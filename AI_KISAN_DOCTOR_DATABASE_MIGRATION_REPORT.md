# AI KISAN DOCTOR — Database & Alembic Migration Report (`DB-001`)

**Date:** `2026-12-28` | **Status:** **BASELINE IMPLEMENTED & ROUND-TRIP TESTED ON DISPOSABLE SQLITE** | **Production TiDB:** **NOT MODIFIED**

## 1. Alembic Configuration Added
- `alembic.ini` — dynamic URL (blank `sqlalchemy.url`, zero hardcoded credentials).
- `backend/alembic/env.py` — reads `ALEMBIC_DATABASE_URL` or `DATABASE_URL` and reuses `app.database._prepare_database_config()` (preserving TiDB TLS + `utf8mb4`).
- `backend/alembic/versions/0001_baseline_baseline_schema_45_tables.py` — complete baseline covering all **45 SQLAlchemy tables**.
- Added `alembic>=1.13.0` to `backend/requirements-dev.txt` (installed in local `venv\`).

## 2. Disposable Database Verification Evidence
Tested on `scratch/alembic_roundtrip.db` (isolated SQLite; zero connection to live TiDB Cloud):
1. `alembic revision --autogenerate --rev-id 0001_baseline -m "baseline schema 45 tables"` → **SUCCESS**
2. `alembic upgrade head` → **`ALEMBIC_VERSION=[('0001_baseline',)]`**
   - **`TABLE_COUNT=45`**
   - **`INDEX_COUNT=172`**
   - **`FOREIGN_KEY_COUNT=48`**
3. `alembic downgrade base` → **SUCCESS** (dropped cleanly)
4. `alembic upgrade head` → **SUCCESS** (re-created all 45 tables cleanly)

## 3. Safe Production Adoption Runbook (TiDB Cloud MySQL)
> **CRITICAL:** Do NOT run `alembic upgrade head` blindly on an existing TiDB database that already has tables!
1. Take a full TiDB Cloud snapshot/backup first.
2. Verify schema drift against a staging copy using `ALEMBIC_DATABASE_URL=... alembic check`.
3. Because all 45 tables already exist on live TiDB, mark the baseline without re-creating tables:
   ```bash
   ALEMBIC_DATABASE_URL="mysql+pymysql://..." alembic stamp 0001_baseline
   ```
4. For all future schema changes, generate small additive revisions (`alembic revision --autogenerate -m "..."`), review manually (no accidental drops!), test upgrade + downgrade on a disposable DB, back up TiDB, and then run `alembic upgrade head`.
5. Keep `_ensure_phase2_columns()` intact until `alembic stamp 0001_baseline` is confirmed on production.

## 4. Remaining External Step
- Live TiDB schema-diff comparison (`alembic check`) & `alembic stamp 0001_baseline`: **Awaiting user approval + backup confirmation.**
