import sqlite3, hashlib
from app.database import SessionLocal
from sqlalchemy import text

try:
    from app.routers.auth import get_password_hash
    pw_hash = get_password_hash("Admin@Sahaya2026")
except Exception:
    pw_hash = hashlib.sha256("Admin@Sahaya2026".encode()).hexdigest()

db = SessionLocal()
existing = db.execute(text("SELECT id FROM users WHERE lower(email)='admin@Sahaya.org'")).fetchone()
if existing:
    db.execute(text("UPDATE users SET role='admin', is_verified=1, hashed_password=:pw WHERE id=:id"), {"pw": pw_hash, "id": existing.id})
else:
    db.execute(
        text("INSERT INTO users (full_name, email, hashed_password, role, is_verified) VALUES (:n, :e, :pw, 'admin', 1)"),
        {"n": "Organization Admin", "e": "admin@Sahaya.org", "pw": pw_hash}
    )
db.commit()
db.close()
print("Trusted Admin seeded: admin@Sahaya.org / Admin@Sahaya2026")
