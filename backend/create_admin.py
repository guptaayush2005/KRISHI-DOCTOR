"""Safe CLI utility to create a KRISHI DOCTOR production administrator account.

Prevents duplicate admin accounts by default. Never hardcode passwords in source code.

Usage:
    .\venv\Scripts\python.exe backend\create_admin.py <email> <password> [name]
    .\venv\Scripts\python.exe backend\create_admin.py <email> <password> [name] --update
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from app.auth import hash_password
from app.database import SessionLocal, init_db
from app.models import User


def main():
    args = [a for a in sys.argv[1:] if a != "--update"]
    allow_update = "--update" in sys.argv[1:]

    if len(args) < 2:
        email = os.getenv("ADMIN_EMAIL", "").strip().lower()
        password = os.getenv("ADMIN_PASSWORD", "")
        name = os.getenv("ADMIN_NAME", "KRISHI Admin").strip() or "KRISHI Admin"
        if not email or not password:
            print("Usage: python backend/create_admin.py <email> <password> [name] [--update]")
            print("   or set ADMIN_EMAIL and ADMIN_PASSWORD environment variables.")
            sys.exit(1)
    else:
        email = args[0].strip().lower()
        password = args[1]
        name = args[2].strip() if len(args) >= 3 else "KRISHI Admin"

    if len(password) < 8:
        print("ERROR: Admin password must be at least 8 characters.")
        sys.exit(1)

    init_db()
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.email == email).first()
        if user:
            if user.role == "admin" and not allow_update:
                print(f"Admin account '{email}' already exists. No duplicate created (pass --update to rotate password).")
                return
            user.role = "admin"
            user.is_active = True
            user.password_hash = hash_password(password)
            if len(args) >= 3:
                user.name = name
            db.commit()
            print(f"Updated existing account '{email}' as active admin.")
        else:
            existing_admin = db.query(User).filter(User.role == "admin").first()
            if existing_admin and not allow_update:
                print(f"An admin account already exists ('{existing_admin.email}'). Refusing duplicate admin creation (pass --update to add another).")
                return
            user = User(
                name=name,
                email=email,
                password_hash=hash_password(password),
                auth_provider="local",
                role="admin",
                is_active=True,
                preferred_language="hi",
            )
            db.add(user)
            db.commit()
            print(f"Created new admin account '{email}'.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
