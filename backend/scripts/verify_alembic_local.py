"""Isolated Alembic baseline migration verifier (DB-001).

NEVER touches production TiDB Cloud MySQL. Always runs against a brand-new
temporary SQLite database, verifies upgrade -> schema counts -> downgrade -> upgrade,
and removes the temporary DB file afterwards.
"""

from __future__ import annotations

import os
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent


def _run_alembic(db_url: str, *args: str) -> None:
    env = os.environ.copy()
    env["ALEMBIC_DATABASE_URL"] = db_url
    proc = subprocess.run(
        [sys.executable, "-m", "alembic", *args],
        cwd=str(ROOT),
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"alembic {' '.join(args)} failed:\n{proc.stderr}\n{proc.stdout}")


def _inspect_sqlite(db_path: Path) -> dict:
    conn = sqlite3.connect(str(db_path))
    try:
        tables = sorted(r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'") if r[0] != "alembic_version")
        indexes = conn.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='index'").fetchone()[0]
        fks = sum(len(conn.execute(f'PRAGMA foreign_key_list("{t}")').fetchall()) for t in tables)
        ver_rows = conn.execute("SELECT version_num FROM alembic_version").fetchall() if conn.execute("SELECT name FROM sqlite_master WHERE name='alembic_version'").fetchone() else []
        return {"tables": len(tables), "indexes": indexes, "foreign_keys": fks, "version": [r[0] for r in ver_rows]}
    finally:
        conn.close()


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="kd_alembic_") as tmp:
        db_path = Path(tmp) / "isolated_verify.db"
        db_url = f"sqlite:///{db_path.as_posix()}"

        _run_alembic(db_url, "upgrade", "head")
        after_up = _inspect_sqlite(db_path)
        print("AFTER_UPGRADE_HEAD:", after_up)
        assert after_up["tables"] == 45, f"Expected 45 tables, got {after_up['tables']}"
        assert after_up["indexes"] == 172, f"Expected 172 indexes, got {after_up['indexes']}"
        assert after_up["foreign_keys"] == 48, f"Expected 48 FKs, got {after_up['foreign_keys']}"
        assert after_up["version"] == ["0001_baseline"]

        _run_alembic(db_url, "downgrade", "base")
        after_down = _inspect_sqlite(db_path)
        print("AFTER_DOWNGRADE_BASE:", after_down)
        assert after_down["tables"] == 0, f"Expected 0 tables after downgrade, got {after_down['tables']}"

        _run_alembic(db_url, "upgrade", "head")
        after_reup = _inspect_sqlite(db_path)
        print("AFTER_REUPGRADE_HEAD:", after_reup)
        assert after_reup == after_up
        print("PASS: Alembic 0001_baseline round-trip verified on isolated SQLite.")
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
