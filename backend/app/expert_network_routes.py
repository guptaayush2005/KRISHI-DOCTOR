"""Live Agricultural Expert Network + Real-Time WebSocket Chat + Government Krishi Sahayata Kendra."""

import json
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Optional

import jwt
from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile, WebSocket, WebSocketDisconnect, status
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import desc, or_
from sqlalchemy.orm import Session

from .auth import create_access_token, get_current_user, get_optional_user, hash_password, require_admin, require_expert, verify_password
from .config import JWT_ALGORITHM, JWT_SECRET_KEY, MAX_UPLOAD_BYTES, PRIVATE_UPLOAD_DIR, UPLOAD_DIR, normalize_lang
from .database import SessionLocal, get_db
from .govt_seed import LAST_VERIFIED_DATE, ensure_govt_seed
from .ml_service import save_optimized_image, validate_and_open_image
from .models import (
    ChatReport,
    ConsultationMessage,
    ConsultationReview,
    ExpertConsultation,
    ExpertProfile,
    GovtHelpline,
    GovtService,
    Notification,
    SavedExpert,
    User,
    VerificationLog,
)
from .schemas import AuthResponse, LoginRequest, UserResponse
from .ws_manager import ws_manager

router = APIRouter()

HEARTBEAT_TIMEOUT_SECONDS = 90
ALLOWED_DOC_EXTS = {".pdf", ".jpg", ".jpeg", ".png", ".webp"}
ALLOWED_AUDIO_EXTS = {".webm", ".ogg", ".mp3", ".wav", ".m4a"}


def _utcnow():
    return datetime.now(timezone.utc)


def _is_expert_actually_online(ep: ExpertProfile) -> str:
    """Prevent stale disconnected experts from appearing online."""
    if not ep.is_verified or ep.verification_status != "approved":
        return "offline"
    if ep.availability_status == "offline":
        return "offline"
    if not ep.last_heartbeat_at:
        return "offline"
    hb = ep.last_heartbeat_at.replace(tzinfo=timezone.utc) if ep.last_heartbeat_at.tzinfo is None else ep.last_heartbeat_at
    if (_utcnow() - hb) > timedelta(seconds=HEARTBEAT_TIMEOUT_SECONDS):
        return "offline"
    return ep.availability_status


def _save_validated_file(raw: bytes, filename: str, kind: str) -> tuple[str, str]:
    if len(raw) == 0:
        raise ValueError("Uploaded file is empty.")
    if len(raw) > MAX_UPLOAD_BYTES:
        raise ValueError(f"File exceeds {MAX_UPLOAD_BYTES // (1024 * 1024)} MB limit.")
    ext = Path(filename or "").suffix.lower()
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    if kind == "image":
        img, _fmt = validate_and_open_image(raw, filename or "img.jpg")
        return save_optimized_image(img), Path(filename or "image.jpg").name
    if kind == "pdf":
        if ext != ".pdf" or not raw.startswith(b"%PDF-"):
            raise ValueError("Only valid PDF documents are allowed.")
        fname = f"{uuid.uuid4().hex}.pdf"
        PRIVATE_UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        (PRIVATE_UPLOAD_DIR / fname).write_bytes(raw)
        return fname, Path(filename or "document.pdf").name
    if kind == "voice":
        if ext not in ALLOWED_AUDIO_EXTS:
            raise ValueError("Unsupported voice audio format.")
        fname = f"{uuid.uuid4().hex}{ext}"
        (UPLOAD_DIR / fname).write_bytes(raw)
        return fname, Path(filename or f"voice{ext}").name
    if kind == "cert":
        if ext not in ALLOWED_DOC_EXTS:
            raise ValueError("Certificate must be PDF, JPG, PNG, or WEBP.")
        PRIVATE_UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        if ext == ".pdf":
            if not raw.startswith(b"%PDF-"):
                raise ValueError("Invalid PDF certificate file.")
            fname = f"{uuid.uuid4().hex}.pdf"
            (PRIVATE_UPLOAD_DIR / fname).write_bytes(raw)
            return fname, Path(filename or "certificate.pdf").name
        img, _fmt = validate_and_open_image(raw, filename or "cert.jpg")
        import io
        from PIL import Image
        buf = io.BytesIO()
        copy_img = img.copy()
        if max(copy_img.size) > 1280:
            copy_img.thumbnail((1280, 1280), Image.Resampling.LANCZOS)
        copy_img.save(buf, format="JPEG", quality=86, optimize=True)
        fname = f"{uuid.uuid4().hex}.jpg"
        (PRIVATE_UPLOAD_DIR / fname).write_bytes(buf.getvalue())
        return fname, Path(filename or "certificate.jpg").name
    raise ValueError("Unsupported upload type.")


def _serialize_expert(ep: ExpertProfile, saved_ids: set[int] | None = None, include_private: bool = False) -> dict[str, Any]:
    return {
        "id": ep.id,
        "user_id": ep.user_id,
        "name": ep.name,
        "phone": ep.phone if include_private else None,
        "qualification": ep.qualification,
        "specialization": ep.specialization,
        "experience_years": ep.experience_years,
        "organization": ep.organization,
        "registration_no": ep.registration_no if include_private else None,
        "languages": ep.languages,
        "state": ep.state,
        "district": ep.district,
        "consultation_fee_inr": int(ep.consultation_fee_inr or 0),
        "bio": ep.bio,
        "photo_url": f"/uploads/{ep.photo_filename}" if ep.photo_filename else None,
        "certificate_url": f"/api/files/private/{ep.certificate_filename}" if (include_private and ep.certificate_filename) else None,
        "is_verified": ep.is_verified,
        "verification_status": ep.verification_status,
        "availability_status": _is_expert_actually_online(ep),
        "raw_availability": ep.availability_status,
        "last_heartbeat_at": ep.last_heartbeat_at.isoformat() if ep.last_heartbeat_at else None,
        "admin_notes": ep.admin_notes,
        "is_saved": ep.id in saved_ids if saved_ids is not None else False,
        "created_at": ep.created_at.isoformat() if ep.created_at else None,
    }


def _serialize_consultation(c: ExpertConsultation, db: Session, viewer_uid: int | None = None) -> dict[str, Any]:
    farmer = db.query(User).filter(User.id == c.user_id).first() if c.user_id else None
    ep = db.query(ExpertProfile).filter(ExpertProfile.id == c.expert_id).first() if c.expert_id else None
    unread = 0
    if viewer_uid:
        unread = (
            db.query(ConsultationMessage)
            .filter(
                ConsultationMessage.consultation_id == c.id,
                ConsultationMessage.sender_user_id != viewer_uid,
                ConsultationMessage.seen_at.is_(None),
            )
            .count()
        )
    last_msg = (
        db.query(ConsultationMessage)
        .filter(ConsultationMessage.consultation_id == c.id)
        .order_by(desc(ConsultationMessage.created_at))
        .first()
    )
    return {
        "id": c.id,
        "farmer_user_id": c.user_id,
        "farmer_name": farmer.name if farmer else "Guest Farmer",
        "expert_id": c.expert_id,
        "expert_name": ep.name if ep else None,
        "expert_user_id": ep.user_id if ep else None,
        "expert_availability": _is_expert_actually_online(ep) if ep else "offline",
        "crop_name": c.crop_name,
        "question": c.question,
        "image_url": f"/uploads/{c.image_filename}" if c.image_filename else None,
        "status": c.status,
        "consultation_fee_inr": int(c.consultation_fee_inr or 0),
        "platform_fee_inr": int(c.platform_fee_inr or 0),
        "total_payable_inr": int(c.total_payable_inr or 0),
        "currency": c.currency or "INR",
        "payment_status": c.payment_status or "not_required",
        "razorpay_order_id": c.razorpay_order_id,
        "razorpay_payment_id": c.razorpay_payment_id,
        "expert_response": c.expert_response,
        "farmer_rating": c.farmer_rating,
        "farmer_feedback": c.farmer_feedback,
        "unread_count": unread,
        "last_message": (last_msg.content or f"[{last_msg.msg_type}]") if last_msg else c.question,
        "last_message_at": last_msg.created_at.isoformat() if last_msg and last_msg.created_at else (c.created_at.isoformat() if c.created_at else None),
        "created_at": c.created_at.isoformat() if c.created_at else None,
        "closed_at": c.closed_at.isoformat() if c.closed_at else None,
    }


def _serialize_message(m: ConsultationMessage) -> dict[str, Any]:
    att_url = None
    if m.attachment_filename:
        if m.msg_type == "pdf":
            att_url = f"/api/files/private/{m.attachment_filename}"
        else:
            att_url = f"/uploads/{m.attachment_filename}"
    return {
        "id": m.id,
        "consultation_id": m.consultation_id,
        "sender_user_id": m.sender_user_id,
        "sender_role": m.sender_role,
        "msg_type": m.msg_type,
        "content": m.content,
        "attachment_url": att_url,
        "attachment_name": m.attachment_name,
        "delivered": m.delivered_at is not None,
        "seen": m.seen_at is not None,
        "delivered_at": m.delivered_at.isoformat() if m.delivered_at else None,
        "seen_at": m.seen_at.isoformat() if m.seen_at else None,
        "created_at": m.created_at.isoformat() if m.created_at else None,
    }


def _can_access_consultation(c: ExpertConsultation, user: User, db: Session) -> bool:
    if user.role == "admin":
        return True
    if c.user_id and c.user_id == user.id:
        return True
    if user.role == "expert":
        ep = db.query(ExpertProfile).filter(ExpertProfile.user_id == user.id).first()
        if ep and ep.is_verified:
            if c.expert_id == ep.id:
                return True
            if c.expert_id is None and c.status in {"requested", "waiting"}:
                return True
    return False


def _decode_ws_user(token: str, db: Session) -> User | None:
    try:
        payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
        uid = int(payload.get("sub", "0"))
        user = db.query(User).filter(User.id == uid).first()
        if not user or not user.is_active:
            return None
        tv = payload.get("tv")
        if tv is not None and int(tv) != int(user.token_version or 1):
            return None
        return user
    except Exception:
        return None


# ============================================================
# 1. EXPERT REGISTRATION, DEDICATED LOGIN & AVAILABILITY
# ============================================================

@router.post("/api/experts/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
async def register_expert(
    name: str = Form(...),
    email: EmailStr = Form(...),
    phone: str = Form(...),
    password: str = Form(...),
    qualification: str = Form(...),
    specialization: str = Form(...),
    experience_years: int = Form(0),
    organization: Optional[str] = Form(None),
    registration_no: Optional[str] = Form(None),
    state: Optional[str] = Form(None),
    district: Optional[str] = Form(None),
    consultation_fee_inr: int = Form(0),
    languages: str = Form("hi,en"),
    bio: Optional[str] = Form(None),
    certificate: Optional[UploadFile] = File(None),
    photo: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
):
    if len(password) < 8:
        raise HTTPException(status_code=400, detail="Password must be at least 8 characters.")
    clean_email = str(email).strip().lower()
    if db.query(User).filter(User.email == clean_email).first():
        raise HTTPException(status_code=409, detail="An account with this email already exists.")

    cert_fname = None
    if certificate and certificate.filename:
        try:
            cert_fname, _ = _save_validated_file(await certificate.read(), certificate.filename, "cert")
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=f"Certificate error: {exc}")

    photo_fname = None
    if photo and photo.filename:
        try:
            photo_fname, _ = _save_validated_file(await photo.read(), photo.filename, "image")
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=f"Photo error: {exc}")

    user = User(
        name=name.strip(),
        email=clean_email,
        password_hash=hash_password(password),
        auth_provider="local",
        role="expert",
        is_active=True,
        preferred_language="hi",
        phone=phone.strip()[:32],
        location=(district or "").strip() or None,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    ep = ExpertProfile(
        user_id=user.id,
        name=name.strip(),
        phone=phone.strip()[:32],
        qualification=qualification.strip(),
        specialization=specialization.strip(),
        experience_years=max(0, min(70, int(experience_years))),
        organization=(organization or "").strip() or None,
        registration_no=(registration_no or "").strip() or None,
        certificate_filename=cert_fname,
        photo_filename=photo_fname,
        languages=languages.strip(),
        state=(state or "").strip()[:80] or None,
        district=(district or "").strip() or None,
        consultation_fee_inr=max(0, min(50000, int(consultation_fee_inr or 0))),
        bio=(bio or "").strip() or None,
        is_verified=False,
        verification_status="pending",
        availability_status="offline",
    )
    db.add(ep)
    db.commit()

    tok = create_access_token(user.id, user.email, user.token_version or 1)
    return AuthResponse(access_token=tok, user=UserResponse.model_validate(user))


@router.post("/api/auth/expert-login", response_model=AuthResponse)
def expert_login(payload: LoginRequest, db: Session = Depends(get_db)):
    clean_email = payload.email.strip().lower()
    user = db.query(User).filter(User.email == clean_email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password.")
    if user.role not in {"expert", "admin"}:
        raise HTTPException(status_code=403, detail="This login portal is for verified/registered Agricultural Experts only.")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="This expert account has been suspended.")
    tok = create_access_token(user.id, user.email, user.token_version or 1)
    return AuthResponse(access_token=tok, user=UserResponse.model_validate(user))


@router.get("/api/experts/me")
def get_my_expert_profile(user: User = Depends(require_expert), db: Session = Depends(get_db)):
    ep = db.query(ExpertProfile).filter(ExpertProfile.user_id == user.id).first()
    if not ep:
        raise HTTPException(status_code=404, detail="Expert profile not found.")
    return _serialize_expert(ep, include_private=True)


class AvailabilityPayload(BaseModel):
    status: str = Field(..., pattern="^(online|offline|busy)$")


@router.post("/api/experts/availability")
async def set_expert_availability(
    payload: AvailabilityPayload,
    user: User = Depends(require_expert),
    db: Session = Depends(get_db),
):
    ep = db.query(ExpertProfile).filter(ExpertProfile.user_id == user.id).first()
    if not ep:
        raise HTTPException(status_code=404, detail="Expert profile not found.")
    if payload.status != "offline" and (not ep.is_verified or ep.verification_status != "approved"):
        raise HTTPException(status_code=403, detail="Only administrator-verified experts can go Online or Busy.")
    ep.availability_status = payload.status
    ep.last_heartbeat_at = _utcnow() if payload.status != "offline" else None
    db.commit()
    await ws_manager.broadcast_experts({"event": "expert_presence", "expert_id": ep.id, "status": _is_expert_actually_online(ep)})
    return _serialize_expert(ep, include_private=True)


@router.post("/api/experts/heartbeat")
def expert_heartbeat(user: User = Depends(require_expert), db: Session = Depends(get_db)):
    ep = db.query(ExpertProfile).filter(ExpertProfile.user_id == user.id).first()
    if not ep:
        raise HTTPException(status_code=404, detail="Expert profile not found.")
    ep.last_heartbeat_at = _utcnow()
    db.commit()
    return {"ok": True, "availability_status": _is_expert_actually_online(ep)}


@router.get("/api/experts/network")
def list_expert_network(
    specialization: Optional[str] = Query(None),
    availability: Optional[str] = Query(None),
    language: Optional[str] = Query(None),
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    saved_ids: set[int] = set()
    if user:
        saved_ids = {s.expert_id for s in db.query(SavedExpert).filter(SavedExpert.farmer_user_id == user.id).all()}

    rows = db.query(ExpertProfile).filter(
        ExpertProfile.is_verified.is_(True),
        ExpertProfile.verification_status == "approved",
    ).order_by(ExpertProfile.name).all()

    items = []
    for ep in rows:
        data = _serialize_expert(ep, saved_ids=saved_ids)
        if specialization and specialization.strip().lower() not in ep.specialization.lower():
            continue
        if language and language.strip().lower() not in (ep.languages or "").lower():
            continue
        if availability and availability.strip().lower() != data["availability_status"]:
            continue
        items.append(data)
    # Sort online first, then busy, then offline
    rank = {"online": 0, "busy": 1, "offline": 2}
    items.sort(key=lambda x: rank.get(x["availability_status"], 3))
    return {"count": len(items), "experts": items}


@router.post("/api/experts/{expert_id}/save")
def toggle_save_expert(expert_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    ep = db.query(ExpertProfile).filter(ExpertProfile.id == expert_id, ExpertProfile.is_verified.is_(True)).first()
    if not ep:
        raise HTTPException(status_code=404, detail="Verified expert not found.")
    existing = db.query(SavedExpert).filter(SavedExpert.farmer_user_id == user.id, SavedExpert.expert_id == expert_id).first()
    if existing:
        db.delete(existing)
        db.commit()
        return {"saved": False, "expert_id": expert_id}
    db.add(SavedExpert(farmer_user_id=user.id, expert_id=expert_id))
    db.commit()
    return {"saved": True, "expert_id": expert_id}


# ============================================================
# 2. LIVE CONSULTATION LIFECYCLE & PERSISTENT CHAT
# ============================================================

@router.post("/api/live-consultations", status_code=status.HTTP_201_CREATED)
async def create_live_consultation(
    crop_name: str = Form(...),
    question: str = Form(...),
    expert_id: Optional[int] = Form(None),
    file: Optional[UploadFile] = File(None),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    img_fname = None
    if file and file.filename:
        try:
            img_fname, _ = _save_validated_file(await file.read(), file.filename, "image")
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc))

    target_ep = None
    init_status = "waiting"
    if expert_id:
        target_ep = db.query(ExpertProfile).filter(ExpertProfile.id == expert_id, ExpertProfile.is_verified.is_(True)).first()
        if not target_ep:
            raise HTTPException(status_code=404, detail="Selected verified expert not found.")
        live_state = _is_expert_actually_online(target_ep)
        init_status = "requested" if live_state == "online" else "waiting"

    c = ExpertConsultation(
        user_id=user.id,
        expert_id=target_ep.id if target_ep else None,
        crop_name=crop_name.strip()[:120],
        question=question.strip()[:2500],
        image_filename=img_fname,
        status=init_status,
    )
    db.add(c)
    db.commit()
    db.refresh(c)

    # Seed opening farmer message inside persistent chat history
    first_msg = ConsultationMessage(
        consultation_id=c.id,
        sender_user_id=user.id,
        sender_role="farmer",
        msg_type="image" if img_fname else "text",
        content=c.question,
        attachment_filename=img_fname,
        attachment_name=f"{c.crop_name}-leaf.jpg" if img_fname else None,
    )
    db.add(first_msg)
    db.commit()

    ser = _serialize_consultation(c, db, viewer_uid=user.id)
    notif_payload = {
        "event": "incoming_consultation",
        "consultation": ser,
    }
    if target_ep and target_ep.user_id:
        db.add(Notification(
            user_id=target_ep.user_id,
            notif_type="expert",
            title=f"New Consultation Request: {c.crop_name}",
            message=c.question[:180],
            link_path="/expert/dashboard",
        ))
        db.commit()
        await ws_manager.notify_user(target_ep.user_id, notif_payload)
    else:
        await ws_manager.broadcast_experts(notif_payload)

    return ser


@router.get("/api/live-consultations")
def list_live_consultations(
    status_filter: Optional[str] = Query(None),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(ExpertConsultation)
    if user.role == "admin":
        pass
    elif user.role == "expert":
        ep = db.query(ExpertProfile).filter(ExpertProfile.user_id == user.id).first()
        if not ep:
            return {"count": 0, "consultations": []}
        q = q.filter(
            or_(
                ExpertConsultation.expert_id == ep.id,
                (ExpertConsultation.expert_id.is_(None) & ExpertConsultation.status.in_(["requested", "waiting"])),
            )
        )
    else:
        q = q.filter(ExpertConsultation.user_id == user.id)

    if status_filter and status_filter.strip():
        q = q.filter(ExpertConsultation.status == status_filter.strip().lower())

    rows = q.order_by(desc(ExpertConsultation.created_at)).limit(100).all()
    return {"count": len(rows), "consultations": [_serialize_consultation(r, db, viewer_uid=user.id) for r in rows]}


@router.get("/api/live-consultations/{cid}")
def get_live_consultation(cid: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    c = db.query(ExpertConsultation).filter(ExpertConsultation.id == cid).first()
    if not c:
        raise HTTPException(status_code=404, detail="Consultation not found.")
    if not _can_access_consultation(c, user, db):
        raise HTTPException(status_code=403, detail="Unauthorized access to this consultation.")
    return _serialize_consultation(c, db, viewer_uid=user.id)


@router.post("/api/live-consultations/{cid}/accept")
async def accept_consultation(cid: int, user: User = Depends(require_expert), db: Session = Depends(get_db)):
    ep = db.query(ExpertProfile).filter(ExpertProfile.user_id == user.id).first()
    if not ep or not ep.is_verified or ep.verification_status != "approved":
        raise HTTPException(status_code=403, detail="Only verified experts can accept consultations.")

    existing = db.query(ExpertConsultation).filter(ExpertConsultation.id == cid).first()
    if not existing:
        raise HTTPException(status_code=404, detail="Consultation not found.")
    # Enforce payment gate server-side — unpaid paid consultations CANNOT be accepted!
    if int(existing.total_payable_inr or 0) > 0 and existing.payment_status != "paid":
        raise HTTPException(status_code=402, detail="Payment is required before accepting this consultation.")

    # Atomic conditional UPDATE prevents race condition where two experts accept simultaneously
    updated = (
        db.query(ExpertConsultation)
        .filter(
            ExpertConsultation.id == cid,
            ExpertConsultation.status.in_(["requested", "waiting", "payment_successful"]),
            or_(ExpertConsultation.expert_id.is_(None), ExpertConsultation.expert_id == ep.id),
        )
        .update({"expert_id": ep.id, "status": "active"}, synchronize_session=False)
    )
    db.commit()
    if updated == 0:
        raise HTTPException(status_code=409, detail="This consultation has already been accepted, rejected, or cancelled.")

    c = db.query(ExpertConsultation).filter(ExpertConsultation.id == cid).first()
    if c.user_id:
        db.add(Notification(
            user_id=c.user_id,
            notif_type="expert",
            title=f"Expert {ep.name} Accepted Your Request",
            message=f"Live consultation for {c.crop_name} is now active.",
            link_path=f"/chat/{c.id}",
        ))
        db.commit()
    ser = _serialize_consultation(c, db, viewer_uid=user.id)
    await ws_manager.broadcast_chat(cid, {"event": "status_change", "status": "active", "consultation": ser})
    await ws_manager.notify_user(c.user_id, {"event": "consultation_accepted", "consultation": ser})
    return ser


@router.post("/api/live-consultations/{cid}/reject")
async def reject_consultation(cid: int, user: User = Depends(require_expert), db: Session = Depends(get_db)):
    ep = db.query(ExpertProfile).filter(ExpertProfile.user_id == user.id).first()
    c = db.query(ExpertConsultation).filter(ExpertConsultation.id == cid).first()
    if not c:
        raise HTTPException(status_code=404, detail="Consultation not found.")
    if not ep or (c.expert_id != ep.id and c.expert_id is not None):
        raise HTTPException(status_code=403, detail="Not authorized.")
    if c.status not in {"requested", "waiting"}:
        raise HTTPException(status_code=409, detail=f"Cannot reject consultation in status '{c.status}'.")
    c.status = "rejected"
    c.closed_at = _utcnow()
    db.commit()
    await ws_manager.notify_user(c.user_id, {"event": "status_change", "consultation_id": cid, "status": "rejected"})
    return {"id": cid, "status": c.status}


@router.post("/api/live-consultations/{cid}/cancel")
async def cancel_consultation(cid: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    c = db.query(ExpertConsultation).filter(ExpertConsultation.id == cid).first()
    if not c:
        raise HTTPException(status_code=404, detail="Consultation not found.")
    if c.user_id != user.id and user.role != "admin":
        raise HTTPException(status_code=403, detail="Only the farmer or admin can cancel this consultation.")
    if c.status in {"completed", "cancelled"}:
        raise HTTPException(status_code=409, detail="Consultation already closed.")
    c.status = "cancelled"
    c.closed_at = _utcnow()
    db.commit()
    await ws_manager.broadcast_chat(cid, {"event": "status_change", "status": "cancelled"})
    return {"id": cid, "status": c.status}


@router.post("/api/live-consultations/{cid}/complete")
async def complete_consultation(cid: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    c = db.query(ExpertConsultation).filter(ExpertConsultation.id == cid).first()
    if not c:
        raise HTTPException(status_code=404, detail="Consultation not found.")
    if not _can_access_consultation(c, user, db):
        raise HTTPException(status_code=403, detail="Not authorized.")
    c.status = "completed"
    c.closed_at = _utcnow()
    db.commit()
    await ws_manager.broadcast_chat(cid, {"event": "status_change", "status": "completed"})
    if c.user_id:
        await ws_manager.notify_user(c.user_id, {"event": "status_change", "consultation_id": cid, "status": "completed"})
    return {"id": cid, "status": c.status}


class FeedbackPayload(BaseModel):
    rating: int = Field(..., ge=1, le=5)
    feedback: Optional[str] = Field(None, max_length=1000)


@router.post("/api/live-consultations/{cid}/feedback")
def submit_feedback(cid: int, payload: FeedbackPayload, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    c = db.query(ExpertConsultation).filter(ExpertConsultation.id == cid).first()
    if not c or c.user_id != user.id:
        raise HTTPException(status_code=403, detail="Only the assigned farmer can submit feedback.")
    c.farmer_rating = payload.rating
    c.farmer_feedback = (payload.feedback or "").strip() or None
    existing_rev = db.query(ConsultationReview).filter(ConsultationReview.consultation_id == cid).first()
    if existing_rev:
        existing_rev.rating = payload.rating
        existing_rev.review_text = c.farmer_feedback
    else:
        db.add(ConsultationReview(
            consultation_id=cid,
            farmer_user_id=user.id,
            expert_id=c.expert_id,
            rating=payload.rating,
            review_text=c.farmer_feedback,
        ))
    db.commit()
    return {"id": cid, "rating": c.farmer_rating, "feedback": c.farmer_feedback}


@router.get("/api/live-consultations/{cid}/messages")
def list_consultation_messages(cid: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    c = db.query(ExpertConsultation).filter(ExpertConsultation.id == cid).first()
    if not c:
        raise HTTPException(status_code=404, detail="Consultation not found.")
    if not _can_access_consultation(c, user, db):
        raise HTTPException(status_code=403, detail="Unauthorized access to conversation history.")
    msgs = (
        db.query(ConsultationMessage)
        .filter(ConsultationMessage.consultation_id == cid)
        .order_by(ConsultationMessage.created_at, ConsultationMessage.id)
        .all()
    )
    return {"count": len(msgs), "messages": [_serialize_message(m) for m in msgs]}


@router.post("/api/live-consultations/{cid}/messages", status_code=status.HTTP_201_CREATED)
async def send_consultation_message(
    cid: int,
    msg_type: str = Form("text"),
    content: Optional[str] = Form(None),
    file: Optional[UploadFile] = File(None),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    c = db.query(ExpertConsultation).filter(ExpertConsultation.id == cid).first()
    if not c:
        raise HTTPException(status_code=404, detail="Consultation not found.")
    if not _can_access_consultation(c, user, db):
        raise HTTPException(status_code=403, detail="Unauthorized to send messages in this consultation.")
    if c.status in {"completed", "cancelled", "rejected", "refund_pending", "refunded"}:
        raise HTTPException(status_code=409, detail="This consultation is closed.")
    if int(c.total_payable_inr or 0) > 0 and c.payment_status != "paid" and user.role != "admin":
        raise HTTPException(status_code=402, detail="Complete consultation payment before sending messages.")

    clean_type = msg_type if msg_type in {"text", "image", "pdf", "voice"} else "text"
    att_fname = None
    att_name = None
    if file and file.filename:
        try:
            file_kind = clean_type if clean_type in {"image", "pdf", "voice"} else "image"
            att_fname, att_name = _save_validated_file(await file.read(), file.filename, file_kind)
            clean_type = file_kind
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc))

    text_val = (content or "").strip()[:3000]
    if not text_val and not att_fname:
        raise HTTPException(status_code=400, detail="Message cannot be empty.")

    sender_role = "admin" if user.role == "admin" else ("expert" if user.role == "expert" else "farmer")
    msg = ConsultationMessage(
        consultation_id=cid,
        sender_user_id=user.id,
        sender_role=sender_role,
        msg_type=clean_type,
        content=text_val or None,
        attachment_filename=att_fname,
        attachment_name=att_name,
        delivered_at=_utcnow(),
    )
    db.add(msg)
    db.commit()
    db.refresh(msg)

    ser = _serialize_message(msg)
    await ws_manager.broadcast_chat(cid, {"event": "message", "message": ser})

    # Notify recipient via notification socket
    recipient_uid = None
    if sender_role == "farmer" and c.expert_id:
        ep = db.query(ExpertProfile).filter(ExpertProfile.id == c.expert_id).first()
        recipient_uid = ep.user_id if ep else None
    elif sender_role in {"expert", "admin"}:
        recipient_uid = c.user_id
    if recipient_uid:
        await ws_manager.notify_user(recipient_uid, {"event": "new_message", "consultation_id": cid, "message": ser})

    return ser


@router.post("/api/live-consultations/{cid}/seen")
async def mark_messages_seen(cid: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    c = db.query(ExpertConsultation).filter(ExpertConsultation.id == cid).first()
    if not c or not _can_access_consultation(c, user, db):
        raise HTTPException(status_code=403, detail="Not authorized.")
    now = _utcnow()
    updated = (
        db.query(ConsultationMessage)
        .filter(
            ConsultationMessage.consultation_id == cid,
            ConsultationMessage.sender_user_id != user.id,
            ConsultationMessage.seen_at.is_(None),
        )
        .update({"seen_at": now}, synchronize_session=False)
    )
    db.commit()
    if updated > 0:
        await ws_manager.broadcast_chat(cid, {"event": "seen", "consultation_id": cid, "seen_by": user.id, "seen_at": now.isoformat()})
    return {"marked_seen": updated}


class ReportPayload(BaseModel):
    reason: str = Field(..., min_length=4, max_length=1000)
    message_id: Optional[int] = None


@router.post("/api/live-consultations/{cid}/report", status_code=status.HTTP_201_CREATED)
def report_consultation(cid: int, payload: ReportPayload, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    c = db.query(ExpertConsultation).filter(ExpertConsultation.id == cid).first()
    if not c or not _can_access_consultation(c, user, db):
        raise HTTPException(status_code=403, detail="Not authorized.")
    rep = ChatReport(
        reporter_user_id=user.id,
        consultation_id=cid,
        message_id=payload.message_id,
        reason=payload.reason.strip(),
    )
    db.add(rep)
    db.commit()
    return {"id": rep.id, "status": rep.status}


# ============================================================
# 3. WEBSOCKET ENDPOINTS (AUTHENTICATED, PERSISTENT)
# ============================================================

@router.websocket("/ws/chat/{consultation_id}")
async def websocket_chat(ws: WebSocket, consultation_id: int, token: str = Query("")):
    db = SessionLocal()
    try:
        user = _decode_ws_user(token, db)
        if not user:
            await ws.close(code=4401)
            return
        c = db.query(ExpertConsultation).filter(ExpertConsultation.id == consultation_id).first()
        if not c or not _can_access_consultation(c, user, db):
            await ws.close(code=4403)
            return

        sender_role = "admin" if user.role == "admin" else ("expert" if user.role == "expert" else "farmer")
        await ws_manager.connect_chat(consultation_id, user.id, sender_role, ws)
        await ws_manager.broadcast_chat(
            consultation_id,
            {"event": "presence", "user_id": user.id, "role": sender_role, "state": "online"},
        )

        while True:
            raw = await ws.receive_text()
            data = json.loads(raw)
            ev = data.get("event")

            if ev == "heartbeat":
                if user.role == "expert":
                    ep = db.query(ExpertProfile).filter(ExpertProfile.user_id == user.id).first()
                    if ep:
                        ep.last_heartbeat_at = _utcnow()
                        db.commit()
                await ws.send_json({"event": "pong", "ts": _utcnow().isoformat()})

            elif ev == "typing":
                await ws_manager.broadcast_chat(
                    consultation_id,
                    {"event": "typing", "user_id": user.id, "role": sender_role, "is_typing": bool(data.get("is_typing"))},
                    exclude_ws=ws,
                )

            elif ev == "seen":
                now = _utcnow()
                db.query(ConsultationMessage).filter(
                    ConsultationMessage.consultation_id == consultation_id,
                    ConsultationMessage.sender_user_id != user.id,
                    ConsultationMessage.seen_at.is_(None),
                ).update({"seen_at": now}, synchronize_session=False)
                db.commit()
                await ws_manager.broadcast_chat(consultation_id, {"event": "seen", "seen_by": user.id, "seen_at": now.isoformat()})

            elif ev == "message":
                c_live = db.query(ExpertConsultation).filter(ExpertConsultation.id == consultation_id).first()
                if not c_live or c_live.status in {"completed", "cancelled", "rejected", "refund_pending", "refunded"}:
                    await ws.send_json({"event": "error", "detail": "This consultation is closed."})
                    continue
                if int(c_live.total_payable_inr or 0) > 0 and c_live.payment_status != "paid" and user.role != "admin":
                    await ws.send_json({"event": "error", "detail": "Complete consultation payment before chatting."})
                    continue
                content = str(data.get("content") or "").strip()[:3000]
                if not content:
                    continue
                msg = ConsultationMessage(
                    consultation_id=consultation_id,
                    sender_user_id=user.id,
                    sender_role=sender_role,
                    msg_type="text",
                    content=content,
                    delivered_at=_utcnow(),
                )
                db.add(msg)
                db.commit()
                db.refresh(msg)
                ser = _serialize_message(msg)
                await ws_manager.broadcast_chat(consultation_id, {"event": "message", "message": ser})
    except WebSocketDisconnect:
        pass
    except Exception:
        pass
    finally:
        await ws_manager.disconnect_chat(consultation_id, ws)
        db.close()


@router.websocket("/ws/notifications")
async def websocket_notifications(ws: WebSocket, token: str = Query("")):
    db = SessionLocal()
    try:
        user = _decode_ws_user(token, db)
        if not user:
            await ws.close(code=4401)
            return
        await ws_manager.connect_notifications(user.id, user.role, ws)
        while True:
            raw = await ws.receive_text()
            data = json.loads(raw)
            if data.get("event") == "heartbeat":
                if user.role == "expert":
                    ep = db.query(ExpertProfile).filter(ExpertProfile.user_id == user.id).first()
                    if ep:
                        ep.last_heartbeat_at = _utcnow()
                        db.commit()
                await ws.send_json({"event": "pong", "ts": _utcnow().isoformat()})
    except WebSocketDisconnect:
        pass
    except Exception:
        pass
    finally:
        if "user" in locals() and user:
            await ws_manager.disconnect_notifications(user.id, ws)
        db.close()


# ============================================================
# 4. GOVERNMENT KRISHI SAHAYATA KENDRA & HELPLINE DIRECTORY
# ============================================================

@router.get("/api/govt-center/services")
def list_govt_services(lang: str = Query("hi"), db: Session = Depends(get_db)):
    ensure_govt_seed(db)
    use_hi = normalize_lang(lang) != "en"
    rows = db.query(GovtService).filter(GovtService.is_active.is_(True)).order_by(GovtService.id).all()
    return {
        "count": len(rows),
        "services": [
            {
                "id": s.id,
                "slug": s.slug,
                "name": s.name_hi if use_hi else s.name_en,
                "description": s.description_hi if use_hi else s.description_en,
                "eligibility": s.eligibility_hi if use_hi else s.eligibility_en,
                "benefits": s.benefits_hi if use_hi else s.benefits_en,
                "documents": s.documents_hi if use_hi else s.documents_en,
                "apply_steps": s.apply_steps_hi if use_hi else s.apply_steps_en,
                "official_url": s.official_url,
                "contact_info": s.contact_info,
                "last_verified": s.last_verified,
            }
            for s in rows
        ],
    }


@router.get("/api/govt-center/helplines")
def list_govt_helplines(
    level: Optional[str] = Query(None),
    state: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    ensure_govt_seed(db)
    q = db.query(GovtHelpline).filter(GovtHelpline.is_active.is_(True))
    if level and level.strip():
        q = q.filter(GovtHelpline.level == level.strip().lower())
    if state and state.strip():
        q = q.filter(GovtHelpline.state.ilike(f"%{state.strip()}%"))
    rows = q.order_by(GovtHelpline.id).all()
    needle = (search or "").strip().lower()
    items = []
    for h in rows:
        if needle and needle not in h.name.lower() and needle not in (h.state or "").lower() and needle not in (h.district or "").lower() and needle not in h.phone.lower():
            continue
        items.append({
            "id": h.id,
            "level": h.level,
            "name": h.name,
            "state": h.state,
            "district": h.district,
            "phone": h.phone,
            "toll_free": h.toll_free,
            "hours": h.hours,
            "official_source": h.official_source,
            "source_url": h.source_url,
            "last_verified": h.last_verified,
        })
    return {"count": len(items), "helplines": items}


class HelplinePayload(BaseModel):
    level: str = Field(..., pattern="^(central|state|district|kcc)$")
    name: str = Field(..., min_length=2, max_length=200)
    state: Optional[str] = None
    district: Optional[str] = None
    phone: str = Field(..., min_length=3, max_length=80)
    toll_free: bool = False
    hours: Optional[str] = None
    official_source: str = Field(..., min_length=2, max_length=200)
    source_url: Optional[str] = None
    last_verified: str = LAST_VERIFIED_DATE


@router.post("/api/admin/govt-center/helplines", status_code=status.HTTP_201_CREATED)
def admin_add_helpline(payload: HelplinePayload, _admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    h = GovtHelpline(**payload.model_dump())
    db.add(h)
    db.commit()
    db.refresh(h)
    return {"id": h.id, "name": h.name}


@router.delete("/api/admin/govt-center/helplines/{hid}")
def admin_delete_helpline(hid: int, _admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    h = db.query(GovtHelpline).filter(GovtHelpline.id == hid).first()
    if not h:
        raise HTTPException(status_code=404, detail="Helpline not found.")
    db.delete(h)
    db.commit()
    return {"deleted": True, "id": hid}


# ============================================================
# 5. ADMIN VERIFICATION, AUDIT LOGS, REPORTS & REAL-TIME MONITOR
# ============================================================

class ExpertReviewPayload(BaseModel):
    action: str = Field(..., pattern="^(approved|rejected|more_docs_needed|suspended|reactivated)$")
    notes: Optional[str] = Field(None, max_length=1000)


@router.get("/api/admin/experts/applications")
def admin_expert_applications(_admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    rows = db.query(ExpertProfile).order_by(desc(ExpertProfile.created_at)).all()
    return {"count": len(rows), "experts": [_serialize_expert(ep, include_private=True) for ep in rows]}


@router.patch("/api/admin/experts/{expert_id}/review")
async def admin_review_expert(
    expert_id: int,
    payload: ExpertReviewPayload,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    ep = db.query(ExpertProfile).filter(ExpertProfile.id == expert_id).first()
    if not ep:
        raise HTTPException(status_code=404, detail="Expert profile not found.")

    if payload.action in {"approved", "reactivated"}:
        ep.is_verified = True
        ep.verification_status = "approved"
    elif payload.action == "suspended":
        ep.is_verified = False
        ep.verification_status = "suspended"
        ep.availability_status = "offline"
        if ep.user_id:
            u = db.query(User).filter(User.id == ep.user_id).first()
            if u:
                u.token_version = int(u.token_version or 1) + 1
    else:
        ep.is_verified = False
        ep.verification_status = payload.action
        ep.availability_status = "offline"

    ep.admin_notes = (payload.notes or "").strip() or ep.admin_notes
    db.add(VerificationLog(expert_id=ep.id, admin_user_id=admin.id, action=payload.action, notes=payload.notes))
    db.commit()
    db.refresh(ep)
    if ep.user_id:
        await ws_manager.notify_user(ep.user_id, {"event": "verification_update", "status": ep.verification_status})
    return _serialize_expert(ep, include_private=True)


@router.get("/api/admin/experts/{expert_id}/verification-logs")
def admin_expert_verification_logs(expert_id: int, _admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    logs = db.query(VerificationLog).filter(VerificationLog.expert_id == expert_id).order_by(desc(VerificationLog.created_at)).all()
    return {
        "logs": [
            {"id": l.id, "action": l.action, "notes": l.notes, "admin_user_id": l.admin_user_id, "created_at": l.created_at.isoformat() if l.created_at else None}
            for l in logs
        ]
    }


@router.get("/api/admin/chat-reports")
def admin_list_chat_reports(_admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    rows = db.query(ChatReport).order_by(desc(ChatReport.created_at)).limit(100).all()
    return {
        "reports": [
            {"id": r.id, "consultation_id": r.consultation_id, "message_id": r.message_id, "reason": r.reason, "status": r.status, "created_at": r.created_at.isoformat() if r.created_at else None}
            for r in rows
        ]
    }


@router.patch("/api/admin/chat-reports/{report_id}")
def admin_update_chat_report(report_id: int, status_val: str = Query(..., alias="status"), _admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    r = db.query(ChatReport).filter(ChatReport.id == report_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Report not found.")
    r.status = status_val if status_val in {"open", "reviewed", "dismissed"} else "reviewed"
    db.commit()
    return {"id": r.id, "status": r.status}


@router.get("/api/admin/realtime/status")
def admin_realtime_status(_admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    all_eps = db.query(ExpertProfile).all()
    online_experts = sum(1 for ep in all_eps if _is_expert_actually_online(ep) == "online")
    busy_experts = sum(1 for ep in all_eps if _is_expert_actually_online(ep) == "busy")
    active_consults = db.query(ExpertConsultation).filter(ExpertConsultation.status == "active").count()
    waiting_consults = db.query(ExpertConsultation).filter(ExpertConsultation.status.in_(["requested", "waiting"])).count()
    open_reports = db.query(ChatReport).filter(ChatReport.status == "open").count()
    return {
        **ws_manager.get_metrics(),
        "online_experts": online_experts,
        "busy_experts": busy_experts,
        "pending_expert_verifications": sum(1 for ep in all_eps if ep.verification_status == "pending"),
        "active_consultations": active_consults,
        "waiting_consultations": waiting_consults,
        "open_chat_reports": open_reports,
        "api_status": "online",
    }
