"""Wave 4 (Nutrient Deficiency), Wave 5 (Grounded RAG Assistant), & Unified Global AI Scanner routes."""

import json
import re
from typing import Optional

import requests
from fastapi import APIRouter, Depends, File, Form, Header, HTTPException, Query, UploadFile
from pydantic import BaseModel, Field
from sqlalchemy import desc
from sqlalchemy.orm import Session

from .auth import get_optional_user
from .config import GEMINI_API_KEY, GEMINI_MODEL, SUPPORTED_LANGUAGES, normalize_lang
from .database import get_db
from .disease_kb import DISEASE_PROFILES, build_base_report, get_crop_name, get_disease_name, get_disclaimer
from .ml_service import analyze_image_quality_and_foliage, get_model_status, predict_leaf_image, save_optimized_image, validate_and_open_image
from .nutrient_inference import (
    NUTRIENT_VERSION_TAG,
    get_nutrient_onnx_info,
    is_nutrient_onnx_ready,
    predict_nutrient_image,
)
from .pest_inference import (
    is_pest_onnx_ready,
    predict_pest_image,
)
from .wave6a_inference import (
    is_wave6a_onnx_ready,
    predict_wave6a_image,
)
from .wave6b_inference import (
    is_wave6b_onnx_ready,
    predict_wave6b_image,
)
from .models import (
    ChatMessage,
    CropCatalog,
    KnowledgeArticle,
    ModelVersion,
    NutrientCatalog,
    NutrientScan,
    PestCatalog,
    User,
)

router = APIRouter()

LANG_NAME_MAP = {l["code"]: l["name"] for l in SUPPORTED_LANGUAGES}


def _serialize_nutrient(n: NutrientCatalog) -> dict:
    return {
        "nutrient_key": n.nutrient_key,
        "symbol": n.symbol,
        "name_en": n.name_en,
        "name_hi": n.name_hi,
        "group_type": n.group_type,
        "mobility": n.mobility,
        "support_status": n.support_status,
        "affected_crops": json.loads(n.affected_crops_json or "[]"),
        "symptoms_en": n.symptoms_en,
        "symptoms_hi": n.symptoms_hi,
        "causes_en": n.causes_en,
        "prevention": json.loads(n.prevention_json or "[]"),
        "reference_source": n.reference_source,
        "verified_at": n.verified_at,
    }


@router.get("/api/nutrients/catalog")
def list_nutrient_catalog(
    group_type: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    rows = db.query(NutrientCatalog).order_by(NutrientCatalog.id.asc()).all()
    counts = {
        "total": len(rows),
        "trained": sum(1 for r in rows if r.support_status == "trained"),
        "in_testing": sum(1 for r in rows if r.support_status == "in_testing"),
        "coming_soon": sum(1 for r in rows if r.support_status == "coming_soon"),
    }
    needle = (search or "").strip().lower()
    items = []
    for r in rows:
        if group_type and r.group_type != group_type:
            continue
        crops = json.loads(r.affected_crops_json or "[]")
        if needle and not (
            needle in r.name_en.lower()
            or needle in r.name_hi.lower()
            or needle in r.symbol.lower()
            or needle in r.symptoms_en.lower()
            or any(needle in c for c in crops)
        ):
            continue
        items.append(_serialize_nutrient(r))

    ninfo = get_nutrient_onnx_info()
    return {
        "counts": counts,
        "model_ready": bool(ninfo.get("ready")),
        "model_info": ninfo,
        "disclaimer": (
            "Wave 4 INT8 ONNX visual screening (CoLeaf v2 CC BY 4.0) covers 8 nutrients (N, P, K, Ca, Mg, Fe, B, Mn); "
            "S, Zn, and Cu remain COMING SOON. Trained on coffee leaves — visual symptoms can overlap across crops, "
            "so ALWAYS confirm with a Soil Health Card / laboratory soil test before applying fertilizers."
            if ninfo.get("ready")
            else "Visual leaf symptoms alone cannot confirm soil nutrient deficiencies. Always confirm with a Soil Health Card test."
        ),
        "nutrients": items,
    }


@router.post("/api/nutrients/scan")
async def scan_nutrient_photo(
    file: UploadFile = File(...),
    x_guest_id: Optional[str] = Header(default=None),
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    raw_bytes = await file.read()
    try:
        img, _fmt = validate_and_open_image(raw_bytes, file.filename or "nutrient.jpg")
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    saved_filename = save_optimized_image(img)
    q = analyze_image_quality_and_foliage(img)
    guest_id = (x_guest_id or "").strip()[:120] or None
    top_preds: list[dict] = []
    n_key = None
    conf = 0.0
    ver_tag = NUTRIENT_VERSION_TAG if is_nutrient_onnx_ready() else "nutrient-pending"

    # Reject obvious wrong photos (selfies, blank walls, sky, extreme exposure, zero foliage)
    # while allowing plucked leaves laid on clean white paper (common in nutrient screening).
    rej = q.get("rejection_reason")
    is_wrong_for_nutrient = (
        rej in {"person_or_skin", "sky_or_screen", "flat_or_wall", "extreme_exposure"}
        or q.get("foliage_ratio", 0.0) < 0.08
    )

    if is_wrong_for_nutrient:
        status_val = "not_plant"
        notes = "Wrong photo detected — please upload a clear close-up of a symptomatic plant leaf."
    elif not is_nutrient_onnx_ready():
        status_val = "model_pending"
        ver_tag = "nutrient-pending"
        notes = (
            "No trained nutrient-deficiency vision model is loaded. "
            "Please use the Soil Health Card tool or consult a KVK expert."
        )
    else:
        npred = predict_nutrient_image(img)
        status_val = npred["status"]
        n_key = npred["predicted_nutrient_key"]
        conf = float(npred["confidence"])
        top_preds = npred.get("top_predictions", [])
        ver_tag = npred.get("model_version_tag", NUTRIENT_VERSION_TAG)
        if status_val == "detected_deficiency":
            notes = (
                "Preliminary visual screening (CoLeaf v2 CC BY 4.0, 82.66% INT8 on symptomatic coffee leaves). "
                "Yellowing/browning can also stem from disease or watering stress — ALWAYS confirm via a Soil Health Card test before fertilizing."
            )
        else:
            notes = (
                "Low confidence — symptom may be unclear, a disease, or an untrained nutrient (S, Zn, Cu). "
                "Do NOT guess fertilizer doses from this photo; use a Soil Health Card test."
            )

    ns = NutrientScan(
        user_id=user.id if user else None,
        guest_id=guest_id,
        image_filename=saved_filename,
        status=status_val,
        predicted_nutrient_key=n_key,
        confidence=conf,
        model_version_tag=ver_tag,
        notes=notes,
    )
    db.add(ns)
    db.commit()
    db.refresh(ns)

    nut_info = None
    if n_key:
        row = db.query(NutrientCatalog).filter(NutrientCatalog.nutrient_key == n_key).first()
        if row:
            nut_info = _serialize_nutrient(row)

    return {
        "id": ns.id,
        "image_url": f"/uploads/{ns.image_filename}",
        "status": ns.status,
        "predicted_nutrient_key": ns.predicted_nutrient_key,
        "nutrient": nut_info,
        "top_predictions": top_preds,
        "confidence": round(ns.confidence, 4),
        "confidence_pct": round(ns.confidence * 100.0, 1),
        "model_version_tag": ns.model_version_tag,
        "notes": ns.notes,
        "created_at": ns.created_at.isoformat() if ns.created_at else None,
    }


@router.get("/api/nutrients/scans")
def list_nutrient_scans(
    x_guest_id: Optional[str] = Header(default=None),
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    guest_id = (x_guest_id or "").strip()[:120] or None
    q = db.query(NutrientScan)
    if user:
        q = q.filter(NutrientScan.user_id == user.id)
    elif guest_id:
        q = q.filter(NutrientScan.user_id.is_(None), NutrientScan.guest_id == guest_id)
    else:
        return {"count": 0, "scans": []}
    rows = q.order_by(desc(NutrientScan.created_at)).limit(50).all()
    return {
        "count": len(rows),
        "scans": [
            {
                "id": r.id,
                "image_url": f"/uploads/{r.image_filename}",
                "status": r.status,
                "notes": r.notes,
                "created_at": r.created_at.isoformat() if r.created_at else None,
            }
            for r in rows
        ],
    }


# ============================================================
# WAVE 5: GROUNDED RAG AI FARMER ASSISTANT (15 GLOBAL LANGS)
# ============================================================

class RagChatRequest(BaseModel):
    message: str = Field(..., min_length=2, max_length=2000)
    session_id: str = Field(default="rag-default", max_length=120)
    language: str = Field(default="hi", max_length=10)


def _retrieve_verified_context(query: str, db: Session) -> tuple[list[dict], list[str]]:
    tokens = {t for t in re.findall(r"[a-zA-Z\u0900-\u097F]+", query.lower()) if len(t) >= 3}
    sources: list[dict] = []
    snippets: list[str] = []

    # 1. Disease KB matches across ALL 50 v3.0 classes / 19 crops (fixes summary/name lookup!)
    for key, prof in DISEASE_PROFILES.items():
        if prof.get("is_healthy"):
            continue
        crop_key = prof.get("crop_key", "")
        en_name = get_disease_name(key, "en")
        hi_name = get_disease_name(key, "hi")
        en_crop = get_crop_name(crop_key, "en")
        hi_crop = get_crop_name(crop_key, "hi")
        hay = f"{key} {crop_key} {en_crop} {hi_crop} {en_name} {hi_name}".lower()
        if any(tok in hay for tok in tokens) and len(sources) < 4:
            sum_en = (prof.get("summary") or {}).get("en", "")
            sum_hi = (prof.get("summary") or {}).get("hi", "")
            prev_en = "; ".join(((prof.get("prevention") or {}).get("en") or [])[:2])
            sources.append({
                "type": "disease_kb",
                "title": f"{en_crop}: {en_name} ({hi_name})",
                "reference": "KRISHI DOCTOR Verified Disease KB (PlantVillage CC0 / PlantDoc & Mendeley CC BY 4.0 / ICAR)",
            })
            snippets.append(f"[Disease: {en_crop} — {en_name} / {hi_name}] {sum_en} ({sum_hi}) Prevention: {prev_en}")

    # 2. Pest Catalog matches
    for p in db.query(PestCatalog).all():
        hay = f"{p.pest_key} {p.name_en} {p.name_hi} {p.scientific_name or ''} {p.symptoms_en or ''} {p.affected_crops_json}".lower()
        if any(tok in hay for tok in tokens) and len(sources) < 6:
            sources.append({
                "type": "pest_catalog",
                "title": f"{p.name_en} ({p.name_hi})",
                "reference": p.reference_source or "FAO / ICAR IPM Guide",
            })
            prev = "; ".join(json.loads(p.prevention_json or "[]")[:3])
            snippets.append(f"[Pest: {p.name_en}] Symptoms: {p.symptoms_en} Prevention: {prev}")

    # 3. Nutrient Catalog matches
    for n in db.query(NutrientCatalog).all():
        hay = f"{n.nutrient_key} {n.symbol.lower()} {n.name_en} {n.name_hi} {n.symptoms_en}".lower()
        if (any(tok in hay for tok in tokens) or re.search(rf"\b{re.escape(n.symbol.lower())}\b", query.lower())) and len(sources) < 8:
            sources.append({
                "type": "nutrient_catalog",
                "title": f"{n.name_en} ({n.symbol})",
                "reference": n.reference_source,
            })
            prev = "; ".join(json.loads(n.prevention_json or "[]")[:3])
            snippets.append(f"[Nutrient: {n.name_en}] Symptoms: {n.symptoms_en} Guidance: {prev}")

    # 4. Published Knowledge Articles
    for a in db.query(KnowledgeArticle).filter(KnowledgeArticle.is_published.is_(True)).all():
        hay = f"{a.title_en} {a.title_hi} {a.summary_en}".lower()
        if any(tok in hay for tok in tokens) and len(sources) < 9:
            sources.append({
                "type": "knowledge_article",
                "title": a.title_en,
                "reference": a.source_name or "Verified Agricultural Reference",
                "url": a.source_url,
            })
            snippets.append(f"[Article: {a.title_en}] {a.summary_en}")

    return sources, snippets


@router.post("/api/assistant/rag")
def rag_farmer_assistant(
    payload: RagChatRequest,
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    lang = normalize_lang(payload.language)
    lang_name = LANG_NAME_MAP.get(lang, "Hindi")
    sources, snippets = _retrieve_verified_context(payload.message, db)
    context_block = "\n".join(snippets) if snippets else "No exact entry matched; answer cautiously using general FAO/ICAR safe farming principles without inventing pesticide doses."

    reply_text = ""
    engine = "grounded_rag_kb"
    gemini_status = None

    if GEMINI_API_KEY:
        clean_key = GEMINI_API_KEY.strip()
        models_to_try = list(dict.fromkeys([GEMINI_MODEL, "gemini-2.5-flash", "gemini-2.5-flash-lite"]))
        prompt = (
            f"You are KRISHI DOCTOR (NEXTAAPX), a responsible multilingual agricultural assistant. "
            f"Respond strictly in {lang_name}. Use ONLY the verified agricultural context below when citing specifics. "
            f"NEVER invent pesticide dosages or claim guaranteed diagnoses. Recommend consulting local KVK/experts before chemical sprays.\n\n"
            f"VERIFIED CONTEXT:\n{context_block}\n\n"
            f"FARMER QUESTION:\n{payload.message}"
        )
        # 1. Official google-genai SDK (supports both legacy AIza & newer AI Studio key formats)
        try:
            from google import genai  # type: ignore

            client = genai.Client(api_key=clean_key)
            for mname in models_to_try:
                try:
                    resp = client.models.generate_content(model=mname, contents=prompt)
                    txt = (getattr(resp, "text", None) or "").strip()
                    if txt:
                        reply_text = txt
                        engine = f"rag_gemini_{mname}"
                        gemini_status = f"sdk_ok:{mname}"
                        break
                except Exception as exc:
                    msg = str(exc)
                    # Extract short safe status keyword only — never expose key material!
                    code = "ERR"
                    for tag in ("API_KEY_INVALID", "INVALID_ARGUMENT", "PERMISSION_DENIED", "RESOURCE_EXHAUSTED", "NOT_FOUND", "UNAUTHENTICATED"):
                        if tag in msg:
                            code = tag
                            break
                    gemini_status = f"sdk_err:{code}:{mname}"
                    if code in ("API_KEY_INVALID", "UNAUTHENTICATED"):
                        break
        except Exception as exc:
            gemini_status = f"sdk_init:{type(exc).__name__}"

        # 2. REST fallback using x-goog-api-key header (not legacy ?key= query param)
        if not reply_text:
            for mname in models_to_try:
                try:
                    r = requests.post(
                        f"https://generativelanguage.googleapis.com/v1beta/models/{mname}:generateContent",
                        headers={"x-goog-api-key": clean_key, "Content-Type": "application/json"},
                        json={"contents": [{"parts": [{"text": prompt}]}]},
                        timeout=18,
                    )
                    reason = ""
                    if r.status_code != 200:
                        try:
                            err_obj = (r.json() or {}).get("error") or {}
                            reason = str(err_obj.get("status") or "")[:32]
                        except Exception:
                            reason = ""
                    gemini_status = f"http_{r.status_code}:{reason or mname}"
                    if r.status_code == 200:
                        cands = r.json().get("candidates") or []
                        if cands:
                            reply_text = cands[0].get("content", {}).get("parts", [{}])[0].get("text", "").strip()
                            if reply_text:
                                engine = f"rag_gemini_{mname}"
                                break
                    elif r.status_code in (400, 401, 403):
                        break
                except Exception as exc:
                    gemini_status = f"err:{type(exc).__name__}"
                    continue

    if not reply_text:
        if snippets:
            header = "Verified Agricultural Knowledge Retrieved:\n\n" if lang != "hi" else "सत्यापित कृषि जानकारी (Verified Sources):\n\n"
            reply_text = header + "\n\n".join(snippets[:4]) + "\n\n" + get_disclaimer(lang)
        else:
            reply_text = (
                (
                    "I could not match a specific verified disease, pest, or nutrient entry for that question. "
                    "Please mention the crop name and visible symptoms (or upload a clear leaf photo), and consult your local KVK expert before applying chemicals."
                )
                if lang != "hi"
                else (
                    "इस प्रश्न के लिए कोई सटीक सत्यापित रोग, कीट या पोषक-तत्व रिकॉर्ड नहीं मिला। "
                    "कृपया फसल का नाम और पत्तियों के लक्षण लिखें (या साफ़ पत्ती की फोटो स्कैन करें)। दवाइयों से पहले नजदीकी KVK विशेषज्ञ से सलाह लें।"
                )
            )

    db.add(ChatMessage(user_id=user.id if user else None, session_id=payload.session_id, language=lang, role="user", content=payload.message))
    db.add(ChatMessage(user_id=user.id if user else None, session_id=payload.session_id, language=lang, role="assistant", content=reply_text, engine=engine))
    db.commit()

    return {
        "reply": reply_text,
        "language": lang,
        "engine": engine,
        "sources": sources,
        "supported_languages_count": len(SUPPORTED_LANGUAGES),
    }


# ============================================================
# UNIFIED GLOBAL AI SCANNER (Crop + Disease + Pest + Nutrient)
# ============================================================

@router.post("/api/scan/unified")
async def unified_ai_scan(
    file: UploadFile = File(...),
    language: str = Form("hi"),
    crop_hint: Optional[str] = Form(None),
    db: Session = Depends(get_db),
):
    use_lang = normalize_lang(language)
    raw_bytes = await file.read()
    try:
        img, _fmt = validate_and_open_image(raw_bytes, file.filename or "scan.jpg")
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    pred = predict_leaf_image(img)
    # Apply optional v3.0 crop_hint filtering over top candidates (boosts real Indian field accuracy +32.1%)
    norm_hint = (crop_hint or "").strip().lower()
    v3_prefix_map = {
        "tomato": "Tomato_", "potato": "Potato___", "bell_pepper": "Pepper__bell___",
        "apple": "Apple___", "banana": "Banana___", "citrus": "Citrus___",
        "maize": "Corn___", "grape": "Grape___", "guava": "Guava___",
        "mango": "Mango___", "papaya": "Papaya___", "peach": "Peach___",
        "pumpkin": "Squash___", "rice": "Rice___", "soybean": "Soybean___",
        "strawberry": "Strawberry___", "blueberry": "Blueberry___",
        "cherry": "Cherry___", "raspberry": "Raspberry___",
    }
    if norm_hint in v3_prefix_map and pred.get("top_predictions"):
        pref = v3_prefix_map[norm_hint]
        # Re-score directly via full ONNX logits when crop_hint matches a v3.0 crop
        try:
            import numpy as np
            from .onnx_inference import load_onnx_model, _preprocess, _softmax
            sess, cls_list, meta = load_onnx_model()
            arr = _preprocess(img)[None, ...]
            logits = sess.run(None, {sess.get_inputs()[0].name: arr})[0]
            probs = _softmax(logits, temperature=meta.get("temperature", 1.0))[0]
            mask = np.array([1.0 if c.startswith(pref) else 0.0 for c in cls_list], dtype=np.float32)
            if mask.sum() > 0:
                mprobs = probs * mask
                s = float(mprobs.sum())
                if s > 1e-8:
                    mprobs = mprobs / s
                    order = np.argsort(mprobs)[::-1][: min(4, len(cls_list))]
                    best_idx = int(order[0])
                    best_cls = cls_list[best_idx]
                    best_p = float(mprobs[best_idx])
                    is_h = "healthy" in best_cls.lower()
                    pred["prediction_key"] = best_cls
                    pred["detected_crop_key"] = norm_hint
                    pred["confidence"] = round(best_p, 4)
                    pred["confidence_pct"] = round(best_p * 100.0, 1)
                    pred["detected_crop_confidence"] = round(best_p * 100.0, 1)
                    pred["status"] = "healthy" if is_h else "diseased"
                    pred["top_predictions"] = [
                        {"class_key": cls_list[int(i)], "confidence": round(float(mprobs[int(i)]), 4), "confidence_pct": round(float(mprobs[int(i)]) * 100.0, 1)}
                        for i in order if mprobs[int(i)] > 0.001
                    ]
        except Exception:
            pass
    active_mv = db.query(ModelVersion).filter(ModelVersion.is_active.is_(True)).first()
    disease_ver = active_mv.version_tag if active_mv else get_model_status().get("model_version", "v3.0-effv2s-int8-50c")
    status_val = pred["status"]

    if status_val == "not_plant":
        return {
            "status": "not_plant",
            "model_version": disease_ver,
            "quality_flags": pred["quality_flags"],
            "crop": None,
            "disease": None,
            "pest": {"status": "not_plant", "detected": None},
            "nutrient": {"status": "not_plant", "detected": None},
            "disclaimer": get_disclaimer(use_lang),
        }

    pred_key = pred["prediction_key"]
    crop_key = pred.get("detected_crop_key")
    report = build_base_report(pred_key, use_lang) if status_val in {"healthy", "diseased"} and pred_key in DISEASE_PROFILES else None

    # 2. Live Wave 3 Pest Classifier (7 CC BY 4.0 insect species)
    if is_pest_onnx_ready():
        pest_pred = predict_pest_image(img)
        p_key = pest_pred.get("predicted_pest_key")
        p_row = db.query(PestCatalog).filter(PestCatalog.pest_key == p_key).first() if p_key else None
        p_label = ((p_row.name_hi if use_lang != "en" else p_row.name_en) if p_row else p_key)
        pest_block = {
            "status": pest_pred["status"],
            "model_version": pest_pred.get("model_version_tag"),
            "detected": p_label if pest_pred["status"] == "detected_pest" else None,
            "confidence_pct": round(float(pest_pred.get("confidence", 0.0)) * 100.0, 1),
            "top_predictions": pest_pred.get("top_predictions", []),
            "note": (
                f"Wave 3 INT8 ONNX classifier ({p_label}, {round(float(pest_pred.get('confidence', 0.0)) * 100.0, 1)}%). Confirm insect visually before spraying."
                if pest_pred["status"] == "detected_pest"
                else "Low confidence for the 7 trained insect species (best used on insect close-ups)."
            ),
        }
    else:
        is_spider_mite = pred_key == "Tomato_Spider_mites_Two_spotted_spider_mite" and status_val == "diseased"
        pest_block = {
            "status": "detected_damage" if is_spider_mite else "model_pending",
            "detected": "Two-Spotted Spider Mite (Tomato leaf damage)" if is_spider_mite else None,
            "confidence_pct": pred["confidence_pct"] if is_spider_mite else 0.0,
            "note": "Multi-pest classifier not loaded.",
        }

    # 3. Live Wave 4 Nutrient Classifier (8 CoLeaf CC BY 4.0 nutrients; S/Zn/Cu COMING SOON)
    if status_val == "healthy" and pred["confidence_pct"] >= 72.0:
        nutrient_block = {
            "status": "healthy",
            "model_version": NUTRIENT_VERSION_TAG if is_nutrient_onnx_ready() else None,
            "detected": None,
            "confidence_pct": pred["confidence_pct"],
            "note": (
                "Leaf looks healthy with no major visible deficiency chlorosis. "
                "Use a Soil Health Card periodically to track NPK & micronutrients."
            ),
        }
    elif is_nutrient_onnx_ready():
        npred = predict_nutrient_image(img)
        n_key = npred.get("predicted_nutrient_key")
        n_row = db.query(NutrientCatalog).filter(NutrientCatalog.nutrient_key == n_key).first() if n_key else None
        n_label = ((n_row.name_hi if use_lang != "en" else n_row.name_en) if n_row else n_key)
        nutrient_block = {
            "status": npred["status"],
            "model_version": npred.get("model_version_tag"),
            "detected": n_label if npred["status"] == "detected_deficiency" else None,
            "confidence_pct": round(float(npred.get("confidence", 0.0)) * 100.0, 1),
            "top_predictions": npred.get("top_predictions", []),
            "note": (
                f"Preliminary CoLeaf visual screening: {n_label} ({round(float(npred.get('confidence', 0.0)) * 100.0, 1)}%). "
                "ALWAYS confirm via Soil Health Card before fertilizing. (S, Zn, Cu: COMING SOON.)"
                if npred["status"] == "detected_deficiency"
                else "Low confidence for the 8 trained nutrients (N, P, K, Ca, Mg, Fe, B, Mn). Use a Soil Health Card."
            ),
        }
    else:
        nutrient_block = {
            "status": "model_pending",
            "detected": None,
            "confidence_pct": 0.0,
            "note": "Nutrient-deficiency model not loaded.",
        }

    # 4. Live Wave 6A Field-Crops Classifier (Wheat, Sugarcane, Cotton, Groundnut — CC BY 4.0)
    field_crops_block = None
    if is_wave6a_onnx_ready():
        wpred = predict_wave6a_image(img)
        wpk = wpred.get("prediction_key")
        wck = wpred.get("detected_crop_key")
        wrep = build_base_report(wpk, use_lang) if wpred["status"] in {"healthy", "diseased"} and wpk in DISEASE_PROFILES else None
        field_crops_block = {
            "status": wpred["status"],
            "model_version": wpred.get("model_version_tag"),
            "crop_key": wck,
            "crop_name": get_crop_name(wck, use_lang) if wck else None,
            "prediction_key": wpk,
            "disease_name": get_disease_name(wpk, use_lang) if wpred["status"] in {"healthy", "diseased"} else None,
            "confidence_pct": wpred.get("confidence_pct", 0.0),
            "top_alternatives": wpred.get("top_predictions", []),
            "summary": wrep.get("summary") if wrep else None,
            "prevention": wrep.get("prevention", []) if wrep else [],
        }

    # 5. Live Wave 6B Vegetable-Crops Classifier (11 Indian Vegetables, 40 classes — VegHealth14 CC BY 4.0)
    vegetables_block = None
    if is_wave6b_onnx_ready():
        vpred = predict_wave6b_image(img)
        vpk = vpred.get("prediction_key")
        vck = vpred.get("detected_crop_key")
        vrep = build_base_report(vpk, use_lang) if vpred["status"] in {"healthy", "diseased"} and vpk in DISEASE_PROFILES else None
        vegetables_block = {
            "status": vpred["status"],
            "model_version": vpred.get("model_version_tag"),
            "crop_key": vck,
            "crop_name": get_crop_name(vck, use_lang) if vck else None,
            "prediction_key": vpk,
            "disease_name": get_disease_name(vpk, use_lang) if vpred["status"] in {"healthy", "diseased"} else None,
            "confidence_pct": vpred.get("confidence_pct", 0.0),
            "top_alternatives": vpred.get("top_predictions", []),
            "summary": vrep.get("summary") if vrep else None,
            "prevention": vrep.get("prevention", []) if vrep else [],
        }

    return {
        "status": status_val,
        "model_version": disease_ver,
        "models_active": {
            "disease": disease_ver,
            "pest": pest_block.get("model_version"),
            "nutrient": nutrient_block.get("model_version"),
            "field_crops": field_crops_block.get("model_version") if field_crops_block else None,
            "vegetables": vegetables_block.get("model_version") if vegetables_block else None,
        },
        "quality_flags": pred["quality_flags"],
        "crop": {
            "crop_key": crop_key,
            "crop_name": get_crop_name(crop_key, use_lang) if crop_key else None,
            "confidence_pct": pred.get("detected_crop_confidence", 0.0),
        },
        "disease": {
            "prediction_key": pred_key,
            "disease_name": get_disease_name(pred_key, use_lang) if status_val in {"healthy", "diseased"} else None,
            "confidence_pct": pred["confidence_pct"],
            "top_alternatives": pred["top_predictions"],
            "summary": report.get("summary") if report else None,
            "prevention": report.get("prevention", []) if report else [],
        },
        "pest": pest_block,
        "nutrient": nutrient_block,
        "field_crops": field_crops_block,
        "vegetables": vegetables_block,
        "disclaimer": get_disclaimer(use_lang),
    }
