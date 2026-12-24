r"""Automated safe backup & retention utility for KRISHI DOCTOR (Phase 7).

Creates:
1. Consistent SQLite online backup (or mysqldump command instructions for MySQL).
2. Compressed ZIP archive of uploaded leaf images (backend/uploads/).
3. Retention cleanup keeping only the newest KEEP_BACKUPS sets.

Usage:
    .\venv\Scripts\python.exe backend\backup_db.py
"""

import os
import shutil
import sqlite3
import zipfile
from datetime import datetime, timezone
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent
BACKUP_DIR = BACKEND_DIR / "backups"
DB_FILE = BACKEND_DIR / "krishi_doctor.db"
UPLOADS_DIR = BACKEND_DIR / "uploads"
KEEP_BACKUPS = int(os.getenv("KEEP_BACKUPS", "7"))


def create_backup():
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    out_dir = BACKUP_DIR / f"backup_{ts}"
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Safe online SQLite backup
    if DB_FILE.is_file():
        dest_db = out_dir / "krishi_doctor.db"
        src_conn = sqlite3.connect(str(DB_FILE))
        dst_conn = sqlite3.connect(str(dest_db))
        try:
            src_conn.backup(dst_conn)
            print(f"[OK] SQLite DB backed up -> {dest_db}")
        finally:
            dst_conn.close()
            src_conn.close()
    else:
        print("[INFO] Local SQLite DB not found (using external DB / MySQL? Use mysqldump).")

    # 2. Uploads image archive
    if UPLOADS_DIR.is_dir():
        zip_path = out_dir / "uploads.zip"
        with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for item in UPLOADS_DIR.rglob("*"):
                if item.is_file():
                    zf.write(item, arcname=item.relative_to(UPLOADS_DIR))
        print(f"[OK] Uploads archived -> {zip_path}")

    # 3. Retention policy
    all_backups = sorted(
        [p for p in BACKUP_DIR.iterdir() if p.is_dir() and p.name.startswith("backup_")],
        key=lambda p: p.name,
        reverse=True,
    )
    for old in all_backups[KEEP_BACKUPS:]:
        shutil.rmtree(old, ignore_errors=True)
        print(f"[CLEAN] Removed old backup -> {old.name}")

    print(f"[DONE] Backup complete ({len(all_backups[:KEEP_BACKUPS])} retained).")


if __name__ == "__main__":
    create_backup()
