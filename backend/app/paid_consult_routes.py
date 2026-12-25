"""Paid Consultation Booking, Commission Config, Earnings & Secure Razorpay-Ready Payment Workflow.

Security invariants:
- Server always computes consultation_fee_inr + platform_fee_inr = total_payable_inr (never trusts client amounts).
- Never stores card numbers, CVVs, or UPI PINs.
- Live payments are blocked unless PAYMENTS_MODE='live' and verified Razorpay keys are configured in backend env.
- Webhook signatures verified via HMAC-SHA256 + raw_event_id deduplication.
- Duplicate payments prevented via idempotency_key + unique order_id/payment_id + state guard.
"""

import hashlib
import hmac
import json
import uuid
from datetime import datetime, timezone
from typing import Optional

import requests
from fastapi import APIRouter, Depends, Form, File, Header, HTTPException, Request, UploadFile, status
from pydantic import BaseModel, Field
from sqlalchemy import desc, func
from sqlalchemy.orm import Session

from .config import (
    DEFAULT_COMMISSION_PERCENT,
    PAYMENTS_MODE,
    RAZORPAY_KEY_ID,
    RAZORPAY_KEY_SECRET,
    RAZORPAY_WEBHOOK_SECRET,
)
from .database import get_db
from .expert_network_routes import (
    _is_expert_actually_online,
    _save_validated_file,
    _serialize_consultation,
)
from .auth import get_current_user, require_admin, require_expert
from .models import (
    ConsultationMessage,
    ConsultationPayment,
    ConsultationReview,
    ExpertConsultation,
    ExpertProfile,
    ExpertQualification,
    Notification,
    PlatformCommission,
    User,
)
from .ws_manager import ws_manager

router = APIRouter()


def _utcnow():
    return datetime.now(timezone.utc)


def get_or_create_commission(db: Session) -> PlatformCommission:
    row = db.query(PlatformCommission).order_by(PlatformCommission.id.asc()).first()
    if not row:
        row = PlatformCommission(
            commission_percent=max(0.0, min(50.0, float(DEFAULT_COMMISSION_PERCENT))),
            fixed_fee_inr=0,
            notes="Default platform commission (configurable by Admin).",
        )
        db.add(row)
        db.commit()
        db.refresh(row)
    return row


def compute_fee_breakdown(expert_fee_inr: int, commission: PlatformCommission) -> dict:
    fee = max(0, int(expert_fee_inr))
    if fee == 0:
        return {"consultation_fee_inr": 0, "platform_fee_inr": 0, "total_payable_inr": 0, "expert_payout_inr": 0}
    pct_charge = round(fee * (max(0.0, min(50.0, float(commission.commission_percent))) / 100.0))
    fixed_charge = max(0, int(commission.fixed_fee_inr))
    platform_fee = pct_charge + fixed_charge
    total_payable = fee + platform_fee
    return {
        "consultation_fee_inr": fee,
        "platform_fee_inr": platform_fee,
        "total_payable_inr": total_payable,
        "expert_payout_inr": fee,
    }


def _razorpay_configured() -> bool:
    return bool(RAZORPAY_KEY_ID and RAZORPAY_KEY_SECRET)


def _create_razorpay_order(amount_inr: int, receipt: str, notes: dict) -> dict:
    resp = requests.post(
        "https://api.razorpay.com/v1/orders",
        auth=(RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET),
        json={
            "amount": int(amount_inr) * 100,  # paise
            "currency": "INR",
            "receipt": receipt[:40],
            "notes": notes,
        },
        timeout=15,
    )
    if resp.status_code not in (200, 201):
        raise HTTPException(status_code=502, detail="Payment gateway could not create order. Please retry.")
    return resp.json()


# ============================================================
# 1. PUBLIC PAYMENT CONFIG (NO SECRETS EXPOSED)
# ============================================================

@router.get("/api/payments/config")
def get_payment_config(db: Session = Depends(get_db)):
    comm = get_or_create_commission(db)
    configured = _razorpay_configured()
    return {
        "mode": PAYMENTS_MODE,
        "gateway_configured": configured,
        "provider": "razorpay" if configured else "sandbox",
        "key_id": RAZORPAY_KEY_ID if (configured and PAYMENTS_MODE in {"live", "sandbox"}) else None,
        "live_payments_active": PAYMENTS_MODE == "live" and configured,
        "commission_percent": comm.commission_percent,
        "fixed_fee_inr": comm.fixed_fee_inr,
        "notice": (
            "Live payments active via Razorpay."
            if (PAYMENTS_MODE == "live" and configured)
            else "Sandbox / test mode active. Real money is NOT charged until business account & payment provider approval are configured."
        ),
    }


# ============================================================
# 2. EXPERT PROFILE, FEE, QUALIFICATIONS & EARNINGS
# ============================================================

class ExpertProfileUpdatePayload(BaseModel):
    consultation_fee_inr: Optional[int] = Field(None, ge=0, le=50000)
    state: Optional[str] = Field(None, max_length=80)
    district: Optional[str] = Field(None, max_length=120)
    specialization: Optional[str] = Field(None, max_length=180)
    experience_years: Optional[int] = Field(None, ge=0, le=70)
    organization: Optional[str] = Field(None, max_length=180)
    languages: Optional[str] = Field(None, max_length=160)
    phone: Optional[str] = Field(None, max_length=32)
    bio: Optional[str] = Field(None, max_length=2000)


@router.put("/api/experts/me/profile")
def update_my_expert_profile(
    payload: ExpertProfileUpdatePayload,
    user: User = Depends(require_expert),
    db: Session = Depends(get_db),
):
    ep = db.query(ExpertProfile).filter(ExpertProfile.user_id == user.id).first()
    if not ep:
        raise HTTPException(status_code=404, detail="Expert profile not found.")
    if payload.consultation_fee_inr is not None:
        ep.consultation_fee_inr = int(payload.consultation_fee_inr)
    if payload.state is not None:
        ep.state = payload.state.strip() or None
    if payload.district is not None:
        ep.district = payload.district.strip() or None
    if payload.specialization is not None and payload.specialization.strip():
        ep.specialization = payload.specialization.strip()
    if payload.experience_years is not None:
        ep.experience_years = int(payload.experience_years)
    if payload.organization is not None:
        ep.organization = payload.organization.strip() or None
    if payload.languages is not None and payload.languages.strip():
        ep.languages = payload.languages.strip()
    if payload.phone is not None:
        ep.phone = payload.phone.strip()[:32] or None
    if payload.bio is not None:
        ep.bio = payload.bio.strip() or None
    db.commit()
    db.refresh(ep)
    return {
        "id": ep.id,
        "name": ep.name,
        "phone": ep.phone,
        "qualification": ep.qualification,
        "specialization": ep.specialization,
        "experience_years": ep.experience_years,
        "organization": ep.organization,
        "state": ep.state,
        "district": ep.district,
        "languages": ep.languages,
        "consultation_fee_inr": ep.consultation_fee_inr,
        "bio": ep.bio,
        "is_verified": ep.is_verified,
        "verification_status": ep.verification_status,
        "availability_status": _is_expert_actually_online(ep),
    }


@router.post("/api/experts/me/qualifications", status_code=status.HTTP_201_CREATED)
async def add_expert_qualification(
    degree: str = Form(...),
    institution: Optional[str] = Form(None),
    year_completed: Optional[int] = Form(None),
    document: Optional[UploadFile] = File(None),
    user: User = Depends(require_expert),
    db: Session = Depends(get_db),
):
    ep = db.query(ExpertProfile).filter(ExpertProfile.user_id == user.id).first()
    if not ep:
        raise HTTPException(status_code=404, detail="Expert profile not found.")
    doc_fname = None
    if document and document.filename:
        try:
            doc_fname, _ = _save_validated_file(await document.read(), document.filename, "cert")
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc))
    q = ExpertQualification(
        expert_id=ep.id,
        degree=degree.strip()[:160],
        institution=(institution or "").strip()[:180] or None,
        year_completed=int(year_completed) if year_completed else None,
        document_filename=doc_fname,
    )
    db.add(q)
    db.commit()
    db.refresh(q)
    return {
        "id": q.id,
        "degree": q.degree,
        "institution": q.institution,
        "year_completed": q.year_completed,
        "document_url": f"/uploads/{q.document_filename}" if q.document_filename else None,
    }


@router.get("/api/experts/me/earnings")
def get_my_earnings(user: User = Depends(require_expert), db: Session = Depends(get_db)):
    ep = db.query(ExpertProfile).filter(ExpertProfile.user_id == user.id).first()
    if not ep:
        raise HTTPException(status_code=404, detail="Expert profile not found.")

    payments = (
        db.query(ConsultationPayment)
        .filter(ConsultationPayment.expert_id == ep.id)
        .order_by(desc(ConsultationPayment.created_at))
        .all()
    )
    paid_rows = [p for p in payments if p.status == "paid"]
    refunded_rows = [p for p in payments if p.status in {"refund_pending", "refunded"}]
    completed_count = (
        db.query(ExpertConsultation)
        .filter(ExpertConsultation.expert_id == ep.id, ExpertConsultation.status == "completed")
        .count()
    )
    avg_rating = (
        db.query(func.avg(ConsultationReview.rating))
        .filter(ConsultationReview.expert_id == ep.id)
        .scalar()
    )
    return {
        "expert_id": ep.id,
        "consultation_fee_inr": ep.consultation_fee_inr,
        "total_paid_bookings": len(paid_rows),
        "completed_consultations": completed_count,
        "gross_earned_inr": sum(p.expert_payout_inr for p in paid_rows),
        "platform_charges_inr": sum(p.platform_fee_inr for p in paid_rows),
        "refunded_count": len(refunded_rows),
        "average_rating": round(float(avg_rating), 2) if avg_rating is not None else None,
        "payments": [
            {
                "id": p.id,
                "consultation_id": p.consultation_id,
                "provider": p.provider,
                "order_id": p.order_id,
                "payment_id": p.payment_id,
                "amount_inr": p.amount_inr,
                "platform_fee_inr": p.platform_fee_inr,
                "expert_payout_inr": p.expert_payout_inr,
                "status": p.status,
                "paid_at": p.paid_at.isoformat() if p.paid_at else None,
                "created_at": p.created_at.isoformat() if p.created_at else None,
            }
            for p in payments
        ],
    }


# ============================================================
# 3. FARMER PAID BOOKING & SECURE PAYMENT VERIFICATION
# ============================================================

@router.post("/api/consultations/book", status_code=status.HTTP_201_CREATED)
async def book_paid_consultation(
    expert_id: int = Form(...),
    crop_name: str = Form(...),
    question: str = Form(...),
    idempotency_key: Optional[str] = Form(None),
    file: Optional[UploadFile] = File(None),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if PAYMENTS_MODE == "disabled":
        raise HTTPException(status_code=503, detail="Consultation booking is temporarily disabled.")

    ep = db.query(ExpertProfile).filter(
        ExpertProfile.id == expert_id,
        ExpertProfile.is_verified.is_(True),
        ExpertProfile.verification_status == "approved",
    ).first()
    if not ep:
        raise HTTPException(status_code=404, detail="Approved agricultural expert not found.")

    idem = (idempotency_key or f"bk-{user.id}-{uuid.uuid4().hex}").strip()[:120]
    existing_pay = db.query(ConsultationPayment).filter(ConsultationPayment.idempotency_key == idem).first()
    if existing_pay:
        existing_c = db.query(ExpertConsultation).filter(ExpertConsultation.id == existing_pay.consultation_id).first()
        return {
            "duplicate_prevented": True,
            "consultation": _serialize_consultation(existing_c, db, viewer_uid=user.id) if existing_c else None,
            "payment": {
                "id": existing_pay.id,
                "order_id": existing_pay.order_id,
                "status": existing_pay.status,
                "amount_inr": existing_pay.amount_inr,
                "provider": existing_pay.provider,
            },
        }

    img_fname = None
    if file and file.filename:
        try:
            img_fname, _ = _save_validated_file(await file.read(), file.filename, "image")
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc))

    comm = get_or_create_commission(db)
    fees = compute_fee_breakdown(ep.consultation_fee_inr or 0, comm)
    is_paid_required = fees["total_payable_inr"] > 0

    if is_paid_required:
        init_status = "pending_payment"
        pay_status = "pending"
    else:
        live_state = _is_expert_actually_online(ep)
        init_status = "requested" if live_state == "online" else "waiting"
        pay_status = "not_required"

    c = ExpertConsultation(
        user_id=user.id,
        expert_id=ep.id,
        crop_name=crop_name.strip()[:120],
        question=question.strip()[:2500],
        image_filename=img_fname,
        status=init_status,
        consultation_fee_inr=fees["consultation_fee_inr"],
        platform_fee_inr=fees["platform_fee_inr"],
        total_payable_inr=fees["total_payable_inr"],
        currency="INR",
        payment_status=pay_status,
    )
    db.add(c)
    db.commit()
    db.refresh(c)

    db.add(ConsultationMessage(
        consultation_id=c.id,
        sender_user_id=user.id,
        sender_role="farmer",
        msg_type="image" if img_fname else "text",
        content=c.question,
        attachment_filename=img_fname,
        attachment_name=f"{c.crop_name}-leaf.jpg" if img_fname else None,
    ))
    db.commit()

    payment_info = None
    if is_paid_required:
        if _razorpay_configured():
            provider = "razorpay"
            order = _create_razorpay_order(
                fees["total_payable_inr"],
                receipt=f"krishi_c_{c.id}",
                notes={"consultation_id": str(c.id), "expert_id": str(ep.id)},
            )
            order_id = order["id"]
        else:
            provider = "sandbox"
            order_id = f"sbx_order_{uuid.uuid4().hex[:14]}"

        pay = ConsultationPayment(
            consultation_id=c.id,
            farmer_user_id=user.id,
            expert_id=ep.id,
            provider=provider,
            idempotency_key=idem,
            order_id=order_id,
            amount_inr=fees["total_payable_inr"],
            platform_fee_inr=fees["platform_fee_inr"],
            expert_payout_inr=fees["expert_payout_inr"],
            currency="INR",
            status="created",
        )
        db.add(pay)
        c.razorpay_order_id = order_id
        db.commit()
        db.refresh(pay)
        payment_info = {
            "id": pay.id,
            "provider": provider,
            "mode": PAYMENTS_MODE,
            "order_id": order_id,
            "amount_inr": pay.amount_inr,
            "consultation_fee_inr": fees["consultation_fee_inr"],
            "platform_fee_inr": fees["platform_fee_inr"],
            "commission_percent": comm.commission_percent,
            "currency": "INR",
            "status": pay.status,
            "key_id": RAZORPAY_KEY_ID if provider == "razorpay" else None,
        }
    else:
        # Free booking immediately notifies expert
        ser = _serialize_consultation(c, db, viewer_uid=user.id)
        if ep.user_id:
            db.add(Notification(
                user_id=ep.user_id,
                notif_type="expert",
                title=f"New Consultation Request: {c.crop_name}",
                message=c.question[:180],
                link_path="/expert/dashboard",
            ))
            db.commit()
            await ws_manager.notify_user(ep.user_id, {"event": "incoming_consultation", "consultation": ser})

    return {
        "duplicate_prevented": False,
        "fee_breakdown": fees,
        "consultation": _serialize_consultation(c, db, viewer_uid=user.id),
        "payment": payment_info,
    }


class VerifyPaymentPayload(BaseModel):
    order_id: str
    payment_id: str
    signature: Optional[str] = None
    sandbox_simulate: bool = False


@router.post("/api/consultations/{cid}/verify-payment")
async def verify_consultation_payment(
    cid: int,
    payload: VerifyPaymentPayload,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    c = db.query(ExpertConsultation).filter(ExpertConsultation.id == cid).first()
    if not c:
        raise HTTPException(status_code=404, detail="Consultation not found.")
    if c.user_id != user.id and user.role != "admin":
        raise HTTPException(status_code=403, detail="Not authorized to verify this payment.")

    pay = db.query(ConsultationPayment).filter(
        ConsultationPayment.consultation_id == cid,
        ConsultationPayment.order_id == payload.order_id,
    ).first()
    if not pay:
        raise HTTPException(status_code=404, detail="Payment order not found.")

    # Prevent duplicate processing cleanly
    if pay.status == "paid":
        return {"ok": True, "already_paid": True, "status": c.status, "payment_status": "paid"}

    if pay.provider == "razorpay":
        if not payload.signature or not RAZORPAY_KEY_SECRET:
            raise HTTPException(status_code=400, detail="Missing payment signature for gateway verification.")
        msg = f"{payload.order_id}|{payload.payment_id}".encode("utf-8")
        expected = hmac.new(RAZORPAY_KEY_SECRET.encode("utf-8"), msg, hashlib.sha256).hexdigest()
        if not hmac.compare_digest(expected, payload.signature):
            pay.status = "failed"
            pay.failure_reason = "Signature mismatch"
            c.payment_status = "failed"
            db.commit()
            raise HTTPException(status_code=400, detail="Invalid payment signature. Payment rejected.")
        verified_by_gateway = True
    else:
        # Sandbox simulation strictly forbidden in live mode
        if PAYMENTS_MODE == "live":
            raise HTTPException(status_code=403, detail="Sandbox payment confirmation is disabled in live mode.")
        if not payload.sandbox_simulate:
            raise HTTPException(status_code=400, detail="Explicit sandbox confirmation flag required in test mode.")
        verified_by_gateway = False

    # Prevent payment_id replay across different bookings
    clash = db.query(ConsultationPayment).filter(
        ConsultationPayment.payment_id == payload.payment_id,
        ConsultationPayment.id != pay.id,
    ).first()
    if clash:
        raise HTTPException(status_code=409, detail="Payment transaction ID has already been processed.")

    pay.payment_id = payload.payment_id.strip()[:120]
    pay.status = "paid"
    pay.webhook_verified = verified_by_gateway
    pay.paid_at = _utcnow()

    c.razorpay_payment_id = pay.payment_id
    c.payment_status = "paid"
    c.status = "waiting"  # payment_successful -> routed to Waiting for Expert
    db.commit()

    # Notify expert ONLY after verified payment!
    ep = db.query(ExpertProfile).filter(ExpertProfile.id == c.expert_id).first() if c.expert_id else None
    ser = _serialize_consultation(c, db, viewer_uid=user.id)
    if ep and ep.user_id:
        db.add(Notification(
            user_id=ep.user_id,
            notif_type="expert",
            title=f"Paid Consultation Request: {c.crop_name} (₹{c.consultation_fee_inr})",
            message=c.question[:180],
            link_path="/expert/dashboard",
        ))
        db.commit()
        await ws_manager.notify_user(ep.user_id, {"event": "incoming_consultation", "consultation": ser})

    return {
        "ok": True,
        "already_paid": False,
        "provider": pay.provider,
        "payment_status": "paid",
        "consultation_status": c.status,
        "consultation": ser,
    }


class PaymentFailPayload(BaseModel):
    order_id: str
    reason: Optional[str] = Field("Payment cancelled or failed", max_length=255)


@router.post("/api/consultations/{cid}/payment-failed")
def mark_payment_failed(
    cid: int,
    payload: PaymentFailPayload,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    c = db.query(ExpertConsultation).filter(ExpertConsultation.id == cid).first()
    if not c or (c.user_id != user.id and user.role != "admin"):
        raise HTTPException(status_code=403, detail="Not authorized.")
    pay = db.query(ConsultationPayment).filter(
        ConsultationPayment.consultation_id == cid,
        ConsultationPayment.order_id == payload.order_id,
    ).first()
    if not pay:
        raise HTTPException(status_code=404, detail="Payment order not found.")
    if pay.status == "paid":
        raise HTTPException(status_code=409, detail="Already paid; cannot mark failed.")
    pay.status = "failed"
    pay.failure_reason = (payload.reason or "Failed")[:255]
    c.payment_status = "failed"
    c.status = "pending_payment"
    db.commit()
    return {"ok": True, "payment_status": "failed", "consultation_status": c.status}


@router.post("/api/consultations/{cid}/refund")
def initiate_refund(
    cid: int,
    action: str = "refund_pending",
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    if action not in {"refund_pending", "refunded"}:
        raise HTTPException(status_code=400, detail="Action must be refund_pending or refunded.")
    c = db.query(ExpertConsultation).filter(ExpertConsultation.id == cid).first()
    if not c:
        raise HTTPException(status_code=404, detail="Consultation not found.")
    pay = db.query(ConsultationPayment).filter(ConsultationPayment.consultation_id == cid).order_by(desc(ConsultationPayment.id)).first()
    if not pay or pay.status not in {"paid", "refund_pending"}:
        raise HTTPException(status_code=409, detail="No refundable paid transaction found for this consultation.")
    pay.status = action
    if action == "refunded":
        pay.refunded_at = _utcnow()
    c.payment_status = action
    c.status = action
    db.commit()
    return {"ok": True, "consultation_id": cid, "status": action, "payment_status": action}


# ============================================================
# 4. RAZORPAY WEBHOOK (HMAC-SHA256 + DEDUPLICATION)
# ============================================================

@router.post("/api/payments/webhook/razorpay")
async def razorpay_webhook(
    request: Request,
    x_razorpay_signature: Optional[str] = Header(default=None),
    x_razorpay_event_id: Optional[str] = Header(default=None),
    db: Session = Depends(get_db),
):
    if not RAZORPAY_WEBHOOK_SECRET:
        raise HTTPException(status_code=503, detail="Razorpay webhook secret is not configured.")
    raw = await request.body()
    expected = hmac.new(RAZORPAY_WEBHOOK_SECRET.encode("utf-8"), raw, hashlib.sha256).hexdigest()
    if not x_razorpay_signature or not hmac.compare_digest(expected, x_razorpay_signature):
        raise HTTPException(status_code=400, detail="Invalid webhook signature.")

    data = json.loads(raw.decode("utf-8") or "{}")
    event_name = data.get("event", "")
    event_id = (x_razorpay_event_id or data.get("event_id") or "").strip()[:120] or None

    if event_id and db.query(ConsultationPayment).filter(ConsultationPayment.raw_event_id == event_id).first():
        return {"ok": True, "deduplicated": True}

    entity = (((data.get("payload") or {}).get("payment") or {}).get("entity") or {})
    order_id = entity.get("order_id")
    payment_id = entity.get("id")
    if not order_id:
        return {"ok": True, "ignored": True}

    pay = db.query(ConsultationPayment).filter(ConsultationPayment.order_id == order_id).first()
    if not pay:
        return {"ok": True, "order_not_found": True}
    c = db.query(ExpertConsultation).filter(ExpertConsultation.id == pay.consultation_id).first()

    if event_name == "payment.captured" and pay.status != "paid":
        pay.payment_id = payment_id
        pay.status = "paid"
        pay.webhook_verified = True
        pay.raw_event_id = event_id
        pay.paid_at = _utcnow()
        if c:
            c.razorpay_payment_id = payment_id
            c.payment_status = "paid"
            c.status = "waiting"
        db.commit()
    elif event_name == "payment.failed" and pay.status != "paid":
        pay.status = "failed"
        pay.raw_event_id = event_id
        pay.failure_reason = entity.get("error_description") or "Payment failed"
        if c:
            c.payment_status = "failed"
            c.status = "pending_payment"
        db.commit()
    elif event_name == "refund.processed":
        pay.status = "refunded"
        pay.raw_event_id = event_id
        pay.refunded_at = _utcnow()
        if c:
            c.payment_status = "refunded"
            c.status = "refunded"
        db.commit()

    return {"ok": True, "event": event_name}


# ============================================================
# 5. ADMIN COMMISSION & PAYMENT RECORDS
# ============================================================

class CommissionUpdatePayload(BaseModel):
    commission_percent: float = Field(..., ge=0.0, le=50.0)
    fixed_fee_inr: int = Field(0, ge=0, le=500)
    notes: Optional[str] = Field(None, max_length=240)


@router.get("/api/admin/commissions")
def admin_get_commissions(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    comm = get_or_create_commission(db)
    return {
        "commission_percent": comm.commission_percent,
        "fixed_fee_inr": comm.fixed_fee_inr,
        "notes": comm.notes,
        "updated_at": comm.updated_at.isoformat() if comm.updated_at else None,
        "payments_mode": PAYMENTS_MODE,
        "gateway_configured": _razorpay_configured(),
    }


@router.put("/api/admin/commissions")
def admin_update_commissions(
    payload: CommissionUpdatePayload,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    comm = get_or_create_commission(db)
    comm.commission_percent = round(float(payload.commission_percent), 2)
    comm.fixed_fee_inr = int(payload.fixed_fee_inr)
    comm.updated_by_admin_id = admin.id
    comm.notes = (payload.notes or "").strip() or comm.notes
    comm.updated_at = _utcnow()
    db.commit()
    return {
        "ok": True,
        "commission_percent": comm.commission_percent,
        "fixed_fee_inr": comm.fixed_fee_inr,
        "updated_at": comm.updated_at.isoformat(),
    }


@router.get("/api/admin/payments")
def admin_list_payments(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    rows = db.query(ConsultationPayment).order_by(desc(ConsultationPayment.created_at)).limit(200).all()
    items = []
    total_gross = 0
    total_platform = 0
    for p in rows:
        farmer = db.query(User).filter(User.id == p.farmer_user_id).first()
        ep = db.query(ExpertProfile).filter(ExpertProfile.id == p.expert_id).first() if p.expert_id else None
        if p.status == "paid":
            total_gross += p.amount_inr
            total_platform += p.platform_fee_inr
        items.append({
            "id": p.id,
            "consultation_id": p.consultation_id,
            "farmer_name": farmer.name if farmer else f"User #{p.farmer_user_id}",
            "expert_name": ep.name if ep else None,
            "provider": p.provider,
            "order_id": p.order_id,
            "payment_id": p.payment_id,
            "amount_inr": p.amount_inr,
            "platform_fee_inr": p.platform_fee_inr,
            "expert_payout_inr": p.expert_payout_inr,
            "status": p.status,
            "webhook_verified": p.webhook_verified,
            "failure_reason": p.failure_reason,
            "paid_at": p.paid_at.isoformat() if p.paid_at else None,
            "created_at": p.created_at.isoformat() if p.created_at else None,
        })
    return {
        "count": len(items),
        "total_paid_gross_inr": total_gross,
        "total_platform_earnings_inr": total_platform,
        "payments": items,
    }
