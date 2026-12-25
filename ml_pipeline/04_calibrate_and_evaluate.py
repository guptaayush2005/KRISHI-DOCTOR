"""Step 6-8: Temperature scaling calibration on val split + independent field_test evaluation."""

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import DataLoader
from torchvision import datasets, transforms

from importlib import import_module
train_mod = import_module("03_train")


def collect_logits(model, loader, device):
    all_logits, all_labels = [], []
    with torch.no_grad():
        for imgs, labels in loader:
            all_logits.append(model(imgs.to(device)).cpu())
            all_labels.append(labels)
    return torch.cat(all_logits), torch.cat(all_labels)


def compute_ece(probs: np.ndarray, labels: np.ndarray, n_bins: int = 15) -> float:
    confs = np.max(probs, axis=1)
    preds = np.argmax(probs, axis=1)
    accs = (preds == labels).astype(np.float32)
    ece = 0.0
    for i in range(n_bins):
        lo, hi = i / n_bins, (i + 1) / n_bins
        mask = (confs > lo) & (confs <= hi)
        if np.any(mask):
            ece += (np.sum(mask) / len(labels)) * abs(np.mean(accs[mask]) - np.mean(confs[mask]))
    return round(float(ece), 4)


def fit_temperature(logits: torch.Tensor, labels: torch.Tensor) -> float:
    temp = nn.Parameter(torch.ones(1))
    opt = torch.optim.LBFGS([temp], lr=0.05, max_iter=50)
    crit = nn.CrossEntropyLoss()

    def closure():
        opt.zero_grad()
        loss = crit(logits / temp.clamp(min=0.05), labels)
        loss.backward()
        return loss

    opt.step(closure)
    return round(float(temp.clamp(min=0.05).item()), 4)


def metrics_summary(logits: torch.Tensor, labels: torch.Tensor, temp: float, classes: list[str]):
    probs = torch.softmax(logits / temp, dim=1).numpy()
    y = labels.numpy()
    preds = np.argmax(probs, axis=1)
    acc = float(np.mean(preds == y) * 100.0)
    ece = compute_ece(probs, y)
    per_class = []
    f1s = []
    for i, cname in enumerate(classes):
        tp = int(np.sum((preds == i) & (y == i)))
        fp = int(np.sum((preds == i) & (y != i)))
        fn = int(np.sum((preds != i) & (y == i)))
        sup = tp + fn
        if sup == 0:
            continue
        p = tp / max(tp + fp, 1)
        r = tp / max(sup, 1)
        f1 = (2 * p * r / (p + r)) if (p + r) > 0 else 0.0
        f1s.append(f1)
        per_class.append({"class_key": cname, "support": sup, "precision_pct": round(p * 100, 1), "recall_pct": round(r * 100, 1), "f1_pct": round(f1 * 100, 1)})
    return {
        "top1_accuracy_pct": round(acc, 2),
        "macro_f1_pct": round(float(np.mean(f1s) * 100.0) if f1s else 0.0, 2),
        "ece": ece,
        "num_images": int(len(y)),
        "per_class": per_class,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--checkpoint", required=True)
    ap.add_argument("--classes", required=True)
    ap.add_argument("--arch", default="efficientnet_v2_s")
    ap.add_argument("--val-dir", required=True)
    ap.add_argument("--field-dir", default="")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    classes = json.loads(Path(args.classes).read_text(encoding="utf-8"))
    model = train_mod.build_model(args.arch, len(classes))
    model.load_state_dict(torch.load(args.checkpoint, map_location="cpu", weights_only=True))
    model.to(device).eval()

    tfm = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
    ])
    val_ds = datasets.ImageFolder(args.val_dir, transform=tfm)
    val_logits, val_labels = collect_logits(model, DataLoader(val_ds, batch_size=64, shuffle=False), device)
    temp = fit_temperature(val_logits, val_labels)
    card = {
        "evaluated_at": datetime.now(timezone.utc).isoformat(),
        "architecture": args.arch,
        "num_classes": len(classes),
        "temperature": temp,
        "val": metrics_summary(val_logits, val_labels, temp, classes),
        "field_test": None,
    }
    if args.field_dir and Path(args.field_dir).is_dir():
        field_ds = datasets.ImageFolder(args.field_dir, transform=tfm)
        f_logits, f_labels = collect_logits(model, DataLoader(field_ds, batch_size=64, shuffle=False), device)
        card["field_test"] = metrics_summary(f_logits, f_labels, temp, field_ds.classes)

    Path(args.out).write_text(json.dumps(card, indent=2), encoding="utf-8")
    print(f"MODEL CARD SAVED: T={temp} val_acc={card['val']['top1_accuracy_pct']}% -> {args.out}")


if __name__ == "__main__":
    main()
