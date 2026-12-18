from typing import List, Optional, Literal
from pydantic import BaseModel, EmailStr, Field

UrgencyEnum = Literal["P0", "P1", "P2", "P3"]
AgeGroupEnum = Literal["minor_under_18", "young_adult_18_25", "adult_26_60", "senior_60_plus"]
RoleEnum = Literal["user", "admin"]
VerificationEnum = Literal["verified", "pending", "archived"]

# --- Auth & User Schemas ---
class UserRegister(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    age_group: Optional[AgeGroupEnum] = "adult_26_60"
    city_district: Optional[str] = Field(None, max_length=100)
    state: Optional[str] = Field(None, max_length=100)

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    role: RoleEnum
    age_group: Optional[str]
    city_district: Optional[str]
    state: Optional[str]
    is_verified: bool = True

    class Config:
        from_attributes = True

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse

class RegisterPendingResponse(BaseModel):
    message: str
    email: EmailStr
    requires_verification: bool = True
    dev_otp: Optional[str] = None

class VerifyEmailRequest(BaseModel):
    email: EmailStr
    otp_code: str = Field(..., min_length=6, max_length=6)

class ResendOtpRequest(BaseModel):
    email: EmailStr

# --- Category Schemas ---
class ProblemCategoryResponse(BaseModel):
    id: int
    code: str
    name: str
    icon: str
    description: Optional[str]
    default_urgency: UrgencyEnum

    class Config:
        from_attributes = True

# --- Support Organisation Schemas ---
class OrganisationBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=200)
    category: str = Field(..., min_length=2, max_length=80)
    service_type: str = Field(..., min_length=2, max_length=80)
    description: str = Field(..., min_length=5)
    address: Optional[str] = None
    city_district: Optional[str] = None
    state: Optional[str] = None
    is_national: bool = False
    contact_number: str = Field(..., min_length=3, max_length=60)
    official_url: Optional[str] = None
    operating_hours: str = "24x7"
    open_24x7: bool = True
    approach_steps: str = Field(..., min_length=5)

class OrganisationCreate(OrganisationBase):
    verification_status: VerificationEnum = "verified"

class OrganisationUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=200)
    category: Optional[str] = None
    service_type: Optional[str] = None
    description: Optional[str] = None
    address: Optional[str] = None
    city_district: Optional[str] = None
    state: Optional[str] = None
    is_national: Optional[bool] = None
    contact_number: Optional[str] = None
    official_url: Optional[str] = None
    operating_hours: Optional[str] = None
    open_24x7: Optional[bool] = None
    approach_steps: Optional[str] = None
    verification_status: Optional[VerificationEnum] = None

class OrganisationResponse(OrganisationBase):
    id: int
    verification_status: str
    last_verified_date: str

    class Config:
        from_attributes = True

# --- Guided Matching Request & Response ---
class SupportGuidanceRequest(BaseModel):
    category_id: int
    urgency: UrgencyEnum
    age_group: AgeGroupEnum
    city_district: Optional[str] = Field(None, max_length=100)
    state: Optional[str] = Field(None, max_length=100)
    concern_summary: Optional[str] = Field(None, max_length=1000)

class RecommendedServiceItem(BaseModel):
    id: int
    name: str
    category: str
    service_type: str
    description: str
    relevance_reason: str
    contact_number: str
    official_url: Optional[str]
    address: Optional[str]
    city_district: Optional[str]
    state: Optional[str]
    is_national: bool
    operating_hours: str
    open_24x7: bool
    approach_steps: str
    match_score: int

class EmergencyBannerAlert(BaseModel):
    is_emergency: bool
    severity: Optional[str] = None
    headline: str
    primary_helpline: str
    secondary_helpline: Optional[str] = None
    safety_note: Optional[str] = None
    disclaimer: Optional[str] = None

class SupportGuidanceResponse(BaseModel):
    category: Optional[ProblemCategoryResponse] = None
    category_code: Optional[str] = None
    category_name: Optional[str] = None
    urgency: Optional[str] = None
    urgency_level: Optional[str] = None
    age_group: Optional[str] = None
    location_applied: Optional[str] = None
    emergency_alert: EmergencyBannerAlert
    actionable_steps: List[str]
    recommended_services: List[RecommendedServiceItem]
    response_time_ms: float

    class Config:
        extra = "allow"

EmergencyAlert = EmergencyBannerAlert


