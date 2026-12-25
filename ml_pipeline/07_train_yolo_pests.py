"""Wave 3: Ultralytics YOLO Object-Detection Trainer for Bounding-Box Pest Datasets.

IMPORTANT:
- Use this script ONLY for datasets with real bounding-box annotations (Pest24 / IP102 bbox / CC-BY YOLO exports).
- For single-label pest photos (no boxes), use 03_train.py (classification) instead.
- Never promote research-only (IP102 / Pest24) weights to commercial production without license clearance.
"""

import argparse
import json
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-yaml", required=True, help="YOLO data.yaml pointing to train/val/test bbox images")
    ap.add_argument("--model", default="yolo11s.pt", help="e.g. yolov8s.pt or yolo11s.pt")
    ap.add_argument("--epochs", type=int, default=60)
    ap.add_argument("--imgsz", type=int, default=640)
    ap.add_argument("--batch", type=int, default=16)
    ap.add_argument("--project", default="work/pest_yolo")
    ap.add_argument("--name", default="run_v1")
    ap.add_argument("--export-onnx", action="store_true")
    args = ap.parse_args()

    try:
        from ultralytics import YOLO
    except ImportError as exc:
        raise SystemExit("Install ultralytics on your GPU environment: pip install ultralytics") from exc

    model = YOLO(args.model)
    model.train(
        data=args.data_yaml,
        epochs=args.epochs,
        imgsz=args.imgsz,
        batch=args.batch,
        project=args.project,
        name=args.name,
        patience=15,
    )
    val_metrics = model.val(data=args.data_yaml, split="val")
    summary = {
        "model": args.model,
        "task": "object_detection",
        "map50": round(float(getattr(val_metrics.box, "map50", 0.0)), 4),
        "map50_95": round(float(getattr(val_metrics.box, "map", 0.0)), 4),
        "precision": round(float(getattr(val_metrics.box, "mp", 0.0)), 4),
        "recall": round(float(getattr(val_metrics.box, "mr", 0.0)), 4),
    }
    out_dir = Path(args.project) / args.name
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "pest_detection_metrics.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("YOLO PEST EVAL:", summary)

    if args.export_onnx:
        model.export(format="onnx", opset=17)


if __name__ == "__main__":
    main()
