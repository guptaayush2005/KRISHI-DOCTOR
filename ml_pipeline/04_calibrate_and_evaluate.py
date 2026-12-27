"""Step 6-8: Temperature scaling calibration, Confusion Matrix, and Baseline Regression Gate."""

import argparse
import json
from datetime import datetime, timezone
from importlib import import_module
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import DataLoader
from torchvision import datasets, transforms

train_mod = import_module("03_train")

# Measured v1.0-mobilenetv3-15c baseline from MODEL_VALIDATION_REPORT.md (2026-12-24)
DEFAULT_BASELINE_V1 = {
    "version_tag": "v1.0-mobilenetv3-15c",
    "top1_accuracy_pct": 93.78,
    "macro_f1_pct": 93.37,
    "per_class_f1": {
        "Pepper__bell___Bacterial_spot": 95.5,
        "Pepper__bell___healthy": 98.0,
        "Potato___Early_blight": 97.3,
        "Potato___Late_blight": 95.5,
        "Potato___healthy": 95.4,
        "Tomato_Bacterial_spot": 96.1,
        "Tomato_Early_blight": 77.6,
        "Tomato_Late_blight": 89.5,
        "Tomato_Leaf_Mold": 93.2,
        "Tomato_Septoria_leaf_spot": 92.9,
        "Tomato_Spider_mites_Two_spotted_spider_mite": 92.4,
        "Tomato__Target_Spot": 87.8,
        "Tomato__Tomato_YellowLeaf__Curl_Virus": 97.6,
        "Tomato__Tomato_mosaic_virus": 94.0,
        "Tomato_healthy": 97.8,
    },
}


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


def metrics_summary(logits: torch.Tensor, labels: torch.Tensor, temp: float, classes: list[str], save_cm_png: Path | None = None):
    probs = torch.softmax(logits / temp, dim=1).numpy()
    y = labels.numpy()
    preds = np.argmax(probs, axis=1)
    n = len(classes)
    cm = np.zeros((n, n), dtype=int)
    for yt, yp in zip(y, preds):
        if 0 <= yt < n and 0 <= yp < n:
            cm[yt, yp] += 1

    acc = float(np.mean(preds == y) * 100.0)
    ece = compute_ece(probs, y)
    per_class = []
    f1s, precs, recs = [], [], []
    for i, cname in enumerate(classes):
        tp = int(cm[i, i])
        fp = int(np.sum(cm[:, i]) - tp)
        fn = int(np.sum(cm[i, :]) - tp)
        sup = tp + fn
        if sup == 0:
            continue
        p = tp / max(tp + fp, 1)
        r = tp / max(sup, 1)
        f1 = (2 * p * r / (p + r)) if (p + r) > 0 else 0.0
        f1s.append(f1)
        precs.append(p)
        recs.append(r)
        per_class.append({
            "class_key": cname,
            "support": sup,
            "precision_pct": round(p * 100, 1),
            "recall_pct": round(r * 100, 1),
            "f1_pct": round(f1 * 100, 1),
        })

    if save_cm_png is not None:
        try:
            import matplotlib.pyplot as plt
            fig, ax = plt.subplots(figsize=(max(6, n * 0.42), max(5, n * 0.36)))
            ax.imshow(cm, cmap="Greens")
            ax.set_xticks(range(n))
            ax.set_yticks(range(n))
            ax.set_xticklabels(classes, rotation=90, fontsize=6)
            ax.set_yticklabels(classes, fontsize=6)
            ax.set_xlabel("Predicted")
            ax.set_ylabel("Actual")
            ax.set_title("Confusion Matrix")
            fig.tight_layout()
            fig.savefig(save_cm_png, dpi=150)
            plt.close(fig)
        except Exception:
            pass

    return {
        "top1_accuracy_pct": round(acc, 2),
        "macro_precision_pct": round(float(np.mean(precs) * 100.0) if precs else 0.0, 2),
        "macro_recall_pct": round(float(np.mean(recs) * 100.0) if recs else 0.0, 2),
        "macro_f1_pct": round(float(np.mean(f1s) * 100.0) if f1s else 0.0, 2),
        "ece": ece,
        "num_images": int(len(y)),
        "per_class": per_class,
        "confusion_matrix": cm.tolist(),
    }


def evaluate_promotion_gate(val_metrics: dict, field_metrics: dict | None, baseline: dict, max_drop_pct: float = 2.0) -> dict:
    reasons = []
    passed = True
    current_by_class = {r["class_key"]: r["f1_pct"] for r in val_metrics["per_class"]}
    regressions = []
    for ck, base_f1 in baseline.get("per_class_f1", {}).items():
        if ck in current_by_class:
            delta = round(current_by_class[ck] - base_f1, 1)
            if delta < -max_drop_pct:
                regressions.append({"class_key": ck, "baseline_f1": base_f1, "candidate_f1": current_by_class[ck], "delta": delta})
    if regressions:
        passed = False
        reasons.append(f"Baseline regression detected on {len(regressions)} existing v1.0 class(es) (> {max_drop_pct}% F1 drop).")
    if field_metrics is None:
        reasons.append("No independent real-world field_test split evaluated (required before production promotion).")
        passed = False
    return {
        "passed": passed,
        "baseline_version": baseline.get("version_tag"),
        "delta_top1_vs_baseline": round(val_metrics["top1_accuracy_pct"] - baseline["top1_accuracy_pct"], 2),
        "delta_macro_f1_vs_baseline": round(val_metrics["macro_f1_pct"] - baseline["macro_f1_pct"], 2),
        "existing_class_regressions": regressions,
        "reasons": reasons if reasons else ["Passed all baseline regression and independent field-test gates."],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--checkpoint", required=True)
    ap.add_argument("--classes", required=True)
    ap.add_argument("--arch", default="efficientnet_v2_s")
    ap.add_argument("--val-dir", required=True)
    ap.add_argument("--test-dir", default="")
    ap.add_argument("--field-dir", default="")
    ap.add_argument("--commercial-only", action="store_true", default=True)
    ap.add_argument("--baseline-json", default="")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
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
    model_idx_map = {cname: i for i, cname in enumerate(classes)}

    def remap_to_canonical(ds, logits, labels):
        remapped = []
        keep_mask = []
        for lbl in labels.tolist():
            cname = ds.classes[lbl]
            if cname in model_idx_map:
                remapped.append(model_idx_map[cname])
                keep_mask.append(True)
            else:
                keep_mask.append(False)
        keep_t = torch.tensor(keep_mask, dtype=torch.bool)
        return logits[keep_t], torch.tensor(remapped, dtype=torch.long)

    val_ds = datasets.ImageFolder(args.val_dir, transform=tfm)
    raw_val_logits, raw_val_labels = collect_logits(model, DataLoader(val_ds, batch_size=64, shuffle=False), device)
    val_logits, val_labels = remap_to_canonical(val_ds, raw_val_logits, raw_val_labels)
    temp = fit_temperature(val_logits, val_labels)

    val_metrics = metrics_summary(val_logits, val_labels, temp, classes, save_cm_png=out_path.parent / "confusion_matrix_val.png")
    test_metrics = None
    if args.test_dir and Path(args.test_dir).is_dir():
        t_ds = datasets.ImageFolder(args.test_dir, transform=tfm)
        raw_t_logits, raw_t_labels = collect_logits(model, DataLoader(t_ds, batch_size=64, shuffle=False), device)
        t_logits, t_labels = remap_to_canonical(t_ds, raw_t_logits, raw_t_labels)
        if t_labels.numel() > 0:
            test_metrics = metrics_summary(t_logits, t_labels, temp, classes, save_cm_png=out_path.parent / "confusion_matrix_test.png")

    field_metrics = None
    if args.field_dir and Path(args.field_dir).is_dir():
        f_ds = datasets.ImageFolder(args.field_dir, transform=tfm)
        raw_f_logits, raw_f_labels = collect_logits(model, DataLoader(f_ds, batch_size=64, shuffle=False), device)
        f_logits, f_labels = remap_to_canonical(f_ds, raw_f_logits, raw_f_labels)
        if f_labels.numel() > 0:
            field_metrics = metrics_summary(
                f_logits,
                f_labels,
                temp,
                classes,
                save_cm_png=out_path.parent / "confusion_matrix_field.png",
            )

    baseline = json.loads(Path(args.baseline_json).read_text(encoding="utf-8")) if args.baseline_json else DEFAULT_BASELINE_V1
    gate = evaluate_promotion_gate(val_metrics, field_metrics, baseline)

    card = {
        "evaluated_at": datetime.now(timezone.utc).isoformat(),
        "architecture": args.arch,
        "commercial_only": args.commercial_only,
        "num_classes": len(classes),
        "classes": classes,
        "temperature": temp,
        "val": val_metrics,
        "test": test_metrics,
        "field_test": field_metrics,
        "promotion_gate": gate,
    }
    out_path.write_text(json.dumps(card, indent=2), encoding="utf-8")
    print(f"MODEL CARD SAVED: T={temp} val_acc={val_metrics['top1_accuracy_pct']}% macro_f1={val_metrics['macro_f1_pct']}% gate_passed={gate['passed']} -> {out_path}")


if __name__ == "__main__":
    main()
