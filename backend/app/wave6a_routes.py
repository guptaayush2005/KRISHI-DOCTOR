"""Wave 6A Field Crops AI routes (Wheat, Sugarcane, Cotton, Groundnut — CC BY 4.0 INT8 ONNX).

Provides:
- GET  /api/wave6a/model-status  -> live artifact readiness & verified metrics
- POST /api/wave6a/scan          -> real ONNX Runtime scan returning bilingual ICAR/FAO-aligned guidance
"""

from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from .disease_kb import (
    DISEASE_PROFILES,
    build_base_report,
    get_crop_name,
    get_disclaimer,
    get_disease_name,
)
from .config import normalize_lang
from .ml_service import validate_and_open_image
from .wave6a_inference import get_wave6a_onnx_info, is_wave6a_onnx_ready, predict_wave6a_image

router = APIRouter()


@router.get("/api/wave6a/model-status")
def wave6a_model_status():
    return get_wave6a_onnx_info()


@router.post("/api/wave6a/scan")
async def wave6a_crop_scan(
    file: UploadFile = File(...),
    language: str = Form("hi"),
    crop_hint: Optional[str] = Form(None),
):
    if not is_wave6a_onnx_ready():
        raise HTTPException(
            status_code=503,
            detail="Wave 6A field-crops model is not loaded on this server.",
        )
    use_lang = normalize_lang(language)
    raw_bytes = await file.read()
    try:
        img, _fmt = validate_and_open_image(raw_bytes, file.filename or "wave6a.jpg")
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    pred = predict_wave6a_image(img, crop_hint=crop_hint)
    if pred["status"] in {"not_plant", "invalid_photo"}:
        return {
            **pred,
            "crop_name": None,
            "disease_name": None,
            "report": None,
            "disclaimer": get_disclaimer(use_lang),
        }

    pk = pred["prediction_key"]
    ck = pred["detected_crop_key"]
    report = (
        build_base_report(pk, use_lang)
        if pred["status"] in {"healthy", "diseased"} and pk in DISEASE_PROFILES
        else None
    )
    enriched_top = [
        {
            **item,
            "crop_name": get_crop_name(item["crop_key"], use_lang),
            "disease_name": get_disease_name(item["class_key"], use_lang),
        }
        for item in pred.get("top_predictions", [])
    ]

    return {
        "status": pred["status"],
        "reason": pred["reason"],
        "model_version": pred["model_version_tag"],
        "prediction_key": pk,
        "crop_key": ck,
        "crop_name": get_crop_name(ck, use_lang),
        "disease_name": get_disease_name(pk, use_lang),
        "confidence": pred["confidence"],
        "confidence_pct": pred["confidence_pct"],
        "top_predictions": enriched_top,
        "report": report,
        "disclaimer": get_disclaimer(use_lang),
    }
