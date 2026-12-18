import sqlite3
import os

def migrate():
    db_path = os.path.join(os.path.dirname(__file__), "sahaya.db")
    if not os.path.exists(db_path):
        print("sahaya.db does not exist yet — it will be created automatically when FastAPI starts.")
        return
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cols = [r[1] for r in cur.execute("PRAGMA table_info(users)").fetchall()]
    if "is_verified" not in cols:
        cur.execute("ALTER TABLE users ADD COLUMN is_verified BOOLEAN NOT NULL DEFAULT 1")
    if "verification_code" not in cols:
        cur.execute("ALTER TABLE users ADD COLUMN verification_code VARCHAR(12)")
    if "verification_expires_at" not in cols:
        cur.execute("ALTER TABLE users ADD COLUMN verification_expires_at DATETIME")
    conn.commit()
    conn.close()
    print("SQLite database migrated successfully (is_verified + OTP columns added).")

if __name__ == "__main__":
    migrate()
