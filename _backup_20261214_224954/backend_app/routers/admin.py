from typing import List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app.models import SupportOrganisation, GuidanceAuditLog, ProblemCategory, MatchingRule, User
from app.schemas import OrganisationCreate, OrganisationUpdate, OrganisationResponse
from app.security import require_admin
from app.services.cache import app_cache

router = APIRouter(prefix="/api/v1/admin", tags=["Administrator Directory Management"])

@router.get("/organisations", response_model=List[OrganisationResponse])
def admin_list_all_organisations(
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    orgs = db.query(SupportOrganisation).order_by(SupportOrganisation.id.asc()).all()
    return [OrganisationResponse.model_validate(o) for o in orgs]

@router.post("/organisations", response_model=OrganisationResponse, status_code=status.HTTP_201_CREATED)
def admin_create_organisation(
    payload: OrganisationCreate,
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    org = SupportOrganisation(**payload.model_dump())
    db.add(org)
    db.commit()
    db.refresh(org)
    app_cache.invalidate_prefix("rules_cat:")
    return OrganisationResponse.model_validate(org)

@router.put("/organisations/{org_id}", response_model=OrganisationResponse)
def admin_update_organisation(
    org_id: int,
    payload: OrganisationUpdate,
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    org = db.query(SupportOrganisation).filter(SupportOrganisation.id == org_id).first()
    if not org:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Support organisation not found.")

    updates = payload.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(org, field, value)

    db.commit()
    db.refresh(org)
    app_cache.invalidate_prefix("rules_cat:")
    return OrganisationResponse.model_validate(org)

@router.delete("/organisations/{org_id}", status_code=status.HTTP_204_NO_CONTENT)
def admin_delete_organisation(
    org_id: int,
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    org = db.query(SupportOrganisation).filter(SupportOrganisation.id == org_id).first()
    if not org:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Support organisation not found.")
    db.delete(org)
    db.commit()
    app_cache.invalidate_prefix("rules_cat:")
    return None

@router.get("/stats")
def admin_system_stats(
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    total_orgs = db.query(SupportOrganisation).count()
    verified_orgs = db.query(SupportOrganisation).filter(SupportOrganisation.verification_status == "verified").count()
    total_categories = db.query(ProblemCategory).count()
    total_rules = db.query(MatchingRule).count()
    total_navigations = db.query(GuidanceAuditLog).count()

    by_category = (
        db.query(GuidanceAuditLog.category_code, func.count(GuidanceAuditLog.id))
        .group_by(GuidanceAuditLog.category_code)
        .all()
    )

    return {
        "directory": {
            "total_organisations": total_orgs,
            "verified_organisations": verified_orgs,
            "pending_or_archived": total_orgs - verified_orgs,
        },
        "engine": {
            "problem_categories": total_categories,
            "active_matching_rules": total_rules,
        },
        "usage_metrics_anonymized": {
            "total_guidance_sessions": total_navigations,
            "by_category": {code: count for code, count in by_category},
        }
    }
