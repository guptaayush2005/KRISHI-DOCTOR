from datetime import datetime, timezone
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import relationship
from .database import Base


def utcnow():
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=True)
    google_sub = Column(String(255), unique=True, nullable=True, index=True)
    auth_provider = Column(String(32), default="local", nullable=False)
    role = Column(String(20), default="user", nullable=False, index=True)  # user | expert | admin
    is_active = Column(Boolean, default=True, nullable=False, index=True)
    token_version = Column(Integer, default=1, nullable=False)
    preferred_language = Column(String(10), default="hi", nullable=False)
    location = Column(String(160), nullable=True)
    phone = Column(String(32), nullable=True)
    last_active_at = Column(DateTime(timezone=True), default=utcnow, nullable=True, index=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    scans = relationship("Scan", back_populates="user", cascade="all, delete-orphan")
    chat_messages = relationship("ChatMessage", back_populates="user", cascade="all, delete-orphan")


class Scan(Base):
    __tablename__ = "scans"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    guest_id = Column(String(120), nullable=True, index=True)
    image_filename = Column(String(255), nullable=False)
    crop_key = Column(String(80), nullable=True)
    crop_name = Column(String(120), nullable=True)
    prediction_key = Column(String(160), nullable=True, index=True)
    disease_name = Column(String(180), nullable=True)
    category = Column(String(40), nullable=True)
    status = Column(String(40), nullable=False, default="diseased")  # healthy | diseased | low_confidence | not_plant
    is_healthy = Column(Boolean, default=False, nullable=False)
    is_supported_plant = Column(Boolean, default=True, nullable=False)
    confidence = Column(Float, nullable=False, default=0.0)
    entropy = Column(Float, nullable=True)
    top_predictions_json = Column(Text, nullable=False, default="[]")
    quality_flags_json = Column(Text, nullable=False, default="{}")
    severity_estimate = Column(Float, nullable=True)
    severity_level = Column(String(40), nullable=True)
    location_name = Column(String(160), nullable=True)
    weather_json = Column(Text, nullable=True)
    risk_level = Column(String(32), nullable=True)
    risk_reasons_json = Column(Text, nullable=True)
    report_language = Column(String(10), default="hi", nullable=False)
    report_json = Column(Text, nullable=False, default="{}")
    model_version_id = Column(Integer, ForeignKey("model_versions.id"), nullable=True, index=True)
    is_saved = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False, index=True)

    user = relationship("User", back_populates="scans")


class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    session_id = Column(String(120), nullable=False, index=True)
    language = Column(String(10), default="hi", nullable=False)
    role = Column(String(20), nullable=False)  # user | assistant
    content = Column(Text, nullable=False)
    engine = Column(String(40), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    user = relationship("User", back_populates="chat_messages")


class ContactMessage(Base):
    __tablename__ = "contact_messages"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    email = Column(String(255), nullable=False)
    phone = Column(String(32), nullable=True)
    subject = Column(String(200), nullable=False)
    message = Column(Text, nullable=False)
    language = Column(String(10), default="hi", nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


# ============================================================
# PHASE 3: SMART AGRICULTURAL INTELLIGENCE TABLES
# ============================================================

class CropRecord(Base):
    __tablename__ = "crop_records"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    guest_id = Column(String(120), nullable=True, index=True)
    crop_name = Column(String(120), nullable=False)
    crop_key = Column(String(60), nullable=True)
    variety = Column(String(120), nullable=True)
    sowing_date = Column(String(20), nullable=True)
    field_location = Column(String(160), nullable=True)
    area_acres = Column(Float, nullable=True)
    notes = Column(Text, nullable=True)
    status = Column(String(30), default="active", nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    logs = relationship("CropProgressLog", back_populates="crop", cascade="all, delete-orphan")


class CropProgressLog(Base):
    __tablename__ = "crop_progress_logs"

    id = Column(Integer, primary_key=True, index=True)
    crop_id = Column(Integer, ForeignKey("crop_records.id"), nullable=False, index=True)
    scan_id = Column(Integer, ForeignKey("scans.id"), nullable=True)
    image_filename = Column(String(255), nullable=True)
    growth_stage = Column(String(60), nullable=False, default="vegetative")
    health_status = Column(String(40), nullable=False, default="monitoring")
    notes = Column(Text, nullable=True)
    confidence = Column(Float, nullable=True)
    recorded_at = Column(DateTime(timezone=True), default=utcnow, nullable=False, index=True)

    crop = relationship("CropRecord", back_populates="logs")


class SoilReport(Base):
    __tablename__ = "soil_reports"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    guest_id = Column(String(120), nullable=True, index=True)
    soil_type = Column(String(60), nullable=False)
    ph = Column(Float, nullable=False)
    nitrogen = Column(Float, nullable=True)
    phosphorus = Column(Float, nullable=True)
    potassium = Column(Float, nullable=True)
    organic_carbon = Column(Float, nullable=True)
    location = Column(String(160), nullable=True)
    health_score = Column(Integer, nullable=False, default=50)
    analysis_json = Column(Text, nullable=False, default="{}")
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False, index=True)


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    guest_id = Column(String(120), nullable=True, index=True)
    notif_type = Column(String(32), nullable=False, index=True)  # weather | monitoring | followup | disease | season
    title = Column(String(180), nullable=False)
    message = Column(Text, nullable=False)
    link_path = Column(String(120), nullable=True)
    dedup_key = Column(String(160), nullable=True, index=True)
    is_read = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False, index=True)


class NotificationPreference(Base):
    __tablename__ = "notification_preferences"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=True, index=True)
    guest_id = Column(String(120), unique=True, nullable=True, index=True)
    weather_alerts = Column(Boolean, default=True, nullable=False)
    crop_reminders = Column(Boolean, default=True, nullable=False)
    followup_scans = Column(Boolean, default=True, nullable=False)
    disease_precautions = Column(Boolean, default=True, nullable=False)
    seasonal_reminders = Column(Boolean, default=True, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class CommunityPost(Base):
    __tablename__ = "community_posts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    author_name = Column(String(120), nullable=False)
    title = Column(String(200), nullable=False)
    body = Column(Text, nullable=False)
    category = Column(String(40), default="diseases", nullable=False, index=True)
    crop_tag = Column(String(60), nullable=True, index=True)
    image_filename = Column(String(255), nullable=True)
    likes_count = Column(Integer, default=0, nullable=False)
    report_count = Column(Integer, default=0, nullable=False)
    status = Column(String(24), default="active", nullable=False, index=True)  # active | flagged | removed
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False, index=True)

    replies = relationship("CommunityReply", back_populates="post", cascade="all, delete-orphan")


class CommunityReply(Base):
    __tablename__ = "community_replies"

    id = Column(Integer, primary_key=True, index=True)
    post_id = Column(Integer, ForeignKey("community_posts.id"), nullable=False, index=True)
    parent_reply_id = Column(Integer, ForeignKey("community_replies.id"), nullable=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    author_name = Column(String(120), nullable=False)
    body = Column(Text, nullable=False)
    likes_count = Column(Integer, default=0, nullable=False)
    is_flagged = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    post = relationship("CommunityPost", back_populates="replies")


class CommunityLike(Base):
    __tablename__ = "community_likes"

    id = Column(Integer, primary_key=True, index=True)
    actor_key = Column(String(160), nullable=False, index=True)
    post_id = Column(Integer, ForeignKey("community_posts.id"), nullable=True, index=True)
    reply_id = Column(Integer, ForeignKey("community_replies.id"), nullable=True, index=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class SystemLog(Base):
    __tablename__ = "system_logs"

    id = Column(Integer, primary_key=True, index=True)
    level = Column(String(16), nullable=False, index=True)  # INFO | WARN | ERROR
    path = Column(String(200), nullable=True)
    message = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False, index=True)


class DeviceToken(Base):
    __tablename__ = "device_tokens"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    guest_id = Column(String(120), nullable=True, index=True)
    token = Column(String(512), unique=True, nullable=False, index=True)
    platform = Column(String(24), default="android", nullable=False)
    language = Column(String(10), default="hi", nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


# ============================================================
# PHASE 6: COMPLETE FARMER ECOSYSTEM TABLES
# ============================================================

class CommunitySave(Base):
    __tablename__ = "community_saves"

    id = Column(Integer, primary_key=True, index=True)
    actor_key = Column(String(160), nullable=False, index=True)
    post_id = Column(Integer, ForeignKey("community_posts.id"), nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class ExpertProfile(Base):
    __tablename__ = "expert_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=True, index=True)
    name = Column(String(120), nullable=False)
    phone = Column(String(32), nullable=True)
    qualification = Column(String(160), nullable=False)
    specialization = Column(String(180), nullable=False)
    experience_years = Column(Integer, default=0, nullable=False)
    organization = Column(String(180), nullable=True)
    registration_no = Column(String(120), nullable=True)
    certificate_filename = Column(String(255), nullable=True)
    photo_filename = Column(String(255), nullable=True)
    languages = Column(String(160), default="hi,en", nullable=False)
    state = Column(String(80), nullable=True)
    district = Column(String(120), nullable=True)
    consultation_fee_inr = Column(Integer, default=0, nullable=False)
    bio = Column(Text, nullable=True)
    is_verified = Column(Boolean, default=False, nullable=False, index=True)
    verification_status = Column(String(32), default="pending", nullable=False, index=True)  # pending | approved | rejected | more_docs_needed | suspended
    availability_status = Column(String(20), default="offline", nullable=False, index=True)  # offline | online | busy
    last_heartbeat_at = Column(DateTime(timezone=True), nullable=True, index=True)
    admin_notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class ExpertConsultation(Base):
    __tablename__ = "expert_consultations"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    guest_id = Column(String(120), nullable=True, index=True)
    expert_id = Column(Integer, ForeignKey("expert_profiles.id"), nullable=True, index=True)
    crop_name = Column(String(120), nullable=False)
    question = Column(Text, nullable=False)
    image_filename = Column(String(255), nullable=True)
    # pending_payment | payment_successful | requested | waiting | accepted | rejected | active | completed | cancelled | refund_pending | refunded
    status = Column(String(28), default="requested", nullable=False, index=True)
    consultation_fee_inr = Column(Integer, default=0, nullable=False)
    platform_fee_inr = Column(Integer, default=0, nullable=False)
    total_payable_inr = Column(Integer, default=0, nullable=False)
    currency = Column(String(8), default="INR", nullable=False)
    payment_status = Column(String(28), default="not_required", nullable=False, index=True)  # not_required | pending | paid | failed | refund_pending | refunded
    razorpay_order_id = Column(String(120), nullable=True, index=True)
    razorpay_payment_id = Column(String(120), nullable=True, index=True)
    expert_response = Column(Text, nullable=True)
    responded_at = Column(DateTime(timezone=True), nullable=True)
    closed_at = Column(DateTime(timezone=True), nullable=True)
    farmer_rating = Column(Integer, nullable=True)
    farmer_feedback = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False, index=True)


class ConsultationMessage(Base):
    __tablename__ = "consultation_messages"

    id = Column(Integer, primary_key=True, index=True)
    consultation_id = Column(Integer, ForeignKey("expert_consultations.id"), nullable=False, index=True)
    sender_user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    sender_role = Column(String(20), nullable=False)  # farmer | expert | admin | system
    msg_type = Column(String(20), default="text", nullable=False)  # text | image | pdf | voice
    content = Column(Text, nullable=True)
    attachment_filename = Column(String(255), nullable=True)
    attachment_name = Column(String(240), nullable=True)
    delivered_at = Column(DateTime(timezone=True), default=utcnow, nullable=True)
    seen_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False, index=True)


class SavedExpert(Base):
    __tablename__ = "saved_experts"

    id = Column(Integer, primary_key=True, index=True)
    farmer_user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    expert_id = Column(Integer, ForeignKey("expert_profiles.id"), nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class ChatReport(Base):
    __tablename__ = "chat_reports"

    id = Column(Integer, primary_key=True, index=True)
    reporter_user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    consultation_id = Column(Integer, ForeignKey("expert_consultations.id"), nullable=True, index=True)
    message_id = Column(Integer, ForeignKey("consultation_messages.id"), nullable=True)
    reported_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    reason = Column(Text, nullable=False)
    status = Column(String(24), default="open", nullable=False, index=True)  # open | reviewed | dismissed
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class VerificationLog(Base):
    __tablename__ = "verification_logs"

    id = Column(Integer, primary_key=True, index=True)
    expert_id = Column(Integer, ForeignKey("expert_profiles.id"), nullable=False, index=True)
    admin_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    action = Column(String(40), nullable=False)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


# ============================================================
# PAID CONSULTATION, QUALIFICATIONS, COMMISSIONS & REVIEWS
# ============================================================

class ExpertQualification(Base):
    __tablename__ = "expert_qualifications"

    id = Column(Integer, primary_key=True, index=True)
    expert_id = Column(Integer, ForeignKey("expert_profiles.id"), nullable=False, index=True)
    degree = Column(String(160), nullable=False)
    institution = Column(String(180), nullable=True)
    year_completed = Column(Integer, nullable=True)
    document_filename = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class PlatformCommission(Base):
    __tablename__ = "platform_commissions"

    id = Column(Integer, primary_key=True, index=True)
    commission_percent = Column(Float, default=10.0, nullable=False)
    fixed_fee_inr = Column(Integer, default=0, nullable=False)
    updated_by_admin_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    notes = Column(String(240), nullable=True)
    updated_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class ConsultationPayment(Base):
    __tablename__ = "consultation_payments"

    id = Column(Integer, primary_key=True, index=True)
    consultation_id = Column(Integer, ForeignKey("expert_consultations.id"), nullable=False, index=True)
    farmer_user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    expert_id = Column(Integer, ForeignKey("expert_profiles.id"), nullable=True, index=True)
    provider = Column(String(32), default="sandbox", nullable=False)  # razorpay | sandbox
    idempotency_key = Column(String(120), unique=True, nullable=False, index=True)
    order_id = Column(String(120), unique=True, nullable=True, index=True)
    payment_id = Column(String(120), unique=True, nullable=True, index=True)
    amount_inr = Column(Integer, default=0, nullable=False)
    platform_fee_inr = Column(Integer, default=0, nullable=False)
    expert_payout_inr = Column(Integer, default=0, nullable=False)
    currency = Column(String(8), default="INR", nullable=False)
    status = Column(String(28), default="created", nullable=False, index=True)  # created | paid | failed | refund_pending | refunded
    failure_reason = Column(String(255), nullable=True)
    webhook_verified = Column(Boolean, default=False, nullable=False)
    raw_event_id = Column(String(120), unique=True, nullable=True, index=True)
    paid_at = Column(DateTime(timezone=True), nullable=True)
    refunded_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False, index=True)


class ConsultationReview(Base):
    __tablename__ = "consultation_reviews"

    id = Column(Integer, primary_key=True, index=True)
    consultation_id = Column(Integer, ForeignKey("expert_consultations.id"), unique=True, nullable=False, index=True)
    farmer_user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    expert_id = Column(Integer, ForeignKey("expert_profiles.id"), nullable=True, index=True)
    rating = Column(Integer, nullable=False)
    review_text = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


# ============================================================
# LIVE MANDI RATES & AUTO-UPDATED GOVT SCHEME FEED
# ============================================================

class MandiPriceCache(Base):
    __tablename__ = "mandi_prices_cache"

    id = Column(Integer, primary_key=True, index=True)
    state = Column(String(80), nullable=False, index=True)
    district = Column(String(120), nullable=True, index=True)
    market = Column(String(160), nullable=False)
    commodity = Column(String(120), nullable=False, index=True)
    variety = Column(String(120), nullable=True)
    grade = Column(String(80), nullable=True)
    arrival_date = Column(String(32), nullable=True, index=True)
    min_price = Column(Float, nullable=True)
    max_price = Column(Float, nullable=True)
    modal_price = Column(Float, nullable=True)
    fetched_at = Column(DateTime(timezone=True), default=utcnow, nullable=False, index=True)


class GovtSchemeUpdate(Base):
    __tablename__ = "govt_scheme_updates"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(350), nullable=False)
    source_name = Column(String(140), nullable=False)
    source_url = Column(String(600), unique=True, nullable=False, index=True)
    language = Column(String(10), default="en", nullable=False, index=True)
    category = Column(String(32), default="official_pib", nullable=False, index=True)  # official_pib | scheme_news
    published_at = Column(String(80), nullable=True)
    published_ts = Column(DateTime(timezone=True), nullable=True, index=True)
    fetched_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class GovtHelpline(Base):
    __tablename__ = "govt_helplines"

    id = Column(Integer, primary_key=True, index=True)
    level = Column(String(24), nullable=False, index=True)  # central | state | district | kcc
    name = Column(String(200), nullable=False)
    state = Column(String(100), nullable=True, index=True)
    district = Column(String(100), nullable=True)
    phone = Column(String(80), nullable=False)
    toll_free = Column(Boolean, default=False, nullable=False)
    hours = Column(String(120), nullable=True)
    official_source = Column(String(200), nullable=False)
    source_url = Column(String(300), nullable=True)
    last_verified = Column(String(20), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class GovtService(Base):
    __tablename__ = "govt_services"

    id = Column(Integer, primary_key=True, index=True)
    slug = Column(String(100), unique=True, nullable=False, index=True)
    name_en = Column(String(220), nullable=False)
    name_hi = Column(String(220), nullable=False)
    description_en = Column(Text, nullable=False)
    description_hi = Column(Text, nullable=False)
    eligibility_en = Column(Text, nullable=False)
    eligibility_hi = Column(Text, nullable=False)
    benefits_en = Column(Text, nullable=False)
    benefits_hi = Column(Text, nullable=False)
    documents_en = Column(Text, nullable=False)
    documents_hi = Column(Text, nullable=False)
    apply_steps_en = Column(Text, nullable=False)
    apply_steps_hi = Column(Text, nullable=False)
    official_url = Column(String(300), nullable=False)
    contact_info = Column(String(240), nullable=True)
    last_verified = Column(String(20), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)


class Farm(Base):
    __tablename__ = "farms"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    guest_id = Column(String(120), nullable=True, index=True)
    name = Column(String(140), nullable=False)
    location = Column(String(160), nullable=True)
    total_area_acres = Column(Float, nullable=True)
    soil_type = Column(String(60), nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    fields = relationship("FarmField", back_populates="farm", cascade="all, delete-orphan")
    expenses = relationship("FarmExpense", back_populates="farm", cascade="all, delete-orphan")


class FarmField(Base):
    __tablename__ = "farm_fields"

    id = Column(Integer, primary_key=True, index=True)
    farm_id = Column(Integer, ForeignKey("farms.id"), nullable=False, index=True)
    name = Column(String(120), nullable=False)
    area_acres = Column(Float, nullable=True)
    current_crop = Column(String(120), nullable=True)
    growing_stage = Column(String(60), nullable=True)
    sowing_date = Column(String(20), nullable=True)

    farm = relationship("Farm", back_populates="fields")


class FarmExpense(Base):
    __tablename__ = "farm_expenses"

    id = Column(Integer, primary_key=True, index=True)
    farm_id = Column(Integer, ForeignKey("farms.id"), nullable=False, index=True)
    category = Column(String(40), nullable=False, index=True)  # seed | fertilizer | irrigation | labor | equipment | other
    amount_inr = Column(Float, nullable=False)
    description = Column(String(240), nullable=True)
    expense_date = Column(String(20), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    farm = relationship("Farm", back_populates="expenses")


class KnowledgeArticle(Base):
    __tablename__ = "knowledge_articles"

    id = Column(Integer, primary_key=True, index=True)
    slug = Column(String(120), unique=True, nullable=False, index=True)
    category = Column(String(40), nullable=False, index=True)
    title_en = Column(String(200), nullable=False)
    title_hi = Column(String(200), nullable=False)
    summary_en = Column(Text, nullable=False)
    summary_hi = Column(Text, nullable=False)
    content_en = Column(Text, nullable=False)
    content_hi = Column(Text, nullable=False)
    source_name = Column(String(160), nullable=True)
    source_url = Column(String(300), nullable=True)
    is_published = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class SavedArticle(Base):
    __tablename__ = "saved_articles"

    id = Column(Integer, primary_key=True, index=True)
    actor_key = Column(String(160), nullable=False, index=True)
    article_id = Column(Integer, ForeignKey("knowledge_articles.id"), nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


# ============================================================
# GLOBAL AI CROP INTELLIGENCE — WAVE 0 REGISTRY & TRANSPARENCY
# ============================================================

class CropCatalog(Base):
    __tablename__ = "crop_catalog"

    id = Column(Integer, primary_key=True, index=True)
    crop_key = Column(String(80), unique=True, nullable=False, index=True)
    name_en = Column(String(120), nullable=False)
    name_hi = Column(String(120), nullable=False)
    scientific_name = Column(String(160), nullable=True)
    category = Column(String(40), nullable=False, index=True)  # food_grain | vegetable | fruit | cash_crop | pulse_oilseed | spice_other
    support_status = Column(String(24), nullable=False, default="coming_soon", index=True)  # trained | in_testing | coming_soon
    region_tags = Column(String(200), nullable=True)
    reference_source = Column(String(240), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class DiseaseCatalog(Base):
    __tablename__ = "disease_catalog"

    id = Column(Integer, primary_key=True, index=True)
    disease_key = Column(String(100), unique=True, nullable=False, index=True)
    name_en = Column(String(160), nullable=False)
    name_hi = Column(String(160), nullable=False)
    pathogen_type = Column(String(32), nullable=False, index=True)  # fungal | bacterial | viral | pest | nutrient | healthy
    scientific_name = Column(String(160), nullable=True)
    summary_en = Column(Text, nullable=True)
    summary_hi = Column(Text, nullable=True)
    symptoms_json = Column(Text, nullable=False, default="[]")
    prevention_json = Column(Text, nullable=False, default="[]")
    expert_trigger_note = Column(Text, nullable=True)
    source_url = Column(String(300), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class CropDiseaseMap(Base):
    __tablename__ = "crop_disease_map"

    id = Column(Integer, primary_key=True, index=True)
    crop_id = Column(Integer, ForeignKey("crop_catalog.id"), nullable=False, index=True)
    disease_id = Column(Integer, ForeignKey("disease_catalog.id"), nullable=False, index=True)
    class_key = Column(String(160), unique=True, nullable=False, index=True)
    support_status = Column(String(24), nullable=False, default="coming_soon", index=True)  # trained | in_testing | coming_soon
    reference_citation = Column(String(240), nullable=True)


class DatasetSource(Base):
    __tablename__ = "dataset_sources"

    id = Column(Integer, primary_key=True, index=True)
    dataset_key = Column(String(80), unique=True, nullable=False, index=True)
    name = Column(String(180), nullable=False)
    focus = Column(String(240), nullable=False)
    approx_scale = Column(String(120), nullable=True)
    official_url = Column(String(300), nullable=False)
    license_name = Column(String(140), nullable=False)
    commercial_allowed = Column(Boolean, default=False, nullable=False)
    attribution_text = Column(Text, nullable=True)
    verified_at = Column(String(32), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class DatasetVersion(Base):
    __tablename__ = "dataset_versions"

    id = Column(Integer, primary_key=True, index=True)
    version_tag = Column(String(80), unique=True, nullable=False, index=True)
    description = Column(Text, nullable=True)
    total_images = Column(Integer, nullable=False, default=0)
    train_count = Column(Integer, nullable=False, default=0)
    val_count = Column(Integer, nullable=False, default=0)
    test_count = Column(Integer, nullable=False, default=0)
    field_test_count = Column(Integer, nullable=False, default=0)
    dedup_removed = Column(Integer, nullable=False, default=0)
    manifest_sha256 = Column(String(128), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class ModelVersion(Base):
    __tablename__ = "model_versions"

    id = Column(Integer, primary_key=True, index=True)
    version_tag = Column(String(80), unique=True, nullable=False, index=True)
    architecture = Column(String(120), nullable=False)
    dataset_version_id = Column(Integer, ForeignKey("dataset_versions.id"), nullable=True)
    artifact_name = Column(String(200), nullable=True)
    artifact_size_mb = Column(Float, nullable=True)
    num_crops = Column(Integer, nullable=False, default=0)
    num_classes = Column(Integer, nullable=False, default=0)
    val_accuracy = Column(Float, nullable=True)
    macro_precision = Column(Float, nullable=True)
    macro_recall = Column(Float, nullable=True)
    macro_f1 = Column(Float, nullable=True)
    field_test_accuracy = Column(Float, nullable=True)
    calibration_ece = Column(Float, nullable=True)
    is_active = Column(Boolean, default=False, nullable=False, index=True)
    is_staging = Column(Boolean, default=False, nullable=False)
    trained_at = Column(String(40), nullable=True)
    limitations_md = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class ModelClassMetric(Base):
    __tablename__ = "model_class_metrics"

    id = Column(Integer, primary_key=True, index=True)
    model_version_id = Column(Integer, ForeignKey("model_versions.id"), nullable=False, index=True)
    class_key = Column(String(160), nullable=False, index=True)
    split = Column(String(24), nullable=False, default="val")  # val | field_test
    support = Column(Integer, nullable=False, default=0)
    precision_pct = Column(Float, nullable=False, default=0.0)
    recall_pct = Column(Float, nullable=False, default=0.0)
    f1_pct = Column(Float, nullable=False, default=0.0)


# ============================================================
# WAVE 3: AGRICULTURAL PEST INTELLIGENCE TABLES
# ============================================================

class PestCatalog(Base):
    __tablename__ = "pest_catalog"

    id = Column(Integer, primary_key=True, index=True)
    pest_key = Column(String(80), unique=True, nullable=False, index=True)
    name_en = Column(String(140), nullable=False)
    name_hi = Column(String(140), nullable=False)
    scientific_name = Column(String(160), nullable=True)
    pest_group = Column(String(40), nullable=False, index=True)  # sucking | chewing | borer | mite | locust | leaf_miner
    detection_mode = Column(String(32), nullable=False, default="classification")  # damage_classification | classification | object_detection
    support_status = Column(String(24), nullable=False, default="coming_soon", index=True)  # trained | in_testing | coming_soon
    affected_crops_json = Column(Text, nullable=False, default="[]")
    symptoms_en = Column(Text, nullable=True)
    symptoms_hi = Column(Text, nullable=True)
    prevention_json = Column(Text, nullable=False, default="[]")
    expert_note = Column(Text, nullable=True)
    reference_source = Column(String(240), nullable=True)
    verified_at = Column(String(32), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class PestScan(Base):
    __tablename__ = "pest_scans"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    guest_id = Column(String(120), nullable=True, index=True)
    image_filename = Column(String(255), nullable=False)
    status = Column(String(40), nullable=False, default="model_pending")  # detected_damage | detected_pest | model_pending | not_plant | low_confidence
    predicted_pest_key = Column(String(120), nullable=True)
    confidence = Column(Float, nullable=False, default=0.0)
    detection_mode = Column(String(32), nullable=False, default="classification")
    detection_boxes_json = Column(Text, nullable=False, default="[]")
    model_version_tag = Column(String(80), nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False, index=True)


# ============================================================
# WAVE 4: NUTRIENT DEFICIENCY INTELLIGENCE TABLES
# ============================================================

class NutrientCatalog(Base):
    __tablename__ = "nutrient_catalog"

    id = Column(Integer, primary_key=True, index=True)
    nutrient_key = Column(String(40), unique=True, nullable=False, index=True)
    symbol = Column(String(8), nullable=False)
    name_en = Column(String(120), nullable=False)
    name_hi = Column(String(120), nullable=False)
    group_type = Column(String(24), nullable=False)  # primary_macro | secondary_macro | micro
    mobility = Column(String(32), nullable=False)  # mobile | immobile
    support_status = Column(String(24), nullable=False, default="coming_soon", index=True)
    affected_crops_json = Column(Text, nullable=False, default="[]")
    symptoms_en = Column(Text, nullable=False)
    symptoms_hi = Column(Text, nullable=False)
    causes_en = Column(Text, nullable=False)
    prevention_json = Column(Text, nullable=False, default="[]")
    reference_source = Column(String(240), nullable=False)
    verified_at = Column(String(32), nullable=True)


class NutrientScan(Base):
    __tablename__ = "nutrient_scans"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    guest_id = Column(String(120), nullable=True, index=True)
    image_filename = Column(String(255), nullable=False)
    status = Column(String(40), nullable=False, default="model_pending")  # model_pending | not_plant | detected
    predicted_nutrient_key = Column(String(40), nullable=True)
    confidence = Column(Float, nullable=False, default=0.0)
    model_version_tag = Column(String(80), nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False, index=True)
