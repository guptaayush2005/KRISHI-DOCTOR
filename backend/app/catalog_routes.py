"""Global AI Crop Intelligence & Model Transparency API routes (Wave 0)."""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from .auth import require_admin
from .database import get_db
from .models import (
    CropCatalog,
    CropDiseaseMap,
    DatasetSource,
    DatasetVersion,
    DiseaseCatalog,
    ModelClassMetric,
    ModelVersion,
    User,
)
from .crop_registry import (
    CATALOG_TO_MODEL_PREFIX,
    _model_classes_by_prefix,
    get_crop_registry_detail,
    list_crop_registry,
)
from .storage_service import get_storage_status

router = APIRouter()

CATEGORY_LABELS = {
    "food_grain": {"en": "Food Grains", "hi": "अनाज"},
    "vegetable": {"en": "Vegetables", "hi": "सब्जियाँ"},
    "fruit": {"en": "Fruits", "hi": "फल"},
    "cash_crop": {"en": "Cash Crops", "hi": "नकदी फसलें"},
    "pulse_oilseed": {"en": "Pulses & Oilseeds", "hi": "दलहन और तिलहन"},
    "spice_other": {"en": "Spices & Medicinal", "hi": "मसाले और औषधीय पौधे"},
}


@router.get("/api/catalog/crops")
def list_global_crops(
    category: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    # Merge real ONNX model class counts so Wave-2 & Wave-6A crops never display stale DB status/counts
    prefix_map = _model_classes_by_prefix()

    def _effective_status(crop_obj: CropCatalog) -> str:
        pref = CATALOG_TO_MODEL_PREFIX.get(crop_obj.crop_key.lower())
        if pref and pref in prefix_map and len(prefix_map[pref]["diseases"]) > 0:
            return "trained"
        return crop_obj.support_status

    all_crops = db.query(CropCatalog).all()
    counts = {
        "total": len(all_crops),
        "trained": sum(1 for c in all_crops if _effective_status(c) == "trained"),
        "in_testing": sum(1 for c in all_crops if _effective_status(c) == "in_testing"),
        "coming_soon": sum(1 for c in all_crops if _effective_status(c) == "coming_soon"),
    }

    q = db.query(CropCatalog)
    if category and category in CATEGORY_LABELS:
        q = q.filter(CropCatalog.category == category)
    rows = q.order_by(CropCatalog.name_en.asc()).all()
    if status in {"trained", "in_testing", "coming_soon"}:
        rows = [c for c in rows if _effective_status(c) == status]

    # Pre-count linked diseases per crop
    links = db.query(CropDiseaseMap).all()
    trained_counts: dict[int, int] = {}
    planned_counts: dict[int, int] = {}
    for lnk in links:
        if lnk.support_status == "trained":
            trained_counts[lnk.crop_id] = trained_counts.get(lnk.crop_id, 0) + 1
        else:
            planned_counts[lnk.crop_id] = planned_counts.get(lnk.crop_id, 0) + 1

    # Put trained first explicitly
    order_rank = {"trained": 0, "in_testing": 1, "coming_soon": 2}
    rows.sort(key=lambda c: (order_rank.get(_effective_status(c), 9), c.name_en.lower()))

    needle = (search or "").strip().lower()
    items = []
    for c in rows:
        if needle and not (
            needle in c.name_en.lower()
            or needle in c.name_hi.lower()
            or needle in (c.scientific_name or "").lower()
            or needle in c.crop_key.lower()
        ):
            continue
        pref = CATALOG_TO_MODEL_PREFIX.get(c.crop_key.lower())
        onnx_count = len(prefix_map[pref]["all"]) if pref and pref in prefix_map else 0
        eff_st = _effective_status(c)
        items.append({
            "crop_key": c.crop_key,
            "name_en": c.name_en,
            "name_hi": c.name_hi,
            "scientific_name": c.scientific_name,
            "category": c.category,
            "category_label": CATEGORY_LABELS.get(c.category, {"en": c.category, "hi": c.category}),
            "support_status": eff_st,
            "region_tags": c.region_tags,
            "trained_classes_count": max(trained_counts.get(c.id, 0), onnx_count),
            "planned_diseases_count": planned_counts.get(c.id, 0),
            "reference_source": c.reference_source,
        })

    return {
        "counts": counts,
        "categories": [{"key": k, **v} for k, v in CATEGORY_LABELS.items()],
        "count": len(items),
        "crops": items,
    }


@router.get("/api/catalog/diseases")
def list_crop_diseases(
    crop_key: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    crop_filter = None
    if crop_key and crop_key.strip():
        crop_filter = db.query(CropCatalog).filter(CropCatalog.crop_key == crop_key.strip().lower()).first()
        if not crop_filter:
            raise HTTPException(status_code=404, detail="Crop not found in catalog.")

    q = db.query(CropDiseaseMap)
    if crop_filter:
        q = q.filter(CropDiseaseMap.crop_id == crop_filter.id)
    links = q.all()
    crops_by_id = {c.id: c for c in db.query(CropCatalog).all()}
    dis_by_id = {d.id: d for d in db.query(DiseaseCatalog).all()}

    items = []
    for lnk in links:
        c = crops_by_id.get(lnk.crop_id)
        d = dis_by_id.get(lnk.disease_id)
        if not c or not d:
            continue
        items.append({
            "class_key": lnk.class_key,
            "support_status": lnk.support_status,
            "crop_key": c.crop_key,
            "crop_name_en": c.name_en,
            "crop_name_hi": c.name_hi,
            "disease_key": d.disease_key,
            "disease_name_en": d.name_en,
            "disease_name_hi": d.name_hi,
            "pathogen_type": d.pathogen_type,
            "scientific_name": d.scientific_name,
            "reference_citation": lnk.reference_citation,
        })

    return {
        "crop": {
            "crop_key": crop_filter.crop_key,
            "name_en": crop_filter.name_en,
            "name_hi": crop_filter.name_hi,
            "support_status": crop_filter.support_status,
        } if crop_filter else None,
        "count": len(items),
        "diseases": items,
    }


@router.get("/api/transparency/models")
def get_model_transparency(db: Session = Depends(get_db)):
    all_crops = db.query(CropCatalog).all()
    all_links = db.query(CropDiseaseMap).all()
    trained_links = [l for l in all_links if l.support_status == "trained"]

    active = db.query(ModelVersion).filter(ModelVersion.is_active.is_(True)).first()
    versions = db.query(ModelVersion).order_by(ModelVersion.id.desc()).all()
    datasets = db.query(DatasetSource).order_by(DatasetSource.commercial_allowed.desc(), DatasetSource.name.asc()).all()
    dv_by_id = {d.id: d for d in db.query(DatasetVersion).all()}

    class_metrics = []
    if active:
        rows = (
            db.query(ModelClassMetric)
            .filter(ModelClassMetric.model_version_id == active.id)
            .order_by(ModelClassMetric.class_key.asc())
            .all()
        )
        for m in rows:
            class_metrics.append({
                "class_key": m.class_key,
                "split": m.split,
                "support": m.support,
                "precision_pct": m.precision_pct,
                "recall_pct": m.recall_pct,
                "f1_pct": m.f1_pct,
            })

    active_dv = dv_by_id.get(active.dataset_version_id) if active and active.dataset_version_id else None

    return {
        "summary": {
            "trained_crops": sum(1 for c in all_crops if c.support_status == "trained"),
            "in_testing_crops": sum(1 for c in all_crops if c.support_status == "in_testing"),
            "coming_soon_crops": sum(1 for c in all_crops if c.support_status == "coming_soon"),
            "total_catalog_crops": len(all_crops),
            "trained_disease_classes": len(trained_links),
            "verified_val_images": active_dv.val_count if active_dv else 0,
            "verified_field_test_images": active_dv.field_test_count if active_dv else 0,
        },
        "active_model": {
            "id": active.id,
            "version_tag": active.version_tag,
            "architecture": active.architecture,
            "artifact_name": active.artifact_name,
            "artifact_size_mb": active.artifact_size_mb,
            "num_crops": active.num_crops,
            "num_classes": active.num_classes,
            "val_accuracy": active.val_accuracy,
            "macro_precision": active.macro_precision,
            "macro_recall": active.macro_recall,
            "macro_f1": active.macro_f1,
            "field_test_accuracy": active.field_test_accuracy,
            "calibration_ece": active.calibration_ece,
            "trained_at": active.trained_at,
            "limitations": active.limitations_md,
        } if active else None,
        "class_metrics": class_metrics,
        "model_versions": [
            {
                "version_tag": v.version_tag,
                "architecture": v.architecture,
                "num_crops": v.num_crops,
                "num_classes": v.num_classes,
                "val_accuracy": v.val_accuracy,
                "macro_f1": v.macro_f1,
                "is_active": v.is_active,
                "is_staging": v.is_staging,
                "trained_at": v.trained_at,
            }
            for v in versions
        ],
        "datasets": [
            {
                "dataset_key": d.dataset_key,
                "name": d.name,
                "focus": d.focus,
                "approx_scale": d.approx_scale,
                "official_url": d.official_url,
                "license_name": d.license_name,
                "commercial_allowed": d.commercial_allowed,
                "attribution_text": d.attribution_text,
                "verified_at": d.verified_at,
            }
            for d in datasets
        ],
        "storage": get_storage_status(),
    }


@router.get("/api/admin/datasets")
def admin_list_datasets(
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    datasets = db.query(DatasetSource).all()
    versions = db.query(DatasetVersion).all()
    models = db.query(ModelVersion).order_by(ModelVersion.id.desc()).all()
    return {
        "datasets": [{"key": d.dataset_key, "name": d.name, "license": d.license_name, "commercial_allowed": d.commercial_allowed} for d in datasets],
        "dataset_versions": [{"tag": dv.version_tag, "val_count": dv.val_count, "field_test_count": dv.field_test_count} for dv in versions],
        "model_versions": [{"tag": m.version_tag, "architecture": m.architecture, "is_active": m.is_active, "val_accuracy": m.val_accuracy} for m in models],
        "storage": get_storage_status(),
    }


@router.get("/api/registry/summary")
def registry_summary(db: Session = Depends(get_db)):
    return list_crop_registry(db)["summary"]


@router.get("/api/registry/crops")
def registry_list_crops(
    disease_status: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    priority_only: bool = Query(False),
    pilot_only: bool = Query(False),
    search: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    return list_crop_registry(
        db,
        disease_status=disease_status,
        category=category,
        priority_only=priority_only,
        pilot_only=pilot_only,
        search=search,
    )


@router.get("/api/registry/crops/{crop_key}")
def registry_crop_detail(crop_key: str, db: Session = Depends(get_db)):
    detail = get_crop_registry_detail(db, crop_key)
    if not detail:
        raise HTTPException(status_code=404, detail="Crop not found in Crop Support Registry.")
    return detail
