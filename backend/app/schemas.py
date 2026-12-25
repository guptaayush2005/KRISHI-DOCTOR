from datetime import datetime
from typing import Any, Optional
from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=128)
    preferred_language: str = "hi"
    location: Optional[str] = Field(None, max_length=160)
    phone: Optional[str] = Field(None, max_length=32)


class LoginRequest(BaseModel):
    # Accepts email OR plain Admin ID (e.g., "Ayushk") — never bypasses password check
    email: str = Field(..., min_length=2, max_length=255)
    password: str = Field(..., min_length=1, max_length=128)


class GoogleAuthRequest(BaseModel):
    credential: str = Field(..., min_length=10)
    preferred_language: str = "hi"


class ProfileUpdateRequest(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=120)
    preferred_language: Optional[str] = None
    location: Optional[str] = Field(None, max_length=160)
    phone: Optional[str] = Field(None, max_length=32)


class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    auth_provider: str
    role: str = "user"
    is_active: bool = True
    preferred_language: str
    location: Optional[str] = None
    phone: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class AdminUserStatusRequest(BaseModel):
    is_active: bool


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class SaveScanRequest(BaseModel):
    is_saved: bool


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    language: str = "hi"
    session_id: Optional[str] = Field(None, max_length=120)
    context_disease: Optional[str] = Field(None, max_length=160)
    context_crop: Optional[str] = Field(None, max_length=120)


class ContactRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    email: EmailStr
    phone: Optional[str] = Field(None, max_length=32)
    subject: str = Field(..., min_length=2, max_length=200)
    message: str = Field(..., min_length=5, max_length=4000)
    language: str = "hi"


class ScanResponse(BaseModel):
    id: int
    image_url: str
    status: str
    is_healthy: bool
    is_supported_plant: bool
    crop_key: Optional[str] = None
    crop_name: Optional[str] = None
    prediction_key: Optional[str] = None
    disease_name: Optional[str] = None
    category: Optional[str] = None
    confidence: float
    entropy: Optional[float] = None
    top_predictions: list[dict[str, Any]]
    quality_flags: dict[str, Any]
    severity_estimate: Optional[float] = None
    severity_level: Optional[str] = None
    location_name: Optional[str] = None
    weather: Optional[dict[str, Any]] = None
    risk_level: Optional[str] = None
    risk_reasons: list[str]
    report_language: str
    report: dict[str, Any]
    is_saved: bool
    created_at: datetime
