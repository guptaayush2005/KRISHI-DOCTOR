"""Safe CLI utility to create or promote a KRISHI DOCTOR administrator account.

Usage:
    .\venv\Scripts\python.exe backend\create_admin.py admin@example.com STRONG_PASSWORD "Admin Name"
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from app.auth import hash_password
from app.database import SessionLocal, init_db
from app.models import User


def main():
    if len(sys.argv) < 3:
        print("Usage: python backend/create_admin.py <email> <password> [name]")
        sys.exit(1)

    email = sys.argv[1].strip().lower()
    password = sys.argv[2]
    name = sys.argv[3].strip() if len(sys.argv) >= 4 else "KRISHI Admin"

    if len(password) < 8:
        print("ERROR: Admin password must be at least 8 characters.")
        sys.exit(1)

    init_db()
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.email == email).first()
        if user:
            user.role = "admin"
            user.is_active = True
            user.password_hash = hash_password(password)
            if len(sys.argv) >= 4:
                user.name = name
            db.commit()
            print(f"Promoted existing user '{email}' to active admin.")
        else:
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
