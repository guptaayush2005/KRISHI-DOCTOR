"""Optional ONNX Runtime inference adapter for KRISHI DOCTOR v2.0+ (EfficientNetV2-S).

Designed for hosts with >= 2 GB RAM (e.g., Hugging Face Spaces Docker Basic 16 GB free,
Render Standard 2 GB, or Google Cloud Run).

NOTE: Does NOT replace the live v1.0-mobilenetv3-15c PyTorch backend automatically.
Enable explicitly via env vars ONLY after a candidate model passes the promotion gate:
    KD_ONNX_MODEL_PATH=/path/to/model.onnx
    KD_ONNX_CARD_PATH=/path/to/model_card.json
"""

from __future__ import annotations

import json
import os
import threading
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

IMG_SIZE = 224
IMAGENET_MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
IMAGENET_STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)

_lock = threading.Lock()
_session = None
_meta: dict[str, Any] = {}


def is_onnx_configured() -> bool:
    model_path = os.getenv("KD_ONNX_MODEL_PATH", "").strip()
    card_path = os.getenv("KD_ONNX_CARD_PATH", "").strip()
    return bool(model_path and card_path and Path(model_path).is_file() and Path(card_path).is_file())


def load_onnx_model():
    """Thread-safe lazy loader for onnxruntime InferenceSession + model_card metadata."""
    global _session, _meta
    if _session is not None and _meta:
        return _session, _meta

    with _lock:
        if _session is not None and _meta:
            return _session, _meta

        try:
            import onnxruntime as ort  # type: ignore
        except ImportError as exc:
            raise RuntimeError(
                "onnxruntime is not installed. Install with `pip install onnxruntime`."
            ) from exc

        model_path = Path(os.getenv("KD_ONNX_MODEL_PATH", ""))
        card_path = Path(os.getenv("KD_ONNX_CARD_PATH", ""))
        if not model_path.is_file():
            raise FileNotFoundError(f"ONNX model not found: {model_path}")
        if not card_path.is_file():
            raise FileNotFoundError(f"model_card.json not found: {card_path}")

        card = json.loads(card_path.read_text(encoding="utf-8"))
        classes = list(card.get("classes") or [])
        if not classes:
            raise ValueError(f"No classes found in {card_path}")

        sess_opts = ort.SessionOptions()
        sess_opts.intra_op_num_threads = int(os.getenv("KD_ONNX_THREADS", "2"))
        sess_opts.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL

        _session = ort.InferenceSession(
            str(model_path),
            sess_options=sess_opts,
            providers=["CPUExecutionProvider"],
        )
        _meta = {
            "model_file": model_path.name,
            "model_size_mb": round(model_path.stat().st_size / (1024 * 1024), 2),
            "architecture": card.get("architecture", "efficientnet_v2_s"),
            "classes": classes,
            "num_classes": len(classes),
            "temperature": float(card.get("temperature", 1.0) or 1.0),
            "commercial_only": bool(card.get("commercial_only", True)),
            "promotion_gate_passed": bool((card.get("promotion_gate") or {}).get("passed", False)),
            "val_top1_pct": (card.get("val") or {}).get("top1_accuracy_pct"),
            "field_top1_pct": (card.get("field_test") or {}).get("top1_accuracy_pct"),
        }
        return _session, _meta


def _preprocess(img: Image.Image) -> np.ndarray:
    resized = img.convert("RGB").resize((IMG_SIZE, IMG_SIZE), Image.Resampling.BILINEAR)
    arr = np.asarray(resized, dtype=np.float32) / 255.0
    norm = (arr - IMAGENET_MEAN) / IMAGENET_STD
    chw = np.transpose(norm, (2, 0, 1))
    return np.expand_dims(chw, axis=0)


def _softmax(logits: np.ndarray, temperature: float = 1.0) -> np.ndarray:
    t = max(float(temperature), 0.05)
    scaled = logits / t
    shifted = scaled - np.max(scaled)
    exps = np.exp(shifted)
    return exps / np.sum(exps)


def predict_onnx(img: Image.Image, top_k: int = 4) -> dict[str, Any]:
    """Run calibrated ONNX CPU inference on a validated PIL leaf image."""
    session, meta = load_onnx_model()
    inp_name = session.get_inputs()[0].name
    tensor = _preprocess(img)
    logits = session.run(None, {inp_name: tensor})[0][0]
    probs = _softmax(logits, temperature=meta["temperature"])

    classes = meta["classes"]
    order = np.argsort(probs)[::-1][: max(1, min(top_k, len(classes)))]
    top_predictions = [
        {
            "class_key": classes[int(i)],
            "confidence": round(float(probs[int(i)]) * 100.0, 2),
        }
        for i in order
    ]
    best = top_predictions[0]
    return {
        "engine": "onnxruntime-cpu",
        "architecture": meta["architecture"],
        "model_file": meta["model_file"],
        "temperature": meta["temperature"],
        "predicted_class": best["class_key"],
        "confidence_pct": best["confidence"],
        "top_predictions": top_predictions,
        "num_classes": meta["num_classes"],
    }


def get_onnx_status() -> dict[str, Any]:
    if not is_onnx_configured():
        return {"configured": False, "loaded": False}
    try:
        _, meta = load_onnx_model()
        return {"configured": True, "loaded": True, **meta}
    except Exception as exc:
        return {"configured": True, "loaded": False, "error": str(exc)}
