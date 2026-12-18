from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import or_
from app.database import get_db
from app.models import ProblemCategory, SupportOrganisation, User
from app.schemas import (
    ProblemCategoryResponse,
    OrganisationResponse,
    SupportGuidanceRequest,
    SupportGuidanceResponse,
)
from app.security import get_current_user
from app.services.matching_engine import evaluate_support_match
from app.services.cache import app_cache

router = APIRouter(prefix="/api/v1/support", tags=["Guided Support & Directory"])

@router.get("/categories", response_model=List[ProblemCategoryResponse])
def list_problem_categories(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not current_user.is_verified:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Please verify your email first.")
    cached = app_cache.get("all_categories")
    if cached is not None:
        return cached
    categories = db.query(ProblemCategory).order_by(ProblemCategory.id.asc()).all()
    result = [ProblemCategoryResponse.model_validate(c).model_dump() for c in categories]
    app_cache.set("all_categories", result)
    return result

@router.get("/directory", response_model=List[OrganisationResponse])
def get_verified_directory(
    category: Optional[str] = Query(None, description="Filter by organisation category"),
    city_district: Optional[str] = Query(None, description="Filter by city or district"),
    state: Optional[str] = Query(None, description="Filter by state"),
    open_24x7: Optional[bool] = Query(None, description="Filter by 24x7 availability"),
    q: Optional[str] = Query(None, description="Keyword search across name and services"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not current_user.is_verified:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Please verify your email to view the directory.")

    query = db.query(SupportOrganisation).filter(SupportOrganisation.verification_status == "verified")

    if category:
        query = query.filter(SupportOrganisation.category.ilike(f"%{category.strip()}%"))
    if open_24x7 is not None:
        query = query.filter(SupportOrganisation.open_24x7 == open_24x7)
    if city_district:
        city = city_district.strip()
        query = query.filter(
            or_(
                SupportOrganisation.is_national == True,
                SupportOrganisation.city_district.ilike(f"%{city}%")
            )
        )
    if state:
        st = state.strip()
        query = query.filter(
            or_(
                SupportOrganisation.is_national == True,
                SupportOrganisation.state.ilike(f"%{st}%")
            )
        )
    if q:
        term = f"%{q.strip()}%"
        query = query.filter(
            or_(
                SupportOrganisation.name.ilike(term),
                SupportOrganisation.description.ilike(term),
                SupportOrganisation.service_type.ilike(term)
            )
        )

    orgs = query.order_by(SupportOrganisation.is_national.asc(), SupportOrganisation.name.asc()).all()
    return [OrganisationResponse.model_validate(o) for o in orgs]

@router.post("/match", response_model=SupportGuidanceResponse)
def get_guided_recommendations(
    payload: SupportGuidanceRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not current_user.is_verified:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Please verify your email before accessing support guidance.")

    if not payload.city_district and current_user.city_district:
        payload.city_district = current_user.city_district
    if not payload.state and current_user.state:
        payload.state = current_user.state

    try:
        return evaluate_support_match(db, payload)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))
