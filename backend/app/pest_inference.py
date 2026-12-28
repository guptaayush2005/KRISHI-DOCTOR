"""Wave 3 ONNX Runtime insect pest classifier (7 major CC BY 4.0 pests, INT8, ~31 MB extra RSS).

Does NOT enforce the leaf green-ratio check because real macro insect photos (e.g., bollworm,
fruit fly, whitefly on soil, bark, wood, or white card) often contain little green foliage.
Still rejects flat/blank/extreme-exposure photos and flags uncertain predictions (< 0.58) honestly.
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

PEST_ONNX_PATH = Path(os.getenv("PEST_ONNX_MODEL_PATH", str(PROJECT_ROOT / "model" / "wave3_pests_int8.onnx")))
PEST_CLASSES_PATH = Path(os.getenv("PEST_ONNX_CLASSES_PATH", str(PROJECT_ROOT / "model" / "wave3_pest_classes.json")))
PEST_TEMPERATURE = float(os.getenv("PEST_ONNX_TEMPERATURE", "0.95"))
PEST_CONF_THRESHOLD = float(os.getenv("PEST_CONF_THRESHOLD", "0.58"))
PEST_VERSION_TAG = "wave3-pests-effv2s-int8-7c"

_MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
_STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)

_lock = threading.Lock()
_session = None
_classes: list[str] = []


def is_pest_onnx_ready() -> bool:
    return PEST_ONNX_PATH.is_file() and PEST_CLASSES_PATH.is_file()


def load_pest_model():
    global _session, _classes
    if _session is not None and _classes:
        return _session, _classes
    with _lock:
        if _session is not None and _classes:
            return _session, _classes
        import onnxruntime as ort  # type: ignore

        if not PEST_ONNX_PATH.is_file() or not PEST_CLASSES_PATH.is_file():
            raise FileNotFoundError("Wave 3 pest ONNX artifacts not found.")
        classes = json.loads(PEST_CLASSES_PATH.read_text(encoding="utf-8"))
        opts = ort.SessionOptions()
        opts.intra_op_num_threads = int(os.getenv("KD_ONNX_THREADS", "2"))
        opts.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
        _session = ort.InferenceSession(str(PEST_ONNX_PATH), sess_options=opts, providers=["CPUExecutionProvider"])
        _classes = list(classes)
        return _session, _classes


def _preprocess(img: Image.Image) -> np.ndarray:
    resized = img.convert("RGB").resize((224, 224), Image.Resampling.BILINEAR)
    arr = np.asarray(resized, dtype=np.float32) / 255.0
    norm = (arr - _MEAN) / _STD
    return np.transpose(norm, (2, 0, 1))


def _softmax(logits: np.ndarray, temperature: float) -> np.ndarray:
    t = max(float(temperature), 0.05)
    shifted = (logits / t) - np.max(logits / t, axis=1, keepdims=True)
    exps = np.exp(shifted)
    return exps / np.sum(exps, axis=1, keepdims=True)


def _check_macro_photo_validity(img: Image.Image) -> tuple[bool, str | None]:
    small = img.copy()
    small.thumbnail((200, 200), Image.Resampling.BILINEAR)
    arr = np.asarray(small, dtype=np.float32)
    gray = 0.299 * arr[..., 0] + 0.587 * arr[..., 1] + 0.114 * arr[..., 2]
    brightness = float(np.mean(gray))
    contrast = float(np.std(gray))
    if brightness < 18.0 or brightness > 246.0:
        return False, "extreme_exposure"
    if contrast < 9.0:
        return False, "blank_or_solid"
    return True, None


def predict_pest_image(img: Image.Image) -> dict[str, Any]:
    valid, reason = _check_macro_photo_validity(img)
    if not valid:
        return {
            "status": "invalid_photo",
            "reason": reason,
            "predicted_pest_key": None,
            "confidence": 0.0,
            "top_predictions": [],
            "model_version_tag": PEST_VERSION_TAG,
        }

    session, classes = load_pest_model()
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
    probs = _softmax(logits, temperature=PEST_TEMPERATURE)
    avg = np.sum(probs * wt[:, None], axis=0)
    avg /= max(float(np.sum(avg)), 1e-8)

    order = np.argsort(avg)[::-1][: min(3, len(classes))]
    top = [
        {
            "pest_key": classes[int(i)],
            "confidence": round(float(avg[int(i)]), 4),
            "confidence_pct": round(float(avg[int(i)]) * 100.0, 1),
        }
        for i in order
    ]
    best = top[0]
    if best["confidence"] < PEST_CONF_THRESHOLD:
        return {
            "status": "low_confidence",
            "reason": "below_threshold",
            "predicted_pest_key": best["pest_key"],
            "confidence": best["confidence"],
            "top_predictions": top,
            "model_version_tag": PEST_VERSION_TAG,
        }

    return {
        "status": "detected_pest",
        "reason": None,
        "predicted_pest_key": best["pest_key"],
        "confidence": best["confidence"],
        "top_predictions": top,
        "model_version_tag": PEST_VERSION_TAG,
    }


def get_pest_onnx_info() -> dict[str, Any]:
    if not is_pest_onnx_ready():
        return {"ready": False, "classes": [], "version": None}
    try:
        classes = json.loads(PEST_CLASSES_PATH.read_text(encoding="utf-8"))
        return {
            "ready": True,
            "version": PEST_VERSION_TAG,
            "architecture": "EfficientNetV2-S INT8 (ONNX Runtime)",
            "size_mb": round(PEST_ONNX_PATH.stat().st_size / (1024 * 1024), 2),
            "classes": list(classes),
            "num_classes": len(classes),
        }
    except Exception as exc:
        return {"ready": False, "error": str(exc), "classes": [], "version": None}
