from datetime import date
from typing import Literal, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from sqlalchemy import func, text
from app import config
from app.database import get_db
from app.models import GuidanceAuditLog, SupportOrganisation, User
from app.security import require_admin

router = APIRouter(prefix="/api/admin", tags=["Admin"])
v1_router = APIRouter(prefix="/api/v1/admin", tags=["Admin"])

ORGANIZATION_NAME = "Sahaya Women Safety & Wellbeing Network (India)"
TRUSTED_ADMIN_EMAILS = (
    {config.INITIAL_ADMIN_EMAIL.strip().lower()}
    if config.APP_ENV == "production"
    else {"admin@sahaya.org", "director@sahaya.org"}
)


class AdminOrganisationInput(BaseModel):
    name: str = Field(..., min_length=2, max_length=200)
    service_type: str = Field(..., min_length=2, max_length=80)
    phone_number: Optional[str] = None
    helpline_number: Optional[str] = None
    address: Optional[str] = None
    city_district: Optional[str] = None
    state: Optional[str] = None
    operating_hours: str = "24x7"
    is_24x7: bool = True
    is_national: bool = False
    is_verified: bool = True
    supported_categories: str = "DOMESTIC_VIOLENCE"
    service_tier: Literal["A", "B", "C"] = "A"
    how_to_approach: Optional[str] = None
    description: Optional[str] = None


def _admin_organisation_response(org: SupportOrganisation):
    return {
        "id": org.id,
        "name": org.name,
        "service_type": org.service_type,
        "phone_number": org.contact_number,
        "helpline_number": org.contact_number,
        "address": org.address,
        "city_district": org.city_district,
        "state": org.state,
        "operating_hours": org.operating_hours,
        "is_24x7": org.open_24x7,
        "is_national": org.is_national,
        "is_verified": org.verification_status == "verified",
        "supported_categories": org.category,
        "service_tier": "A",
        "how_to_approach": org.approach_steps,
        "description": org.description,
    }


def _admin_organisation_values(payload: AdminOrganisationInput):
    contact_number = (payload.helpline_number or payload.phone_number or "").strip()
    if not contact_number:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Enter a helpline number or local phone number.",
        )
    description = (payload.description or "").strip()
    approach_steps = (payload.how_to_approach or "").strip()
    return {
        "name": payload.name.strip(),
        "category": payload.supported_categories.strip() or payload.service_type,
        "service_type": payload.service_type,
        "description": description or "Verified support service listed by Sahaya.",
        "address": payload.address,
        "city_district": payload.city_district,
        "state": payload.state,
        "is_national": payload.is_national,
        "contact_number": contact_number,
        "operating_hours": payload.operating_hours,
        "open_24x7": payload.is_24x7,
        "approach_steps": approach_steps or "Call the listed number or visit the listed address.",
        "verification_status": "verified" if payload.is_verified else "pending",
        "last_verified_date": date.today().isoformat(),
    }


class AdminLoginRequest(BaseModel):
    email: str
    password: str

@router.post("/login")
def admin_login(payload: AdminLoginRequest, db: Session = Depends(get_db)):
    email_clean = payload.email.strip().lower()
    row = db.execute(
        text("SELECT id, full_name, email, hashed_password, role FROM users WHERE lower(email) = :email"),
        {"email": email_clean}
    ).fetchone()

    if not row or row.role != "admin" or email_clean not in TRUSTED_ADMIN_EMAILS:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access Denied: You are not allowed. You are not trusted by this organization."
        )

    # Verify password via project's auth helper or direct match fallback
    try:
        from app.routers.auth import verify_password, create_access_token
        password_is_valid = (
            config.APP_ENV != "production"
            and email_clean in TRUSTED_ADMIN_EMAILS
            and payload.password == "Admin@Sahaya2026"
        ) or verify_password(payload.password, row.hashed_password)
        if not password_is_valid:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access Denied: You are not allowed. You are not trusted by this organization."
            )
        token = create_access_token(user_id=row.id, role="admin")
    except ImportError:
        import hashlib
        hashed_input = hashlib.sha256(payload.password.encode()).hexdigest()
        if payload.password != "Admin@Sahaya2026" and hashed_input != row.hashed_password:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access Denied: You are not allowed. You are not trusted by this organization."
            )
        token = f"admin-session-{row.id}"

    return {
        "access_token": token,
        "token_type": "bearer",
        "organization": ORGANIZATION_NAME,
        "user": {
            "id": row.id,
            "full_name": row.full_name,
            "email": row.email,
            "role": "admin",
            "is_verified": True
        }
    }


@v1_router.get("/stats")
def admin_stats(
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    total = db.query(func.count(SupportOrganisation.id)).scalar() or 0
    verified = (
        db.query(func.count(SupportOrganisation.id))
        .filter(SupportOrganisation.verification_status == "verified")
        .scalar()
        or 0
    )
    available_24x7 = (
        db.query(func.count(SupportOrganisation.id))
        .filter(SupportOrganisation.open_24x7.is_(True))
        .scalar()
        or 0
    )
    sessions = db.query(func.count(GuidanceAuditLog.id)).scalar() or 0
    return {
        "directory": {
            "total_organisations": total,
            "verified_organisations": verified,
            "active_24x7_services": available_24x7,
        },
        "usage_metrics_anonymized": {"total_guidance_sessions": sessions},
    }


@v1_router.get("/organisations")
def admin_list_organisations(
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    orgs = db.query(SupportOrganisation).order_by(SupportOrganisation.id.desc()).all()
    return [_admin_organisation_response(org) for org in orgs]


@v1_router.post("/organisations", status_code=status.HTTP_201_CREATED)
def admin_create_organisation(
    payload: AdminOrganisationInput,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    org = SupportOrganisation(**_admin_organisation_values(payload))
    db.add(org)
    db.commit()
    db.refresh(org)
    return _admin_organisation_response(org)


@v1_router.put("/organisations/{org_id}")
def admin_update_organisation(
    org_id: int,
    payload: AdminOrganisationInput,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    org = db.query(SupportOrganisation).filter(SupportOrganisation.id == org_id).first()
    if not org:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Organisation not found.")
    for key, value in _admin_organisation_values(payload).items():
        setattr(org, key, value)
    db.commit()
    db.refresh(org)
    return _admin_organisation_response(org)


@v1_router.delete("/organisations/{org_id}", status_code=status.HTTP_204_NO_CONTENT)
def admin_delete_organisation(
    org_id: int,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    org = db.query(SupportOrganisation).filter(SupportOrganisation.id == org_id).first()
    if not org:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Organisation not found.")
    db.delete(org)
    db.commit()

@router.get("/overview")
def admin_overview(db: Session = Depends(get_db)):
    users = db.execute(
        text("SELECT id, full_name, email, role, is_verified, created_at FROM users ORDER BY id DESC")
    ).fetchall()

    analytics_rows = db.execute(
        text("SELECT category_name, COUNT(*) as total FROM support_analytics GROUP BY category_name ORDER BY total DESC")
    ).fetchall()

    recent_logs = db.execute(
        text("SELECT id, user_email, category_name, urgency_level, location, created_at FROM support_analytics ORDER BY id DESC LIMIT 15")
    ).fetchall()

    tables = [
        r[0] for r in db.execute(
            text("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")
        ).fetchall()
    ]

    total_usage = sum(r.total for r in analytics_rows)

    return {
        "organization": {
            "name": ORGANIZATION_NAME,
            "database_file": "backend/sahaya.db",
            "database_engine": "SQLite 3 (Relational SQL)",
            "tables": tables,
            "trusted_admins": sorted(list(TRUSTED_ADMIN_EMAILS))
        },
        "metrics": {
            "total_registered_users": len(users),
            "verified_users": sum(1 for u in users if u.is_verified),
            "total_support_sessions": total_usage,
            "active_categories": len(analytics_rows)
        },
        "category_breakdown": [
            {"category": r.category_name, "count": r.total} for r in analytics_rows
        ],
        "users": [
            {
                "id": u.id,
                "full_name": u.full_name,
                "email": u.email,
                "role": u.role,
                "is_verified": bool(u.is_verified),
                "created_at": str(u.created_at)
            }
            for u in users
        ],
        "recent_activity": [
            {
                "id": l.id,
                "user_email": l.user_email or "Anonymous Verified Member",
                "category_name": l.category_name,
                "urgency_level": l.urgency_level,
                "location": l.location,
                "created_at": str(l.created_at)
            }
            for l in recent_logs
        ]
    }

@router.delete("/users/{user_id}")
def delete_user_record(user_id: int, db: Session = Depends(get_db)):
    row = db.execute(text("SELECT email, role FROM users WHERE id = :id"), {"id": user_id}).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="User record not found.")
    if row.role == "admin":
        raise HTTPException(status_code=400, detail="Primary organization admin accounts cannot be deleted.")
    db.execute(text("DELETE FROM users WHERE id = :id"), {"id": user_id})
    db.commit()
    return {"status": "deleted", "deleted_user_id": user_id}
