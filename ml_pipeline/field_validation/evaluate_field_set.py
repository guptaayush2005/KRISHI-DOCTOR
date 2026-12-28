"""Real external field-image evaluator for Wave 3 Pests (7c) & Wave 4 Nutrients (8c).

- Uses exact 224x224 bilinear RGB + ImageNet normalization preprocessing from production inference.
- NEVER fabricates accuracy: if no labelled images exist, prints BLOCKED honestly and exits 0.
- Supports evaluating future Sulfur/Zinc/Copper folders in a SEPARATE non-trained bucket
  (never adds S/Zn/Cu to the model's supported classes!).
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent.parent
MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)
EXTS = {".jpg", ".jpeg", ".png", ".webp"}


def preprocess(path: Path) -> np.ndarray:
    img = Image.open(path).convert("RGB").resize((224, 224), Image.Resampling.BILINEAR)
    arr = np.asarray(img, dtype=np.float32) / 255.0
    return np.transpose((arr - MEAN) / STD, (2, 0, 1))[None, ...]


def softmax(logits: np.ndarray, temperature: float) -> np.ndarray:
    scaled = logits / max(float(temperature), 0.05)
    exps = np.exp(scaled - np.max(scaled, axis=1, keepdims=True))
    return exps / np.sum(exps, axis=1, keepdims=True)


def evaluate(task: str, data_dir: Path, out_json: Path | None) -> int:
    import onnxruntime as ort

    if task == "pests":
        model_path = ROOT / "model" / "wave3_pests_int8.onnx"
        classes_path = ROOT / "model" / "wave3_pest_classes.json"
        temperature = 0.95
        future_only = []
    elif task == "nutrients":
        model_path = ROOT / "model" / "wave4_nutrients_int8.onnx"
        classes_path = ROOT / "model" / "wave4_nutrient_classes.json"
        temperature = 1.1223
        future_only = ["sulfur", "zinc", "copper"]
    else:
        raise ValueError("task must be 'pests' or 'nutrients'")

    classes = json.loads(classes_path.read_text(encoding="utf-8"))
    if not data_dir.is_dir():
        print(f"BLOCKED: Field dataset directory not found: {data_dir}")
        return 0

    samples: list[tuple[str, Path]] = []
    for cls in classes:
        cdir = data_dir / cls
        if cdir.is_dir():
            for fp in sorted(cdir.iterdir()):
                if fp.suffix.lower() in EXTS:
                    samples.append((cls, fp))

    future_counts = {}
    for fcls in future_only:
        fdir = data_dir / "future_eval_only" / fcls
        future_counts[fcls] = len([fp for fp in fdir.iterdir() if fp.suffix.lower() in EXTS]) if fdir.is_dir() else 0

    if not samples:
        print(f"BLOCKED: 0 labelled field images found in {data_dir} for trained {task} classes {classes}.")
        print(f"FUTURE_ONLY_COUNTS (NOT added to model classes): {future_counts}")
        return 0

    opts = ort.SessionOptions()
    opts.intra_op_num_threads = 2
    sess = ort.InferenceSession(str(model_path), sess_options=opts, providers=["CPUExecutionProvider"])
    inp_name = sess.get_inputs()[0].name

    top1_ok = 0
    top3_ok = 0
    cls_to_idx = {c: i for i, c in enumerate(classes)}
    cm = np.zeros((len(classes), len(classes)), dtype=int)
    errors = []

    for label, fp in samples:
        x = preprocess(fp)
        logits = sess.run(None, {inp_name: x})[0]
        probs = softmax(logits, temperature)[0]
        order = np.argsort(probs)[::-1]
        pred = classes[int(order[0])]
        top3 = [classes[int(i)] for i in order[:3]]
        y_true = cls_to_idx[label]
        y_pred = int(order[0])
        cm[y_true, y_pred] += 1
        if pred == label:
            top1_ok += 1
        else:
            errors.append({"file": str(fp.relative_to(data_dir)), "true": label, "pred": pred, "conf": round(float(probs[y_pred]), 4)})
        if label in top3:
            top3_ok += 1

    per_class = []
    f1s = []
    for i, c in enumerate(classes):
        tp = int(cm[i, i])
        fp = int(cm[:, i].sum() - tp)
        fn = int(cm[i, :].sum() - tp)
        sup = int(cm[i, :].sum())
        prec = tp / (tp + fp) if (tp + fp) else 0.0
        rec = tp / (tp + fn) if (tp + fn) else 0.0
        f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) else 0.0
        if sup > 0:
            f1s.append(f1)
        per_class.append({"class": c, "support": sup, "precision_pct": round(prec * 100, 1), "recall_pct": round(rec * 100, 1), "f1_pct": round(f1 * 100, 1)})

    report = {
        "task": task,
        "num_samples": len(samples),
        "top1_accuracy_pct": round((top1_ok / len(samples)) * 100, 2),
        "top3_accuracy_pct": round((top3_ok / len(samples)) * 100, 2),
        "macro_f1_pct": round((sum(f1s) / len(f1s)) * 100, 2) if f1s else 0.0,
        "per_class": per_class,
        "confusion_matrix": cm.tolist(),
        "false_predictions_sample": errors[:30],
        "future_eval_only_counts": future_counts,
        "distribution": dict(Counter(lbl for lbl, _ in samples)),
    }
    print(json.dumps({k: report[k] for k in ("task", "num_samples", "top1_accuracy_pct", "top3_accuracy_pct", "macro_f1_pct", "future_eval_only_counts")}, indent=2))
    if out_json:
        out_json.parent.mkdir(parents=True, exist_ok=True)
        out_json.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", choices=["pests", "nutrients"], required=True)
    ap.add_argument("--data-dir", required=True)
    ap.add_argument("--out-json", default="")
    args = ap.parse_args()
    return evaluate(args.task, Path(args.data_dir), Path(args.out_json) if args.out_json else None)


if __name__ == "__main__":
    raise SystemExit(main())
