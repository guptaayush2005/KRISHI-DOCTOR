# TiDB Cloud MySQL — Safe Alembic Adoption & Backup Checklist (`DB-001`)

> **CRITICAL SAFETY RULE:** NEVER run `alembic stamp 0001_baseline` or `alembic upgrade head` on production TiDB until **ALL** backup checkboxes below are verified AND the project owner gives explicit approval.

## Step 1 — Pre-Migration Backup Verification
- [ ] Log into TiDB Cloud Console → Cluster → **Backups** → create a **Manual Snapshot** (label: `pre-alembic-baseline-YYYY-MM-DD`).
- [ ] Verify snapshot status shows **`Completed`** with non-zero backup size.
- [ ] Record the snapshot timestamp & cluster ID securely (never commit credentials).
- [ ] Export row counts of critical tables read-only (`users`, `scans`, `expert_profiles`, `expert_consultations`, `consultation_messages`, `consultation_payments`).

## Step 2 — Read-Only Drift Check (Staging / Restored Copy Recommended)
```bash
ALEMBIC_DATABASE_URL="mysql+pymysql://<user>:<pass>@<host>:4000/<db>?ssl=true" \
  python -m alembic check
```
- Confirm zero unexpected `DROP TABLE` or `DROP COLUMN` operations.
- Resolve any column/index mismatch with a reviewed additive migration before stamping.

## Step 3 — Stamp Baseline (NO Tables Created or Dropped!)
```bash
ALEMBIC_DATABASE_URL="mysql+pymysql://<user>:<pass>@<host>:4000/<db>?ssl=true" \
  python -m alembic stamp 0001_baseline
```
- Verify: `SELECT version_num FROM alembic_version;` returns `0001_baseline`.
- Confirm row counts match Step 1 exactly.

## Step 4 — Future Schema Changes Procedure
1. Create migration: `python -m alembic revision --autogenerate -m "describe change"`.
2. Inspect generated SQL manually (ban accidental drops on live data).
3. Test `upgrade -> downgrade -> upgrade` on isolated SQLite / staging MySQL.
4. Take TiDB snapshot, then execute `alembic upgrade head` with explicit approval.
5. Keep `_ensure_phase2_columns()` intact until Step 3 is confirmed live.
