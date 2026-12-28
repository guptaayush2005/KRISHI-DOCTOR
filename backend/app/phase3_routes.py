"""Phase 3 FastAPI routes: Weather 5-day forecast, Smart Advisory, Crop Health Monitoring,
Soil Health Module, Government Schemes, Smart Notifications, Community Q&A, and Admin Analytics.
"""

import csv
import io
import json
import re
from collections import Counter
from datetime import datetime, timedelta, timezone
from typing import Any, Optional

from fastapi import APIRouter, Depends, File, Form, Header, HTTPException, Query, Response, UploadFile, status
from pydantic import BaseModel, Field
from sqlalchemy import desc
from sqlalchemy.orm import Session

from .auth import get_optional_user, require_admin
from .config import GEMINI_API_KEY, GOOGLE_CLIENT_ID, UPLOAD_DIR, normalize_lang
from .database import get_db, get_db_dialect
from .disease_kb import get_crop_name, get_disease_name
from .ml_service import get_model_status, predict_leaf_image, save_optimized_image, validate_and_open_image
from .models import (
    CommunityLike,
    CommunityPost,
    CommunityReply,
    CropProgressLog,
    CropRecord,
    DeviceToken,
    Notification,
    NotificationPreference,
    Scan,
    SoilReport,
    SystemLog,
    User,
)
from .phase3_services import (
    analyze_soil_measurements,
    fetch_5day_forecast,
    generate_smart_advisory,
    get_current_season_reminder,
    get_localized_schemes,
)

router = APIRouter()

SPAM_PATTERNS = [
    re.compile(r"(https?://\S+.*){3,}", re.IGNORECASE),
    re.compile(r"\b(buy cheap|casino|crypto giveaway|telegram\.me/\w+|whatsapp loan)\b", re.IGNORECASE),
]


def _clean_guest_id(raw: Optional[str]) -> Optional[str]:
    if not raw:
        return None
    cleaned = raw.strip()[:120]
    return cleaned or None


def _is_spam(text: str) -> bool:
    for pat in SPAM_PATTERNS:
        if pat.search(text or ""):
            return True
    return False


def _actor_key(user: Optional[User], guest_id: Optional[str]) -> str:
    if user:
        return f"u:{user.id}"
    if guest_id:
        return f"g:{guest_id}"
    return "anon"


def _touch_user_activity(user: Optional[User], db: Session):
    if user:
        user.last_active_at = datetime.now(timezone.utc)
        db.commit()


# ============================================================
# SCHEMAS
# ============================================================

class AdvisoryRequest(BaseModel):
    question: str = Field(..., min_length=3, max_length=1500)
    crop_type: Optional[str] = Field(None, max_length=100)
    soil_type: Optional[str] = Field(None, max_length=100)
    location: Optional[str] = Field(None, max_length=160)
    season: Optional[str] = Field(None, max_length=60)
    growth_stage: Optional[str] = Field(None, max_length=80)
    language: str = "hi"


class CropCreateRequest(BaseModel):
    crop_name: str = Field(..., min_length=2, max_length=120)
    crop_key: Optional[str] = Field(None, max_length=60)
    variety: Optional[str] = Field(None, max_length=120)
    sowing_date: Optional[str] = Field(None, max_length=20)
    field_location: Optional[str] = Field(None, max_length=160)
    area_acres: Optional[float] = Field(None, ge=0, le=10000)
    notes: Optional[str] = Field(None, max_length=1000)


class SoilAnalyzeRequest(BaseModel):
    soil_type: str = Field(..., min_length=2, max_length=60)
    ph: float = Field(..., ge=0.0, le=14.0)
    nitrogen: Optional[float] = Field(None, ge=0.0, le=5000.0)
    phosphorus: Optional[float] = Field(None, ge=0.0, le=1000.0)
    potassium: Optional[float] = Field(None, ge=0.0, le=5000.0)
    organic_carbon: Optional[float] = Field(None, ge=0.0, le=20.0)
    location: Optional[str] = Field(None, max_length=160)
    language: str = "hi"


class NotifPrefRequest(BaseModel):
    weather_alerts: bool = True
    crop_reminders: bool = True
    followup_scans: bool = True
    disease_precautions: bool = True
    seasonal_reminders: bool = True


class ReplyCreateRequest(BaseModel):
    body: str = Field(..., min_length=2, max_length=2000)
    author_name: Optional[str] = Field(None, max_length=100)


class ModeratePostRequest(BaseModel):
    status: str = Field(..., pattern="^(active|flagged|removed)$")


# ============================================================
# 1. SMART WEATHER 5-DAY FORECAST & ALERTS
# ============================================================

@router.get("/api/weather/forecast")
def weather_5day_forecast(
    location: Optional[str] = Query(None),
    lat: Optional[float] = Query(None),
    lon: Optional[float] = Query(None),
    lang: str = Query("hi"),
):
    use_lang = normalize_lang(lang)
    try:
        return fetch_5day_forecast(location=location, lat=lat, lon=lon, lang=use_lang)
    except LookupError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Weather service is temporarily busy. Please try again in a few seconds.",
        )


# ============================================================
# 2. SMART CROP ADVISORY
# ============================================================

@router.post("/api/advisory")
def crop_advisory(
    payload: AdvisoryRequest,
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    use_lang = normalize_lang(payload.language)
    _touch_user_activity(user, db)
    weather_data = None
    loc = (payload.location or (user.location if user else "") or "").strip()
    if loc:
        try:
            weather_data = fetch_5day_forecast(location=loc, lang=use_lang)
        except Exception:
            weather_data = None
    return generate_smart_advisory(
        question=payload.question.strip(),
        crop_type=payload.crop_type,
        soil_type=payload.soil_type,
        location=loc or None,
        season=payload.season,
        growth_stage=payload.growth_stage,
        weather_data=weather_data,
        lang=use_lang,
    )


# ============================================================
# 3. AI CROP HEALTH MONITORING (PERIODIC TRACKING)
# ============================================================

def _serialize_crop(crop: CropRecord) -> dict[str, Any]:
    ordered_logs = sorted(crop.logs, key=lambda l: l.recorded_at or datetime.min.replace(tzinfo=timezone.utc))
    logs_out = [
        {
            "id": lg.id,
            "scan_id": lg.scan_id,
            "image_url": f"/uploads/{lg.image_filename}" if lg.image_filename else None,
            "growth_stage": lg.growth_stage,
            "health_status": lg.health_status,
            "notes": lg.notes,
            "confidence_pct": round(lg.confidence * 100.0, 1) if lg.confidence is not None else None,
            "recorded_at": lg.recorded_at.isoformat() if lg.recorded_at else None,
        }
        for lg in ordered_logs
    ]
    comparison = None
    if len(logs_out) >= 2:
        comparison = {"first": logs_out[0], "latest": logs_out[-1]}
    return {
        "id": crop.id,
        "crop_name": crop.crop_name,
        "crop_key": crop.crop_key,
        "variety": crop.variety,
        "sowing_date": crop.sowing_date,
        "field_location": crop.field_location,
        "area_acres": crop.area_acres,
        "notes": crop.notes,
        "status": crop.status,
        "log_count": len(logs_out),
        "logs": logs_out,
        "comparison": comparison,
        "created_at": crop.created_at.isoformat() if crop.created_at else None,
    }


def _crop_owner_ok(crop: CropRecord, user: Optional[User], guest_id: Optional[str]) -> bool:
    if user and user.role == "admin":
        return True
    if crop.user_id is not None:
        return user is not None and crop.user_id == user.id
    return bool(crop.guest_id and guest_id and crop.guest_id == guest_id)


@router.post("/api/crops", status_code=status.HTTP_201_CREATED)
def create_crop_record(
    payload: CropCreateRequest,
    x_guest_id: Optional[str] = Header(default=None),
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    _touch_user_activity(user, db)
    guest_id = None if user else _clean_guest_id(x_guest_id)
    if not user and not guest_id:
        raise HTTPException(status_code=400, detail="Client session identifier missing.")
    crop = CropRecord(
        user_id=user.id if user else None,
        guest_id=guest_id,
        crop_name=payload.crop_name.strip(),
        crop_key=(payload.crop_key or "").strip().lower() or None,
        variety=(payload.variety or "").strip() or None,
        sowing_date=(payload.sowing_date or "").strip() or None,
        field_location=(payload.field_location or "").strip() or None,
        area_acres=payload.area_acres,
        notes=(payload.notes or "").strip() or None,
    )
    db.add(crop)
    db.commit()
    db.refresh(crop)
    return _serialize_crop(crop)


@router.get("/api/crops")
def list_crop_records(
    x_guest_id: Optional[str] = Header(default=None),
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    guest_id = _clean_guest_id(x_guest_id)
    q = db.query(CropRecord)
    if user:
        q = q.filter(CropRecord.user_id == user.id)
    elif guest_id:
        q = q.filter(CropRecord.user_id.is_(None), CropRecord.guest_id == guest_id)
    else:
        return {"count": 0, "crops": []}
    crops = q.order_by(desc(CropRecord.created_at)).all()
    return {"count": len(crops), "crops": [_serialize_crop(c) for c in crops]}


@router.get("/api/crops/{crop_id}")
def get_crop_record(
    crop_id: int,
    x_guest_id: Optional[str] = Header(default=None),
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    crop = db.query(CropRecord).filter(CropRecord.id == crop_id).first()
    if not crop:
        raise HTTPException(status_code=404, detail="Crop record not found.")
    if not _crop_owner_ok(crop, user, _clean_guest_id(x_guest_id)):
        raise HTTPException(status_code=403, detail="Not authorized to access this crop record.")
    return _serialize_crop(crop)


@router.post("/api/crops/{crop_id}/logs", status_code=status.HTTP_201_CREATED)
async def add_crop_progress_log(
    crop_id: int,
    growth_stage: str = Form("vegetative"),
    notes: Optional[str] = Form(None),
    file: Optional[UploadFile] = File(None),
    x_guest_id: Optional[str] = Header(default=None),
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    crop = db.query(CropRecord).filter(CropRecord.id == crop_id).first()
    if not crop:
        raise HTTPException(status_code=404, detail="Crop record not found.")
    guest_id = _clean_guest_id(x_guest_id)
    if not _crop_owner_ok(crop, user, guest_id):
        raise HTTPException(status_code=403, detail="Not authorized to update this crop record.")

    saved_filename = None
    health_status = "monitoring"
    confidence = None
    if file and file.filename:
        raw = await file.read()
        try:
            img, _fmt = validate_and_open_image(raw, file.filename)
            saved_filename = save_optimized_image(img)
            pred = predict_leaf_image(img)
            health_status = pred["status"]
            confidence = pred["confidence"]
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc))

    lg = CropProgressLog(
        crop_id=crop.id,
        image_filename=saved_filename,
        growth_stage=growth_stage.strip()[:60],
        health_status=health_status,
        notes=(notes or "").strip() or None,
        confidence=confidence,
    )
    db.add(lg)
    db.commit()
    db.refresh(crop)
    return _serialize_crop(crop)


@router.delete("/api/crops/{crop_id}")
def delete_crop_record(
    crop_id: int,
    x_guest_id: Optional[str] = Header(default=None),
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    crop = db.query(CropRecord).filter(CropRecord.id == crop_id).first()
    if not crop:
        raise HTTPException(status_code=404, detail="Crop record not found.")
    if not _crop_owner_ok(crop, user, _clean_guest_id(x_guest_id)):
        raise HTTPException(status_code=403, detail="Not authorized to delete this crop record.")
    for lg in crop.logs:
        if lg.image_filename:
            p = UPLOAD_DIR / lg.image_filename
            if p.is_file():
                try:
                    p.unlink()
                except OSError:
                    pass
    db.delete(crop)
    db.commit()
    return {"deleted": True, "id": crop_id}


# ============================================================
# 4. SOIL HEALTH MODULE
# ============================================================

@router.post("/api/soil/analyze", status_code=status.HTTP_201_CREATED)
def analyze_soil(
    payload: SoilAnalyzeRequest,
    x_guest_id: Optional[str] = Header(default=None),
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    use_lang = normalize_lang(payload.language)
    _touch_user_activity(user, db)
    analysis = analyze_soil_measurements(
        soil_type=payload.soil_type.strip(),
        ph=payload.ph,
        nitrogen=payload.nitrogen,
        phosphorus=payload.phosphorus,
        potassium=payload.potassium,
        organic_carbon=payload.organic_carbon,
        lang=use_lang,
    )
    guest_id = None if user else _clean_guest_id(x_guest_id)
    rec = SoilReport(
        user_id=user.id if user else None,
        guest_id=guest_id,
        soil_type=payload.soil_type.strip(),
        ph=payload.ph,
        nitrogen=payload.nitrogen,
        phosphorus=payload.phosphorus,
        potassium=payload.potassium,
        organic_carbon=payload.organic_carbon,
        location=(payload.location or "").strip() or None,
        health_score=analysis["health_score"],
        analysis_json=json.dumps(analysis, ensure_ascii=False),
    )
    db.add(rec)
    db.commit()
    db.refresh(rec)
    return {
        "id": rec.id,
        "soil_type": rec.soil_type,
        "ph": rec.ph,
        "nitrogen": rec.nitrogen,
        "phosphorus": rec.phosphorus,
        "potassium": rec.potassium,
        "organic_carbon": rec.organic_carbon,
        "location": rec.location,
        "health_score": rec.health_score,
        "analysis": analysis,
        "created_at": rec.created_at.isoformat() if rec.created_at else None,
    }


@router.get("/api/soil/reports")
def list_soil_reports(
    x_guest_id: Optional[str] = Header(default=None),
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    guest_id = _clean_guest_id(x_guest_id)
    q = db.query(SoilReport)
    if user:
        q = q.filter(SoilReport.user_id == user.id)
    elif guest_id:
        q = q.filter(SoilReport.user_id.is_(None), SoilReport.guest_id == guest_id)
    else:
        return {"count": 0, "reports": []}
    rows = q.order_by(desc(SoilReport.created_at)).limit(30).all()
    return {
        "count": len(rows),
        "reports": [
            {
                "id": r.id,
                "soil_type": r.soil_type,
                "ph": r.ph,
                "nitrogen": r.nitrogen,
                "phosphorus": r.phosphorus,
                "potassium": r.potassium,
                "organic_carbon": r.organic_carbon,
                "location": r.location,
                "health_score": r.health_score,
                "analysis": json.loads(r.analysis_json or "{}"),
                "created_at": r.created_at.isoformat() if r.created_at else None,
            }
            for r in rows
        ],
    }


@router.delete("/api/soil/reports/{report_id}")
def delete_soil_report(
    report_id: int,
    x_guest_id: Optional[str] = Header(default=None),
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    rec = db.query(SoilReport).filter(SoilReport.id == report_id).first()
    if not rec:
        raise HTTPException(status_code=404, detail="Soil report not found.")
    guest_id = _clean_guest_id(x_guest_id)
    if rec.user_id is not None and (not user or (user.id != rec.user_id and user.role != "admin")):
        raise HTTPException(status_code=403, detail="Not authorized.")
    if rec.user_id is None and rec.guest_id and rec.guest_id != guest_id and (not user or user.role != "admin"):
        raise HTTPException(status_code=403, detail="Not authorized.")
    db.delete(rec)
    db.commit()
    return {"deleted": True, "id": report_id}


# ============================================================
# 5. GOVERNMENT AGRICULTURAL SCHEMES
# ============================================================

@router.get("/api/schemes")
def list_govt_schemes(lang: str = Query("hi")):
    use_lang = normalize_lang(lang)
    schemes = get_localized_schemes(use_lang)
    return {"language": use_lang, "count": len(schemes), "schemes": schemes}


# ============================================================
# 6. SMART NOTIFICATION SYSTEM
# ============================================================

def _get_or_create_prefs(db: Session, user: Optional[User], guest_id: Optional[str]) -> NotificationPreference:
    if user:
        pref = db.query(NotificationPreference).filter(NotificationPreference.user_id == user.id).first()
        if not pref:
            pref = NotificationPreference(user_id=user.id)
            db.add(pref)
            db.commit()
            db.refresh(pref)
        return pref
    if guest_id:
        pref = db.query(NotificationPreference).filter(NotificationPreference.guest_id == guest_id).first()
        if not pref:
            pref = NotificationPreference(guest_id=guest_id)
            db.add(pref)
            db.commit()
            db.refresh(pref)
        return pref
    return NotificationPreference()


def _create_notif_once(
    db: Session,
    user: Optional[User],
    guest_id: Optional[str],
    notif_type: str,
    title: str,
    message: str,
    link_path: str,
    dedup_key: str,
):
    q = db.query(Notification).filter(Notification.dedup_key == dedup_key)
    if user:
        q = q.filter(Notification.user_id == user.id)
    elif guest_id:
        q = q.filter(Notification.user_id.is_(None), Notification.guest_id == guest_id)
    if q.first():
        return
    db.add(Notification(
        user_id=user.id if user else None,
        guest_id=None if user else guest_id,
        notif_type=notif_type,
        title=title[:180],
        message=message,
        link_path=link_path,
        dedup_key=dedup_key[:160],
    ))
    db.commit()


@router.get("/api/notifications/preferences")
def get_notif_preferences(
    x_guest_id: Optional[str] = Header(default=None),
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    pref = _get_or_create_prefs(db, user, _clean_guest_id(x_guest_id))
    return {
        "weather_alerts": pref.weather_alerts,
        "crop_reminders": pref.crop_reminders,
        "followup_scans": pref.followup_scans,
        "disease_precautions": pref.disease_precautions,
        "seasonal_reminders": pref.seasonal_reminders,
    }


@router.put("/api/notifications/preferences")
def update_notif_preferences(
    payload: NotifPrefRequest,
    x_guest_id: Optional[str] = Header(default=None),
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    guest_id = _clean_guest_id(x_guest_id)
    if not user and not guest_id:
        raise HTTPException(status_code=400, detail="Missing session identifier.")
    pref = _get_or_create_prefs(db, user, guest_id)
    pref.weather_alerts = payload.weather_alerts
    pref.crop_reminders = payload.crop_reminders
    pref.followup_scans = payload.followup_scans
    pref.disease_precautions = payload.disease_precautions
    pref.seasonal_reminders = payload.seasonal_reminders
    pref.updated_at = datetime.now(timezone.utc)
    db.commit()
    return payload.model_dump()


@router.post("/api/notifications/sync")
def sync_notifications(
    lang: str = Query("hi"),
    x_guest_id: Optional[str] = Header(default=None),
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    """Generate real, preference-respecting reminders from seasonal calendar, saved crops, scans & live weather."""
    use_lang = normalize_lang(lang)
    use_hi = use_lang != "en"
    guest_id = _clean_guest_id(x_guest_id)
    if not user and not guest_id:
        return {"synced": 0}
    pref = _get_or_create_prefs(db, user, guest_id)

    # 1. Seasonal reminder
    if pref.seasonal_reminders:
        rem = get_current_season_reminder(use_lang)
        _create_notif_once(db, user, guest_id, "season", rem["title"], rem["message"], "/advisory", rem["key"])

    # 2. Follow-up scan reminder from latest diseased scan
    if pref.followup_scans or pref.disease_precautions:
        sq = db.query(Scan).filter(Scan.status == "diseased")
        sq = sq.filter(Scan.user_id == user.id) if user else sq.filter(Scan.user_id.is_(None), Scan.guest_id == guest_id)
        latest_dis = sq.order_by(desc(Scan.created_at)).first()
        if latest_dis:
            dis_name = get_disease_name(latest_dis.prediction_key, use_lang)
            _create_notif_once(
                db, user, guest_id, "followup",
                "फॉलो-अप फसल स्कैन रिमाइंडर" if use_hi else "Follow-Up Crop Scan Reminder",
                (f"पिछले स्कैन में {dis_name} मिला था। 5–7 दिन बाद नई पत्तियों की दोबारा जांच करें।" if use_hi else f"Your last scan flagged {dis_name}. Re-scan new leaves after 5–7 days to monitor recovery."),
                f"/results/{latest_dis.id}",
                f"followup-scan-{latest_dis.id}",
            )

    # 3. Saved crop monitoring reminder
    if pref.crop_reminders:
        cq = db.query(CropRecord)
        cq = cq.filter(CropRecord.user_id == user.id) if user else cq.filter(CropRecord.user_id.is_(None), CropRecord.guest_id == guest_id)
        latest_crop = cq.order_by(desc(CropRecord.created_at)).first()
        if latest_crop:
            week_key = datetime.now(timezone.utc).strftime("%Y-W%W")
            _create_notif_once(
                db, user, guest_id, "monitoring",
                f"{latest_crop.crop_name} निगरानी रिमाइंडर" if use_hi else f"{latest_crop.crop_name} Monitoring Reminder",
                (f"अपनी फसल '{latest_crop.crop_name}' की साप्ताहिक फोटो अपलोड कर स्वास्थ्य प्रगति ट्रैक करें।" if use_hi else f"Upload a weekly photo for '{latest_crop.crop_name}' to track health progress."),
                "/monitoring",
                f"crop-mon-{latest_crop.id}-{week_key}",
            )

    # 4. Live weather alert if user has saved location
    if pref.weather_alerts and user and user.location:
        try:
            wf = fetch_5day_forecast(location=user.location, lang=use_lang)
            if wf.get("alerts"):
                top = wf["alerts"][0]
                if top["severity"] in {"high", "moderate"}:
                    day_key = datetime.now(timezone.utc).strftime("%Y-%m-%d")
                    _create_notif_once(db, user, guest_id, "weather", top["title"], top["advice"], "/advisory", f"wx-{top['type']}-{day_key}")
        except Exception:
            pass

    return {"synced": True}


@router.get("/api/notifications")
def list_notifications(
    x_guest_id: Optional[str] = Header(default=None),
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    guest_id = _clean_guest_id(x_guest_id)
    q = db.query(Notification)
    if user:
        q = q.filter(Notification.user_id == user.id)
    elif guest_id:
        q = q.filter(Notification.user_id.is_(None), Notification.guest_id == guest_id)
    else:
        return {"unread_count": 0, "notifications": []}
    rows = q.order_by(desc(Notification.created_at)).limit(30).all()
    unread = sum(1 for r in rows if not r.is_read)
    return {
        "unread_count": unread,
        "notifications": [
            {
                "id": r.id,
                "notif_type": r.notif_type,
                "title": r.title,
                "message": r.message,
                "link_path": r.link_path,
                "is_read": r.is_read,
                "created_at": r.created_at.isoformat() if r.created_at else None,
            }
            for r in rows
        ],
    }


@router.patch("/api/notifications/{notif_id}/read")
def mark_notification_read(
    notif_id: int,
    x_guest_id: Optional[str] = Header(default=None),
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    rec = db.query(Notification).filter(Notification.id == notif_id).first()
    if not rec:
        raise HTTPException(status_code=404, detail="Notification not found.")
    guest_id = _clean_guest_id(x_guest_id)
    if rec.user_id is not None and (not user or rec.user_id != user.id):
        raise HTTPException(status_code=403, detail="Not authorized.")
    if rec.user_id is None and rec.guest_id and rec.guest_id != guest_id:
        raise HTTPException(status_code=403, detail="Not authorized.")
    rec.is_read = True
    db.commit()
    return {"id": rec.id, "is_read": True}


# ============================================================
# 7. FARMER COMMUNITY SECTION (WITH ANTI-SPAM & MODERATION)
# ============================================================

@router.get("/api/community/posts")
def list_community_posts(
    crop_tag: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    x_guest_id: Optional[str] = Header(default=None),
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    from .models import CommunitySave
    akey = _actor_key(user, _clean_guest_id(x_guest_id))
    saved_ids = {s.post_id for s in db.query(CommunitySave).filter(CommunitySave.actor_key == akey).all()}

    q = db.query(CommunityPost).filter(CommunityPost.status == "active")
    if crop_tag and crop_tag.strip():
        q = q.filter(CommunityPost.crop_tag == crop_tag.strip().lower())
    if category and category.strip():
        q = q.filter(CommunityPost.category == category.strip().lower())
    posts = q.order_by(desc(CommunityPost.created_at)).limit(50).all()
    needle = (search or "").strip().lower()
    items = []
    for p in posts:
        if needle and needle not in p.title.lower() and needle not in p.body.lower() and needle not in (p.crop_tag or "").lower() and needle not in (p.category or "").lower():
            continue
        replies = [
            {
                "id": r.id,
                "parent_reply_id": r.parent_reply_id,
                "author_name": r.author_name,
                "body": r.body,
                "likes_count": r.likes_count,
                "created_at": r.created_at.isoformat() if r.created_at else None,
            }
            for r in sorted(p.replies, key=lambda x: x.created_at or datetime.min.replace(tzinfo=timezone.utc))
            if not r.is_flagged
        ]
        items.append({
            "id": p.id,
            "author_name": p.author_name,
            "title": p.title,
            "body": p.body,
            "category": p.category or "diseases",
            "crop_tag": p.crop_tag,
            "image_url": f"/uploads/{p.image_filename}" if p.image_filename else None,
            "likes_count": p.likes_count,
            "is_saved": p.id in saved_ids,
            "report_count": p.report_count,
            "reply_count": len(replies),
            "replies": replies,
            "created_at": p.created_at.isoformat() if p.created_at else None,
        })
    return {"count": len(items), "posts": items}


@router.post("/api/community/posts", status_code=status.HTTP_201_CREATED)
async def create_community_post(
    title: str = Form(...),
    body: str = Form(...),
    category: str = Form("diseases"),
    crop_tag: Optional[str] = Form(None),
    author_name: Optional[str] = Form(None),
    file: Optional[UploadFile] = File(None),
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    title_c = title.strip()
    body_c = body.strip()
    if len(title_c) < 4 or len(body_c) < 8:
        raise HTTPException(status_code=400, detail="Please enter a descriptive title and question.")
    if _is_spam(title_c + " " + body_c):
        raise HTTPException(status_code=400, detail="Post blocked by spam protection filter.")

    allowed_cats = {"diseases", "fertilizers", "irrigation", "soil", "organic", "schemes", "modern"}
    clean_cat = category.strip().lower()
    if clean_cat not in allowed_cats:
        clean_cat = "diseases"

    saved_filename = None
    if file and file.filename:
        raw = await file.read()
        try:
            img, _fmt = validate_and_open_image(raw, file.filename)
            saved_filename = save_optimized_image(img)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc))

    display_name = user.name if user else ((author_name or "").strip() or "Kisan Member")
    post = CommunityPost(
        user_id=user.id if user else None,
        author_name=display_name[:120],
        title=title_c[:200],
        body=body_c[:3000],
        category=clean_cat,
        crop_tag=(crop_tag or "").strip().lower()[:60] or None,
        image_filename=saved_filename,
        status="active",
    )
    db.add(post)
    db.commit()
    db.refresh(post)
    return {"id": post.id, "status": post.status, "title": post.title, "category": post.category}


@router.post("/api/community/posts/{post_id}/replies", status_code=status.HTTP_201_CREATED)
def add_community_reply(
    post_id: int,
    payload: ReplyCreateRequest,
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    post = db.query(CommunityPost).filter(CommunityPost.id == post_id, CommunityPost.status == "active").first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found.")
    if _is_spam(payload.body):
        raise HTTPException(status_code=400, detail="Reply blocked by spam protection filter.")
    display_name = user.name if user else ((payload.author_name or "").strip() or "Kisan Member")
    reply = CommunityReply(
        post_id=post.id,
        user_id=user.id if user else None,
        author_name=display_name[:120],
        body=payload.body.strip()[:2000],
    )
    db.add(reply)
    db.commit()
    db.refresh(reply)
    return {"id": reply.id, "author_name": reply.author_name, "body": reply.body}


@router.post("/api/community/posts/{post_id}/like")
def like_community_post(
    post_id: int,
    x_guest_id: Optional[str] = Header(default=None),
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    post = db.query(CommunityPost).filter(CommunityPost.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found.")
    akey = _actor_key(user, _clean_guest_id(x_guest_id))
    exists = db.query(CommunityLike).filter(CommunityLike.actor_key == akey, CommunityLike.post_id == post_id).first()
    if exists:
        return {"likes_count": post.likes_count, "already_liked": True}
    db.add(CommunityLike(actor_key=akey, post_id=post_id))
    post.likes_count += 1
    db.commit()
    return {"likes_count": post.likes_count, "already_liked": False}


@router.post("/api/community/replies/{reply_id}/like")
def like_community_reply(
    reply_id: int,
    x_guest_id: Optional[str] = Header(default=None),
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    reply = db.query(CommunityReply).filter(CommunityReply.id == reply_id).first()
    if not reply:
        raise HTTPException(status_code=404, detail="Reply not found.")
    akey = _actor_key(user, _clean_guest_id(x_guest_id))
    exists = db.query(CommunityLike).filter(CommunityLike.actor_key == akey, CommunityLike.reply_id == reply_id).first()
    if exists:
        return {"likes_count": reply.likes_count, "already_liked": True}
    db.add(CommunityLike(actor_key=akey, reply_id=reply_id))
    reply.likes_count += 1
    db.commit()
    return {"likes_count": reply.likes_count, "already_liked": False}


@router.post("/api/community/posts/{post_id}/report")
def report_community_post(post_id: int, db: Session = Depends(get_db)):
    post = db.query(CommunityPost).filter(CommunityPost.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found.")
    post.report_count += 1
    if post.report_count >= 2:
        post.status = "flagged"
    db.commit()
    return {"id": post.id, "report_count": post.report_count, "status": post.status}


# ============================================================
# 8. PROFESSIONAL ADMIN ANALYTICS + CSV EXPORT + MODERATION
# ============================================================

@router.get("/api/admin/analytics")
def admin_analytics(
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    lang: str = Query("en"),
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    use_lang = normalize_lang(lang)
    scans_q = db.query(Scan)
    if start_date:
        try:
            sd = datetime.fromisoformat(start_date).replace(tzinfo=timezone.utc)
            scans_q = scans_q.filter(Scan.created_at >= sd)
        except ValueError:
            pass
    if end_date:
        try:
            ed = datetime.fromisoformat(end_date).replace(tzinfo=timezone.utc) + timedelta(days=1)
            scans_q = scans_q.filter(Scan.created_at < ed)
        except ValueError:
            pass

    scans = scans_q.order_by(desc(Scan.created_at)).all()
    users = db.query(User).all()
    day_ago = datetime.now(timezone.utc) - timedelta(hours=24)
    dau = sum(1 for u in users if u.last_active_at and (u.last_active_at.replace(tzinfo=timezone.utc) if u.last_active_at.tzinfo is None else u.last_active_at) >= day_ago)

    disease_counts = Counter(s.prediction_key for s in scans if s.status == "diseased" and s.prediction_key)
    crop_counts = Counter(s.crop_key for s in scans if s.crop_key)
    logs = db.query(SystemLog).order_by(desc(SystemLog.created_at)).limit(25).all()
    flagged_posts = db.query(CommunityPost).filter(CommunityPost.status.in_(["flagged", "active"])).order_by(desc(CommunityPost.report_count), desc(CommunityPost.created_at)).limit(30).all()

    return {
        "filters": {"start_date": start_date, "end_date": end_date},
        "kpis": {
            "registered_farmers": sum(1 for u in users if u.role != "admin"),
            "daily_active_users": dau,
            "crop_scans": len(scans),
            "soil_reports": db.query(SoilReport).count(),
            "tracked_crops": db.query(CropRecord).count(),
            "community_posts": db.query(CommunityPost).filter(CommunityPost.status == "active").count(),
            "flagged_posts": db.query(CommunityPost).filter(CommunityPost.status == "flagged").count(),
            "system_errors": db.query(SystemLog).filter(SystemLog.level == "ERROR").count(),
        },
        "disease_distribution": [
            {"key": k, "name": get_disease_name(k, use_lang), "count": c}
            for k, c in disease_counts.most_common(10)
        ],
        "top_crops": [
            {"key": k, "name": get_crop_name(k, use_lang), "count": c}
            for k, c in crop_counts.most_common(6)
        ],
        "system_logs": [
            {"id": l.id, "level": l.level, "path": l.path, "message": l.message, "created_at": l.created_at.isoformat() if l.created_at else None}
            for l in logs
        ],
        "moderation_queue": [
            {"id": p.id, "title": p.title, "author_name": p.author_name, "report_count": p.report_count, "status": p.status, "created_at": p.created_at.isoformat() if p.created_at else None}
            for p in flagged_posts
        ],
        "health": {
            "api_status": "online",
            "database": get_db_dialect(),
            "model": get_model_status(),
            "google_signin_configured": bool(GOOGLE_CLIENT_ID),
            "gemini_assistant_configured": bool(GEMINI_API_KEY),
        },
    }


@router.get("/api/admin/analytics/export")
def export_admin_csv(
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    q = db.query(Scan)
    if start_date:
        try:
            q = q.filter(Scan.created_at >= datetime.fromisoformat(start_date).replace(tzinfo=timezone.utc))
        except ValueError:
            pass
    if end_date:
        try:
            q = q.filter(Scan.created_at < datetime.fromisoformat(end_date).replace(tzinfo=timezone.utc) + timedelta(days=1))
        except ValueError:
            pass
    scans = q.order_by(desc(Scan.created_at)).all()
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["scan_id", "user_id", "crop", "prediction_key", "status", "confidence", "severity_level", "severity_pct", "location", "risk_level", "language", "created_at"])
    for s in scans:
        writer.writerow([
            s.id, s.user_id or "guest", s.crop_key or "", s.prediction_key or "",
            s.status, round(float(s.confidence), 4), s.severity_level or "", s.severity_estimate or "",
            s.location_name or "", s.risk_level or "", s.report_language, s.created_at.isoformat() if s.created_at else "",
        ])
    return Response(
        content=buf.getvalue().encode("utf-8"),
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="krishi-doctor-analytics.csv"'},
    )


@router.patch("/api/admin/community/posts/{post_id}/moderate")
def moderate_community_post(
    post_id: int,
    payload: ModeratePostRequest,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    post = db.query(CommunityPost).filter(CommunityPost.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found.")
    post.status = payload.status
    if payload.status == "active":
        post.report_count = 0
    db.commit()
    return {"id": post.id, "status": post.status}


# ============================================================
# 9. ANDROID FCM DEVICE TOKEN REGISTRATION (PHASE 4)
# ============================================================

class DeviceTokenRequest(BaseModel):
    token: str = Field(..., min_length=10, max_length=512)
    platform: str = Field("android", max_length=24)
    language: str = "hi"


@router.post("/api/devices/register", status_code=status.HTTP_201_CREATED)
def register_device_token(
    payload: DeviceTokenRequest,
    x_guest_id: Optional[str] = Header(default=None),
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    guest_id = None if user else _clean_guest_id(x_guest_id)
    cleaned_tok = payload.token.strip()
    existing = db.query(DeviceToken).filter(DeviceToken.token == cleaned_tok).first()
    if existing:
        existing.user_id = user.id if user else existing.user_id
        existing.guest_id = guest_id if not user else None
        existing.platform = payload.platform.strip()[:24]
        existing.language = normalize_lang(payload.language)
        existing.updated_at = datetime.now(timezone.utc)
        db.commit()
        return {"registered": True, "updated": True}

    rec = DeviceToken(
        user_id=user.id if user else None,
        guest_id=guest_id,
        token=cleaned_tok,
        platform=payload.platform.strip()[:24],
        language=normalize_lang(payload.language),
    )
    db.add(rec)
    db.commit()
    return {"registered": True, "updated": False}


@router.delete("/api/devices/unregister")
def unregister_device_token(
    token: str = Query(..., min_length=10),
    db: Session = Depends(get_db),
):
    rec = db.query(DeviceToken).filter(DeviceToken.token == token.strip()).first()
    if rec:
        db.delete(rec)
        db.commit()
    return {"unregistered": True}


@router.post("/api/admin/users/{user_id}/revoke-sessions")
def admin_revoke_user_sessions(
    user_id: int,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    target = db.query(User).filter(User.id == user_id).first()
    if not target:
        raise HTTPException(status_code=404, detail="User not found.")
    target.token_version = int(target.token_version or 1) + 1
    db.commit()
    return {"revoked": True, "user_id": user_id, "token_version": target.token_version}
