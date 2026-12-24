"""Real independent AI model evaluation on dataset/val (Phase 7 Audit).

Evaluates model/crop_disease_model.pth on dataset/val using exact inference transforms
and saves factual accuracy, macro precision/recall/F1, and per-class breakdown.
Never fabricates metrics.
"""

import json
import os
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import torch
from torchvision import datasets, models, transforms
from torch.utils.data import DataLoader

ROOT = Path(__file__).resolve().parent.parent
MODEL_PATH = ROOT / "model" / "crop_disease_model.pth"
CLASS_PATH = ROOT / "model" / "class_names.json"
VAL_DIR = ROOT / "dataset" / "val"
REPORT_PATH = ROOT / "MODEL_VALIDATION_REPORT.md"


def main():
    classes = json.loads(CLASS_PATH.read_text(encoding="utf-8"))
    num_classes = len(classes)

    model = models.mobilenet_v3_small(weights=None)
    model.classifier[-1] = torch.nn.Linear(model.classifier[-1].in_features, num_classes)
    model.load_state_dict(torch.load(MODEL_PATH, map_location="cpu", weights_only=True))
    model.eval()

    tfm = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
    ])
    ds = datasets.ImageFolder(str(VAL_DIR), transform=tfm)
    loader = DataLoader(ds, batch_size=64, shuffle=False, num_workers=0)

    tp = [0] * num_classes
    fp = [0] * num_classes
    fn = [0] * num_classes
    total = 0
    correct = 0

    with torch.no_grad():
        for images, labels in loader:
            outputs = model(images)
            preds = torch.argmax(outputs, dim=1)
            for y, p in zip(labels.tolist(), preds.tolist()):
                total += 1
                if y == p:
                    correct += 1
                    tp[y] += 1
                else:
                    fp[p] += 1
                    fn[y] += 1

    acc = (correct / max(total, 1)) * 100.0
    rows = []
    precs, recs, f1s = [], [], []
    for i, cname in enumerate(classes):
        support = tp[i] + fn[i]
        prec = tp[i] / max(tp[i] + fp[i], 1)
        rec = tp[i] / max(support, 1)
        f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0
        precs.append(prec)
        recs.append(rec)
        f1s.append(f1)
        rows.append((cname, support, prec * 100, rec * 100, f1 * 100))

    macro_p = sum(precs) / num_classes * 100
    macro_r = sum(recs) / num_classes * 100
    macro_f1 = sum(f1s) / num_classes * 100

    md = [
        "# KRISHI DOCTOR — Real AI Model Validation Report",
        "",
        f"- **Evaluated At:** `{datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}`",
        "- **Model Architecture:** `MobileNetV3-Small` (PyTorch)",
        f"- **Weights File:** `model/{MODEL_PATH.name}` ({round(MODEL_PATH.stat().st_size / (1024*1024), 2)} MB)",
        f"- **Validation Split:** `dataset/val/` (**{total}** images across **{num_classes}** classes)",
        "",
        "## Overall Validation Metrics (Measured)",
        f"- **Top-1 Accuracy:** **{acc:.2f}%** ({correct}/{total})",
        f"- **Macro Precision:** **{macro_p:.2f}%**",
        f"- **Macro Recall:** **{macro_r:.2f}%**",
        f"- **Macro F1-Score:** **{macro_f1:.2f}%**",
        "",
        "## Per-Class Validation Breakdown",
        "",
        "| Class | Images | Precision | Recall | F1-Score |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for cname, sup, p, r, f in rows:
        md.append(f"| `{cname}` | {sup} | {p:.1f}% | {r:.1f}% | {f:.1f}% |")

    md.extend([
        "",
        "## Known Limitations (Honest Disclosure)",
        "- Trained on PlantVillage (`dataset/train/`), which consists mostly of controlled single-leaf images. Real-world field photos with harsh shadows, multiple overlapping leaves, mud, or cluttered backgrounds may show lower accuracy.",
        "- Covers **15 classes across 3 crops** (Tomato, Potato, Bell Pepper). Unsupported crops must not be treated as reliable diagnoses.",
        "- Always combine screening results with local Krishi Vigyan Kendra (KVK) confirmation before applying pesticides.",
    ])

    REPORT_PATH.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"VALIDATION DONE: acc={acc:.2f}% macro_f1={macro_f1:.2f}% ({correct}/{total}) -> {REPORT_PATH.name}")


if __name__ == "__main__":
    main()
