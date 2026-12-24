"""Phase 6 FastAPI Router: Complete Farmer Ecosystem.

Includes:
- Community enhancements (7 categories, save/bookmark posts, nested comment replies)
- Agricultural Expert Consultation (admin-verified experts ONLY — zero fake profiles!)
- Multi-Farm Management (farms, fields, growing stages, farming expenses)
- Searchable Agricultural Knowledge Library (ICAR/Govt references, multilingual, bookmarking)
- Honest Farm Planning Calculators (Crop Recommendation, Fertilizer, Irrigation, Yield, Calendar)
- Admin Notification Broadcast & Expert Verification & Article Management
- Privacy-compliant Account Deletion (DELETE /api/auth/account)
"""

from collections import Counter
from datetime import datetime, timezone
from typing import Any, Optional

from fastapi import APIRouter, Depends, File, Form, Header, HTTPException, Query, UploadFile, status
from pydantic import BaseModel, Field
from sqlalchemy import desc
from sqlalchemy.orm import Session

from .auth import get_current_user, get_optional_user, require_admin, verify_password
from .config import UPLOAD_DIR, normalize_lang
from .database import get_db
from .ml_service import save_optimized_image, validate_and_open_image
from .models import (
    ChatMessage,
    CommunityPost,
    CommunityReply,
    CommunitySave,
    CropRecord,
    DeviceToken,
    ExpertConsultation,
    ExpertProfile,
    Farm,
    FarmExpense,
    FarmField,
    KnowledgeArticle,
    Notification,
    NotificationPreference,
    SavedArticle,
    Scan,
    SoilReport,
    User,
)

router = APIRouter()

COMMUNITY_CATEGORIES = [
    "diseases",
    "fertilizers",
    "irrigation",
    "soil",
    "organic",
    "schemes",
    "modern",
]

SEED_ARTICLES = [
    {
        "slug": "tomato-blight-guide",
        "category": "diseases",
        "title_en": "Preventing Early & Late Blight in Tomato",
        "title_hi": "टमाटर में अगेती और पछेती झुलसा से बचाव",
        "summary_en": "Key symptoms, spacing, drip irrigation, and field hygiene steps to reduce tomato blight losses.",
        "summary_hi": "टमाटर झुलसा रोग के लक्षण, पौधों की दूरी, ड्रिप सिंचाई और खेत की सफाई से बचाव के उपाय।",
        "content_en": "Always use certified disease-free seedlings, stake vines for airflow, avoid evening overhead irrigation, prune infected lower leaves promptly, and rotate away from tomato/potato for 2–3 seasons. Consult your local KVK before spraying any approved fungicide.",
        "content_hi": "हमेशा प्रमाणित स्वस्थ पौध लगाएं, पौधों को सहारा (स्टेकिंग) दें ताकि हवा का संचार रहे, शाम को ऊपर से सिंचाई न करें, संक्रमित नीचे की पत्तियों को तुरंत हटाएं और 2–3 साल फसल चक्र अपनाएं। किसी भी दवा से पहले KVK से सलाह लें।",
        "source_name": "ICAR / KVK Crop Health Guidance",
        "source_url": "https://icar.org.in/",
    },
    {
        "slug": "balanced-npk-guide",
        "category": "fertilizers",
        "title_en": "Balanced Fertilizer Management Using Soil Health Card",
        "title_hi": "मृदा स्वास्थ्य कार्ड के आधार पर संतुलित खाद प्रबंधन",
        "summary_en": "Why soil-test-based NPK planning saves fertilizer cost and protects crop health.",
        "summary_hi": "मिट्टी जांच के अनुसार NPK देने से लागत घटती है और फसल स्वस्थ रहती है।",
        "content_en": "Excess urea softens foliage and increases fungal and sucking-pest attacks. Always begin with a Soil Health Card lab test, combine well-decomposed compost/vermicompost with split nitrogen doses, and maintain potassium during flowering and fruiting.",
        "content_hi": "अधिक यूरिया से पत्तियां कोमल हो जाती हैं और रोग व कीट तेजी से लगते हैं। हमेशा Soil Health Card जांच से शुरुआत करें, गोबर खाद/वर्मीकम्पोस्ट मिलाएं और नाइट्रोजन को 2–3 किस्तों में दें।",
        "source_name": "Soil Health Card Portal (Govt. of India)",
        "source_url": "https://soilhealth.dac.gov.in/",
    },
    {
        "slug": "drip-irrigation-benefits",
        "category": "irrigation",
        "title_en": "Smart Drip Irrigation & Mulching Practices",
        "title_hi": "स्मार्ट ड्रिप सिंचाई और मल्चिंग के फायदे",
        "summary_en": "Conserve water and dramatically reduce leaf-wetness fungal infections.",
        "summary_hi": "पानी की बचत करें और पत्तियों की नमी से होने वाले फफूंद रोग घटाएं।",
        "content_en": "Watering directly at the root zone in the early morning prevents prolonged overnight leaf wetness, lowers fungal blight pressure, and saves substantial irrigation water when paired with organic straw mulching.",
        "content_hi": "सुबह जड़ के पास पानी देने से रातभर पत्तियां गीली नहीं रहतीं और झुलसा रोग का खतरा कम होता है। पुआल या सूखी घास की मल्चिंग करने से नमी लंबे समय तक बनी रहती है।",
        "source_name": "PMKSY / Ministry of Agriculture",
        "source_url": "https://pmksy.gov.in/",
    },
    {
        "slug": "organic-ipm-basics",
        "category": "organic",
        "title_en": "Organic Farming & Integrated Pest Management (IPM)",
        "title_hi": "जैविक खेती और एकीकृत कीट प्रबंधन (IPM)",
        "summary_en": "Use sticky traps, field sanitation, crop rotation, and beneficial insects before chemical sprays.",
        "summary_hi": "रासायनिक छिड़काव से पहले स्टिकी ट्रैप, फसल चक्र, साफ-सफाई और मित्र कीटों का उपयोग।",
        "content_en": "Install yellow sticky traps for whiteflies, practice clean border weed control, remove severely infected young plants early, use well-aged compost, and preserve beneficial predator insects by avoiding blind broad-spectrum sprays.",
        "content_hi": "सफेद मक्खी के लिए पीले चिपचिपे ट्रैप लगाएं, मेड़ों से खरपतवार हटाएं, गंभीर रूप से संक्रमित पौधों को शुरुआत में ही निकाल दें और अनावश्यक दवाओं से बचकर मित्र कीट बचाएं।",
        "source_name": "Paramparagat Krishi Vikas Yojana (PKVY)",
        "source_url": "https://pgsindia-ncof.gov.in/",
    },
    {
        "slug": "indian-cropping-seasons",
        "category": "seasonal",
        "title_en": "Kharif, Rabi & Zaid Seasonal Planning Guide",
        "title_hi": "खरीफ, रबी और जायद मौसमी खेती गाइड",
        "summary_en": "Match sowing windows, drainage, and disease scouting to India's three cropping seasons.",
        "summary_hi": "भारत के तीनों मुख्य कृषि सीजन के अनुसार बुवाई, सिंचाई और रोग निगरानी।",
        "content_en": "Kharif (June–Oct): paddy, maize, soybean, moong, okra — focus on drainage. Rabi (Nov–Mar): wheat, mustard, chickpea, potato, tomato — scout closely for late blight during fog. Zaid (Mar–Jun): cucumber, watermelon, moong — use mulch and morning irrigation.",
        "content_hi": "खरीफ (जून–अक्टूबर): धान, मक्का, सोयाबीन, मूंग, भिंडी — जल निकासी पर ध्यान दें। रबी (नवंबर–मार्च): गेहूं, सरसों, चना, आलू, टमाटर — कोहरे में झुलसा रोग की जांच रखें। जायद (मार्च–जून): खीरा, तरबूज, मूंग — मल्चिंग व सुबह सिंचाई करें।",
        "source_name": "ICAR Seasonal Advisory",
        "source_url": "https://icar.org.in/",
    },
    {
        "slug": "post-harvest-handling",
        "category": "harvesting",
        "title_en": "Harvesting & Post-Harvest Storage Best Practices",
        "title_hi": "सही तुड़ाई और कटाई के बाद भंडारण के उपाय",
        "summary_en": "Reduce spoilage and improve mandi price realization after harvest.",
        "summary_hi": "उपज को सड़ने से बचाएं और मंडी में बेहतर दाम पाएं।",
        "content_en": "Harvest vegetables during cool morning hours, sort out bruised or diseased produce immediately so rot does not spread, use ventilated crates rather than tight plastic sacks, and follow dry cool storage guidelines.",
        "content_hi": "सब्जियों की तुड़ाई सुबह ठंडे समय में करें, खराब व दागी फल अलग रखें ताकि बाकी उपज न सड़े, हवादार क्रेट का उपयोग करें और सूखे-ठंडे स्थान पर भंडारण करें।",
        "source_name": "e-NAM / Directorate of Marketing",
        "source_url": "https://www.enam.gov.in/",
    },
]


def ensure_seed_articles(db: Session):
    existing_slugs = {row[0] for row in db.query(KnowledgeArticle.slug).all()}
    added = False
    for art in SEED_ARTICLES:
        if art["slug"] not in existing_slugs:
            db.add(KnowledgeArticle(**art))
            added = True
    if added:
        db.commit()


def _clean_guest_id(raw: Optional[str]) -> Optional[str]:
    return raw.strip()[:120] if raw and raw.strip() else None


def _actor_key(user: Optional[User], guest_id: Optional[str]) -> str:
    if user:
        return f"u:{user.id}"
    return f"g:{guest_id}" if guest_id else "anon"


# ============================================================
# 1. COMMUNITY ENHANCEMENTS (SAVES + CATEGORIES + NESTED REPLIES)
# ============================================================

class SavePostResponse(BaseModel):
    saved: bool
    post_id: int


class NestedReplyRequest(BaseModel):
    body: str = Field(..., min_length=2, max_length=2000)
    parent_reply_id: Optional[int] = None
    author_name: Optional[str] = Field(None, max_length=100)


@router.get("/api/community/categories")
def get_community_categories():
    return {"categories": COMMUNITY_CATEGORIES}


@router.post("/api/community/posts/{post_id}/save", response_model=SavePostResponse)
def toggle_save_community_post(
    post_id: int,
    x_guest_id: Optional[str] = Header(default=None),
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    post = db.query(CommunityPost).filter(CommunityPost.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found.")
    akey = _actor_key(user, _clean_guest_id(x_guest_id))
    existing = db.query(CommunitySave).filter(CommunitySave.actor_key == akey, CommunitySave.post_id == post_id).first()
    if existing:
        db.delete(existing)
        db.commit()
        return {"saved": False, "post_id": post_id}
    db.add(CommunitySave(actor_key=akey, post_id=post_id))
    db.commit()
    return {"saved": True, "post_id": post_id}


@router.post("/api/community/posts/{post_id}/nested-reply", status_code=status.HTTP_201_CREATED)
def add_nested_reply(
    post_id: int,
    payload: NestedReplyRequest,
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    post = db.query(CommunityPost).filter(CommunityPost.id == post_id, CommunityPost.status == "active").first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found.")
    if payload.parent_reply_id:
        parent = db.query(CommunityReply).filter(CommunityReply.id == payload.parent_reply_id, CommunityReply.post_id == post_id).first()
        if not parent:
            raise HTTPException(status_code=404, detail="Parent comment not found.")
    from .phase3_routes import _is_spam
    if _is_spam(payload.body):
        raise HTTPException(status_code=400, detail="Reply blocked by spam protection filter.")
    author = user.name if user else ((payload.author_name or "").strip() or "Kisan Member")
    rep = CommunityReply(
        post_id=post_id,
        parent_reply_id=payload.parent_reply_id,
        user_id=user.id if user else None,
        author_name=author[:120],
        body=payload.body.strip()[:2000],
    )
    db.add(rep)
    db.commit()
    db.refresh(rep)
    return {"id": rep.id, "parent_reply_id": rep.parent_reply_id, "author_name": rep.author_name, "body": rep.body}


# ============================================================
# 2. AGRICULTURAL EXPERT CONSULTATION (NO FAKE EXPERTS!)
# ============================================================

class ExpertCreateRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    qualification: str = Field(..., min_length=2, max_length=160)
    specialization: str = Field(..., min_length=2, max_length=180)
    languages: str = "hi,en"
    district: Optional[str] = Field(None, max_length=120)
    bio: Optional[str] = Field(None, max_length=1200)


class ExpertResponsePayload(BaseModel):
    expert_response: str = Field(..., min_length=5, max_length=3000)


@router.get("/api/experts")
def list_verified_experts(db: Session = Depends(get_db)):
    rows = db.query(ExpertProfile).filter(ExpertProfile.is_verified.is_(True)).order_by(ExpertProfile.name).all()
    return {
        "count": len(rows),
        "experts": [
            {
                "id": e.id,
                "name": e.name,
                "qualification": e.qualification,
                "specialization": e.specialization,
                "languages": e.languages,
                "district": e.district,
                "bio": e.bio,
                "is_verified": e.is_verified,
            }
            for e in rows
        ],
    }


@router.post("/api/experts/apply", status_code=status.HTTP_201_CREATED)
def apply_as_expert(
    payload: ExpertCreateRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    existing = db.query(ExpertProfile).filter(ExpertProfile.user_id == user.id).first()
    if existing:
        raise HTTPException(status_code=409, detail="An expert profile application already exists for this account.")
    ep = ExpertProfile(
        user_id=user.id,
        name=payload.name.strip(),
        qualification=payload.qualification.strip(),
        specialization=payload.specialization.strip(),
        languages=payload.languages.strip(),
        district=(payload.district or "").strip() or None,
        bio=(payload.bio or "").strip() or None,
        is_verified=False,  # Must be verified by Admin before appearing publicly!
    )
    db.add(ep)
    db.commit()
    db.refresh(ep)
    return {"id": ep.id, "is_verified": ep.is_verified, "status": "pending_admin_verification"}


@router.post("/api/consultations", status_code=status.HTTP_201_CREATED)
async def submit_consultation(
    crop_name: str = Form(...),
    question: str = Form(...),
    expert_id: Optional[int] = Form(None),
    file: Optional[UploadFile] = File(None),
    x_guest_id: Optional[str] = Header(default=None),
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    saved_filename = None
    if file and file.filename:
        raw = await file.read()
        try:
            img, _fmt = validate_and_open_image(raw, file.filename)
            saved_filename = save_optimized_image(img)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc))

    guest_id = None if user else _clean_guest_id(x_guest_id)
    rec = ExpertConsultation(
        user_id=user.id if user else None,
        guest_id=guest_id,
        expert_id=expert_id,
        crop_name=crop_name.strip()[:120],
        question=question.strip()[:2500],
        image_filename=saved_filename,
        status="open",
    )
    db.add(rec)
    db.commit()
    db.refresh(rec)
    return {"id": rec.id, "status": rec.status, "crop_name": rec.crop_name}


@router.get("/api/consultations")
def list_my_consultations(
    x_guest_id: Optional[str] = Header(default=None),
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    q = db.query(ExpertConsultation)
    guest_id = _clean_guest_id(x_guest_id)
    if user and user.role == "admin":
        pass
    elif user:
        q = q.filter(ExpertConsultation.user_id == user.id)
    elif guest_id:
        q = q.filter(ExpertConsultation.user_id.is_(None), ExpertConsultation.guest_id == guest_id)
    else:
        return {"count": 0, "consultations": []}

    rows = q.order_by(desc(ExpertConsultation.created_at)).limit(50).all()
    return {
        "count": len(rows),
        "consultations": [
            {
                "id": r.id,
                "crop_name": r.crop_name,
                "question": r.question,
                "image_url": f"/uploads/{r.image_filename}" if r.image_filename else None,
                "status": r.status,
                "expert_response": r.expert_response,
                "responded_at": r.responded_at.isoformat() if r.responded_at else None,
                "created_at": r.created_at.isoformat() if r.created_at else None,
            }
            for r in rows
        ],
    }


@router.get("/api/admin/experts")
def admin_list_experts(_admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    rows = db.query(ExpertProfile).order_by(desc(ExpertProfile.created_at)).all()
    return {
        "experts": [
            {
                "id": e.id,
                "name": e.name,
                "qualification": e.qualification,
                "specialization": e.specialization,
                "district": e.district,
                "is_verified": e.is_verified,
            }
            for e in rows
        ]
    }


@router.post("/api/admin/experts", status_code=status.HTTP_201_CREATED)
def admin_add_expert(payload: ExpertCreateRequest, _admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    ep = ExpertProfile(
        name=payload.name.strip(),
        qualification=payload.qualification.strip(),
        specialization=payload.specialization.strip(),
        languages=payload.languages.strip(),
        district=(payload.district or "").strip() or None,
        bio=(payload.bio or "").strip() or None,
        is_verified=True,
    )
    db.add(ep)
    db.commit()
    db.refresh(ep)
    return {"id": ep.id, "is_verified": ep.is_verified}


@router.patch("/api/admin/experts/{expert_id}/verify")
def admin_verify_expert(
    expert_id: int,
    verified: bool = Query(True),
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    ep = db.query(ExpertProfile).filter(ExpertProfile.id == expert_id).first()
    if not ep:
        raise HTTPException(status_code=404, detail="Expert profile not found.")
    ep.is_verified = verified
    db.commit()
    return {"id": ep.id, "is_verified": ep.is_verified}


@router.post("/api/admin/consultations/{cid}/respond")
def admin_respond_consultation(
    cid: int,
    payload: ExpertResponsePayload,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    rec = db.query(ExpertConsultation).filter(ExpertConsultation.id == cid).first()
    if not rec:
        raise HTTPException(status_code=404, detail="Consultation not found.")
    rec.expert_response = payload.expert_response.strip()
    rec.status = "answered"
    rec.responded_at = datetime.now(timezone.utc)
    # Notify the farmer
    if rec.user_id or rec.guest_id:
        db.add(Notification(
            user_id=rec.user_id,
            guest_id=None if rec.user_id else rec.guest_id,
            notif_type="expert",
            title="विशेषज्ञ का उत्तर मिला / Expert Response Received",
            message=f"Your consultation for {rec.crop_name} has been answered.",
            link_path="/ecosystem",
            dedup_key=f"expert-reply-{rec.id}",
        ))
    db.commit()
    return {"id": rec.id, "status": rec.status}


# ============================================================
# 3. MULTI-FARM MANAGEMENT (FARMS, FIELDS, EXPENSES)
# ============================================================

class FarmCreateRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=140)
    location: Optional[str] = Field(None, max_length=160)
    total_area_acres: Optional[float] = Field(None, ge=0, le=50000)
    soil_type: Optional[str] = Field(None, max_length=60)
    notes: Optional[str] = Field(None, max_length=1000)


class FieldCreateRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    area_acres: Optional[float] = Field(None, ge=0, le=50000)
    current_crop: Optional[str] = Field(None, max_length=120)
    growing_stage: Optional[str] = Field(None, max_length=60)
    sowing_date: Optional[str] = Field(None, max_length=20)


class ExpenseCreateRequest(BaseModel):
    category: str = Field(..., pattern="^(seed|fertilizer|irrigation|labor|equipment|other)$")
    amount_inr: float = Field(..., gt=0, le=10000000)
    description: Optional[str] = Field(None, max_length=240)
    expense_date: Optional[str] = Field(None, max_length=20)


def _farm_ok(farm: Farm, user: Optional[User], guest_id: Optional[str]) -> bool:
    if user and user.role == "admin":
        return True
    if farm.user_id is not None:
        return user is not None and farm.user_id == user.id
    return bool(farm.guest_id and guest_id and farm.guest_id == guest_id)


def _serialize_farm(f: Farm) -> dict[str, Any]:
    total_exp = round(sum(e.amount_inr for e in f.expenses), 2)
    by_cat = Counter()
    for e in f.expenses:
        by_cat[e.category] += e.amount_inr
    return {
        "id": f.id,
        "name": f.name,
        "location": f.location,
        "total_area_acres": f.total_area_acres,
        "soil_type": f.soil_type,
        "notes": f.notes,
        "total_expenses_inr": total_exp,
        "expense_by_category": {k: round(v, 2) for k, v in by_cat.items()},
        "fields": [
            {
                "id": fl.id,
                "name": fl.name,
                "area_acres": fl.area_acres,
                "current_crop": fl.current_crop,
                "growing_stage": fl.growing_stage,
                "sowing_date": fl.sowing_date,
            }
            for fl in f.fields
        ],
        "expenses": [
            {
                "id": ex.id,
                "category": ex.category,
                "amount_inr": ex.amount_inr,
                "description": ex.description,
                "expense_date": ex.expense_date,
            }
            for ex in sorted(f.expenses, key=lambda x: x.created_at or datetime.min.replace(tzinfo=timezone.utc), reverse=True)
        ],
        "created_at": f.created_at.isoformat() if f.created_at else None,
    }


@router.get("/api/farms")
def list_farms(
    x_guest_id: Optional[str] = Header(default=None),
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    guest_id = _clean_guest_id(x_guest_id)
    q = db.query(Farm)
    if user:
        q = q.filter(Farm.user_id == user.id)
    elif guest_id:
        q = q.filter(Farm.user_id.is_(None), Farm.guest_id == guest_id)
    else:
        return {"count": 0, "farms": []}
    farms = q.order_by(desc(Farm.created_at)).all()
    return {"count": len(farms), "farms": [_serialize_farm(f) for f in farms]}


@router.post("/api/farms", status_code=status.HTTP_201_CREATED)
def create_farm(
    payload: FarmCreateRequest,
    x_guest_id: Optional[str] = Header(default=None),
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    guest_id = None if user else _clean_guest_id(x_guest_id)
    if not user and not guest_id:
        raise HTTPException(status_code=400, detail="Missing session identifier.")
    f = Farm(
        user_id=user.id if user else None,
        guest_id=guest_id,
        name=payload.name.strip(),
        location=(payload.location or "").strip() or None,
        total_area_acres=payload.total_area_acres,
        soil_type=(payload.soil_type or "").strip() or None,
        notes=(payload.notes or "").strip() or None,
    )
    db.add(f)
    db.commit()
    db.refresh(f)
    return _serialize_farm(f)


@router.post("/api/farms/{farm_id}/fields", status_code=status.HTTP_201_CREATED)
def add_farm_field(
    farm_id: int,
    payload: FieldCreateRequest,
    x_guest_id: Optional[str] = Header(default=None),
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    f = db.query(Farm).filter(Farm.id == farm_id).first()
    if not f:
        raise HTTPException(status_code=404, detail="Farm not found.")
    if not _farm_ok(f, user, _clean_guest_id(x_guest_id)):
        raise HTTPException(status_code=403, detail="Not authorized.")
    fl = FarmField(farm_id=farm_id, **payload.model_dump())
    db.add(fl)
    db.commit()
    db.refresh(f)
    return _serialize_farm(f)


@router.post("/api/farms/{farm_id}/expenses", status_code=status.HTTP_201_CREATED)
def add_farm_expense(
    farm_id: int,
    payload: ExpenseCreateRequest,
    x_guest_id: Optional[str] = Header(default=None),
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    f = db.query(Farm).filter(Farm.id == farm_id).first()
    if not f:
        raise HTTPException(status_code=404, detail="Farm not found.")
    if not _farm_ok(f, user, _clean_guest_id(x_guest_id)):
        raise HTTPException(status_code=403, detail="Not authorized.")
    ex = FarmExpense(farm_id=farm_id, **payload.model_dump())
    db.add(ex)
    db.commit()
    db.refresh(f)
    return _serialize_farm(f)


@router.delete("/api/farms/{farm_id}")
def delete_farm(
    farm_id: int,
    x_guest_id: Optional[str] = Header(default=None),
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    f = db.query(Farm).filter(Farm.id == farm_id).first()
    if not f:
        raise HTTPException(status_code=404, detail="Farm not found.")
    if not _farm_ok(f, user, _clean_guest_id(x_guest_id)):
        raise HTTPException(status_code=403, detail="Not authorized.")
    db.delete(f)
    db.commit()
    return {"deleted": True, "id": farm_id}


# ============================================================
# 4. SEARCHABLE KNOWLEDGE LIBRARY
# ============================================================

class ArticleCreateRequest(BaseModel):
    slug: str = Field(..., min_length=3, max_length=120)
    category: str = Field(..., min_length=2, max_length=40)
    title_en: str = Field(..., min_length=3, max_length=200)
    title_hi: str = Field(..., min_length=3, max_length=200)
    summary_en: str = Field(..., min_length=5, max_length=500)
    summary_hi: str = Field(..., min_length=5, max_length=500)
    content_en: str = Field(..., min_length=10, max_length=6000)
    content_hi: str = Field(..., min_length=10, max_length=6000)
    source_name: Optional[str] = None
    source_url: Optional[str] = None


@router.get("/api/knowledge")
def list_knowledge_articles(
    lang: str = Query("hi"),
    category: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    x_guest_id: Optional[str] = Header(default=None),
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    ensure_seed_articles(db)
    use_hi = normalize_lang(lang) != "en"
    akey = _actor_key(user, _clean_guest_id(x_guest_id))
    saved_ids = {s.article_id for s in db.query(SavedArticle).filter(SavedArticle.actor_key == akey).all()}

    q = db.query(KnowledgeArticle).filter(KnowledgeArticle.is_published.is_(True))
    if category and category.strip():
        q = q.filter(KnowledgeArticle.category == category.strip().lower())
    rows = q.order_by(KnowledgeArticle.id).all()
    needle = (search or "").strip().lower()
    items = []
    for a in rows:
        title = a.title_hi if use_hi else a.title_en
        summary = a.summary_hi if use_hi else a.summary_en
        content = a.content_hi if use_hi else a.content_en
        if needle and needle not in title.lower() and needle not in summary.lower() and needle not in a.category.lower():
            continue
        items.append({
            "id": a.id,
            "slug": a.slug,
            "category": a.category,
            "title": title,
            "summary": summary,
            "content": content,
            "source_name": a.source_name,
            "source_url": a.source_url,
            "is_saved": a.id in saved_ids,
        })
    return {"count": len(items), "articles": items}


@router.post("/api/knowledge/{article_id}/save")
def toggle_save_article(
    article_id: int,
    x_guest_id: Optional[str] = Header(default=None),
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    art = db.query(KnowledgeArticle).filter(KnowledgeArticle.id == article_id).first()
    if not art:
        raise HTTPException(status_code=404, detail="Article not found.")
    akey = _actor_key(user, _clean_guest_id(x_guest_id))
    ex = db.query(SavedArticle).filter(SavedArticle.actor_key == akey, SavedArticle.article_id == article_id).first()
    if ex:
        db.delete(ex)
        db.commit()
        return {"saved": False, "article_id": article_id}
    db.add(SavedArticle(actor_key=akey, article_id=article_id))
    db.commit()
    return {"saved": True, "article_id": article_id}


@router.post("/api/admin/knowledge", status_code=status.HTTP_201_CREATED)
def admin_create_article(
    payload: ArticleCreateRequest,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    if db.query(KnowledgeArticle).filter(KnowledgeArticle.slug == payload.slug.strip()).first():
        raise HTTPException(status_code=409, detail="An article with this slug already exists.")
    art = KnowledgeArticle(**payload.model_dump())
    db.add(art)
    db.commit()
    db.refresh(art)
    return {"id": art.id, "slug": art.slug}


# ============================================================
# 5. HONEST FARM PLANNING CALCULATORS (ICAR-RANGE ESTIMATES)
# ============================================================

# General indicative reference ranges (per acre) — ALWAYS paired with Soil Health Card disclaimer!
CROP_REF_TABLE = {
    "tomato": {"n": 48, "p": 24, "k": 24, "yield_q_acre": (80, 140), "water_interval_days": (4, 6), "season": "Rabi / Kharif / Zaid"},
    "potato": {"n": 60, "p": 32, "k": 40, "yield_q_acre": (70, 120), "water_interval_days": (7, 10), "season": "Rabi"},
    "bell_pepper": {"n": 40, "p": 20, "k": 20, "yield_q_acre": (40, 80), "water_interval_days": (4, 6), "season": "Rabi / Mild summer"},
    "wheat": {"n": 48, "p": 24, "k": 16, "yield_q_acre": (16, 22), "water_interval_days": (18, 22), "season": "Rabi"},
    "rice": {"n": 48, "p": 24, "k": 24, "yield_q_acre": (18, 26), "water_interval_days": (3, 5), "season": "Kharif"},
}


class CalcRequest(BaseModel):
    crop: str = "tomato"
    area_acres: float = Field(1.0, gt=0, le=5000)
    soil_type: str = "Loamy"
    language: str = "hi"


@router.post("/api/tools/plan")
def farm_planning_calculator(payload: CalcRequest):
    crop_key = payload.crop.strip().lower()
    ref = CROP_REF_TABLE.get(crop_key, CROP_REF_TABLE["tomato"])
    area = float(payload.area_acres)
    soil_factor = 0.85 if payload.soil_type.lower() == "sandy" else 1.15 if payload.soil_type.lower() == "clay" else 1.0
    w_low = max(2, round(ref["water_interval_days"][0] * soil_factor))
    w_high = max(w_low + 1, round(ref["water_interval_days"][1] * soil_factor))
    hi = normalize_lang(payload.language) != "en"

    return {
        "crop": crop_key,
        "area_acres": area,
        "fertilizer_estimate_kg": {
            "nitrogen_n": round(ref["n"] * area, 1),
            "phosphorus_p2o5": round(ref["p"] * area, 1),
            "potassium_k2o": round(ref["k"] * area, 1),
        },
        "irrigation_plan": {
            "recommended_interval_days": f"{w_low}–{w_high}",
            "note": (
                "सुबह ड्रिप/जड़ में सिंचाई करें और बारिश होने पर सिंचाई टाल दें।"
                if hi else
                "Prefer morning drip/root-zone irrigation and skip irrigation when rainfall occurs."
            ),
        },
        "yield_estimate_quintals": {
            "low": round(ref["yield_q_acre"][0] * area, 1),
            "high": round(ref["yield_q_acre"][1] * area, 1),
        },
        "season": ref["season"],
        "disclaimer": (
            "ये केवल सामान्य संदर्भ अनुमान हैं। सटीक खाद व पैदावार आपकी Soil Health Card रिपोर्ट, किस्म और मौसम पर निर्भर करती है।"
            if hi else
            "These are general planning estimates only — actual fertilizer doses and yields depend on your Soil Health Card test, seed variety, and weather."
        ),
    }


@router.get("/api/tools/crop-calendar")
def get_crop_calendar(lang: str = Query("hi")):
    hi = normalize_lang(lang) != "en"
    return {
        "calendar": [
            {
                "season": "Kharif (खरीफ)" if hi else "Kharif",
                "months": "June – October",
                "crops": ["Rice / धान", "Maize / मक्का", "Soybean / सोयाबीन", "Moong / मूंग", "Okra / भिंडी"],
                "tip": "अच्छी जल निकासी रखें और नमी वाले मौसम में फफूंद रोग की निगरानी करें।" if hi else "Prioritize field drainage and weekly fungal disease scouting.",
            },
            {
                "season": "Rabi (रबी)" if hi else "Rabi",
                "months": "November – March",
                "crops": ["Wheat / गेहूं", "Mustard / सरसों", "Potato / आलू", "Tomato / टमाटर", "Chickpea / चना"],
                "tip": "कोहरे में आलू व टमाटर पर लेट ब्लाइट (पछेती झुलसा) की नियमित जांच करें।" if hi else "Scout potato and tomato closely for late blight during cool foggy spells.",
            },
            {
                "season": "Zaid (जायद)" if hi else "Zaid",
                "months": "March – June",
                "crops": ["Cucumber / खीरा", "Watermelon / तरबूज", "Muskmelon / खरबूजा", "Moong / मूंग"],
                "tip": "गर्मी में मल्चिंग और सुबह ड्रिप सिंचाई से पानी बचाएं।" if hi else "Use mulch and morning drip irrigation to beat summer heat stress.",
            },
        ]
    }


# ============================================================
# 6. ADMIN BROADCAST NOTIFICATION
# ============================================================

class BroadcastRequest(BaseModel):
    notif_type: str = Field("announcement", pattern="^(weather|disease|season|scheme|announcement)$")
    title: str = Field(..., min_length=3, max_length=180)
    message: str = Field(..., min_length=5, max_length=1000)
    link_path: Optional[str] = Field("/schemes", max_length=120)


@router.post("/api/admin/notifications/broadcast", status_code=status.HTTP_201_CREATED)
def admin_broadcast_notification(
    payload: BroadcastRequest,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    users = db.query(User).filter(User.is_active.is_(True)).all()
    count = 0
    for u in users:
        db.add(Notification(
            user_id=u.id,
            notif_type=payload.notif_type,
            title=payload.title.strip(),
            message=payload.message.strip(),
            link_path=payload.link_path,
        ))
        count += 1
    db.commit()
    return {"sent_to_users": count}


# ============================================================
# 7. PRIVACY-COMPLIANT ACCOUNT DELETION
# ============================================================

class DeleteAccountRequest(BaseModel):
    password: Optional[str] = None
    confirm_text: str = Field(..., pattern="^DELETE$")


@router.delete("/api/auth/account")
def delete_my_account(
    payload: DeleteAccountRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if current_user.auth_provider == "local":
        if not payload.password or not verify_password(payload.password, current_user.password_hash):
            raise HTTPException(status_code=403, detail="Password confirmation failed.")

    # Clean up owned scan files from disk
    user_scans = db.query(Scan).filter(Scan.user_id == current_user.id).all()
    for sc in user_scans:
        p = UPLOAD_DIR / sc.image_filename
        if p.is_file():
            try:
                p.unlink()
            except OSError:
                pass

    # Delete owned records cleanly
    db.query(SoilReport).filter(SoilReport.user_id == current_user.id).delete()
    db.query(Notification).filter(Notification.user_id == current_user.id).delete()
    db.query(NotificationPreference).filter(NotificationPreference.user_id == current_user.id).delete()
    db.query(DeviceToken).filter(DeviceToken.user_id == current_user.id).delete()
    db.query(ExpertConsultation).filter(ExpertConsultation.user_id == current_user.id).delete()
    for fm in db.query(Farm).filter(Farm.user_id == current_user.id).all():
        db.delete(fm)
    for cr in db.query(CropRecord).filter(CropRecord.user_id == current_user.id).all():
        db.delete(cr)

    db.delete(current_user)
    db.commit()
    return {"deleted": True, "message": "Your account and associated personal records have been permanently deleted."}
