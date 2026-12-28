"""Wave 4 ONNX Runtime nutrient-deficiency visual screening classifier (CoLeaf v2, CC BY 4.0, 8 classes).

Covers: Boron (B), Calcium (Ca), Iron (Fe), Magnesium (Mg), Manganese (Mn), Nitrogen (N), Phosphorus (P), Potassium (K).
Sulfur (S), Zinc (Zn), and Copper (Cu) remain honestly COMING SOON.

NOTE: Trained on CoLeaf coffee leaves — treat results as preliminary visual screening for stressed leaves,
NEVER as a replacement for a Soil Health Card / laboratory soil or leaf-tissue test.
"""

from __future__ import annotations

import json
import os
import threading
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageOps

from .config import PROJECT_ROOT

NUTRIENT_ONNX_PATH = Path(os.getenv("NUTRIENT_ONNX_MODEL_PATH", str(PROJECT_ROOT / "model" / "wave4_nutrients_int8.onnx")))
NUTRIENT_CLASSES_PATH = Path(os.getenv("NUTRIENT_ONNX_CLASSES_PATH", str(PROJECT_ROOT / "model" / "wave4_nutrient_classes.json")))
NUTRIENT_TEMPERATURE = float(os.getenv("NUTRIENT_ONNX_TEMPERATURE", "1.1223"))
NUTRIENT_CONF_THRESHOLD = float(os.getenv("NUTRIENT_CONF_THRESHOLD", "0.45"))
NUTRIENT_VERSION_TAG = "wave4-nutrients-effv2s-int8-8c"

_MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
_STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)

_lock = threading.Lock()
_session = None
_classes: list[str] = []


def is_nutrient_onnx_ready() -> bool:
    return NUTRIENT_ONNX_PATH.is_file() and NUTRIENT_CLASSES_PATH.is_file()


def load_nutrient_model():
    global _session, _classes
    if _session is not None and _classes:
        return _session, _classes
    with _lock:
        if _session is not None and _classes:
            return _session, _classes
        import onnxruntime as ort  # type: ignore

        if not NUTRIENT_ONNX_PATH.is_file() or not NUTRIENT_CLASSES_PATH.is_file():
            raise FileNotFoundError("Wave 4 nutrient ONNX artifacts not found.")
        classes = json.loads(NUTRIENT_CLASSES_PATH.read_text(encoding="utf-8"))
        opts = ort.SessionOptions()
        opts.intra_op_num_threads = int(os.getenv("KD_ONNX_THREADS", "2"))
        opts.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
        _session = ort.InferenceSession(str(NUTRIENT_ONNX_PATH), sess_options=opts, providers=["CPUExecutionProvider"])
        _classes = list(classes)
        return _session, _classes


def _preprocess(img: Image.Image) -> np.ndarray:
    resized = img.convert("RGB").resize((224, 224), Image.Resampling.BILINEAR)
    arr = np.asarray(resized, dtype=np.float32) / 255.0
    norm = (arr - _MEAN) / _STD
    return np.transpose(norm, (2, 0, 1))


def _softmax(logits: np.ndarray, temperature: float) -> np.ndarray:
    t = max(float(temperature), 0.05)
    scaled = logits / t
    shifted = scaled - np.max(scaled, axis=1, keepdims=True)
    exps = np.exp(shifted)
    return exps / np.sum(exps, axis=1, keepdims=True)


def predict_nutrient_image(img: Image.Image) -> dict[str, Any]:
    session, classes = load_nutrient_model()
    w, h = img.size
    cx0, cy0, cx1, cy1 = int(w * 0.1), int(h * 0.1), int(w * 0.9), int(h * 0.9)
    views = [img, ImageOps.mirror(img)]
    weights = [0.55, 0.20]
    if (cx1 - cx0) >= 80 and (cy1 - cy0) >= 80:
        views.append(img.crop((cx0, cy0, cx1, cy1)))
        weights.append(0.25)
    wt = np.array(weights, dtype=np.float32)
    wt /= np.sum(wt)

    batch = np.stack([_preprocess(v) for v in views], axis=0)
    inp_name = session.get_inputs()[0].name
    logits = session.run(None, {inp_name: batch})[0]
    probs = _softmax(logits, temperature=NUTRIENT_TEMPERATURE)
    avg = np.sum(probs * wt[:, None], axis=0)
    avg /= max(float(np.sum(avg)), 1e-8)

    order = np.argsort(avg)[::-1][: min(3, len(classes))]
    top = [
        {
            "nutrient_key": classes[int(i)],
            "confidence": round(float(avg[int(i)]), 4),
            "confidence_pct": round(float(avg[int(i)]) * 100.0, 1),
        }
        for i in order
    ]
    best = top[0]
    status = "detected_deficiency" if best["confidence"] >= NUTRIENT_CONF_THRESHOLD else "low_confidence"
    return {
        "status": status,
        "predicted_nutrient_key": best["nutrient_key"],
        "confidence": best["confidence"],
        "top_predictions": top,
        "model_version_tag": NUTRIENT_VERSION_TAG,
    }


def get_nutrient_onnx_info() -> dict[str, Any]:
    if not is_nutrient_onnx_ready():
        return {"ready": False, "classes": [], "version": None}
    try:
        classes = json.loads(NUTRIENT_CLASSES_PATH.read_text(encoding="utf-8"))
        return {
            "ready": True,
            "version": NUTRIENT_VERSION_TAG,
            "architecture": "EfficientNetV2-S INT8 (ONNX Runtime)",
            "size_mb": round(NUTRIENT_ONNX_PATH.stat().st_size / (1024 * 1024), 2),
            "classes": list(classes),
            "num_classes": len(classes),
        }
    except Exception as exc:
        return {"ready": False, "error": str(exc), "classes": [], "version": None}
