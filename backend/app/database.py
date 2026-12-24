from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import sessionmaker, declarative_base
from .config import DATABASE_URL

is_sqlite = DATABASE_URL.startswith("sqlite")

engine_kwargs = {"pool_pre_ping": True}
if is_sqlite:
    engine_kwargs["connect_args"] = {"check_same_thread": False}
else:
    engine_kwargs["pool_recycle"] = 1800

engine = create_engine(DATABASE_URL, **engine_kwargs)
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
            ]:
                if col_name not in ep_cols:
                    conn.execute(text(f"ALTER TABLE expert_profiles ADD COLUMN {col_name} {col_def}"))
        if "expert_consultations" in tables:
            ec_cols = {c["name"] for c in inspector.get_columns("expert_consultations")}
            for col_name, col_def in [
                ("closed_at", "DATETIME"),
                ("farmer_rating", "INTEGER"),
                ("farmer_feedback", "TEXT"),
            ]:
                if col_name not in ec_cols:
                    conn.execute(text(f"ALTER TABLE expert_consultations ADD COLUMN {col_name} {col_def}"))


def init_db():
    from . import models  # noqa: F401
    Base.metadata.create_all(bind=engine)
    _ensure_phase2_columns()


def get_db_dialect() -> str:
    return engine.dialect.name
