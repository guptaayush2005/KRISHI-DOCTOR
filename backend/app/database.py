import os
import ssl
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import sessionmaker, declarative_base
from .config import DATABASE_URL


def _prepare_database_config(raw_url: str):
    """Normalize SQLite / Cloud MySQL (Aiven, TiDB, Railway, RDS) URLs and SSL options."""
    url = raw_url.strip()
    if url.startswith("mysql://"):
        url = "mysql+pymysql://" + url[len("mysql://"):]

    if url.startswith("sqlite"):
        return url, {"pool_pre_ping": True, "connect_args": {"check_same_thread": False}}

    parsed = urlsplit(url)
    params = parse_qsl(parsed.query, keep_blank_values=True)
    cleaned_params = []
    need_ssl = False
    for key, val in params:
        lower = key.lower()
        if lower in {"ssl-mode", "ssl_mode", "sslmode"}:
            if val.upper() not in {"DISABLED", "OFF", "FALSE", "0"}:
                need_ssl = True
            continue
        if lower == "ssl":
            if val.lower() in {"true", "1", "required", "yes"}:
                need_ssl = True
            continue
        cleaned_params.append((key, val))

    if "charset" not in {k.lower() for k, _ in cleaned_params} and url.startswith("mysql+pymysql"):
        cleaned_params.append(("charset", "utf8mb4"))

    host = (parsed.hostname or "").lower()
    if any(marker in host for marker in ("aivencloud.com", "tidbcloud.com", "psdb.cloud", "rds.amazonaws.com", "mysql.database.azure.com")):
        need_ssl = True

    ssl_ca = os.getenv("DB_SSL_CA", "").strip()
    connect_args = {}
    if need_ssl or ssl_ca or os.getenv("DB_SSL_REQUIRED", "").lower() in {"1", "true", "yes"}:
        if ssl_ca and os.path.exists(ssl_ca):
            connect_args["ssl"] = {"ca": ssl_ca}
        else:
            ctx = ssl.create_default_context()
            connect_args["ssl"] = ctx

    normalized_url = urlunsplit((parsed.scheme, parsed.netloc, parsed.path, urlencode(cleaned_params), parsed.fragment))
    kwargs = {"pool_pre_ping": True, "pool_recycle": 1800}
    if connect_args:
        kwargs["connect_args"] = connect_args
    return normalized_url, kwargs


_effective_url, engine_kwargs = _prepare_database_config(DATABASE_URL)
is_sqlite = _effective_url.startswith("sqlite")

engine = create_engine(_effective_url, **engine_kwargs)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _ensure_phase2_columns():
    """Safely add Phase 2 columns to existing SQLite/MySQL databases without data loss."""
    inspector = inspect(engine)
    tables = set(inspector.get_table_names())
    with engine.begin() as conn:
        if "users" in tables:
            user_cols = {c["name"] for c in inspector.get_columns("users")}
            if "role" not in user_cols:
                conn.execute(text("ALTER TABLE users ADD COLUMN role VARCHAR(20) NOT NULL DEFAULT 'user'"))
            if "is_active" not in user_cols:
                conn.execute(text("ALTER TABLE users ADD COLUMN is_active BOOLEAN NOT NULL DEFAULT 1"))
            if "last_active_at" not in user_cols:
                conn.execute(text("ALTER TABLE users ADD COLUMN last_active_at DATETIME"))
            if "token_version" not in user_cols:
                conn.execute(text("ALTER TABLE users ADD COLUMN token_version INTEGER NOT NULL DEFAULT 1"))
        if "scans" in tables:
            scan_cols = {c["name"] for c in inspector.get_columns("scans")}
            if "guest_id" not in scan_cols:
                conn.execute(text("ALTER TABLE scans ADD COLUMN guest_id VARCHAR(120)"))
            if "model_version_id" not in scan_cols:
                conn.execute(text("ALTER TABLE scans ADD COLUMN model_version_id INTEGER"))
        if "community_posts" in tables:
            cp_cols = {c["name"] for c in inspector.get_columns("community_posts")}
            if "category" not in cp_cols:
                conn.execute(text("ALTER TABLE community_posts ADD COLUMN category VARCHAR(40) NOT NULL DEFAULT 'diseases'"))
        if "community_replies" in tables:
            cr_cols = {c["name"] for c in inspector.get_columns("community_replies")}
            if "parent_reply_id" not in cr_cols:
                conn.execute(text("ALTER TABLE community_replies ADD COLUMN parent_reply_id INTEGER"))
        if "expert_profiles" in tables:
            ep_cols = {c["name"] for c in inspector.get_columns("expert_profiles")}
            for col_name, col_def in [
                ("phone", "VARCHAR(32)"),
                ("experience_years", "INTEGER NOT NULL DEFAULT 0"),
                ("organization", "VARCHAR(180)"),
                ("registration_no", "VARCHAR(120)"),
                ("certificate_filename", "VARCHAR(255)"),
                ("photo_filename", "VARCHAR(255)"),
                ("verification_status", "VARCHAR(32) NOT NULL DEFAULT 'pending'"),
                ("availability_status", "VARCHAR(20) NOT NULL DEFAULT 'offline'"),
                ("last_heartbeat_at", "DATETIME"),
                ("admin_notes", "TEXT"),
                ("state", "VARCHAR(80)"),
                ("consultation_fee_inr", "INTEGER NOT NULL DEFAULT 0"),
            ]:
                if col_name not in ep_cols:
                    conn.execute(text(f"ALTER TABLE expert_profiles ADD COLUMN {col_name} {col_def}"))
        if "expert_consultations" in tables:
            ec_cols = {c["name"] for c in inspector.get_columns("expert_consultations")}
            for col_name, col_def in [
                ("closed_at", "DATETIME"),
                ("farmer_rating", "INTEGER"),
                ("farmer_feedback", "TEXT"),
                ("consultation_fee_inr", "INTEGER NOT NULL DEFAULT 0"),
                ("platform_fee_inr", "INTEGER NOT NULL DEFAULT 0"),
                ("total_payable_inr", "INTEGER NOT NULL DEFAULT 0"),
                ("currency", "VARCHAR(8) NOT NULL DEFAULT 'INR'"),
                ("payment_status", "VARCHAR(28) NOT NULL DEFAULT 'not_required'"),
                ("razorpay_order_id", "VARCHAR(120)"),
                ("razorpay_payment_id", "VARCHAR(120)"),
            ]:
                if col_name not in ec_cols:
                    conn.execute(text(f"ALTER TABLE expert_consultations ADD COLUMN {col_name} {col_def}"))


def init_db():
    from . import models  # noqa: F401
    Base.metadata.create_all(bind=engine)
    _ensure_phase2_columns()


def get_db_dialect() -> str:
    return engine.dialect.name
