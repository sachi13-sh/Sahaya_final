import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
from app.database import engine, Base, SessionLocal
from app import config
from app.seed import seed_initial_data
from app.routers import auth, support, admin, chat

CORS_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173",
    ).split(",")
    if origin.strip()
]

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_initial_data(db)
    finally:
        db.close()
    yield

app = FastAPI(
    title="Sahaya API",
    description="Guided Support Navigation System for Women and Girls – Rule-Based Matching & Verified Support Directory API",
    version="1.0.0",
    lifespan=lifespan,
)

# Performance: GZip compression for JSON responses > 500 bytes
app.add_middleware(GZipMiddleware, minimum_size=500)

# Security: CORS configuration for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# Security Headers Middleware
@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Cache-Control"] = "no-store"
    return response

app.include_router(auth.router)
app.include_router(support.router)
app.include_router(admin.router)
app.include_router(admin.v1_router)
app.include_router(chat.router)

@app.get("/api/v1/health", tags=["System Health"])
def health_check():
    return {
        "status": "healthy",
        "service": "Sahaya Backend API",
        "version": "1.0.0",
        "ai_configured": bool(config.GEMINI_API_KEY),
        "ai_model": config.GEMINI_MODEL if config.GEMINI_API_KEY else None,
    }
