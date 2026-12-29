"""Wave 6A ONNX Runtime classifier (Wheat, Sugarcane, Cotton, Groundnut — CC BY 4.0, INT8).

Designed as a lightweight additive module alongside v3.0 (50c), pest (7c), and nutrient (8c).
Only activates once real trained artifacts exist at:
  model/wave6a_crops_int8.onnx
  model/wave6a_class_names.json
  model/wave6a_model_card.json (optional, for calibrated temperature & metrics)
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

WAVE6A_ONNX_PATH = Path(os.getenv("WAVE6A_ONNX_MODEL_PATH", str(PROJECT_ROOT / "model" / "wave6a_crops_int8.onnx")))
WAVE6A_CLASSES_PATH = Path(os.getenv("WAVE6A_ONNX_CLASSES_PATH", str(PROJECT_ROOT / "model" / "wave6a_class_names.json")))
WAVE6A_CARD_PATH = Path(os.getenv("WAVE6A_ONNX_CARD_PATH", str(PROJECT_ROOT / "model" / "wave6a_model_card.json")))
WAVE6A_CONF_THRESHOLD = float(os.getenv("WAVE6A_CONF_THRESHOLD", "0.52"))

_MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
_STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)

_lock = threading.Lock()
_session = None
_classes: list[str] = []
_meta: dict[str, Any] = {}


def is_wave6a_onnx_ready() -> bool:
    return WAVE6A_ONNX_PATH.is_file() and WAVE6A_CLASSES_PATH.is_file()


def _read_card() -> dict[str, Any]:
    if not WAVE6A_CARD_PATH.is_file():
        return {}
    try:
        return json.loads(WAVE6A_CARD_PATH.read_text(encoding="utf-8"))
    except Exception:
        return {}


def get_wave6a_classes() -> list[str]:
    if not WAVE6A_CLASSES_PATH.is_file():
        return []
    try:
        return list(json.loads(WAVE6A_CLASSES_PATH.read_text(encoding="utf-8")))
    except Exception:
        return []


def load_wave6a_model():
    global _session, _classes, _meta
    if _session is not None and _classes:
        return _session, _classes, _meta
    with _lock:
        if _session is not None and _classes:
            return _session, _classes, _meta
        import onnxruntime as ort  # type: ignore

        if not is_wave6a_onnx_ready():
            raise FileNotFoundError("Wave 6A ONNX artifacts not found.")
        classes = json.loads(WAVE6A_CLASSES_PATH.read_text(encoding="utf-8"))
        card = _read_card()
        opts = ort.SessionOptions()
        opts.intra_op_num_threads = int(os.getenv("KD_ONNX_THREADS", "2"))
        opts.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
        _session = ort.InferenceSession(str(WAVE6A_ONNX_PATH), sess_options=opts, providers=["CPUExecutionProvider"])
        _classes = list(classes)
        _meta = {
            "version": f"wave6a-effv2s-int8-{len(classes)}c",
            "temperature": float(card.get("temperature", 1.0) or 1.0),
            "val_top1_pct": (card.get("val") or {}).get("top1_accuracy_pct"),
            "int8_top1_pct": (card.get("val") or {}).get("int8_top1_accuracy_pct"),
            "macro_f1_pct": (card.get("val") or {}).get("macro_f1_pct"),
            "size_mb": round(WAVE6A_ONNX_PATH.stat().st_size / (1024 * 1024), 2),
        }
        return _session, _classes, _meta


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


def _check_leaf_photo_validity(img: Image.Image) -> tuple[bool, str | None]:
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
    # Broad foliage check (allows rust/yellow/brown diseased leaves, blocks pure white/blue UI screenshots)
    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
    plant_like = ((g > b + 6) & (g >= r - 28)) | ((r > b + 20) & (g > b + 8))
    if float(np.mean(plant_like)) < 0.08:
        return False, "not_plant"
    return True, None


def predict_wave6a_image(img: Image.Image, crop_hint: str | None = None) -> dict[str, Any]:
    valid, reason = _check_leaf_photo_validity(img)
    if not valid:
        return {
            "status": "not_plant" if reason == "not_plant" else "invalid_photo",
            "reason": reason,
            "prediction_key": None,
            "detected_crop_key": None,
            "confidence": 0.0,
            "confidence_pct": 0.0,
            "top_predictions": [],
            "model_version_tag": None,
        }

    session, classes, meta = load_wave6a_model()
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
    probs = _softmax(logits, temperature=meta["temperature"])
    avg = np.sum(probs * wt[:, None], axis=0)
    avg /= max(float(np.sum(avg)), 1e-8)

    # Optional crop filter when farmer explicitly selected Wheat/Sugarcane/Cotton/Groundnut
    hint = (crop_hint or "").strip().lower()
    if hint in {"wheat", "sugarcane", "cotton", "groundnut"}:
        mask = np.array([1.0 if c.lower().startswith(hint + "___") else 0.0 for c in classes], dtype=np.float32)
        if mask.sum() > 0:
            masked = avg * mask
            s = float(masked.sum())
            if s > 1e-8:
                avg = masked / s

    order = np.argsort(avg)[::-1][: min(4, len(classes))]
    top = [
        {
            "class_key": classes[int(i)],
            "crop_key": classes[int(i)].split("___", 1)[0].lower(),
            "confidence": round(float(avg[int(i)]), 4),
            "confidence_pct": round(float(avg[int(i)]) * 100.0, 1),
        }
        for i in order
    ]
    best = top[0]
    is_healthy = "healthy" in best["class_key"].lower()
    if best["confidence"] < WAVE6A_CONF_THRESHOLD:
        status = "low_confidence"
    else:
        status = "healthy" if is_healthy else "diseased"

    return {
        "status": status,
        "reason": "below_threshold" if status == "low_confidence" else None,
        "prediction_key": best["class_key"],
        "detected_crop_key": best["crop_key"],
        "confidence": best["confidence"],
        "confidence_pct": best["confidence_pct"],
        "top_predictions": top,
        "model_version_tag": meta["version"],
    }


def get_wave6a_onnx_info() -> dict[str, Any]:
    if not is_wave6a_onnx_ready():
        return {"ready": False, "classes": [], "version": None, "crops": []}
    try:
        classes = get_wave6a_classes()
        card = _read_card()
        crops = sorted({c.split("___", 1)[0].lower() for c in classes if "___" in c})
        return {
            "ready": True,
            "version": f"wave6a-effv2s-int8-{len(classes)}c",
            "architecture": "EfficientNetV2-S INT8 (ONNX Runtime)",
            "size_mb": round(WAVE6A_ONNX_PATH.stat().st_size / (1024 * 1024), 2),
            "classes": classes,
            "num_classes": len(classes),
            "crops": crops,
            "val_top1_pct": (card.get("val") or {}).get("top1_accuracy_pct"),
            "int8_top1_pct": (card.get("val") or {}).get("int8_top1_accuracy_pct"),
            "macro_f1_pct": (card.get("val") or {}).get("macro_f1_pct"),
            "field_test_accuracy_pct": None,
            "license": "CC BY 4.0",
        }
    except Exception as exc:
        return {"ready": False, "error": str(exc), "classes": [], "version": None, "crops": []}
