import json
import time
from typing import List, Dict, Any
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import text
from app.models import ProblemCategory, MatchingRule, SupportOrganisation, GuidanceAuditLog
from app.schemas import (
    SupportGuidanceRequest,
    SupportGuidanceResponse,
    RecommendedServiceItem,
    EmergencyAlert,
    ProblemCategoryResponse,
)
from app.services.cache import app_cache

URGENCY_BANNERS = {
    "P0": EmergencyAlert(
        is_emergency=True,
        severity_code="P0",
        headline="IMMEDIATE DANGER (P0): Call Emergency Response 112 immediately or move to a safe location.",
        primary_helpline="112",
        disclaimer="Sahaya is a support navigation platform and does not directly dispatch police or emergency responders."
    ),
    "P1": EmergencyAlert(
        is_emergency=False,
        severity_code="P1",
        headline="URGENT SUPPORT (P1): Prompt intervention recommended. Contact a 24x7 helpline or local authority below.",
        primary_helpline="181",
        disclaimer="If your situation escalates into immediate physical danger, call 112 right away."
    ),
    "P2": EmergencyAlert(
        is_emergency=False,
        severity_code="P2",
        headline="TIMELY SUPPORT (P2): Connect with the verified support services below to plan your next steps safely.",
        primary_helpline="181",
        disclaimer="You remain in full control of when and how you contact any listed organisation."
    ),
    "P3": EmergencyAlert(
        is_emergency=False,
        severity_code="P3",
        headline="GENERAL INFORMATION & AWARENESS (P3): Verified resources and legal/support rights for your reference.",
        primary_helpline="181",
        disclaimer="Information is provided for guidance and awareness, not as formal legal or medical advice."
    ),
}

MINOR_GUIDANCE_PREFIX = [
    "CHILD & MINOR PROTECTION PRIORITY: Because this involves someone under 18, Childline (1098) and Child Welfare authorities are prioritized.",
    "Reach out to a trusted adult, teacher, school counsellor, or call 1098 directly (free, confidential, 24x7)."
]

def evaluate_support_match(db: Session, req: SupportGuidanceRequest) -> SupportGuidanceResponse:
    start_time = time.perf_counter()

    # 1. Fetch Problem Category (cached)
    cat_cache_key = f"category:{req.category_id}"
    category_data = app_cache.get(cat_cache_key)
    if not category_data:
        category_obj = db.query(ProblemCategory).filter(ProblemCategory.id == req.category_id).first()
        if not category_obj:
            raise ValueError(f"Invalid problem category ID: {req.category_id}")
        category_data = {
            "id": category_obj.id,
            "code": category_obj.code,
            "name": category_obj.name,
            "icon": category_obj.icon,
            "description": category_obj.description,
            "default_urgency": category_obj.default_urgency,
            "steps": json.loads(category_obj.actionable_steps_json),
        }
        app_cache.set(cat_cache_key, category_data)

    # 2. Fetch active rules for this category (cached with eager-loaded organisations)
    rules_cache_key = f"rules_cat:{req.category_id}"
    cached_rules = app_cache.get(rules_cache_key)
    if cached_rules is None:
        rules = (
            db.query(MatchingRule)
            .options(joinedload(MatchingRule.organisations))
            .filter(MatchingRule.category_id == req.category_id)
            .order_by(MatchingRule.priority_weight.desc())
            .all()
        )
        # Fetch association metadata (priority_rank, relevance_reason)
        assoc_rows = db.execute(
            text("SELECT rule_id, organisation_id, priority_rank, relevance_reason FROM rule_organisation_map")
        ).fetchall()
        assoc_map = {(r[0], r[1]): {"rank": r[2], "reason": r[3]} for r in assoc_rows}

        cached_rules = []
        for rule in rules:
            orgs_serialized = []
            for org in rule.organisations:
                if org.verification_status != "verified":
                    continue
                meta = assoc_map.get((rule.id, org.id), {"rank": 5, "reason": "Verified support service matched to your category."})
                orgs_serialized.append({
                    "org": {
                        "id": org.id,
                        "name": org.name,
                        "category": org.category,
                        "service_type": org.service_type,
                        "description": org.description,
                        "contact_number": org.contact_number,
                        "official_url": org.official_url,
                        "address": org.address,
                        "city_district": org.city_district,
                        "state": org.state,
                        "is_national": org.is_national,
                        "operating_hours": org.operating_hours,
                        "open_24x7": org.open_24x7,
                        "approach_steps": org.approach_steps,
                        "verification_status": org.verification_status,
                        "last_verified_date": org.last_verified_date,
                    },
                    "priority_rank": meta["rank"],
                    "relevance_reason": meta["reason"],
                })
            cached_rules.append({
                "id": rule.id,
                "urgency_level": rule.urgency_level,
                "age_group": rule.age_group,
                "priority_weight": rule.priority_weight,
                "custom_guidance": json.loads(rule.custom_guidance_json) if rule.custom_guidance_json else None,
                "organisations": orgs_serialized,
            })
        app_cache.set(rules_cache_key, cached_rules)

    # 3. Deterministic Rule Scoring & Filtering
    is_minor = req.age_group == "minor_under_18"
    norm_city = (req.city_district or "").strip().lower()
    norm_state = (req.state or "").strip().lower()

    scored_orgs: Dict[int, Dict[str, Any]] = {}
    selected_steps: List[str] = list(category_data["steps"])

    for rule in cached_rules:
        # Check rule conditions
        if rule["urgency_level"] and rule["urgency_level"] != req.urgency:
            continue
        if rule["age_group"]:
            if rule["age_group"] == "minor_under_18" and not is_minor:
                continue
            if rule["age_group"] == "adult" and is_minor:
                continue

        if rule["custom_guidance"]:
            selected_steps = list(rule["custom_guidance"])

        specificity_bonus = 0
        if rule["urgency_level"] == req.urgency:
            specificity_bonus += 25
        if rule["age_group"] == "minor_under_18" and is_minor:
            specificity_bonus += 40

        for item in rule["organisations"]:
            org = item["org"]
            org_id = org["id"]

            # Location relevance scoring
            org_city = (org["city_district"] or "").strip().lower()
            org_state = (org["state"] or "").strip().lower()

            location_bonus = 0
            if norm_city and org_city and norm_city == org_city:
                location_bonus += 50  # Exact local city/district match (e.g., Hubballi/Dharwad)
            elif norm_state and org_state and norm_state == org_state:
                location_bonus += 25  # Same state match (e.g., Karnataka)
            elif org["is_national"]:
                location_bonus += 15  # National helpline always accessible
            elif not org["is_national"] and (org_city or org_state):
                # Exclude local services belonging to an unrelated city/state
                if (norm_city and org_city and norm_city != org_city) or (norm_state and org_state and norm_state != org_state):
                    continue

            # Urgency 24x7 boost for P0/P1
            availability_bonus = 20 if (req.urgency in ("P0", "P1") and org["open_24x7"]) else 0

            # Minor boost for Child Protection services
            minor_bonus = 60 if (is_minor and "child" in org["category"].lower()) else 0

            total_score = (
                rule["priority_weight"]
                + specificity_bonus
                + location_bonus
                + availability_bonus
                + minor_bonus
                - (item["priority_rank"] * 2)
            )

            if org_id not in scored_orgs or total_score > scored_orgs[org_id]["match_score"]:
                scored_orgs[org_id] = {
                    **org,
                    "relevance_reason": item["relevance_reason"],
                    "match_score": total_score,
                }

    # 4. Enforce Minor Protection & P0 Emergency Guarantee Rules
    if is_minor:
        selected_steps = MINOR_GUIDANCE_PREFIX + selected_steps
        childline = (
            db.query(SupportOrganisation)
            .filter(SupportOrganisation.contact_number == "1098", SupportOrganisation.verification_status == "verified")
            .first()
        )
        if childline and childline.id not in scored_orgs:
            scored_orgs[childline.id] = {
                "id": childline.id,
                "name": childline.name,
                "category": childline.category,
                "service_type": childline.service_type,
                "description": childline.description,
                "relevance_reason": "Mandatory Childline 1098 protection service for individuals under 18.",
                "contact_number": childline.contact_number,
                "official_url": childline.official_url,
                "address": childline.address,
                "city_district": childline.city_district,
                "state": childline.state,
                "is_national": childline.is_national,
                "operating_hours": childline.operating_hours,
                "open_24x7": childline.open_24x7,
                "approach_steps": childline.approach_steps,
                "verification_status": childline.verification_status,
                "last_verified_date": childline.last_verified_date,
                "match_score": 200,
            }

    if req.urgency == "P0":
        emergency_112 = (
            db.query(SupportOrganisation)
            .filter(SupportOrganisation.contact_number == "112", SupportOrganisation.verification_status == "verified")
            .first()
        )
        if emergency_112:
            scored_orgs[emergency_112.id] = {
                "id": emergency_112.id,
                "name": emergency_112.name,
                "category": emergency_112.category,
                "service_type": emergency_112.service_type,
                "description": emergency_112.description,
                "relevance_reason": "Immediate emergency intervention (P0) for life or physical safety threats.",
                "contact_number": emergency_112.contact_number,
                "official_url": emergency_112.official_url,
                "address": emergency_112.address,
                "city_district": emergency_112.city_district,
                "state": emergency_112.state,
                "is_national": emergency_112.is_national,
                "operating_hours": emergency_112.operating_hours,
                "open_24x7": emergency_112.open_24x7,
                "approach_steps": emergency_112.approach_steps,
                "verification_status": emergency_112.verification_status,
                "last_verified_date": emergency_112.last_verified_date,
                "match_score": 999,
            }

    ranked_services = sorted(scored_orgs.values(), key=lambda x: x["match_score"], reverse=True)

    # 5. Privacy-Preserving Telemetry (NO sensitive concern_summary stored!)
    audit = GuidanceAuditLog(
        category_code=category_data["code"],
        urgency_level=req.urgency,
        age_group=req.age_group,
        city_district=req.city_district.strip() if req.city_district else None,
        matched_org_count=len(ranked_services),
    )
    db.add(audit)
    db.commit()

    elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)
    location_label = ", ".join(filter(None, [req.city_district, req.state])) or "National / All India"

    return SupportGuidanceResponse(
        category=ProblemCategoryResponse(**{k: category_data[k] for k in ["id", "code", "name", "icon", "description", "default_urgency"]}),
        urgency=req.urgency,
        age_group=req.age_group,
        location_applied=location_label,
        emergency_alert=URGENCY_BANNERS[req.urgency],
        actionable_steps=selected_steps,
        recommended_services=[RecommendedServiceItem(**s) for s in ranked_services],
        privacy_notice="Your personal concern description is processed ephemerally and is never stored in our database.",
        response_time_ms=elapsed_ms,
    )
