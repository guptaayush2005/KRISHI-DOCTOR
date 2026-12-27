"""Advanced PyTorch MobileNetV3-Small plant disease inference & preprocessing service.

Phase 2 enhancements:
- Automatic gentle exposure/contrast preprocessing for field photos.
- Multi-crop Test-Time Augmentation (TTA) + multi-leaf quadrant awareness using real model outputs.
- Aggregated per-crop probability distribution (Tomato / Potato / Bell Pepper).
- Clear blurry vs. severely blurry image handling.
- Improved non-plant / irrelevant image rejection (foliage + skin/UI/flat/aspect checks).
- Top-4 real softmax alternative candidates (never fabricated percentages).
"""

import io
import json
import math
import os
import threading
import uuid
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageEnhance, ImageOps, UnidentifiedImageError

from .config import (
    ALLOWED_IMAGE_EXTENSIONS,
    ALLOWED_IMAGE_FORMATS,
    CLASS_NAMES_PATH,
    CONFIDENCE_THRESHOLD,
    MAX_UPLOAD_BYTES,
    MODEL_ENGINE,
    MODEL_PATH,
    ONNX_CLASS_NAMES_PATH,
    ONNX_MODEL_PATH,
    ONNX_TEMPERATURE,
    UPLOAD_DIR,
)
from .disease_kb_v2 import V2_CLASS_TO_CROP, V2_HEALTHY_KEYS
from .disease_kb_v3 import V3_CLASS_TO_CROP, V3_HEALTHY_KEYS

IMG_SIZE = 224
MIN_DIMENSION = 120
SEVERE_BLUR_THRESHOLD = 18.0
SOFT_BLUR_THRESHOLD = 42.0
PLANT_FOLIAGE_MIN_RATIO = 0.22
GREEN_MIN_RATIO = 0.09
CENTER_FOLIAGE_MIN_RATIO = 0.16
MIN_CROP_CONFIDENCE = 0.58

HEALTHY_CLASS_KEYS = {
    "Pepper__bell___healthy",
    "Potato___healthy",
    "Tomato_healthy",
} | V2_HEALTHY_KEYS | V3_HEALTHY_KEYS

CLASS_TO_CROP = {
    "Pepper__bell___Bacterial_spot": "bell_pepper",
    "Pepper__bell___healthy": "bell_pepper",
    "Potato___Early_blight": "potato",
    "Potato___Late_blight": "potato",
    "Potato___healthy": "potato",
    "Tomato_Bacterial_spot": "tomato",
    "Tomato_Early_blight": "tomato",
    "Tomato_Late_blight": "tomato",
    "Tomato_Leaf_Mold": "tomato",
    "Tomato_Septoria_leaf_spot": "tomato",
    "Tomato_Spider_mites_Two_spotted_spider_mite": "tomato",
    "Tomato__Target_Spot": "tomato",
    "Tomato__Tomato_YellowLeaf__Curl_Virus": "tomato",
    "Tomato__Tomato_mosaic_virus": "tomato",
    "Tomato_healthy": "tomato",
    **V2_CLASS_TO_CROP,
    **V3_CLASS_TO_CROP,
}

_IMAGENET_MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
_IMAGENET_STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)

_model_lock = threading.Lock()
_cached_engine: str | None = None
_cached_model: Any = None
_cached_classes: list[str] = []


def _select_engine() -> str:
    if MODEL_ENGINE == "pytorch":
        return "pytorch"
    if MODEL_ENGINE == "onnx":
        return "onnx"
    # "auto": prefer lightweight INT8 ONNX v2.0 when available (saves ~250 MB RAM!)
    if ONNX_MODEL_PATH.is_file() and ONNX_CLASS_NAMES_PATH.is_file():
        try:
            import onnxruntime  # noqa: F401
            return "onnx"
        except ImportError:
            pass
    return "pytorch"


def _pil_to_normalized_chw(img: Image.Image) -> np.ndarray:
    resized = img.convert("RGB").resize((IMG_SIZE, IMG_SIZE), Image.Resampling.BILINEAR)
    arr = np.asarray(resized, dtype=np.float32) / 255.0
    norm = (arr - _IMAGENET_MEAN) / _IMAGENET_STD
    return np.transpose(norm, (2, 0, 1))


def _softmax_np(logits: np.ndarray, temperature: float = 1.0) -> np.ndarray:
    t = max(float(temperature), 0.05)
    scaled = logits / t
    shifted = scaled - np.max(scaled, axis=1, keepdims=True)
    exps = np.exp(shifted)
    return exps / np.sum(exps, axis=1, keepdims=True)


def load_model() -> tuple[Any, list[str]]:
    global _cached_engine, _cached_model, _cached_classes
    if _cached_model is not None and _cached_classes:
        return _cached_model, _cached_classes

    with _model_lock:
        if _cached_model is not None and _cached_classes:
            return _cached_model, _cached_classes

        engine = _select_engine()
        if engine == "onnx":
            import onnxruntime as ort  # type: ignore

            if not ONNX_CLASS_NAMES_PATH.is_file():
                raise FileNotFoundError(f"ONNX class names file not found: {ONNX_CLASS_NAMES_PATH}")
            if not ONNX_MODEL_PATH.is_file():
                raise FileNotFoundError(f"ONNX model file not found: {ONNX_MODEL_PATH}")

            with open(ONNX_CLASS_NAMES_PATH, "r", encoding="utf-8") as f:
                class_names = json.load(f)

            opts = ort.SessionOptions()
            opts.intra_op_num_threads = int(os.getenv("KD_ONNX_THREADS", "2"))
            opts.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
            session = ort.InferenceSession(
                str(ONNX_MODEL_PATH),
                sess_options=opts,
                providers=["CPUExecutionProvider"],
            )
            _cached_engine = "onnx"
            _cached_model = session
            _cached_classes = class_names
            return _cached_model, _cached_classes

        # Lazy PyTorch fallback (only imported if explicitly needed for .pth checkpoints)
        import torch
        from torchvision import models

        if not CLASS_NAMES_PATH.is_file():
            raise FileNotFoundError(f"Class names file not found: {CLASS_NAMES_PATH}")
        if not MODEL_PATH.is_file():
            raise FileNotFoundError(f"Model weights file not found: {MODEL_PATH}")

        with open(CLASS_NAMES_PATH, "r", encoding="utf-8") as f:
            class_names = json.load(f)

        model = models.mobilenet_v3_small(weights=None)
        in_features = model.classifier[-1].in_features
        model.classifier[-1] = torch.nn.Linear(in_features, len(class_names))
        state_dict = torch.load(MODEL_PATH, map_location="cpu", weights_only=True)
        model.load_state_dict(state_dict)
        model.eval()

        _cached_engine = "pytorch"
        _cached_model = model
        _cached_classes = class_names
        return _cached_model, _cached_classes


def get_model_status() -> dict[str, Any]:
    try:
        _, classes = load_model()
        crops = sorted({CLASS_TO_CROP.get(c, c.split("_")[0]).replace("_", " ").title() for c in classes})
        if _cached_engine == "onnx":
            size_mb = round(ONNX_MODEL_PATH.stat().st_size / (1024 * 1024), 2) if ONNX_MODEL_PATH.is_file() else None
            ver_tag = f"v3.0-effv2s-int8-{len(classes)}c" if len(classes) >= 45 else f"v2.0-effv2s-int8-{len(classes)}c"
            return {
                "loaded": True,
                "engine": "onnxruntime-cpu",
                "architecture": "EfficientNetV2-S INT8 (ONNX Runtime)",
                "model_version": ver_tag,
                "inference_mode": "Multi-Crop TTA + Multi-Leaf Region Analysis",
                "model_size_mb": size_mb,
                "temperature": ONNX_TEMPERATURE,
                "num_classes": len(classes),
                "classes": classes,
                "crops_supported": crops,
                "confidence_threshold": CONFIDENCE_THRESHOLD,
                "model_file": ONNX_MODEL_PATH.name,
            }

        size_mb = round(MODEL_PATH.stat().st_size / (1024 * 1024), 2) if MODEL_PATH.is_file() else None
        return {
            "loaded": True,
            "engine": "pytorch-cpu",
            "architecture": "MobileNetV3-Small (PyTorch)",
            "model_version": "v1.0-mobilenetv3-15c",
            "inference_mode": "Multi-Crop TTA + Multi-Leaf Region Analysis",
            "model_size_mb": size_mb,
            "num_classes": len(classes),
            "classes": classes,
            "crops_supported": crops,
            "confidence_threshold": CONFIDENCE_THRESHOLD,
            "model_file": MODEL_PATH.name,
        }
    except Exception as exc:
        return {
            "loaded": False,
            "error": str(exc),
            "num_classes": 0,
            "classes": [],
        }


def validate_and_open_image(file_bytes: bytes, filename: str) -> tuple[Image.Image, str]:
    ext = Path(filename or "").suffix.lower()
    if ext not in ALLOWED_IMAGE_EXTENSIONS:
        raise ValueError(
            f"Unsupported file format '{ext or 'unknown'}'. Allowed formats: JPG, JPEG, PNG, WEBP."
        )

    if len(file_bytes) == 0:
        raise ValueError("Uploaded image file is empty.")

    if len(file_bytes) > MAX_UPLOAD_BYTES:
        raise ValueError(
            f"Image exceeds maximum size limit of {MAX_UPLOAD_BYTES // (1024 * 1024)} MB."
        )

    try:
        img = Image.open(io.BytesIO(file_bytes))
        detected_format = (img.format or "").upper()
        if detected_format not in ALLOWED_IMAGE_FORMATS:
            raise ValueError(
                f"Invalid image content format '{detected_format or 'unknown'}'. Allowed: JPG, PNG, WEBP."
            )
        img.verify()
        img = Image.open(io.BytesIO(file_bytes))
        img = ImageOps.exif_transpose(img).convert("RGB")
    except ValueError:
        raise
    except (UnidentifiedImageError, OSError) as exc:
        raise ValueError(f"Could not decode image file: {exc}")

    w, h = img.size
    if w < MIN_DIMENSION or h < MIN_DIMENSION:
        raise ValueError(
            f"Image resolution is too small ({w}x{h}px). Please upload a clearer photo (at least {MIN_DIMENSION}x{MIN_DIMENSION}px)."
        )
    aspect = max(w / max(h, 1), h / max(w, 1))
    if aspect > 4.5:
        raise ValueError(
            "Image aspect ratio is too narrow/wide to analyze a crop leaf. Please capture a normal close-up photo."
        )
    return img, detected_format


def save_optimized_image(img: Image.Image) -> str:
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    save_img = img.copy()
    max_side = 1280
    if max(save_img.size) > max_side:
        save_img.thumbnail((max_side, max_side), Image.Resampling.LANCZOS)
    filename = f"{uuid.uuid4().hex}.jpg"
    out_path = UPLOAD_DIR / filename
    save_img.save(out_path, format="JPEG", quality=86, optimize=True)
    return filename


def _rgb_to_hsv_arrays(arr_uint8: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    rgb = arr_uint8.astype(np.float32) / 255.0
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    cmax = np.maximum(np.maximum(r, g), b)
    cmin = np.minimum(np.minimum(r, g), b)
    delta = cmax - cmin

    h = np.zeros_like(cmax)
    mask = delta > 1e-6
    r_mask = mask & (cmax == r)
    g_mask = mask & (cmax == g)
    b_mask = mask & (cmax == b)
    h[r_mask] = ((g[r_mask] - b[r_mask]) / delta[r_mask]) % 6.0
    h[g_mask] = ((b[g_mask] - r[g_mask]) / delta[g_mask]) + 2.0
    h[b_mask] = ((r[b_mask] - g[b_mask]) / delta[b_mask]) + 4.0
    h *= 60.0

    s = np.where(cmax > 1e-6, delta / np.maximum(cmax, 1e-6), 0.0)
    v = cmax
    return h, s, v


def _enhance_for_inference(img: Image.Image, brightness: float, contrast: float) -> Image.Image:
    """Gentle lighting normalization for real-world field photos without altering leaf colors."""
    out = img.copy()
    if brightness < 75.0:
        factor = min(1.38, max(1.05, 95.0 / max(brightness, 25.0)))
        out = ImageEnhance.Brightness(out).enhance(factor)
    elif brightness > 195.0:
        factor = max(0.78, min(0.95, 175.0 / brightness))
        out = ImageEnhance.Brightness(out).enhance(factor)

    if contrast < 38.0:
        out = ImageEnhance.Contrast(out).enhance(1.18)
    return out


def _estimate_leaf_regions(foliage_mask: np.ndarray) -> tuple[int, list[float]]:
    """Split mask into a 2x2 grid to detect multiple leaves / broad canopy spread."""
    h, w = foliage_mask.shape
    mh, mw = h // 2, w // 2
    quadrants = [
        foliage_mask[:mh, :mw],
        foliage_mask[:mh, mw:],
        foliage_mask[mh:, :mw],
        foliage_mask[mh:, mw:],
    ]
    ratios = [round(float(np.mean(q)), 3) for q in quadrants]
    active_quads = sum(1 for r in ratios if r >= 0.24)
    return active_quads, ratios


def analyze_image_quality_and_foliage(img: Image.Image) -> dict[str, Any]:
    small = img.copy()
    small.thumbnail((256, 256), Image.Resampling.BILINEAR)
    arr = np.asarray(small, dtype=np.uint8)
    gray = (0.299 * arr[..., 0] + 0.587 * arr[..., 1] + 0.114 * arr[..., 2]).astype(np.float32)

    brightness = float(np.mean(gray))
    contrast = float(np.std(gray))

    lap = (
        -4.0 * gray[1:-1, 1:-1]
        + gray[:-2, 1:-1]
        + gray[2:, 1:-1]
        + gray[1:-1, :-2]
        + gray[1:-1, 2:]
    )
    sharpness = float(np.var(lap))

    h, s, v = _rgb_to_hsv_arrays(arr)

    # Healthy green foliage
    green_mask = (h >= 48) & (h <= 168) & (s >= 0.16) & (v >= 0.12) & (v <= 0.96)
    # Yellowing / chlorotic / early-brown diseased leaf tissue
    stressed_mask = (h >= 12) & (h < 55) & (s >= 0.18) & (v >= 0.14) & (v <= 0.94)
    # Dark necrotic spots
    dark_spot_mask = (h >= 0) & (h <= 48) & (s >= 0.14) & (v >= 0.05) & (v < 0.35)
    # Detect likely screenshots/documents (large flat white/gray/blue UI regions)
    ui_white_mask = (s < 0.08) & (v > 0.88)
    ui_white_ratio = float(np.mean(ui_white_mask))
    # Detect dominant non-plant blue/purple sky or screen backgrounds
    blue_mask = (h >= 190) & (h <= 265) & (s >= 0.25) & (v >= 0.2)
    blue_ratio = float(np.mean(blue_mask))

    foliage_mask = green_mask | stressed_mask
    green_ratio = float(np.mean(green_mask))
    stressed_ratio = float(np.mean(stressed_mask))
    foliage_ratio = float(np.mean(foliage_mask))
    active_quads, quad_ratios = _estimate_leaf_regions(foliage_mask)

    # Check center 60% of the frame — real crop leaf scans have foliage near the center
    ah, aw = foliage_mask.shape
    cy0, cy1 = int(ah * 0.2), int(ah * 0.8)
    cx0, cx1 = int(aw * 0.2), int(aw * 0.8)
    center_foliage_ratio = float(np.mean(foliage_mask[cy0:cy1, cx0:cx1])) if (cy1 > cy0 and cx1 > cx0) else foliage_ratio

    # YCbCr human skin-tone detection to catch selfies / portraits / faces
    r_f = arr[..., 0].astype(np.float32)
    g_f = arr[..., 1].astype(np.float32)
    b_f = arr[..., 2].astype(np.float32)
    y_ch = 0.299 * r_f + 0.587 * g_f + 0.114 * b_f
    cb_ch = 128.0 - 0.168736 * r_f - 0.331264 * g_f + 0.5 * b_f
    cr_ch = 128.0 + 0.5 * r_f - 0.418688 * g_f - 0.081312 * b_f
    skin_mask = (y_ch > 45) & (cb_ch >= 77) & (cb_ch <= 127) & (cr_ch >= 133) & (cr_ch <= 173)
    skin_ratio = float(np.mean(skin_mask))

    # Flat solid-color wall / graphic / cartoon check (real leaves have veins & micro-texture)
    green_val_std = float(np.std(v[green_mask])) if int(np.sum(green_mask)) >= 50 else 0.0
    is_flat_surface = (sharpness < 14.0 and contrast < 26.0) or (green_ratio >= 0.45 and green_val_std < 0.045 and sharpness < 35.0)

    is_severely_blurry = sharpness < SEVERE_BLUR_THRESHOLD
    is_blurry = sharpness < SOFT_BLUR_THRESHOLD
    is_too_dark = brightness < 32.0
    is_too_bright = brightness > 232.0
    is_low_contrast = contrast < 16.0
    # Broad canopy / multiple leaves present across 3-4 quadrants with moderate total coverage
    multi_leaf_detected = active_quads >= 3 and foliage_ratio >= 0.32 and max(quad_ratios) - min(quad_ratios) < 0.55

    # Honest non-plant ("Wrong Photo") rejection
    is_likely_document_or_ui = ui_white_ratio > 0.58 and green_ratio < 0.35
    is_likely_sky_or_screen = blue_ratio > 0.45 and green_ratio < 0.16
    is_likely_person = skin_ratio > 0.16 and green_ratio < 0.35
    is_center_missing_leaf = center_foliage_ratio < CENTER_FOLIAGE_MIN_RATIO and green_ratio < 0.25

    rejection_reason = None
    if is_likely_document_or_ui:
        rejection_reason = "document_or_screenshot"
    elif is_likely_sky_or_screen:
        rejection_reason = "sky_or_screen"
    elif is_likely_person:
        rejection_reason = "person_or_skin"
    elif is_flat_surface:
        rejection_reason = "flat_or_wall"
    elif is_too_dark or is_too_bright:
        rejection_reason = "extreme_exposure"
    elif not ((foliage_ratio >= PLANT_FOLIAGE_MIN_RATIO and green_ratio >= GREEN_MIN_RATIO) or (green_ratio >= 0.18)):
        rejection_reason = "insufficient_foliage"
    elif is_center_missing_leaf:
        rejection_reason = "no_leaf_in_center"

    is_likely_plant = rejection_reason is None

    lesion_pixels = np.sum(stressed_mask | dark_spot_mask)
    total_leaf_pixels = max(1, int(np.sum(foliage_mask | dark_spot_mask)))
    raw_lesion_pct = float((lesion_pixels / total_leaf_pixels) * 100.0)
    estimated_lesion_pct = round(min(92.0, max(3.0, raw_lesion_pct)), 1) if (green_ratio >= 0.08) else None

    warnings: list[str] = []
    if is_severely_blurry:
        warnings.append("severely_blurry")
    elif is_blurry:
        warnings.append("blurry")
    if is_too_dark:
        warnings.append("too_dark")
    if is_too_bright:
        warnings.append("too_bright")
    if is_low_contrast:
        warnings.append("low_contrast")
    if multi_leaf_detected:
        warnings.append("multiple_leaves")
    if not is_likely_plant:
        warnings.append("not_plant")

    return {
        "width": img.size[0],
        "height": img.size[1],
        "brightness": round(brightness, 1),
        "contrast": round(contrast, 1),
        "sharpness": round(sharpness, 1),
        "green_ratio": round(green_ratio, 3),
        "foliage_ratio": round(foliage_ratio, 3),
        "stressed_ratio": round(stressed_ratio, 3),
        "ui_white_ratio": round(ui_white_ratio, 3),
        "skin_ratio": round(skin_ratio, 3),
        "center_foliage_ratio": round(center_foliage_ratio, 3),
        "rejection_reason": rejection_reason,
        "active_leaf_quadrants": active_quads,
        "quadrant_ratios": quad_ratios,
        "is_blurry": is_blurry,
        "is_severely_blurry": is_severely_blurry,
        "is_too_dark": is_too_dark,
        "is_too_bright": is_too_bright,
        "is_low_contrast": is_low_contrast,
        "multi_leaf_detected": multi_leaf_detected,
        "is_likely_plant": is_likely_plant,
        "warnings": warnings,
        "estimated_lesion_pct": estimated_lesion_pct,
    }


def _severity_label_from_pct(pct: float | None) -> str | None:
    if pct is None:
        return None
    if pct < 15.0:
        return "mild"
    if pct < 40.0:
        return "moderate"
    return "severe"


def _build_inference_views(img: Image.Image, multi_leaf: bool) -> list[tuple[Image.Image, float]]:
    """Build weighted views for Test-Time Augmentation and multi-leaf scanning."""
    w, h = img.size
    views: list[tuple[Image.Image, float]] = [
        (img, 0.45),
        (ImageOps.mirror(img), 0.15),
    ]
    # Center crop (80%) focuses on central leaf while suppressing noisy field background
    cx0, cy0 = int(w * 0.10), int(h * 0.10)
    cx1, cy1 = int(w * 0.90), int(h * 0.90)
    if (cx1 - cx0) >= 80 and (cy1 - cy0) >= 80:
        views.append((img.crop((cx0, cy0, cx1, cy1)), 0.25))

    if multi_leaf and w >= 240 and h >= 240:
        # 4 overlapping leaf-cluster crops to capture localized disease spots across multiple leaves
        qw, qh = int(w * 0.62), int(h * 0.62)
        quad_boxes = [
            (0, 0, qw, qh),
            (w - qw, 0, w, qh),
            (0, h - qh, qw, h),
            (w - qw, h - qh, w, h),
        ]
        for box in quad_boxes:
            views.append((img.crop(box), 0.08))

    return views


def _aggregate_crop_probabilities(probs_np: np.ndarray, class_names: list[str]) -> dict[str, float]:
    crop_totals: dict[str, float] = {}
    for idx, cname in enumerate(class_names):
        crop = CLASS_TO_CROP.get(cname, "unknown")
        crop_totals[crop] = crop_totals.get(crop, 0.0) + float(probs_np[idx])
    return {k: round(v, 4) for k, v in sorted(crop_totals.items(), key=lambda kv: kv[1], reverse=True)}


def predict_leaf_image(img: Image.Image) -> dict[str, Any]:
    """Run enhanced MobileNetV3-Small inference with TTA, multi-leaf handling & honest guards."""
    quality = analyze_image_quality_and_foliage(img)
    model, class_names = load_model()

    # Apply gentle exposure/contrast preprocessing ONLY when needed for real-world photos
    proc_img = _enhance_for_inference(img, quality["brightness"], quality["contrast"])
    views = _build_inference_views(proc_img, quality["multi_leaf_detected"])

    batch_np = np.stack([_pil_to_normalized_chw(v_img) for v_img, _ in views], axis=0)
    weights = np.array([wt for _, wt in views], dtype=np.float32)
    weights /= np.sum(weights)

    if _cached_engine == "onnx":
        inp_name = model.get_inputs()[0].name
        logits = model.run(None, {inp_name: batch_np})[0]
        all_probs = _softmax_np(logits, temperature=ONNX_TEMPERATURE)
    else:
        import torch

        with torch.no_grad():
            logits = model(torch.from_numpy(batch_np))
            all_probs = torch.softmax(logits, dim=1).cpu().numpy()

    # Weighted average of genuine model softmax outputs
    avg_probs = np.sum(all_probs * weights[:, None], axis=0)
    avg_probs = avg_probs / max(float(np.sum(avg_probs)), 1e-8)

    # Check consistency between primary view and secondary views
    primary_idx = int(np.argmax(all_probs[0]))
    top_idx = int(np.argmax(avg_probs))
    view_disagreement = int(np.sum(np.argmax(all_probs, axis=1) != top_idx))
    tta_agreement_ratio = round(1.0 - (view_disagreement / len(views)), 2)

    num_classes = len(class_names)
    raw_entropy = -float(np.sum(avg_probs * np.log(np.clip(avg_probs, 1e-12, 1.0))))
    norm_entropy = round(raw_entropy / max(math.log(num_classes), 1e-6), 4)

    top_k = min(4, num_classes)
    sorted_idxs = np.argsort(avg_probs)[::-1][:top_k]
    top_predictions = [
        {
            "class_key": class_names[int(idx)],
            "crop_key": CLASS_TO_CROP.get(class_names[int(idx)], "unknown"),
            "confidence": round(float(avg_probs[int(idx)]), 4),
            "confidence_pct": round(float(avg_probs[int(idx)]) * 100.0, 1),
        }
        for idx in sorted_idxs
    ]

    crop_probs = _aggregate_crop_probabilities(avg_probs, class_names)
    top_crop_key = next(iter(crop_probs.keys()), None)
    top_crop_conf = crop_probs.get(top_crop_key, 0.0) if top_crop_key else 0.0

    best_key = top_predictions[0]["class_key"]
    best_conf = top_predictions[0]["confidence"]
    second_conf = top_predictions[1]["confidence"] if len(top_predictions) > 1 else 0.0
    margin = best_conf - second_conf
    is_healthy = best_key in HEALTHY_CLASS_KEYS

    quality["tta_views"] = len(views)
    quality["tta_agreement"] = tta_agreement_ratio
    quality["primary_matches_ensemble"] = (primary_idx == top_idx)
    quality["crop_probabilities"] = crop_probs
    quality["detected_crop_key"] = top_crop_key
    quality["detected_crop_confidence"] = round(top_crop_conf * 100.0, 1)

    # Honest diagnostic status classification
    if not quality["is_likely_plant"]:
        status = "not_plant"
        is_supported_plant = False
        # Do not return misleading disease predictions or percentages for wrong/non-plant photos
        return {
            "status": status,
            "is_healthy": False,
            "is_supported_plant": False,
            "prediction_key": "not_plant",
            "confidence": 0.0,
            "confidence_pct": 0.0,
            "entropy": norm_entropy,
            "margin": 0.0,
            "top_predictions": [],
            "quality_flags": quality,
            "severity_estimate": None,
            "severity_level": None,
            "detected_crop_key": None,
            "detected_crop_confidence": 0.0,
        }
    elif quality["is_severely_blurry"]:
        status = "low_confidence"
        is_supported_plant = True
    elif best_conf < CONFIDENCE_THRESHOLD:
        status = "low_confidence"
        is_supported_plant = top_crop_conf >= MIN_CROP_CONFIDENCE
    elif norm_entropy > 0.52 and margin < 0.22:
        status = "low_confidence"
        is_supported_plant = top_crop_conf >= MIN_CROP_CONFIDENCE
    elif is_healthy:
        status = "healthy"
        is_supported_plant = True
    else:
        status = "diseased"
        is_supported_plant = True

    severity_estimate = None
    severity_level = None
    if status == "diseased" and quality.get("estimated_lesion_pct") is not None:
        severity_estimate = quality["estimated_lesion_pct"]
        severity_level = _severity_label_from_pct(severity_estimate)

    return {
        "status": status,
        "is_healthy": is_healthy if status == "healthy" else False,
        "is_supported_plant": is_supported_plant,
        "prediction_key": best_key,
        "confidence": round(best_conf, 4),
        "confidence_pct": round(best_conf * 100.0, 1),
        "entropy": norm_entropy,
        "margin": round(margin, 4),
        "top_predictions": top_predictions,
        "quality_flags": quality,
        "severity_estimate": severity_estimate,
        "severity_level": severity_level,
        "detected_crop_key": top_crop_key,
        "detected_crop_confidence": round(top_crop_conf * 100.0, 1),
    }
