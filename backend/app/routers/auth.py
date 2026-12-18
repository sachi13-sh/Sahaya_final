import secrets
from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app import config
from app.database import get_db
from app.models import User
from app.schemas import (
    UserRegister,
    UserLogin,
    TokenResponse,
    UserResponse,
    RegisterPendingResponse,
    VerifyEmailRequest,
    ResendOtpRequest,
)
from app.security import hash_password, verify_password, create_access_token, get_current_user
from app.services.email_service import send_verification_email

router = APIRouter(prefix="/api/v1/auth", tags=["Authentication & Access Control"])

def _generate_otp() -> str:
    return f"{secrets.randbelow(900000) + 100000}"

def _development_otp(sent: bool, otp: str) -> str | None:
    if sent:
        return None
    if config.APP_ENV == "production":
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Email verification is temporarily unavailable. Please try again later.",
        )
    return otp

@router.post("/register", response_model=RegisterPendingResponse, status_code=status.HTTP_201_CREATED)
def register_user(payload: UserRegister, db: Session = Depends(get_db)):
    email_clean = payload.email.lower().strip()
    existing = db.query(User).filter(User.email == email_clean).first()

    otp = _generate_otp()
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=15)

    if existing:
        if existing.is_verified:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="An account with this email already exists. Please sign in."
            )
        existing.full_name = payload.full_name.strip()
        existing.hashed_password = hash_password(payload.password)
        existing.age_group = payload.age_group
        existing.city_district = payload.city_district.strip() if payload.city_district else None
        existing.state = payload.state.strip() if payload.state else None
        existing.verification_code = otp
        existing.verification_expires_at = expires_at
        db.commit()
        sent = send_verification_email(email_clean, existing.full_name, otp)
        return RegisterPendingResponse(
            message="Verification code sent to your email. Enter the 6-digit code to activate your account.",
            email=email_clean,
            dev_otp=_development_otp(sent, otp),
        )

    user = User(
        full_name=payload.full_name.strip(),
        email=email_clean,
        hashed_password=hash_password(payload.password),
        role="user",
        age_group=payload.age_group,
        city_district=payload.city_district.strip() if payload.city_district else None,
        state=payload.state.strip() if payload.state else None,
        is_verified=False,
        verification_code=otp,
        verification_expires_at=expires_at,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    sent = send_verification_email(email_clean, user.full_name, otp)
    return RegisterPendingResponse(
        message="Account created. Please verify your email using the 6-digit code sent to your inbox.",
        email=email_clean,
        dev_otp=_development_otp(sent, otp),
    )

@router.post("/verify-email", response_model=TokenResponse)
def verify_email(payload: VerifyEmailRequest, db: Session = Depends(get_db)):
    email_clean = payload.email.lower().strip()
    user = db.query(User).filter(User.email == email_clean).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found.")

    if user.is_verified:
        token = create_access_token(user_id=user.id, role=user.role)
        return TokenResponse(access_token=token, user=UserResponse.model_validate(user))

    if not user.verification_code or user.verification_code != payload.otp_code.strip():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid verification code.")

    if user.verification_expires_at:
        exp = user.verification_expires_at
        if exp.tzinfo is None:
            exp = exp.replace(tzinfo=timezone.utc)
        if datetime.now(timezone.utc) > exp:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Verification code has expired. Please request a new code."
            )

    user.is_verified = True
    user.verification_code = None
    user.verification_expires_at = None
    db.commit()
    db.refresh(user)

    token = create_access_token(user_id=user.id, role=user.role)
    return TokenResponse(access_token=token, user=UserResponse.model_validate(user))

@router.post("/resend-otp", response_model=RegisterPendingResponse)
def resend_verification_otp(payload: ResendOtpRequest, db: Session = Depends(get_db)):
    email_clean = payload.email.lower().strip()
    user = db.query(User).filter(User.email == email_clean).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found.")
    if user.is_verified:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email is already verified. Please sign in.")

    otp = _generate_otp()
    user.verification_code = otp
    user.verification_expires_at = datetime.now(timezone.utc) + timedelta(minutes=15)
    db.commit()

    sent = send_verification_email(email_clean, user.full_name, otp)
    return RegisterPendingResponse(
        message="A new 6-digit verification code has been sent to your email.",
        email=email_clean,
        dev_otp=_development_otp(sent, otp),
    )

@router.post("/login", response_model=TokenResponse)
def login_user(payload: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email.lower().strip()).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password."
        )
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account is deactivated.")
    if not user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="EMAIL_NOT_VERIFIED"
        )

    token = create_access_token(user_id=user.id, role=user.role)
    return TokenResponse(access_token=token, user=UserResponse.model_validate(user))

@router.get("/me", response_model=UserResponse)
def get_profile(current_user: User = Depends(get_current_user)):
    return UserResponse.model_validate(current_user)
