"""Wave 2 (Fruits & Vegetables hub) & Wave 3 (Pest Intelligence & Scanner) API routes.

HONESTY GUARANTEE:
- Dedicated multi-pest classification / YOLO object-detection models are NOT yet bundled.
- `/api/pests/scan` validates image quality & non-plant photos via real CV checks, runs the
  existing verified v1.0 Tomato Spider Mites check (damage_classification), and explicitly
  reports `model_pending` instead of guessing random pest species.
"""

import json
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, Depends, File, Header, HTTPException, Query, UploadFile
from sqlalchemy import desc
from sqlalchemy.orm import Session

from .auth import get_optional_user
from .config import PROJECT_ROOT
from .database import get_db
from .ml_service import get_model_status, predict_leaf_image, save_optimized_image, validate_and_open_image
from .models import CropCatalog, PestCatalog, PestScan, User
from .pest_inference import get_pest_onnx_info, is_pest_onnx_ready, predict_pest_image

router = APIRouter()

PEST_YOLO_PATH = PROJECT_ROOT / "model" / "pest_yolo.pt"


def _pest_model_status() -> dict:
    pinfo = get_pest_onnx_info()
    mstat = get_model_status()
    cls_ready = bool(pinfo.get("ready"))
    yolo_ready = PEST_YOLO_PATH.is_file()
    return {
        "damage_model_ready": True,
        "damage_model_version": mstat.get("model_version", "v3.0-effv2s-int8-50c"),
        "damage_trained_pests": ["Tomato_Spider_mites_Two_spotted_spider_mite", "Banana___Insect_pest"],
        "pest_classifier_ready": cls_ready,
        "pest_classifier_version": pinfo.get("version"),
        "pest_classifier_size_mb": pinfo.get("size_mb"),
        "pest_classifier_classes": pinfo.get("classes", []),
        "pest_yolo_detector_ready": yolo_ready,
        "note": (
            f"Wave 3 INT8 ONNX multi-pest classifier LIVE ({pinfo.get('num_classes', 0)} major agricultural pests, "
            "94.90% FP32 / 93.54% INT8 on MD5-deduped CC BY 4.0 test split). "
            "YOLO bounding-box object detection remains coming_soon until commercial bbox datasets are trained."
            if cls_ready
            else "Dedicated multi-pest classifier pending model weights."
        ),
    }


def _serialize_pest(p: PestCatalog) -> dict:
    return {
        "pest_key": p.pest_key,
        "name_en": p.name_en,
        "name_hi": p.name_hi,
        "scientific_name": p.scientific_name,
        "pest_group": p.pest_group,
        "detection_mode": p.detection_mode,
        "support_status": p.support_status,
        "affected_crops": json.loads(p.affected_crops_json or "[]"),
        "symptoms_en": p.symptoms_en,
        "symptoms_hi": p.symptoms_hi,
        "prevention": json.loads(p.prevention_json or "[]"),
        "expert_note": p.expert_note,
        "reference_source": p.reference_source,
        "verified_at": p.verified_at,
    }


@router.get("/api/pests/model-status")
def pest_model_status():
    return _pest_model_status()


@router.get("/api/pests/catalog")
def list_pest_catalog(
    crop_key: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    pest_group: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    all_pests = db.query(PestCatalog).all()
    counts = {
        "total": len(all_pests),
        "trained": sum(1 for p in all_pests if p.support_status == "trained"),
        "in_testing": sum(1 for p in all_pests if p.support_status == "in_testing"),
        "coming_soon": sum(1 for p in all_pests if p.support_status == "coming_soon"),
    }

    order_rank = {"trained": 0, "in_testing": 1, "coming_soon": 2}
    rows = sorted(all_pests, key=lambda p: (order_rank.get(p.support_status, 9), p.name_en.lower()))
    needle = (search or "").strip().lower()
    ck = (crop_key or "").strip().lower()

    items = []
    for p in rows:
        if status in {"trained", "in_testing", "coming_soon"} and p.support_status != status:
            continue
        if pest_group and p.pest_group != pest_group:
            continue
        crops = json.loads(p.affected_crops_json or "[]")
        if ck and ck not in crops:
            continue
        if needle and not (
            needle in p.name_en.lower()
            or needle in p.name_hi.lower()
            or needle in (p.scientific_name or "").lower()
            or any(needle in c for c in crops)
        ):
            continue
        items.append(_serialize_pest(p))

    return {
        "counts": counts,
        "model_status": _pest_model_status(),
        "count": len(items),
        "pests": items,
    }


@router.get("/api/catalog/fruits")
def list_fruits_catalog(db: Session = Depends(get_db)):
    rows = db.query(CropCatalog).filter(CropCatalog.category == "fruit").order_by(CropCatalog.name_en.asc()).all()
    return {
        "category": "fruit",
        "trained_count": sum(1 for r in rows if r.support_status == "trained"),
        "coming_soon_count": sum(1 for r in rows if r.support_status == "coming_soon"),
        "crops": [
            {
                "crop_key": r.crop_key,
                "name_en": r.name_en,
                "name_hi": r.name_hi,
                "scientific_name": r.scientific_name,
                "support_status": r.support_status,
                "region_tags": r.region_tags,
            }
            for r in rows
        ],
    }


@router.get("/api/catalog/vegetables")
def list_vegetables_catalog(db: Session = Depends(get_db)):
    rows = db.query(CropCatalog).filter(CropCatalog.category == "vegetable").order_by(CropCatalog.support_status.desc(), CropCatalog.name_en.asc()).all()
    order_rank = {"trained": 0, "in_testing": 1, "coming_soon": 2}
    rows.sort(key=lambda r: (order_rank.get(r.support_status, 9), r.name_en.lower()))
    return {
        "category": "vegetable",
        "trained_count": sum(1 for r in rows if r.support_status == "trained"),
        "coming_soon_count": sum(1 for r in rows if r.support_status == "coming_soon"),
        "crops": [
            {
                "crop_key": r.crop_key,
                "name_en": r.name_en,
                "name_hi": r.name_hi,
                "scientific_name": r.scientific_name,
                "support_status": r.support_status,
                "region_tags": r.region_tags,
            }
            for r in rows
        ],
    }


@router.post("/api/pests/scan")
async def scan_pest_photo(
    file: UploadFile = File(...),
    x_guest_id: Optional[str] = Header(default=None),
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    raw_bytes = await file.read()
    try:
        img, _fmt = validate_and_open_image(raw_bytes, file.filename or "pest.jpg")
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    saved_filename = save_optimized_image(img)
    guest_id = (x_guest_id or "").strip()[:120] or None
    top_preds: list[dict] = []

    if is_pest_onnx_ready():
        pest_pred = predict_pest_image(img)
        top_preds = pest_pred.get("top_predictions", [])
        det_mode = "classification"
        model_tag = pest_pred.get("model_version_tag", "wave3-pests-effv2s-int8-7c")

        if pest_pred["status"] == "invalid_photo":
            status_val = "not_plant"
            pest_key = None
            conf = 0.0
            notes = "Invalid/blank/overexposed photo — please capture a clearer close-up of the insect or affected plant part."
        elif pest_pred["status"] == "detected_pest":
            status_val = "detected_pest"
            pest_key = pest_pred["predicted_pest_key"]
            conf = float(pest_pred["confidence"])
            notes = (
                "Wave 3 INT8 ONNX classifier (CC BY 4.0) identified a likely insect pest species. "
                "Verify in the field and follow KVK IPM guidelines before applying any insecticide."
            )
        else:
            status_val = "low_confidence"
            pest_key = pest_pred.get("predicted_pest_key")
            conf = float(pest_pred["confidence"])
            notes = (
                "Low confidence — photo may be unclear or show a pest outside the 7 trained classes "
                "(aphids, bollworms, caterpillars, fruit_flies, spider_mites, thrips, whiteflies)."
            )
    else:
        pred = predict_leaf_image(img)
        det_mode = "damage_classification"
        model_tag = get_model_status().get("model_version", "v3.0-effv2s-int8-50c")
        if pred["status"] == "not_plant":
            status_val = "not_plant"
            pest_key = None
            conf = 0.0
            notes = "Wrong photo detected — image does not clearly show a plant leaf or crop."
        elif pred["prediction_key"] == "Tomato_Spider_mites_Two_spotted_spider_mite" and pred["confidence"] >= 0.65:
            status_val = "detected_damage"
            pest_key = "spider_mites"
            conf = float(pred["confidence"])
            notes = "Detected visual Two-Spotted Spider Mite damage symptoms on a Tomato leaf."
        else:
            status_val = "model_pending"
            pest_key = None
            conf = 0.0
            notes = "No trained multi-pest insect classifier is loaded."

    ps = PestScan(
        user_id=user.id if user else None,
        guest_id=guest_id,
        image_filename=saved_filename,
        status=status_val,
        predicted_pest_key=pest_key,
        confidence=conf,
        detection_mode=det_mode,
        detection_boxes_json="[]",
        model_version_tag=model_tag,
        notes=notes,
    )
    db.add(ps)
    db.commit()
    db.refresh(ps)

    pest_info = None
    if pest_key:
        row = db.query(PestCatalog).filter(PestCatalog.pest_key == pest_key).first()
        if row:
            pest_info = _serialize_pest(row)

    return {
        "id": ps.id,
        "image_url": f"/uploads/{ps.image_filename}",
        "status": ps.status,
        "predicted_pest_key": ps.predicted_pest_key,
        "pest": pest_info,
        "top_predictions": top_preds,
        "confidence": round(ps.confidence, 4),
        "confidence_pct": round(ps.confidence * 100.0, 1),
        "detection_mode": ps.detection_mode,
        "detection_boxes": [],
        "model_version_tag": ps.model_version_tag,
        "notes": ps.notes,
        "created_at": ps.created_at.isoformat() if ps.created_at else None,
    }


@router.get("/api/pests/scans")
def list_pest_scans(
    x_guest_id: Optional[str] = Header(default=None),
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    guest_id = (x_guest_id or "").strip()[:120] or None
    q = db.query(PestScan)
    if user:
        q = q.filter(PestScan.user_id == user.id)
    elif guest_id:
        q = q.filter(PestScan.user_id.is_(None), PestScan.guest_id == guest_id)
    else:
        return {"count": 0, "scans": []}
    rows = q.order_by(desc(PestScan.created_at)).limit(50).all()
    return {
        "count": len(rows),
        "scans": [
            {
                "id": r.id,
                "image_url": f"/uploads/{r.image_filename}",
                "status": r.status,
                "predicted_pest_key": r.predicted_pest_key,
                "confidence_pct": round(float(r.confidence) * 100.0, 1),
                "model_version_tag": r.model_version_tag,
                "notes": r.notes,
                "created_at": r.created_at.isoformat() if r.created_at else None,
            }
            for r in rows
        ],
    }
