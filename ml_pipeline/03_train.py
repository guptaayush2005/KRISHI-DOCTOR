"""Step 4-5: Reproducible GPU transfer-learning trainer (EfficientNetV2-S / MobileNetV3 / ConvNeXt-Tiny)."""

import argparse
import json
from collections import Counter
from pathlib import Path

import torch
import torch.nn as nn
from torch.utils.data import DataLoader
from torchvision import datasets, models, transforms


def build_model(arch: str, num_classes: int) -> nn.Module:
    if arch == "mobilenet_v3_small":
        m = models.mobilenet_v3_small(weights=models.MobileNet_V3_Small_Weights.DEFAULT)
        m.classifier[-1] = nn.Linear(m.classifier[-1].in_features, num_classes)
        return m
    if arch == "efficientnet_v2_s":
        m = models.efficientnet_v2_s(weights=models.EfficientNet_V2_S_Weights.DEFAULT)
        m.classifier[-1] = nn.Linear(m.classifier[-1].in_features, num_classes)
        return m
    if arch == "convnext_tiny":
        m = models.convnext_tiny(weights=models.ConvNeXt_Tiny_Weights.DEFAULT)
        m.classifier[-1] = nn.Linear(m.classifier[-1].in_features, num_classes)
        return m
    raise ValueError(f"Unsupported arch: {arch}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True, help="Split directory containing train/ and val/")
    ap.add_argument("--arch", default="efficientnet_v2_s", choices=["mobilenet_v3_small", "efficientnet_v2_s", "convnext_tiny"])
    ap.add_argument("--img-size", type=int, default=224)
    ap.add_argument("--epochs", type=int, default=25)
    ap.add_argument("--batch-size", type=int, default=32)
    ap.add_argument("--lr", type=float, default=3e-4)
    ap.add_argument("--label-smoothing", type=float, default=0.05)
    ap.add_argument("--init-weights", default="", help="Optional path to existing .pth checkpoint to resume/fine-tune from")
    ap.add_argument("--warm-start-backbone", action="store_true", help="Load matching backbone weights and re-init classifier when class count changes")
    ap.add_argument("--init-best-acc", type=float, default=0.0, help="Initial best val_acc (0-1) when resuming from a checkpoint")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Training {args.arch} on device={device}")

    train_tfm = transforms.Compose([
        transforms.RandomResizedCrop(args.img_size, scale=(0.72, 1.0)),
        transforms.RandomHorizontalFlip(),
        transforms.RandomVerticalFlip(p=0.2),
        transforms.ColorJitter(brightness=0.25, contrast=0.25, saturation=0.2, hue=0.04),
        transforms.RandomRotation(18),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
    ])
    val_tfm = transforms.Compose([
        transforms.Resize((args.img_size, args.img_size)),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
    ])

    train_ds = datasets.ImageFolder(str(Path(args.data) / "train"), transform=train_tfm)
    val_ds = datasets.ImageFolder(str(Path(args.data) / "val"), transform=val_tfm)
    # Align val_ds class indices to train_ds.class_to_idx so subset val dirs (e.g. real-field PlantDoc) never shift labels
    if val_ds.class_to_idx != train_ds.class_to_idx:
        orig_classes = val_ds.classes
        aligned_samples = []
        for path, local_lbl in val_ds.samples:
            cname = orig_classes[local_lbl]
            if cname in train_ds.class_to_idx:
                aligned_samples.append((path, train_ds.class_to_idx[cname]))
        val_ds.samples = aligned_samples
        val_ds.imgs = aligned_samples
        val_ds.targets = [lbl for _, lbl in aligned_samples]
        val_ds.classes = train_ds.classes
        val_ds.class_to_idx = train_ds.class_to_idx
        print(f"Aligned val_ds labels to train canonical classes ({len(val_ds.samples)} images)")
    (out_dir / "class_names.json").write_text(json.dumps(train_ds.classes, indent=2), encoding="utf-8")

    # Inverse-frequency class weighting to handle imbalance (e.g., Potato___healthy vs TYLCV)
    counts = Counter(train_ds.targets)
    total = sum(counts.values())
    weights = torch.tensor(
        [total / max(len(counts) * counts[i], 1) for i in range(len(train_ds.classes))],
        dtype=torch.float32,
        device=device,
    )

    train_loader = DataLoader(train_ds, batch_size=args.batch_size, shuffle=True, num_workers=2, pin_memory=True)
    val_loader = DataLoader(val_ds, batch_size=args.batch_size, shuffle=False, num_workers=2, pin_memory=True)

    model = build_model(args.arch, len(train_ds.classes)).to(device)
    if args.init_weights and Path(args.init_weights).is_file():
        sd = torch.load(args.init_weights, map_location="cpu", weights_only=True)
        if args.warm_start_backbone:
            cur_sd = model.state_dict()
            compatible = {k: v for k, v in sd.items() if k in cur_sd and cur_sd[k].shape == v.shape}
            cur_sd.update(compatible)
            model.load_state_dict(cur_sd)
            print(f"Warm-started {len(compatible)}/{len(cur_sd)} compatible tensors from {args.init_weights}")
        else:
            model.load_state_dict(sd)
            print(f"Loaded initial weights from {args.init_weights}")
    criterion = nn.CrossEntropyLoss(weight=weights, label_smoothing=args.label_smoothing)
    optimizer = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=1e-2)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=args.epochs)
    scaler = torch.amp.GradScaler("cuda", enabled=(device.type == "cuda"))

    best_acc = float(args.init_best_acc)
    history = []
    for epoch in range(1, args.epochs + 1):
        model.train()
        running_loss = 0.0
        for imgs, labels in train_loader:
            imgs, labels = imgs.to(device), labels.to(device)
            optimizer.zero_grad()
            with torch.amp.autocast("cuda", enabled=(device.type == "cuda")):
                logits = model(imgs)
                loss = criterion(logits, labels)
            scaler.scale(loss).backward()
            scaler.step(optimizer)
            scaler.update()
            running_loss += float(loss.item())
        scheduler.step()

        model.eval()
        correct = 0
        total_val = 0
        with torch.no_grad():
            for imgs, labels in val_loader:
                imgs, labels = imgs.to(device), labels.to(device)
                preds = torch.argmax(model(imgs), dim=1)
                correct += int((preds == labels).sum().item())
                total_val += int(labels.size(0))
        val_acc = correct / max(total_val, 1)
        history.append({"epoch": epoch, "train_loss": round(running_loss / max(len(train_loader), 1), 4), "val_acc": round(val_acc, 4)})
        print(f"Epoch {epoch:02d}/{args.epochs} | loss={history[-1]['train_loss']:.4f} | val_acc={val_acc*100:.2f}%")

        if val_acc > best_acc:
            best_acc = val_acc
            torch.save(model.state_dict(), out_dir / "best_model.pth")

    (out_dir / "training_log.json").write_text(json.dumps({"arch": args.arch, "best_val_acc": round(best_acc * 100, 2), "history": history}, indent=2), encoding="utf-8")
    print(f"DONE: Best val_acc={best_acc*100:.2f}% -> {out_dir / 'best_model.pth'}")


if __name__ == "__main__":
    main()
