import sqlite3, hashlib, os
from datetime import datetime

db_path = r"C:\Projects\Sahaya\backend\sahaya.db"
conn = sqlite3.connect(db_path)
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name VARCHAR(120) NOT NULL DEFAULT 'Member',
    email VARCHAR(255) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    role VARCHAR(32) NOT NULL DEFAULT 'user',
    is_verified BOOLEAN NOT NULL DEFAULT 1,
    verification_code VARCHAR(12),
    verification_expires_at DATETIME,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
)
""")

cols = [r[1] for r in cur.execute("PRAGMA table_info(users)").fetchall()]
if "role" not in cols:
    cur.execute("ALTER TABLE users ADD COLUMN role VARCHAR(32) NOT NULL DEFAULT 'user'")
if "is_verified" not in cols:
    cur.execute("ALTER TABLE users ADD COLUMN is_verified BOOLEAN NOT NULL DEFAULT 1")
if "verification_code" not in cols:
    cur.execute("ALTER TABLE users ADD COLUMN verification_code VARCHAR(12)")
if "verification_expires_at" not in cols:
    cur.execute("ALTER TABLE users ADD COLUMN verification_expires_at DATETIME")

cur.execute("""
CREATE TABLE IF NOT EXISTS support_analytics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_email VARCHAR(255),
    category_name VARCHAR(120) NOT NULL,
    urgency_level VARCHAR(32) DEFAULT 'moderate',
    location VARCHAR(120) DEFAULT 'India',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
)
""")

# Seed baseline analytics if empty so admin graph renders immediately
count_logs = cur.execute("SELECT COUNT(*) FROM support_analytics").fetchone()[0]
if count_logs == 0:
    sample_logs = [
        ("member1@example.com", "Anxiety & Panic Support", "moderate", "Bengaluru"),
        ("member2@example.com", "Workplace & Academic Burnout", "low", "Hubballi"),
        ("member3@example.com", "Domestic Safety & Legal Aid", "high", "Mumbai"),
        ("member4@example.com", "Anxiety & Panic Support", "moderate", "Delhi"),
        ("member5@example.com", "Depression & Emotional Distress", "high", "Bengaluru"),
        ("member6@example.com", "Relationship & Family Counseling", "low", "Pune"),
    ]
    cur.executemany(
        "INSERT INTO support_analytics (user_email, category_name, urgency_level, location) VALUES (?, ?, ?, ?)",
        sample_logs
    )

conn.commit()
conn.close()
print("SQLite schema and analytics table ready.")
