"""Centralized Universal Crop Support Registry (Zero-migration extension over existing catalog & ONNX models).

Enforces the core honesty principle:
  Every crop exposes FOUR SEPARATE capability statuses:
    1. advisory_status      (Crop knowledge & RAG Q&A)
    2. disease_ai_status    (Image-based disease detection — v3_effv2s_int8.onnx)
    3. pest_ai_status       (Image-based insect pest detection — wave3_pests_int8.onnx)
    4. nutrient_ai_status   (Visual nutrient screening — wave4_nutrients_int8.onnx, coffee-leaf trained!)

Allowed statuses:
  FULLY SUPPORTED | PARTIALLY SUPPORTED | ADVISORY ONLY | EXPERIMENTAL | NOT YET SUPPORTED
"""

from __future__ import annotations

import json
from typing import Any, Optional

from sqlalchemy.orm import Session

from .config import PROJECT_ROOT
from .models import CropCatalog, CropDiseaseMap, DiseaseCatalog

UNSUPPORTED_CROP_MESSAGE_HI = (
    "इस फसल के लिए अभी verified AI image diagnosis उपलब्ध नहीं है। "
    "आप इस फसल से संबंधित सवाल पूछ सकते हैं या कृषि विशेषज्ञ से सलाह ले सकते हैं।"
)
UNSUPPORTED_CROP_MESSAGE_EN = (
    "Verified AI image diagnosis is not yet available for this crop. "
    "You can ask questions about this crop in AI Assistant or consult a verified agricultural expert."
)

# Priority expansion roadmap (12 key Indian crops — exact catalog crop_keys)
PRIORITY_12_CROPS = {
    "wheat", "rice", "maize", "tomato", "potato", "mustard",
    "sugarcane", "cotton", "green_chilli", "onion", "soybean", "chickpea",
}

# Initial practical pilot focus (Uttar Pradesh — Chandauli & nearby Purvanchal districts)
CHANDAULI_PILOT_CROPS = {
    "rice", "wheat", "maize", "potato", "tomato", "mustard",
    "chickpea", "pigeon_pea", "lentil", "onion", "garlic", "brinjal", "green_chilli", "peas", "sugarcane",
}

# Direct mapping between catalog crop_key and live v3_class_names.json prefix
CATALOG_TO_MODEL_PREFIX = {
    "apple": "Apple",
    "banana": "Banana",
    "bell_pepper": "Pepper__bell",
    "blueberry": "Blueberry",
    "cherry": "Cherry",
    "orange": "Citrus",
    "lemon": "Citrus",
    "maize": "Corn",
    "grape": "Grape",
    "guava": "Guava",
    "mango": "Mango",
    "papaya": "Papaya",
    "peach": "Peach",
    "potato": "Potato",
    "pumpkin": "Squash",
    "raspberry": "Raspberry",
    "rice": "Rice",
    "soybean": "Soybean",
    "strawberry": "Strawberry",
    "tomato": "Tomato",
    "wheat": "Wheat",
    "sugarcane": "Sugarcane",
    "cotton": "Cotton",
    "groundnut": "Groundnut",
    "beans": "Beans",
    "bitter_gourd": "Bitter_gourd",
    "bottle_gourd": "Bottle_gourd",
    "brinjal": "Brinjal",
    "cabbage": "Cabbage",
    "cauliflower": "Cauliflower",
    "cucumber": "Cucumber",
    "green_chilli": "Green_chilli",
    "okra": "Okra",
    "radish": "Radish",
    "ridge_gourd": "Ridge_gourd",
    "jute": "Jute",
    "sunflower": "Sunflower",
    "black_gram": "Black_gram",
    "tea": "Tea",
    "coconut": "Coconut",
    "turmeric": "Turmeric",
    "pineapple": "Pineapple",
    "onion": "Onion",
    "watermelon": "Watermelon",
    "spinach": "Spinach",
    "mustard": "Mustard",
    "coffee": "Coffee",
    "sesame": "Sesame",
    "sorghum": "Sorghum",
    "pigeon_pea": "Pigeon_pea",
    "green_gram": "Green_gram",
    "broccoli": "Broccoli",
    "aloe_vera": "Aloe_vera",
    "peas": "Peas",
    "litchi": "Litchi",
    "rubber": "Rubber",
    "garlic": "Garlic",
    "tulsi": "Tulsi",
    "barley": "Barley",
    "pearl_millet": "Pearl_millet",
    "black_pepper": "Black_pepper",
    "pear": "Pear",
    "lentil": "Lentil",
    "lettuce": "Lettuce",
    "pomegranate": "Pomegranate",
}

VERIFICATION_DATE = "2026-12-28"


def _load_json(rel_path: str, default: Any):
    fp = PROJECT_ROOT / rel_path
    if not fp.is_file():
        return default
    try:
        return json.loads(fp.read_text(encoding="utf-8"))
    except Exception:
        return default


def _model_classes_by_prefix() -> dict[str, dict[str, Any]]:
    grouped: dict[str, dict[str, Any]] = {}

    def _add(classes: list[str], version_tag: str, model_file: str, val_pct: float | None, field_pct: float | None):
        for cls in classes:
            prefix = cls.split("___", 1)[0] if "___" in cls else cls.split("_", 1)[0]
            rec = grouped.setdefault(
                prefix,
                {
                    "all": [],
                    "diseases": [],
                    "has_healthy": False,
                    "model_version": version_tag,
                    "model_file": model_file,
                    "val_accuracy_pct": val_pct,
                    "field_test_accuracy_pct": field_pct,
                },
            )
            if cls not in rec["all"]:
                rec["all"].append(cls)
            low_cls = cls.lower()
            if "healthy" in low_cls and "unhealthy" not in low_cls:
                rec["has_healthy"] = True
            elif cls not in rec["diseases"]:
                rec["diseases"].append(cls)

    v3_classes: list[str] = _load_json("model/v3_class_names.json", [])
    _add(v3_classes, "v3.0-effv2s-int8-50c", "model/v3_effv2s_int8.onnx", 99.01, 68.22)

    # Dynamically merge Wave 6A ONLY when real trained ONNX artifacts exist on disk
    if (PROJECT_ROOT / "model" / "wave6a_crops_int8.onnx").is_file():
        w6a_classes: list[str] = _load_json("model/wave6a_class_names.json", [])
        if w6a_classes:
            w6a_card = _load_json("model/wave6a_model_card.json", {})
            w6a_val = (w6a_card.get("val") or {}).get("int8_top1_accuracy_pct") or (w6a_card.get("val") or {}).get("top1_accuracy_pct")
            w6a_ft = (w6a_card.get("field_test") or {}).get("with_hint_top1_pct")
            _add(
                w6a_classes,
                f"wave6a-effv2s-int8-{len(w6a_classes)}c",
                "model/wave6a_crops_int8.onnx",
                w6a_val,
                w6a_ft,
            )

    # Dynamically merge Wave 6B ONLY when real trained ONNX artifacts exist on disk
    if (PROJECT_ROOT / "model" / "wave6b_veg_int8.onnx").is_file():
        w6b_classes: list[str] = _load_json("model/wave6b_class_names.json", [])
        if w6b_classes:
            w6b_card = _load_json("model/wave6b_model_card.json", {})
            w6b_val = (w6b_card.get("val") or {}).get("int8_top1_accuracy_pct") or (w6b_card.get("val") or {}).get("top1_accuracy_pct")
            w6b_ft = (w6b_card.get("field_test") or {}).get("with_hint_top1_pct")
            _add(
                w6b_classes,
                f"wave6b-effv2s-int8-{len(w6b_classes)}c",
                "model/wave6b_veg_int8.onnx",
                w6b_val,
                w6b_ft,
            )

    # Dynamically merge Wave 6C ONLY when real trained ONNX artifacts exist on disk
    if (PROJECT_ROOT / "model" / "wave6c_crops_int8.onnx").is_file():
        w6c_classes: list[str] = _load_json("model/wave6c_class_names.json", [])
        if w6c_classes:
            w6c_card = _load_json("model/wave6c_model_card.json", {})
            w6c_val = (w6c_card.get("val") or {}).get("int8_top1_accuracy_pct") or (w6c_card.get("val") or {}).get("top1_accuracy_pct")
            _add(
                w6c_classes,
                f"wave6c-effv2s-int8-{len(w6c_classes)}c",
                "model/wave6c_crops_int8.onnx",
                w6c_val,
                None,
            )

    # Dynamically merge Wave 6D ONLY when real trained ONNX artifacts exist on disk
    if (PROJECT_ROOT / "model" / "wave6d_crops_int8.onnx").is_file():
        w6d_classes: list[str] = _load_json("model/wave6d_class_names.json", [])
        if w6d_classes:
            w6d_card = _load_json("model/wave6d_model_card.json", {})
            w6d_val = (w6d_card.get("val") or {}).get("int8_top1_accuracy_pct") or (w6d_card.get("val") or {}).get("top1_accuracy_pct")
            w6d_ft = (w6d_card.get("field_test") or {}).get("with_hint_top1_pct")
            _add(
                w6d_classes,
                f"wave6d-effv2s-int8-{len(w6d_classes)}c",
                "model/wave6d_crops_int8.onnx",
                w6d_val,
                w6d_ft,
            )

    # Dynamically merge Wave 6E ONLY when real trained ONNX artifacts exist on disk
    if (PROJECT_ROOT / "model" / "wave6e_crops_int8.onnx").is_file():
        w6e_classes: list[str] = _load_json("model/wave6e_class_names.json", [])
        if w6e_classes:
            w6e_card = _load_json("model/wave6e_model_card.json", {})
            w6e_val = (w6e_card.get("val") or {}).get("int8_top1_accuracy_pct") or (w6e_card.get("val") or {}).get("top1_accuracy_pct")
            w6e_ft = (w6e_card.get("field_test") or {}).get("with_hint_top1_pct")
            _add(
                w6e_classes,
                f"wave6e-effv2s-int8-{len(w6e_classes)}c",
                "model/wave6e_crops_int8.onnx",
                w6e_val,
                w6e_ft,
            )

    # Dynamically merge Wave 6F ONLY when real trained ONNX artifacts exist on disk
    if (PROJECT_ROOT / "model" / "wave6f_crops_int8.onnx").is_file():
        w6f_classes: list[str] = _load_json("model/wave6f_class_names.json", [])
        if w6f_classes:
            w6f_card = _load_json("model/wave6f_model_card.json", {})
            w6f_val = (w6f_card.get("val") or {}).get("int8_top1_accuracy_pct") or (w6f_card.get("val") or {}).get("top1_accuracy_pct")
            _add(
                w6f_classes,
                f"wave6f-effv2s-int8-{len(w6f_classes)}c",
                "model/wave6f_crops_int8.onnx",
                w6f_val,
                None,
            )

    # Dynamically merge Wave 6G ONLY when real trained ONNX artifacts exist on disk
    if (PROJECT_ROOT / "model" / "wave6g_crops_int8.onnx").is_file():
        w6g_classes: list[str] = _load_json("model/wave6g_class_names.json", [])
        if w6g_classes:
            w6g_card = _load_json("model/wave6g_model_card.json", {})
            w6g_val = (w6g_card.get("val") or {}).get("int8_top1_accuracy_pct") or (w6g_card.get("val") or {}).get("top1_accuracy_pct")
            _add(
                w6g_classes,
                f"wave6g-effv2s-int8-{len(w6g_classes)}c",
                "model/wave6g_crops_int8.onnx",
                w6g_val,
                None,
            )

    # Dynamically merge Wave 6H ONLY when real trained ONNX artifacts exist on disk
    if (PROJECT_ROOT / "model" / "wave6h_crops_int8.onnx").is_file():
        w6h_classes: list[str] = _load_json("model/wave6h_class_names.json", [])
        if w6h_classes:
            w6h_card = _load_json("model/wave6h_model_card.json", {})
            w6h_val = (w6h_card.get("val") or {}).get("int8_top1_accuracy_pct") or (w6h_card.get("val") or {}).get("top1_accuracy_pct")
            _add(
                w6h_classes,
                f"wave6h-effv2s-int8-{len(w6h_classes)}c",
                "model/wave6h_crops_int8.onnx",
                w6h_val,
                None,
            )

    # Dynamically merge Wave 6I ONLY when real trained ONNX artifacts exist on disk
    if (PROJECT_ROOT / "model" / "wave6i_crops_int8.onnx").is_file():
        w6i_classes: list[str] = _load_json("model/wave6i_class_names.json", [])
        if w6i_classes:
            w6i_card = _load_json("model/wave6i_model_card.json", {})
            w6i_val = (w6i_card.get("val") or {}).get("int8_top1_accuracy_pct") or (w6i_card.get("val") or {}).get("top1_accuracy_pct")
            _add(
                w6i_classes,
                f"wave6i-effv2s-int8-{len(w6i_classes)}c",
                "model/wave6i_crops_int8.onnx",
                w6i_val,
                None,
            )

    # Dynamically merge Wave 6J ONLY when real trained ONNX artifacts exist on disk
    if (PROJECT_ROOT / "model" / "wave6j_crops_int8.onnx").is_file():
        w6j_classes: list[str] = _load_json("model/wave6j_class_names.json", [])
        if w6j_classes:
            w6j_card = _load_json("model/wave6j_model_card.json", {})
            w6j_val = (w6j_card.get("val") or {}).get("int8_top1_accuracy_pct") or (w6j_card.get("val") or {}).get("top1_accuracy_pct")
            _add(
                w6j_classes,
                f"wave6j-effv2s-int8-{len(w6j_classes)}c",
                "model/wave6j_crops_int8.onnx",
                w6j_val,
                None,
            )

    # Dynamically merge Wave 6K ONLY when real trained ONNX artifacts exist on disk
    if (PROJECT_ROOT / "model" / "wave6k_crops_int8.onnx").is_file():
        w6k_classes: list[str] = _load_json("model/wave6k_class_names.json", [])
        if w6k_classes:
            w6k_card = _load_json("model/wave6k_model_card.json", {})
            w6k_val = (w6k_card.get("val") or {}).get("int8_top1_accuracy_pct") or (w6k_card.get("val") or {}).get("top1_accuracy_pct")
            _add(
                w6k_classes,
                f"wave6k-effv2s-int8-{len(w6k_classes)}c",
                "model/wave6k_crops_int8.onnx",
                w6k_val,
                None,
            )

    # Dynamically merge Wave 6L ONLY when real trained ONNX artifacts exist on disk
    if (PROJECT_ROOT / "model" / "wave6l_crops_int8.onnx").is_file():
        w6l_classes: list[str] = _load_json("model/wave6l_class_names.json", [])
        if w6l_classes:
            w6l_card = _load_json("model/wave6l_model_card.json", {})
            w6l_val = (w6l_card.get("val") or {}).get("int8_top1_accuracy_pct") or (w6l_card.get("val") or {}).get("top1_accuracy_pct")
            _add(
                w6l_classes,
                f"wave6l-effv2s-int8-{len(w6l_classes)}c",
                "model/wave6l_crops_int8.onnx",
                w6l_val,
                None,
            )
    return grouped


def build_crop_registry_entry(
    crop: CropCatalog,
    prefix_map: dict[str, dict[str, Any]],
    pest_classes: list[str],
    nutrient_classes: list[str],
    planned_disease_count: int = 0,
) -> dict[str, Any]:
    key = crop.crop_key.lower()
    prefix = CATALOG_TO_MODEL_PREFIX.get(key)
    model_info = prefix_map.get(prefix) if prefix else None

    disease_classes = model_info["diseases"] if model_info else []
    all_model_classes = model_info["all"] if model_info else []
    has_healthy = bool(model_info["has_healthy"]) if model_info else False

    disease_model_val = model_info.get("val_accuracy_pct") if model_info else None
    disease_model_field = model_info.get("field_test_accuracy_pct") if model_info else None
    if len(disease_classes) > 0:
        disease_ai_status = "PARTIALLY SUPPORTED"
        disease_model_version = model_info.get("model_version", "v3.0-effv2s-int8-50c")
        disease_model_file = model_info.get("model_file", "model/v3_effv2s_int8.onnx")
        field_txt = (
            f"PlantDoc field_test={disease_model_field}% (n=236)."
            if (disease_model_field is not None and "v3.0" in (model_info.get("model_version") or ""))
            else (f"DigiGreen Indian field_test={disease_model_field}% (with crop_hint)." if disease_model_field is not None else "External field_test pending.")
        )
        disease_note = (
            f"{disease_model_version} covers {len(disease_classes)} disease class(es)"
            + (" + healthy leaf." if has_healthy else " (no healthy-leaf class yet).")
            + f" Internal val={disease_model_val}%. {field_txt}"
        )
    elif has_healthy:
        disease_ai_status = "EXPERIMENTAL"
        disease_model_version = model_info.get("model_version", "v3.0-effv2s-int8-50c")
        disease_model_file = model_info.get("model_file", "model/v3_effv2s_int8.onnx")
        disease_note = f"Healthy-leaf class only in {disease_model_version} — disease diagnosis is NOT yet trained for this crop."
    else:
        disease_ai_status = "NOT YET SUPPORTED"
        disease_note = UNSUPPORTED_CROP_MESSAGE_EN
        disease_model_version = None
        disease_model_file = None

    return {
        "crop_key": crop.crop_key,
        "name_en": crop.name_en,
        "name_hi": crop.name_hi,
        "scientific_name": crop.scientific_name,
        "category": crop.category,
        "region_tags": crop.region_tags,
        "is_priority_12": key in PRIORITY_12_CROPS,
        "is_chandauli_pilot_crop": key in CHANDAULI_PILOT_CROPS,
        "capabilities": {
            "advisory_status": "ADVISORY ONLY",
            "disease_ai_status": disease_ai_status,
            "pest_ai_status": "EXPERIMENTAL",
            "nutrient_ai_status": "EXPERIMENTAL",
        },
        "disease_model": {
            "supported_classes": all_model_classes,
            "disease_classes_count": len(disease_classes),
            "has_healthy_class": has_healthy,
            "planned_diseases_count": planned_disease_count,
            "model_version": disease_model_version,
            "model_file": disease_model_file,
            "val_accuracy_pct": disease_model_val if disease_model_version else None,
            "field_test_accuracy_pct": disease_model_field if disease_model_version else None,
            "note": disease_note,
        },
        "pest_model": {
            "supported_classes_count": len(pest_classes),
            "model_version": "wave3-pests-effv2s-int8-7c",
            "val_accuracy_pct": 94.9,
            "field_test_accuracy_pct": None,
            "note": "Generic cross-crop macro insect classifier (7 pests); external field_test pending.",
        },
        "nutrient_model": {
            "supported_classes_count": len(nutrient_classes),
            "model_version": "wave4-nutrients-effv2s-int8-8c",
            "val_accuracy_pct": 84.97,
            "field_test_accuracy_pct": None,
            "note": "Preliminary visual screening only (CoLeaf coffee-leaf trained); NOT a Soil Health Card lab test. S/Zn/Cu not yet supported.",
        },
        "unsupported_message_hi": UNSUPPORTED_CROP_MESSAGE_HI if disease_ai_status != "PARTIALLY SUPPORTED" else None,
        "unsupported_message_en": UNSUPPORTED_CROP_MESSAGE_EN if disease_ai_status != "PARTIALLY SUPPORTED" else None,
        "reference_source": crop.reference_source,
        "last_verified_date": VERIFICATION_DATE,
    }


def list_crop_registry(
    db: Session,
    disease_status: Optional[str] = None,
    category: Optional[str] = None,
    priority_only: bool = False,
    pilot_only: bool = False,
    search: Optional[str] = None,
) -> dict[str, Any]:
    crops = db.query(CropCatalog).order_by(CropCatalog.name_en.asc()).all()
    prefix_map = _model_classes_by_prefix()
    pest_classes = _load_json("model/wave3_pest_classes.json", [])
    nutrient_classes = _load_json("model/wave4_nutrient_classes.json", [])

    planned_counts: dict[int, int] = {}
    for lnk in db.query(CropDiseaseMap).all():
        if lnk.support_status != "trained":
            planned_counts[lnk.crop_id] = planned_counts.get(lnk.crop_id, 0) + 1

    entries = [
        build_crop_registry_entry(c, prefix_map, pest_classes, nutrient_classes, planned_counts.get(c.id, 0))
        for c in crops
    ]

    summary = {
        "total_catalog_crops": len(entries),
        "advisory_available": len(entries),
        "disease_ai_partially_supported": sum(1 for e in entries if e["capabilities"]["disease_ai_status"] == "PARTIALLY SUPPORTED"),
        "disease_ai_healthy_only_experimental": sum(1 for e in entries if e["capabilities"]["disease_ai_status"] == "EXPERIMENTAL"),
        "disease_ai_not_yet_supported": sum(1 for e in entries if e["capabilities"]["disease_ai_status"] == "NOT YET SUPPORTED"),
        "priority_12_count": sum(1 for e in entries if e["is_priority_12"]),
        "chandauli_pilot_count": sum(1 for e in entries if e["is_chandauli_pilot_crop"]),
        "pilot_region": "Chandauli & nearby Purvanchal districts, Uttar Pradesh",
        "pest_model_status": "EXPERIMENTAL (7 classes, field_test pending)",
        "nutrient_model_status": "EXPERIMENTAL (8 classes, CoLeaf coffee-leaf trained, field_test pending)",
        "last_verified_date": VERIFICATION_DATE,
    }

    needle = (search or "").strip().lower()
    filtered = []
    for e in entries:
        if disease_status and e["capabilities"]["disease_ai_status"] != disease_status.upper():
            continue
        if category and e["category"] != category:
            continue
        if priority_only and not e["is_priority_12"]:
            continue
        if pilot_only and not e["is_chandauli_pilot_crop"]:
            continue
        if needle and not (needle in e["name_en"].lower() or needle in e["name_hi"].lower() or needle in e["crop_key"].lower()):
            continue
        filtered.append(e)

    rank = {"PARTIALLY SUPPORTED": 0, "EXPERIMENTAL": 1, "NOT YET SUPPORTED": 2}
    filtered.sort(key=lambda e: (rank.get(e["capabilities"]["disease_ai_status"], 9), e["name_en"].lower()))

    return {"summary": summary, "count": len(filtered), "crops": filtered}


def get_crop_registry_detail(db: Session, crop_key: str) -> Optional[dict[str, Any]]:
    crop = db.query(CropCatalog).filter(CropCatalog.crop_key == crop_key.strip().lower()).first()
    if not crop:
        return None
    prefix_map = _model_classes_by_prefix()
    pest_classes = _load_json("model/wave3_pest_classes.json", [])
    nutrient_classes = _load_json("model/wave4_nutrient_classes.json", [])
    planned = db.query(CropDiseaseMap).filter(CropDiseaseMap.crop_id == crop.id, CropDiseaseMap.support_status != "trained").count()
    entry = build_crop_registry_entry(crop, prefix_map, pest_classes, nutrient_classes, planned)
    dis_rows = (
        db.query(DiseaseCatalog)
        .join(CropDiseaseMap, CropDiseaseMap.disease_id == DiseaseCatalog.id)
        .filter(CropDiseaseMap.crop_id == crop.id)
        .all()
    )
    entry["catalog_diseases"] = [
        {"disease_key": d.disease_key, "name_en": d.name_en, "name_hi": d.name_hi, "pathogen_type": d.pathogen_type}
        for d in dis_rows
    ]
    return entry
