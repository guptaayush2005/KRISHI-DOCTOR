import os
from pathlib import Path
from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parent.parent
PROJECT_ROOT = BACKEND_DIR.parent

load_dotenv(BACKEND_DIR / ".env")

DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{(BACKEND_DIR / 'krishi_doctor.db').as_posix()}")

ENV = os.getenv("ENV", "production" if os.getenv("RENDER", "").lower() == "true" else "development").strip().lower()
IS_PRODUCTION = ENV == "production"

_DEV_JWT_PLACEHOLDER = "krishi-doctor-dev-secret-change-in-production-2026"
_raw_jwt_secret = os.getenv("JWT_SECRET_KEY", "").strip()


def validate_jwt_secret(secret: str, is_production: bool) -> str:
    """Fail closed in production if JWT_SECRET_KEY is missing, weak, or uses the dev placeholder."""
    if is_production:
        if not secret or secret == _DEV_JWT_PLACEHOLDER or "change-in-production" in secret or len(secret) < 32:
            raise RuntimeError(
                "Insecure JWT_SECRET_KEY configuration for production: set a unique secret of at least 32 characters."
            )
        return secret
    if not secret:
        return _DEV_JWT_PLACEHOLDER
    return secret


JWT_SECRET_KEY = validate_jwt_secret(_raw_jwt_secret, IS_PRODUCTION)
JWT_ALGORITHM = "HS256"
JWT_EXPIRE_HOURS = int(os.getenv("JWT_EXPIRE_HOURS", "168"))

_base_origins = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000,http://127.0.0.1:3000",
    ).split(",")
    if origin.strip()
]
# Always allow Capacitor Android/iOS native WebView origins so the installed APK works seamlessly!
_capacitor_origins = ["https://localhost", "http://localhost", "capacitor://localhost"]
CORS_ORIGINS = list(dict.fromkeys(_base_origins + _capacitor_origins))

MAX_UPLOAD_MB = int(os.getenv("MAX_UPLOAD_MB", "10"))
MAX_UPLOAD_BYTES = MAX_UPLOAD_MB * 1024 * 1024
ALLOWED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
ALLOWED_IMAGE_FORMATS = {"JPEG", "PNG", "WEBP"}

_upload_dir_env = os.getenv("UPLOAD_DIR", "")
UPLOAD_DIR = Path(_upload_dir_env) if _upload_dir_env else (BACKEND_DIR / "uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
PRIVATE_UPLOAD_DIR = UPLOAD_DIR / "private"
PRIVATE_UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

_model_path_env = os.getenv("MODEL_PATH", "")
MODEL_PATH = Path(_model_path_env) if _model_path_env else (PROJECT_ROOT / "model" / "crop_disease_model.pth")

_class_path_env = os.getenv("CLASS_NAMES_PATH", "")
CLASS_NAMES_PATH = Path(_class_path_env) if _class_path_env else (PROJECT_ROOT / "model" / "class_names.json")

MODEL_ENGINE = os.getenv("MODEL_ENGINE", "auto").strip().lower()
_onnx_model_env = os.getenv("ONNX_MODEL_PATH", "")
ONNX_MODEL_PATH = Path(_onnx_model_env) if _onnx_model_env else (PROJECT_ROOT / "model" / "v3_effv2s_int8.onnx")
_onnx_classes_env = os.getenv("ONNX_CLASS_NAMES_PATH", "")
ONNX_CLASS_NAMES_PATH = Path(_onnx_classes_env) if _onnx_classes_env else (PROJECT_ROOT / "model" / "v3_class_names.json")
# Field-safe calibrated temperature (Epoch 05 PlantDoc ECE=0.108 at T=1.0786)
ONNX_TEMPERATURE = float(os.getenv("ONNX_TEMPERATURE", "1.08"))

CONFIDENCE_THRESHOLD = float(os.getenv("CONFIDENCE_THRESHOLD", "0.65"))

GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID", "").strip()
GEMINI_API_KEY = "".join(os.getenv("GEMINI_API_KEY", "").replace('"', "").replace("'", "").split())
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip()

# Paid Consultation & Payment Gateway Config (kept strictly backend-only)
# PAYMENTS_MODE: "sandbox" (default safe test mode), "live" (requires verified merchant keys), or "disabled"
PAYMENTS_MODE = os.getenv("PAYMENTS_MODE", "sandbox").strip().lower()
if PAYMENTS_MODE not in {"sandbox", "live", "disabled"}:
    PAYMENTS_MODE = "sandbox"
RAZORPAY_KEY_ID = os.getenv("RAZORPAY_KEY_ID", "").strip()
RAZORPAY_KEY_SECRET = os.getenv("RAZORPAY_KEY_SECRET", "").strip()
RAZORPAY_WEBHOOK_SECRET = os.getenv("RAZORPAY_WEBHOOK_SECRET", "").strip()
DEFAULT_COMMISSION_PERCENT = float(os.getenv("DEFAULT_COMMISSION_PERCENT", "10.0"))

# Live APMC Mandi Rates (Official Govt of India data.gov.in Agmarknet API)
# Leave blank to use data.gov.in's public sample key; set your own free key for higher production quota.
DATA_GOV_API_KEY = os.getenv("DATA_GOV_API_KEY", "").strip()
MANDI_RESOURCE_ID = os.getenv("MANDI_RESOURCE_ID", "9ef84268-d588-465a-a308-a864a43d0070").strip()

SUPPORTED_LANGUAGES = [
    {"code": "hi", "name": "Hindi", "native_name": "हिन्दी", "script": "Devanagari"},
    {"code": "en", "name": "English", "native_name": "English", "script": "Latin"},
    {"code": "bho", "name": "Bhojpuri", "native_name": "भोजपुरी", "script": "Devanagari"},
    {"code": "pa", "name": "Punjabi", "native_name": "ਪੰਜਾਬੀ", "script": "Gurmukhi"},
    {"code": "mr", "name": "Marathi", "native_name": "मराठी", "script": "Devanagari"},
    {"code": "gu", "name": "Gujarati", "native_name": "ગુજરાતી", "script": "Gujarati"},
    {"code": "bn", "name": "Bengali", "native_name": "বাংলা", "script": "Bengali"},
    {"code": "ta", "name": "Tamil", "native_name": "தமிழ்", "script": "Tamil"},
    {"code": "te", "name": "Telugu", "native_name": "తెలుగు", "script": "Telugu"},
    {"code": "kn", "name": "Kannada", "native_name": "ಕನ್ನಡ", "script": "Kannada"},
    {"code": "ml", "name": "Malayalam", "native_name": "മലയാളം", "script": "Malayalam"},
    {"code": "or", "name": "Odia", "native_name": "ଓଡ଼ିଆ", "script": "Odia"},
    {"code": "as", "name": "Assamese", "native_name": "অসমীয়া", "script": "Bengali-Assamese"},
    {"code": "ur", "name": "Urdu", "native_name": "اردو", "script": "Perso-Arabic"},
    {"code": "es", "name": "Spanish", "native_name": "Español", "script": "Latin"},
    {"code": "fr", "name": "French", "native_name": "Français", "script": "Latin"},
    {"code": "ar", "name": "Arabic", "native_name": "العربية", "script": "Arabic"},
]

LANGUAGE_CODES = {lang["code"] for lang in SUPPORTED_LANGUAGES}


def normalize_lang(code: str | None) -> str:
    if not code:
        return "hi"
    cleaned = code.strip().lower()
    return cleaned if cleaned in LANGUAGE_CODES else "hi"
