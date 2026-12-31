"""KRISHI DOCTOR - Production FastAPI Backend (Phase 2)."""

import json
import logging
import os
import time
import uuid
from collections import Counter, defaultdict
from contextlib import asynccontextmanager
from typing import Any, Optional

from fastapi import Depends, FastAPI, File, Form, Header, HTTPException, Query, Request, Response, UploadFile, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from sqlalchemy import desc, func, or_, text
from sqlalchemy.orm import Session

logger = logging.getLogger("krishi_doctor")
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

from .assistant_service import generate_assistant_reply
from .auth import (
    create_access_token,
    get_current_user,
    get_optional_user,
    hash_password,
    require_admin,
    verify_google_id_token,
    verify_password,
)
from .config import (
    CORS_ORIGINS,
    GEMINI_API_KEY,
    GOOGLE_CLIENT_ID,
    IS_PRODUCTION,
    MAX_UPLOAD_MB,
    PRIVATE_UPLOAD_DIR,
    SUPPORTED_LANGUAGES,
    UPLOAD_DIR,
    normalize_lang,
)
from .rate_limit import extract_client_identity, rate_limiter
from .database import get_db, get_db_dialect, init_db
from .disease_kb import (
    DISEASE_PROFILES,
    build_base_report,
    get_crop_name,
    get_disclaimer,
    get_disease_name,
)
from .ml_service import (
    get_model_status,
    load_model,
    predict_leaf_image,
    save_optimized_image,
    validate_and_open_image,
)
from .models import ChatMessage, ContactMessage, ModelVersion, Scan, SystemLog, User
from .pdf_service import generate_scan_pdf
from .catalog_routes import router as catalog_router
from .expert_network_routes import router as expert_network_router
from .global_catalog_seed import ensure_global_catalog_seed
from .govt_seed import ensure_govt_seed
from .mandi_and_schemes_routes import router as mandi_schemes_router
from .nearby_stores_routes import router as nearby_stores_router
from .wave23_routes import router as wave23_router
from .wave23_seed import ensure_wave23_seed
from .wave45_routes import router as wave45_router
from .wave45_seed import ensure_wave45_seed
from .wave6a_routes import router as wave6a_router
from .wave6b_routes import router as wave6b_router
from .wave6c_routes import router as wave6c_router
from .wave6d_routes import router as wave6d_router
from .wave6e_routes import router as wave6e_router
from .wave6f_routes import router as wave6f_router
from .wave6g_routes import router as wave6g_router
from .wave6h_routes import router as wave6h_router
from .wave6i_routes import router as wave6i_router
from .wave6j_routes import router as wave6j_router
from .wave6k_routes import router as wave6k_router
from .wave6l_routes import router as wave6l_router
from .pan_india_routes import router as pan_india_router
from .paid_consult_routes import get_or_create_commission, router as paid_consult_router
from .phase3_routes import router as phase3_router
from .phase3_services import build_leaf_intelligence
from .phase6_routes import ensure_seed_articles, router as phase6_router
from .schemas import (
    AdminUserStatusRequest,
    AuthResponse,
    ChatRequest,
    ContactRequest,
    GoogleAuthRequest,
    LoginRequest,
    ProfileUpdateRequest,
    RegisterRequest,
    SaveScanRequest,
    UserResponse,
)
from .translator import maybe_translate_report
from .weather_adapter import compute_disease_risk, fetch_location_and_weather, fetch_weather_by_coords

SERVER_STARTED_AT = time.time()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    try:
        from .database import SessionLocal
        with SessionLocal() as seed_db:
            from sqlalchemy.exc import IntegrityError

            for step_name, step_fn in (
                ("seed_articles", ensure_seed_articles),
                ("govt_seed", ensure_govt_seed),
                ("mandi_commission", get_or_create_commission),
                ("global_catalog", ensure_global_catalog_seed),
                ("wave23_seed", ensure_wave23_seed),
                ("wave45_seed", ensure_wave45_seed),
            ):
                try:
                    step_fn(seed_db)
                except IntegrityError:
                    seed_db.rollback()
                    logger.info("Seed step '%s' skipped duplicate rows already present.", step_name)
                except Exception as step_exc:
                    seed_db.rollback()
                    logger.warning("Seed step '%s' warning: %s", step_name, step_exc)
            # Secure env-only admin bootstrap (never hardcodes passwords in code!)
            adm_id = os.getenv("ADMIN_ID", "").strip()
            adm_pw = os.getenv("ADMIN_PASSWORD", "")
            if adm_id and len(adm_pw) >= 8:
                adm_email = adm_id.lower() if "@" in adm_id else f"{adm_id.lower()}@admin.krishidoctor"
                existing_adm = seed_db.query(User).filter(
                    (User.email == adm_email) | ((User.role == "admin") & (User.name == adm_id))
                ).first()
                if not existing_adm:
                    seed_db.add(User(
                        name=adm_id,
                        email=adm_email,
                        password_hash=hash_password(adm_pw),
                        auth_provider="local",
                        role="admin",
                        is_active=True,
                        preferred_language="hi",
                    ))
                    seed_db.commit()
                    logger.info("Bootstrapped admin account for ID '%s' from environment.", adm_id)
    except Exception as exc:
        logger.warning("Seed warning: %s", exc)
    try:
        load_model()
    except Exception as exc:
        logger.warning("Model preload warning: %s", exc)
    if os.getenv("ENV", "development").lower() == "production" and "change-in-production" in os.getenv("JWT_SECRET_KEY", "change-in-production"):
        logger.critical("SECURITY WARNING: Set a strong JWT_SECRET_KEY in production!")
    yield


app = FastAPI(
    title="KRISHI DOCTOR API",
    description="Multilingual AI Crop Disease Detection, Live Expert Network & Smart Farming Backend (v3.0)",
    version="3.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    path = str(request.url.path)
    # SEC-003: Bounded, user-aware, Redis-ready rate limiting across auth, uploads, AI & RAG endpoints
    if request.method == "POST":
        rule = rate_limiter.match_rule(path)
        if rule is not None:
            bucket, max_req, win_s = rule
            identity = extract_client_identity(request)
            allowed, retry_after = rate_limiter.check(f"{bucket}:{identity}", max_req, win_s)
            if not allowed:
                return JSONResponse(
                    status_code=429,
                    content={"detail": "Rate limit exceeded. Please wait before retrying."},
                    headers={"Retry-After": str(retry_after)},
                )

    try:
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = "camera=(self), microphone=(self), geolocation=(self)"
        if IS_PRODUCTION or request.headers.get("x-forwarded-proto") == "https":
            response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        if response.status_code >= 500:
            try:
                from .database import SessionLocal
                with SessionLocal() as log_db:
                    log_db.add(SystemLog(level="ERROR", path=path[:200], message=f"HTTP {response.status_code}"))
                    log_db.commit()
            except Exception:
                pass
        return response
    except Exception as exc:
        logger.exception("Unhandled error on %s", path)
        try:
            from .database import SessionLocal
            with SessionLocal() as log_db:
                log_db.add(SystemLog(level="ERROR", path=path[:200], message=type(exc).__name__))
                log_db.commit()
        except Exception:
            pass
        # Never expose internal stack traces to clients
        return JSONResponse(status_code=500, content={"detail": "An internal error occurred. Please try again."})


app.include_router(phase3_router)
app.include_router(phase6_router)
app.include_router(expert_network_router)
app.include_router(paid_consult_router)
app.include_router(mandi_schemes_router)
app.include_router(nearby_stores_router)
app.include_router(catalog_router)
app.include_router(wave23_router)
app.include_router(wave45_router)
app.include_router(wave6a_router)
app.include_router(wave6b_router)
app.include_router(wave6c_router)
app.include_router(wave6d_router)
app.include_router(wave6e_router)
app.include_router(wave6f_router)
app.include_router(wave6g_router)
app.include_router(wave6h_router)
app.include_router(wave6i_router)
app.include_router(wave6j_router)
app.include_router(wave6k_router)
app.include_router(wave6l_router)
app.include_router(pan_india_router)


UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
PRIVATE_UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


def _is_sensitive_filename(filename: str, db: Session) -> bool:
    """Return True if filename belongs to an expert certificate or private consultation PDF."""
    from .models import ConsultationMessage, ExpertProfile

    if db.query(ExpertProfile.id).filter(ExpertProfile.certificate_filename == filename).first():
        return True
    if db.query(ConsultationMessage.id).filter(
        ConsultationMessage.attachment_filename == filename,
        ConsultationMessage.msg_type == "pdf",
    ).first():
        return True
    return False


@app.get("/api/files/private/{filename}")
def get_private_file(
    filename: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """SEC-001: Authenticated & authorized download for expert certificates & consultation PDFs."""
    from pathlib import Path as _Path
    from .models import ConsultationMessage, ExpertConsultation, ExpertProfile
    from .storage_service import get_private_presigned_url

    safe_name = _Path(filename).name
    if not safe_name or safe_name != filename or ".." in filename or "/" in filename or "\\" in filename:
        raise HTTPException(status_code=400, detail="Invalid filename.")

    allowed = current_user.role == "admin"
    if not allowed:
        ep = db.query(ExpertProfile).filter(ExpertProfile.certificate_filename == safe_name).first()
        if ep and ep.user_id == current_user.id:
            allowed = True
    if not allowed:
        msg = db.query(ConsultationMessage).filter(ConsultationMessage.attachment_filename == safe_name).first()
        if msg:
            cons = db.query(ExpertConsultation).filter(ExpertConsultation.id == msg.consultation_id).first()
            if cons:
                ep_c = db.query(ExpertProfile).filter(ExpertProfile.id == cons.expert_id).first() if cons.expert_id else None
                if cons.user_id == current_user.id or (ep_c and ep_c.user_id == current_user.id):
                    allowed = True
    if not allowed:
        raise HTTPException(status_code=403, detail="Not authorized to access this private document.")

    presigned = get_private_presigned_url(safe_name)
    if presigned:
        from fastapi.responses import RedirectResponse
        return RedirectResponse(url=presigned, status_code=307)

    # Check PRIVATE_UPLOAD_DIR first, then legacy UPLOAD_DIR location (read-only backwards compat)
    for base in (PRIVATE_UPLOAD_DIR, UPLOAD_DIR):
        base_res = base.resolve()
        candidate = (base_res / safe_name).resolve()
        try:
            candidate.relative_to(base_res)
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid file path.")
        if candidate.is_file():
            return FileResponse(str(candidate))
    raise HTTPException(status_code=404, detail="Private document not found.")


@app.get("/uploads/{filepath:path}")
def serve_public_upload(filepath: str, db: Session = Depends(get_db)):
    """SEC-001: Serve public crop/avatar media ONLY — block traversal, private/, certificates & PDFs."""
    from pathlib import Path as _Path

    if not filepath or ".." in filepath or "\\" in filepath or filepath.startswith("private/"):
        raise HTTPException(status_code=403, detail="Access denied.")
    safe_name = _Path(filepath).name
    if safe_name != filepath:
        raise HTTPException(status_code=403, detail="Access denied.")
    if safe_name.lower().endswith(".pdf") or _is_sensitive_filename(safe_name, db):
        raise HTTPException(status_code=403, detail="Private documents require authentication via /api/files/private/.")

    base_res = UPLOAD_DIR.resolve()
    candidate = (base_res / safe_name).resolve()
    try:
        candidate.relative_to(base_res)
    except ValueError:
        raise HTTPException(status_code=403, detail="Access denied.")
    if not candidate.is_file():
        raise HTTPException(status_code=404, detail="File not found.")
    return FileResponse(str(candidate))


def _clean_guest_id(raw: Optional[str]) -> Optional[str]:
    if not raw:
        return None
    cleaned = raw.strip()[:120]
    return cleaned if cleaned else None


def _can_access_scan(scan: Scan, user: Optional[User], guest_id: Optional[str]) -> bool:
    if user and user.role == "admin":
        return True
    if scan.user_id is not None:
        return user is not None and scan.user_id == user.id
    # SEC-006: Guest scans strictly require matching non-null guest_id (no anonymous IDOR on legacy rows)
    if scan.guest_id:
        return guest_id is not None and scan.guest_id == guest_id
    return False


def _scope_scan_query(q, user: Optional[User], guest_id: Optional[str]):
    if user:
        return q.filter(Scan.user_id == user.id)
    if guest_id:
        return q.filter(Scan.user_id.is_(None), Scan.guest_id == guest_id)
    return q.filter(Scan.id == -1)  # Never leak other users' scans to anonymous requests without guest id


def _serialize_scan(scan: Scan, lang: Optional[str] = None) -> dict[str, Any]:
    use_lang = normalize_lang(lang or scan.report_language)
    top_preds = json.loads(scan.top_predictions_json or "[]")
    for item in top_preds:
        ck = item.get("class_key", "")
        item["disease_name"] = get_disease_name(ck, use_lang)
        prof = DISEASE_PROFILES.get(ck)
        if prof:
            item["crop_key"] = prof["crop_key"]
            item["crop_name"] = get_crop_name(prof["crop_key"], use_lang)

    quality_flags = json.loads(scan.quality_flags_json or "{}")
    weather = json.loads(scan.weather_json) if scan.weather_json else None
    risk_reasons = json.loads(scan.risk_reasons_json or "[]")

    if scan.prediction_key and scan.status in {"healthy", "diseased"}:
        report = build_base_report(scan.prediction_key, use_lang)
        report = maybe_translate_report(scan.prediction_key, use_lang, report)
    else:
        report = json.loads(scan.report_json or "{}")
        report["disclaimer"] = get_disclaimer(use_lang)

    detected_crop_key = quality_flags.get("detected_crop_key")
    detected_crop_name = get_crop_name(detected_crop_key, use_lang) if detected_crop_key else None
    leaf_intel = build_leaf_intelligence(quality_flags, scan.crop_key or detected_crop_key, scan.status)

    return {
        "id": scan.id,
        "user_id": scan.user_id,
        "image_filename": scan.image_filename,
        "image_url": f"/uploads/{scan.image_filename}",
        "status": scan.status,
        "is_healthy": scan.is_healthy,
        "is_supported_plant": scan.is_supported_plant,
        "crop_key": scan.crop_key,
        "crop_name": get_crop_name(scan.crop_key, use_lang) if scan.crop_key else (report.get("crop_name") or detected_crop_name),
        "detected_crop_key": detected_crop_key,
        "detected_crop_name": detected_crop_name,
        "detected_crop_confidence": quality_flags.get("detected_crop_confidence"),
        "leaf_intelligence": leaf_intel,
        "prediction_key": scan.prediction_key,
        "disease_name": get_disease_name(scan.prediction_key, use_lang) if scan.prediction_key else (report.get("disease_name") or None),
        "category": scan.category,
        "confidence": round(float(scan.confidence), 4),
        "confidence_pct": round(float(scan.confidence) * 100.0, 1),
        "entropy": scan.entropy,
        "top_predictions": top_preds,
        "quality_flags": quality_flags,
        "severity_estimate": scan.severity_estimate,
        "severity_level": scan.severity_level,
        "location_name": scan.location_name,
        "weather": weather,
        "risk_level": scan.risk_level,
        "risk_reasons": risk_reasons,
        "report_language": use_lang,
        "report": report,
        "model_version_id": scan.model_version_id,
        "model_version": get_model_status().get("model_version", "v2.0-effv2s-int8-30c"),
        "is_saved": scan.is_saved,
        "created_at": scan.created_at.isoformat() if scan.created_at else None,
    }


# ============================================================
# SYSTEM & METADATA
# ============================================================

@app.api_route("/", methods=["GET", "HEAD"])
def root():
    return {
        "service": "KRISHI DOCTOR API",
        "version": "3.0.0",
        "status": "ok",
        "health": "/api/health",
        "docs": "/docs",
    }


@app.get("/api/health")
def health_check(db: Session = Depends(get_db)):
    model_info = get_model_status()
    db_ok = True
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        db_ok = False
    storage_ok = UPLOAD_DIR.is_dir()
    overall = "ok" if (db_ok and model_info.get("loaded") and storage_ok) else "degraded"
    return {
        "status": overall,
        "service": "KRISHI DOCTOR API",
        "version": "3.0.0",
        "uptime_seconds": round(time.time() - SERVER_STARTED_AT, 1),
        "database": get_db_dialect(),
        "database_healthy": db_ok,
        "storage_healthy": storage_ok,
        "model": model_info,
        "integrations": {
            "google_signin_configured": bool(GOOGLE_CLIENT_ID),
            "gemini_assistant_configured": bool(GEMINI_API_KEY),
            "weather_api": "Open-Meteo (live, no key required)",
        },
        "max_upload_mb": MAX_UPLOAD_MB,
    }


@app.get("/api/languages")
def list_languages():
    return {"languages": SUPPORTED_LANGUAGES, "default": "hi"}


@app.get("/api/diseases")
def list_diseases(lang: str = Query("hi")):
    use_lang = normalize_lang(lang)
    items = []
    for key in DISEASE_PROFILES.keys():
        rep = build_base_report(key, use_lang)
        rep["class_key"] = key
        items.append(rep)
    return {"language": use_lang, "count": len(items), "diseases": items}


# ============================================================
# AUTHENTICATION & PROFILE
# ============================================================

@app.post("/api/auth/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
def register_user(payload: RegisterRequest, db: Session = Depends(get_db)):
    email = payload.email.strip().lower()
    existing = db.query(User).filter(User.email == email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )

    user = User(
        name=payload.name.strip(),
        email=email,
        password_hash=hash_password(payload.password),
        auth_provider="local",
        role="user",
        is_active=True,
        preferred_language=normalize_lang(payload.preferred_language),
        location=(payload.location or "").strip() or None,
        phone=(payload.phone or "").strip() or None,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_access_token(user.id, user.email, user.token_version or 1)
    return AuthResponse(access_token=token, user=UserResponse.model_validate(user))


@app.post("/api/auth/login", response_model=AuthResponse)
def login_user(payload: LoginRequest, db: Session = Depends(get_db)):
    ident = payload.email.strip().lower()
    user = db.query(User).filter(
        or_(
            func.lower(User.email) == ident,
            func.lower(User.email) == f"{ident}@admin.krishidoctor",
            (User.role == "admin") & (func.lower(User.name) == ident),
        )
    ).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email/ID or password.",
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This account has been suspended by an administrator. Please contact support.",
        )
    token = create_access_token(user.id, user.email, user.token_version or 1)
    return AuthResponse(access_token=token, user=UserResponse.model_validate(user))


@app.post("/api/auth/google", response_model=AuthResponse)
def google_signin(payload: GoogleAuthRequest, db: Session = Depends(get_db)):
    idinfo = verify_google_id_token(payload.credential)
    email = idinfo["email"].strip().lower()
    sub = idinfo.get("sub")
    name = idinfo.get("name") or email.split("@")[0]

    user = db.query(User).filter((User.google_sub == sub) | (User.email == email)).first()
    if not user:
        user = User(
            name=name[:120],
            email=email,
            google_sub=sub,
            auth_provider="google",
            role="user",
            is_active=True,
            preferred_language=normalize_lang(payload.preferred_language),
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    else:
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="This account has been suspended by an administrator.",
            )
        if not user.google_sub and sub:
            user.google_sub = sub
            db.commit()
            db.refresh(user)

    token = create_access_token(user.id, user.email, user.token_version or 1)
    return AuthResponse(access_token=token, user=UserResponse.model_validate(user))


@app.get("/api/auth/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return UserResponse.model_validate(current_user)


@app.put("/api/auth/profile", response_model=UserResponse)
def update_profile(
    payload: ProfileUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.name is not None:
        current_user.name = payload.name.strip()
    if payload.preferred_language is not None:
        current_user.preferred_language = normalize_lang(payload.preferred_language)
    if payload.location is not None:
        current_user.location = payload.location.strip() or None
    if payload.phone is not None:
        current_user.phone = payload.phone.strip() or None
    db.commit()
    db.refresh(current_user)
    return UserResponse.model_validate(current_user)


# ============================================================
# WEATHER API
# ============================================================

@app.get("/api/weather")
def get_weather_info(
    location: Optional[str] = Query(None),
    lat: Optional[float] = Query(None),
    lon: Optional[float] = Query(None),
):
    try:
        if lat is not None and lon is not None:
            return fetch_weather_by_coords(lat, lon)
        if location and location.strip():
            data = fetch_location_and_weather(location.strip())
            if not data:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Location not found in India. Try entering your district or nearest city name.",
                )
            return data
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Provide either 'location' or 'lat' and 'lon'.",
        )
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Weather service is temporarily busy. Please try again in a few seconds.",
        )


# ============================================================
# AI CROP DISEASE DETECTION
# ============================================================

@app.post("/api/scan")
async def analyze_crop_image(
    file: UploadFile = File(...),
    language: str = Form("hi"),
    location: Optional[str] = Form(None),
    lat: Optional[float] = Form(None),
    lon: Optional[float] = Form(None),
    x_guest_id: Optional[str] = Header(default=None),
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    use_lang = normalize_lang(language or (user.preferred_language if user else "hi"))
    guest_id = None if user else (_clean_guest_id(x_guest_id) or uuid.uuid4().hex)
    file_bytes = await file.read()

    try:
        img, _fmt = validate_and_open_image(file_bytes, file.filename or "upload.jpg")
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))

    saved_filename = save_optimized_image(img)

    try:
        pred = predict_leaf_image(img)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Inference failed: {exc}")

    weather_data = None
    location_label = (location or "").strip() or None
    if location_label or (lat is not None and lon is not None):
        try:
            if lat is not None and lon is not None:
                weather_data = fetch_weather_by_coords(lat, lon)
            elif location_label:
                weather_data = fetch_location_and_weather(location_label)
                if weather_data and weather_data.get("location"):
                    loc = weather_data["location"]
                    parts = [loc.get("name"), loc.get("state")]
                    location_label = ", ".join(p for p in parts if p) or location_label
        except Exception:
            weather_data = None

    pred_key = pred["prediction_key"]
    status_val = pred["status"]
    profile = DISEASE_PROFILES.get(pred_key) if status_val in {"healthy", "diseased"} else None

    if profile:
        report = build_base_report(pred_key, use_lang)
        report = maybe_translate_report(pred_key, use_lang, report)
    else:
        report = {
            "crop_key": pred.get("detected_crop_key"),
            "crop_name": get_crop_name(pred.get("detected_crop_key"), use_lang) if pred.get("detected_crop_key") else None,
            "disease_name": None,
            "category": status_val,
            "category_label": status_val,
            "is_healthy": False,
            "summary": "",
            "symptoms": [],
            "causes": [],
            "organic_treatments": [],
            "chemical_treatments": [],
            "active_ingredients": [],
            "irrigation": [],
            "prevention": [],
            "follow_up": [],
            "precautions": [],
            "disclaimer": get_disclaimer(use_lang),
        }

    risk = {"level": None, "score": None, "reasons": [], "message": None, "action_plan": []}
    if weather_data and status_val in {"healthy", "diseased"}:
        try:
            risk = compute_disease_risk(pred_key, weather_data)
            report["weather_action_plan"] = risk.get("action_plan", [])
            report["weather_risk_message"] = risk.get("message")
        except Exception:
            pass

    active_mv = db.query(ModelVersion).filter(ModelVersion.is_active.is_(True)).first()
    scan = Scan(
        user_id=user.id if user else None,
        guest_id=guest_id,
        image_filename=saved_filename,
        crop_key=profile["crop_key"] if profile else (pred.get("detected_crop_key") if status_val == "low_confidence" else None),
        crop_name=report.get("crop_name"),
        prediction_key=pred_key,
        disease_name=report.get("disease_name"),
        category=profile["category"] if profile else status_val,
        status=status_val,
        is_healthy=pred["is_healthy"],
        is_supported_plant=pred["is_supported_plant"],
        confidence=pred["confidence"],
        entropy=pred["entropy"],
        top_predictions_json=json.dumps(pred["top_predictions"], ensure_ascii=False),
        quality_flags_json=json.dumps(pred["quality_flags"], ensure_ascii=False),
        severity_estimate=pred["severity_estimate"],
        severity_level=pred["severity_level"],
        location_name=location_label,
        weather_json=json.dumps(weather_data, ensure_ascii=False) if weather_data else None,
        risk_level=risk.get("level"),
        risk_reasons_json=json.dumps(risk.get("reasons", []), ensure_ascii=False),
        report_language=use_lang,
        report_json=json.dumps(report, ensure_ascii=False),
        model_version_id=active_mv.id if active_mv else None,
        is_saved=False,
    )
    db.add(scan)
    db.commit()
    db.refresh(scan)

    result = _serialize_scan(scan, lang=use_lang)
    result["report"]["weather_action_plan"] = risk.get("action_plan", [])
    result["report"]["weather_risk_message"] = risk.get("message")
    return result


@app.get("/api/scans")
def list_scans(
    lang: str = Query("hi"),
    saved_only: bool = Query(False),
    status_filter: Optional[str] = Query(None),
    crop: Optional[str] = Query(None),
    disease: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    limit: int = Query(100, ge=1, le=200),
    x_guest_id: Optional[str] = Header(default=None),
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    guest_id = _clean_guest_id(x_guest_id)
    q = _scope_scan_query(db.query(Scan), user, guest_id)

    if saved_only:
        q = q.filter(Scan.is_saved.is_(True))
    if status_filter in {"healthy", "diseased", "low_confidence", "not_plant"}:
        q = q.filter(Scan.status == status_filter)
    if crop and crop.strip():
        q = q.filter(Scan.crop_key == crop.strip().lower())
    if disease and disease.strip():
        q = q.filter(Scan.prediction_key == disease.strip())

    scans = q.order_by(desc(Scan.created_at)).limit(limit).all()
    serialized = [_serialize_scan(s, lang=lang) for s in scans]

    if search and search.strip():
        needle = search.strip().lower()
        serialized = [
            item
            for item in serialized
            if needle in (item.get("crop_name") or "").lower()
            or needle in (item.get("disease_name") or "").lower()
            or needle in (item.get("prediction_key") or "").lower()
            or needle in (item.get("location_name") or "").lower()
            or needle in str(item.get("id", ""))
        ]

    return {
        "count": len(serialized),
        "scans": serialized,
        "scope": "user" if user else "guest",
    }


@app.get("/api/scans/compare")
def compare_scans(
    a: int = Query(...),
    b: int = Query(...),
    lang: str = Query("hi"),
    x_guest_id: Optional[str] = Header(default=None),
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    guest_id = _clean_guest_id(x_guest_id)
    scan_a = db.query(Scan).filter(Scan.id == a).first()
    scan_b = db.query(Scan).filter(Scan.id == b).first()
    if not scan_a or not scan_b:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="One or both scan reports were not found.")
    if not _can_access_scan(scan_a, user, guest_id) or not _can_access_scan(scan_b, user, guest_id):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You can only compare your own scan reports.")
    return {
        "a": _serialize_scan(scan_a, lang=lang),
        "b": _serialize_scan(scan_b, lang=lang),
    }


@app.get("/api/scans/{scan_id}")
def get_scan(
    scan_id: int,
    lang: Optional[str] = Query(None),
    x_guest_id: Optional[str] = Header(default=None),
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    scan = db.query(Scan).filter(Scan.id == scan_id).first()
    if not scan:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Scan report not found.")
    guest_id = _clean_guest_id(x_guest_id)
    if not _can_access_scan(scan, user, guest_id):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to view this scan report.")

    res = _serialize_scan(scan, lang=lang)
    if scan.weather_json and scan.status in {"healthy", "diseased"} and scan.prediction_key:
        try:
            weather_data = json.loads(scan.weather_json)
            risk = compute_disease_risk(scan.prediction_key, weather_data)
            res["report"]["weather_action_plan"] = risk.get("action_plan", [])
            res["report"]["weather_risk_message"] = risk.get("message")
        except Exception:
            pass
    return res


@app.patch("/api/scans/{scan_id}/save")
def toggle_save_scan(
    scan_id: int,
    payload: SaveScanRequest,
    x_guest_id: Optional[str] = Header(default=None),
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    scan = db.query(Scan).filter(Scan.id == scan_id).first()
    if not scan:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Scan report not found.")
    guest_id = _clean_guest_id(x_guest_id)
    if not _can_access_scan(scan, user, guest_id):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to modify this scan.")
    if scan.user_id is None and user is not None:
        scan.user_id = user.id
    scan.is_saved = payload.is_saved
    db.commit()
    db.refresh(scan)
    return {"id": scan.id, "is_saved": scan.is_saved}


@app.delete("/api/scans/{scan_id}")
def delete_scan(
    scan_id: int,
    x_guest_id: Optional[str] = Header(default=None),
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    scan = db.query(Scan).filter(Scan.id == scan_id).first()
    if not scan:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Scan report not found.")
    guest_id = _clean_guest_id(x_guest_id)
    if not _can_access_scan(scan, user, guest_id):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to delete this scan.")
    img_path = UPLOAD_DIR / scan.image_filename
    db.delete(scan)
    db.commit()
    if img_path.is_file():
        try:
            img_path.unlink()
        except OSError:
            pass
    return {"deleted": True, "id": scan_id}


@app.get("/api/scans/{scan_id}/pdf")
def download_scan_pdf(
    scan_id: int,
    guest_id: Optional[str] = Query(None),
    x_guest_id: Optional[str] = Header(default=None),
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    scan = db.query(Scan).filter(Scan.id == scan_id).first()
    if not scan:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Scan report not found.")
    eff_guest = _clean_guest_id(x_guest_id or guest_id)
    # Allow PDF download when authorized (or legacy anonymous scans)
    if scan.user_id is not None and (not user or (user.id != scan.user_id and user.role != "admin")):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to download this report.")
    if scan.user_id is None and scan.guest_id and (not eff_guest or scan.guest_id != eff_guest) and (not user or user.role != "admin"):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to download this report.")

    data = _serialize_scan(scan, lang="en")
    data["image_filename"] = scan.image_filename
    pdf_bytes = generate_scan_pdf(data)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="krishi-doctor-report-{scan_id}.pdf"'},
    )


# ============================================================
# DASHBOARD STATS (100% REAL DATABASE DATA)
# ============================================================

@app.get("/api/dashboard/stats")
def dashboard_stats(
    lang: str = Query("hi"),
    x_guest_id: Optional[str] = Header(default=None),
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    use_lang = normalize_lang(lang)
    guest_id = _clean_guest_id(x_guest_id)
    scans = _scope_scan_query(db.query(Scan), user, guest_id).order_by(desc(Scan.created_at)).all()

    total = len(scans)
    healthy = sum(1 for s in scans if s.status == "healthy")
    diseased = sum(1 for s in scans if s.status == "diseased")
    low_conf = sum(1 for s in scans if s.status == "low_confidence")
    not_plant = sum(1 for s in scans if s.status == "not_plant")
    saved = sum(1 for s in scans if s.is_saved)

    disease_counter = Counter(s.prediction_key for s in scans if s.status == "diseased" and s.prediction_key)
    disease_breakdown = [
        {"prediction_key": key, "name": get_disease_name(key, use_lang), "count": count}
        for key, count in disease_counter.most_common(8)
    ]

    crop_counter = Counter(s.crop_key for s in scans if s.crop_key)
    crop_breakdown = [
        {"crop_key": key, "name": get_crop_name(key, use_lang), "count": count}
        for key, count in crop_counter.most_common(6)
    ]

    # Monthly scan activity (real DB timestamps grouped by YYYY-MM)
    month_buckets: dict[str, dict[str, Any]] = {}
    for s in reversed(scans):
        month_key = s.created_at.strftime("%Y-%m") if s.created_at else "unknown"
        if month_key not in month_buckets:
            month_buckets[month_key] = {"month": month_key, "healthy": 0, "diseased": 0, "other": 0, "total": 0}
        month_buckets[month_key]["total"] += 1
        if s.status == "healthy":
            month_buckets[month_key]["healthy"] += 1
        elif s.status == "diseased":
            month_buckets[month_key]["diseased"] += 1
        else:
            month_buckets[month_key]["other"] += 1
    monthly_activity = list(month_buckets.values())[-12:]

    # Daily trend for last 14 active dates
    date_buckets: dict[str, dict[str, Any]] = {}
    for s in reversed(scans):
        day = s.created_at.strftime("%Y-%m-%d") if s.created_at else "unknown"
        if day not in date_buckets:
            date_buckets[day] = {"date": day, "healthy": 0, "diseased": 0, "other": 0}
        if s.status == "healthy":
            date_buckets[day]["healthy"] += 1
        elif s.status == "diseased":
            date_buckets[day]["diseased"] += 1
        else:
            date_buckets[day]["other"] += 1
    timeline = list(date_buckets.values())[-14:]

    recent_crops: list[dict[str, Any]] = []
    seen_crops: set[str] = set()
    for s in scans:
        if s.crop_key and s.crop_key not in seen_crops:
            seen_crops.add(s.crop_key)
            recent_crops.append({
                "crop_key": s.crop_key,
                "name": get_crop_name(s.crop_key, use_lang),
                "last_status": s.status,
                "last_scanned_at": s.created_at.isoformat() if s.created_at else None,
            })

    return {
        "scope": "user" if user else "guest",
        "totals": {
            "total_scans": total,
            "healthy_crops": healthy,
            "diseased_reports": diseased,
            "low_confidence": low_conf,
            "not_plant": not_plant,
            "saved_reports": saved,
        },
        "disease_breakdown": disease_breakdown,
        "crop_breakdown": crop_breakdown,
        "recent_crops": recent_crops,
        "monthly_activity": monthly_activity,
        "timeline": timeline,
        "recent_scans": [_serialize_scan(s, lang=use_lang) for s in scans[:6]],
    }


# ============================================================
# ADMIN DASHBOARD API (STRICT RBAC)
# ============================================================

@app.get("/api/admin/overview")
def admin_overview(
    lang: str = Query("en"),
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    use_lang = normalize_lang(lang)
    users = db.query(User).all()
    scans = db.query(Scan).order_by(desc(Scan.created_at)).all()
    messages_count = db.query(ContactMessage).count()

    total_users = len(users)
    active_users = sum(1 for u in users if u.is_active)
    suspended_users = total_users - active_users
    admin_count = sum(1 for u in users if u.role == "admin")

    total_scans = len(scans)
    healthy = sum(1 for s in scans if s.status == "healthy")
    diseased = sum(1 for s in scans if s.status == "diseased")
    low_conf = sum(1 for s in scans if s.status == "low_confidence")
    not_plant = sum(1 for s in scans if s.status == "not_plant")

    disease_counts = Counter(s.prediction_key for s in scans if s.status == "diseased" and s.prediction_key)
    disease_stats = [
        {"prediction_key": key, "name": get_disease_name(key, use_lang), "count": cnt}
        for key, cnt in disease_counts.most_common(10)
    ]

    lang_user_counts = Counter(u.preferred_language for u in users if u.preferred_language)
    lang_scan_counts = Counter(s.report_language for s in scans if s.report_language)
    lang_map = {l["code"]: l["native_name"] for l in SUPPORTED_LANGUAGES}
    all_lang_codes = sorted(set(lang_user_counts.keys()) | set(lang_scan_counts.keys()))
    language_stats = [
        {
            "code": code,
            "name": lang_map.get(code, code),
            "users": lang_user_counts.get(code, 0),
            "scans": lang_scan_counts.get(code, 0),
        }
        for code in all_lang_codes
    ]

    return {
        "totals": {
            "total_farmers": total_users - admin_count,
            "total_users": total_users,
            "active_users": active_users,
            "suspended_users": suspended_users,
            "total_scans": total_scans,
            "healthy_scans": healthy,
            "diseased_scans": diseased,
            "low_confidence_scans": low_conf,
            "not_plant_scans": not_plant,
            "contact_messages": messages_count,
        },
        "disease_stats": disease_stats,
        "language_stats": language_stats,
        "system_health": {
            "api_status": "online",
            "uptime_seconds": round(time.time() - SERVER_STARTED_AT, 1),
            "database": get_db_dialect(),
            "model": get_model_status(),
            "google_signin_configured": bool(GOOGLE_CLIENT_ID),
            "gemini_assistant_configured": bool(GEMINI_API_KEY),
        },
    }


@app.get("/api/admin/users")
def admin_list_users(
    search: Optional[str] = Query(None),
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    users = db.query(User).order_by(desc(User.created_at)).all()
    scan_counts = Counter(s.user_id for s in db.query(Scan.user_id).filter(Scan.user_id.isnot(None)).all())

    items = []
    needle = (search or "").strip().lower()
    for u in users:
        if needle and needle not in u.name.lower() and needle not in u.email.lower() and needle not in (u.location or "").lower():
            continue
        items.append({
            "id": u.id,
            "name": u.name,
            "email": u.email,
            "role": u.role,
            "is_active": u.is_active,
            "auth_provider": u.auth_provider,
            "preferred_language": u.preferred_language,
            "location": u.location,
            "scan_count": scan_counts.get(u.id, 0),
            "created_at": u.created_at.isoformat() if u.created_at else None,
        })
    return {"count": len(items), "users": items}


@app.patch("/api/admin/users/{user_id}/status")
def admin_update_user_status(
    user_id: int,
    payload: AdminUserStatusRequest,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    if user_id == admin.id and not payload.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Administrators cannot suspend their own account.",
        )
    target = db.query(User).filter(User.id == user_id).first()
    if not target:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
    target.is_active = payload.is_active
    if not payload.is_active:
        target.token_version = int(target.token_version or 1) + 1
    db.commit()
    db.refresh(target)
    return {"id": target.id, "email": target.email, "is_active": target.is_active}


@app.get("/api/admin/scans")
def admin_list_scans(
    lang: str = Query("en"),
    status_filter: Optional[str] = Query(None),
    limit: int = Query(100, ge=1, le=300),
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    q = db.query(Scan)
    if status_filter in {"healthy", "diseased", "low_confidence", "not_plant"}:
        q = q.filter(Scan.status == status_filter)
    scans = q.order_by(desc(Scan.created_at)).limit(limit).all()
    user_map = {u.id: u.email for u in db.query(User.id, User.email).all()}
    items = []
    for s in scans:
        ser = _serialize_scan(s, lang=lang)
        ser["user_email"] = user_map.get(s.user_id, "Guest")
        items.append(ser)
    return {"count": len(items), "scans": items}


@app.delete("/api/admin/scans/{scan_id}")
def admin_delete_scan(
    scan_id: int,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    scan = db.query(Scan).filter(Scan.id == scan_id).first()
    if not scan:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Scan record not found.")
    img_path = UPLOAD_DIR / scan.image_filename
    db.delete(scan)
    db.commit()
    if img_path.is_file():
        try:
            img_path.unlink()
        except OSError:
            pass
    return {"deleted": True, "id": scan_id}


# ============================================================
# AI KRISHI ASSISTANT CHAT
# ============================================================

@app.post("/api/chat")
def chat_with_assistant(
    payload: ChatRequest,
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    use_lang = normalize_lang(payload.language or (user.preferred_language if user else "hi"))
    session_id = (payload.session_id or "").strip() or (f"user-{user.id}" if user else uuid.uuid4().hex)

    past_rows = (
        db.query(ChatMessage)
        .filter(ChatMessage.session_id == session_id)
        .order_by(desc(ChatMessage.created_at))
        .limit(8)
        .all()
    )
    history = [{"role": r.role, "content": r.content} for r in reversed(past_rows)]

    user_msg = ChatMessage(
        user_id=user.id if user else None,
        session_id=session_id,
        language=use_lang,
        role="user",
        content=payload.message.strip(),
        engine=None,
    )
    db.add(user_msg)
    db.commit()

    result = generate_assistant_reply(
        message=payload.message.strip(),
        lang=use_lang,
        history=history,
        context_disease=payload.context_disease,
        context_crop=payload.context_crop,
    )

    assistant_msg = ChatMessage(
        user_id=user.id if user else None,
        session_id=session_id,
        language=use_lang,
        role="assistant",
        content=result["reply"],
        engine=result["engine"],
    )
    db.add(assistant_msg)
    db.commit()
    db.refresh(assistant_msg)

    return {
        "session_id": session_id,
        "language": use_lang,
        "reply": result["reply"],
        "engine": result["engine"],
        "model": result.get("model"),
        "created_at": assistant_msg.created_at.isoformat() if assistant_msg.created_at else None,
    }


@app.get("/api/chat/history")
def get_chat_history(
    session_id: str = Query(...),
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    q = db.query(ChatMessage).filter(ChatMessage.session_id == session_id)
    if user:
        q = q.filter((ChatMessage.user_id == user.id) | (ChatMessage.user_id.is_(None)))
    rows = q.order_by(ChatMessage.created_at).limit(60).all()
    return {
        "session_id": session_id,
        "messages": [
            {
                "id": r.id,
                "role": r.role,
                "content": r.content,
                "language": r.language,
                "engine": r.engine,
                "created_at": r.created_at.isoformat() if r.created_at else None,
            }
            for r in rows
        ],
    }


# ============================================================
# CONTACT / SUPPORT
# ============================================================

@app.post("/api/contact", status_code=status.HTTP_201_CREATED)
def submit_contact_message(payload: ContactRequest, db: Session = Depends(get_db)):
    msg = ContactMessage(
        name=payload.name.strip(),
        email=payload.email.strip().lower(),
        phone=(payload.phone or "").strip() or None,
        subject=payload.subject.strip(),
        message=payload.message.strip(),
        language=normalize_lang(payload.language),
    )
    db.add(msg)
    db.commit()
    db.refresh(msg)
    return {"id": msg.id, "status": "received", "message": "Thank you! Your message has been recorded."}
