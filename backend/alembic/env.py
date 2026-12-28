"""Alembic migration environment for AI KISAN DOCTOR / KRISHI DOCTOR.

Reads ALEMBIC_DATABASE_URL (preferred for disposable tests/dry-runs) or DATABASE_URL
from backend/.env and uses the exact TLS/charset settings from app.database.
NEVER run destructive migrations against production without a verified backup.
"""

from __future__ import annotations

import os
import sys
from logging.config import fileConfig
from pathlib import Path

from alembic import context
from sqlalchemy import create_engine, pool

BACKEND_DIR = Path(__file__).resolve().parent.parent
PROJECT_ROOT = BACKEND_DIR.parent
for path_str in (str(BACKEND_DIR), str(PROJECT_ROOT)):
    if path_str not in sys.path:
        sys.path.insert(0, path_str)

from app.config import DATABASE_URL  # noqa: E402
from app.database import Base, _prepare_database_config  # noqa: E402
import app.models  # noqa: E402,F401  (registers all 45 SQLAlchemy tables)

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def _resolve_url_and_kwargs():
    raw = (
        os.getenv("ALEMBIC_DATABASE_URL", "").strip()
        or config.get_main_option("sqlalchemy.url")
        or DATABASE_URL
    )
    return _prepare_database_config(raw)


def run_migrations_offline() -> None:
    url, _ = _resolve_url_and_kwargs()
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    url, engine_kwargs = _resolve_url_and_kwargs()
    engine_kwargs = dict(engine_kwargs)
    engine_kwargs.pop("pool_recycle", None)
    engine_kwargs.pop("pool_pre_ping", None)
    engine_kwargs["poolclass"] = pool.NullPool
    connectable = create_engine(url, **engine_kwargs)

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
            render_as_batch=url.startswith("sqlite"),
        )
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
