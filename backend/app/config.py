import os
from datetime import timedelta

APP_ENV = os.getenv("APP_ENV", "development").strip().lower()
SECRET_KEY = os.getenv("SAHAYA_SECRET_KEY", "sahaya-dev-secret-key-change-in-prod-2026")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./sahaya.db")
CACHE_TTL_SECONDS = int(os.getenv("CACHE_TTL_SECONDS", "300"))
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
INITIAL_ADMIN_EMAIL = os.getenv(
    "INITIAL_ADMIN_EMAIL",
    "" if APP_ENV == "production" else "admin@Sahaya.org",
).strip().lower()
INITIAL_ADMIN_PASSWORD = os.getenv(
    "INITIAL_ADMIN_PASSWORD",
    "" if APP_ENV == "production" else "Admin@Sahaya2026",
)
