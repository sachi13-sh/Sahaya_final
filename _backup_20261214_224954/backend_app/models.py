from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey, Index, Table
from sqlalchemy.orm import relationship
from app.database import Base

rule_organisation_map = Table(
    "rule_organisation_map",
    Base.metadata,
    Column("rule_id", Integer, ForeignKey("matching_rules.id", ondelete="CASCADE"), primary_key=True),
    Column("organisation_id", Integer, ForeignKey("support_organisations.id", ondelete="CASCADE"), primary_key=True),
    Column("priority_rank", Integer, default=1),
    Column("relevance_reason", String(255), nullable=False)
)

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(120), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(20), default="user", nullable=False)  # 'user' or 'admin'
    age_group = Column(String(30), nullable=True)  # 'minor_under_18', 'young_adult_18_25', 'adult_26_60', 'senior_60_plus'
    city_district = Column(String(100), nullable=True)
    state = Column(String(100), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False)
    verification_code = Column(String(12), nullable=True)
    verification_expires_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class ProblemCategory(Base):
    __tablename__ = "problem_categories"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(50), unique=True, index=True, nullable=False)
    name = Column(String(150), nullable=False)
    icon = Column(String(20), default="🛡️")
    description = Column(Text, nullable=True)
    default_urgency = Column(String(10), default="P1", nullable=False)
    actionable_steps_json = Column(Text, nullable=False)

    rules = relationship("MatchingRule", back_populates="category", cascade="all, delete-orphan")

class SupportOrganisation(Base):
    __tablename__ = "support_organisations"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False, index=True)
    category = Column(String(80), nullable=False, index=True)
    service_type = Column(String(80), nullable=False)
    description = Column(Text, nullable=False)
    address = Column(Text, nullable=True)
    city_district = Column(String(100), nullable=True, index=True)
    state = Column(String(100), nullable=True, index=True)
    is_national = Column(Boolean, default=False, nullable=False, index=True)
    contact_number = Column(String(60), nullable=False)
    official_url = Column(String(255), nullable=True)
    operating_hours = Column(String(100), default="24x7", nullable=False)
    open_24x7 = Column(Boolean, default=True, nullable=False)
    approach_steps = Column(Text, nullable=False)
    verification_status = Column(String(30), default="verified", nullable=False, index=True)
    last_verified_date = Column(String(20), nullable=False)
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    __table_args__ = (
        Index("idx_org_verified_location", "verification_status", "is_national", "state", "city_district"),
    )

class MatchingRule(Base):
    __tablename__ = "matching_rules"

    id = Column(Integer, primary_key=True, index=True)
    rule_name = Column(String(150), nullable=False)
    category_id = Column(Integer, ForeignKey("problem_categories.id", ondelete="CASCADE"), nullable=False, index=True)
    urgency_level = Column(String(10), nullable=True, index=True)
    age_group = Column(String(30), nullable=True, index=True)
    priority_weight = Column(Integer, default=10, nullable=False)
    custom_guidance_json = Column(Text, nullable=True)

    category = relationship("ProblemCategory", back_populates="rules")
    organisations = relationship("SupportOrganisation", secondary=rule_organisation_map)

    __table_args__ = (
        Index("idx_rule_lookup", "category_id", "urgency_level", "age_group"),
    )

class GuidanceAuditLog(Base):
    __tablename__ = "guidance_audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    category_code = Column(String(50), nullable=False, index=True)
    urgency_level = Column(String(10), nullable=False)
    age_group = Column(String(30), nullable=False)
    city_district = Column(String(100), nullable=True)
    matched_org_count = Column(Integer, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
