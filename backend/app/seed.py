import json
from sqlalchemy.orm import Session
from sqlalchemy import text
from app import config
from app.models import User, ProblemCategory, SupportOrganisation, MatchingRule, rule_organisation_map
from app.security import hash_password

def seed_initial_data(db: Session) -> None:
    if config.APP_ENV == "production":
        if not config.INITIAL_ADMIN_EMAIL or not config.INITIAL_ADMIN_PASSWORD:
            raise RuntimeError(
                "INITIAL_ADMIN_EMAIL and INITIAL_ADMIN_PASSWORD must be configured in production."
            )
        trusted_admin = db.query(User).filter(User.email == config.INITIAL_ADMIN_EMAIL).first()
        if trusted_admin:
            trusted_admin.role = "admin"
            trusted_admin.is_verified = True
        else:
            db.add(User(
                full_name="Sahaya Admin",
                email=config.INITIAL_ADMIN_EMAIL,
                hashed_password=hash_password(config.INITIAL_ADMIN_PASSWORD),
                role="admin",
                is_verified=True,
                age_group="adult_26_60",
            ))
    else:
        trusted_admin = db.query(User).filter(User.email == "admin@Sahaya.org").first()
        if trusted_admin:
            trusted_admin.role = "admin"
            trusted_admin.is_verified = True
            trusted_admin.hashed_password = hash_password("Admin@Sahaya2026")
        else:
            db.add(User(
                full_name="Organization Admin",
                email="admin@Sahaya.org",
                hashed_password=hash_password("Admin@Sahaya2026"),
                role="admin",
                is_verified=True,
                age_group="adult_26_60",
                city_district="Hubballi",
                state="Karnataka",
            ))
    db.commit()

    if db.query(ProblemCategory).count() > 0:
        return

    if config.APP_ENV != "production":
        admin = User(
            full_name="Sahaya System Admin",
            email="admin@sahaya.org",
            hashed_password=hash_password("Admin@Sahaya2026"),
            role="admin",
            age_group="adult_26_60",
            city_district="Hubballi",
            state="Karnataka",
        )
        demo_user = User(
            full_name="Ananya Rao",
            email="user@sahaya.org",
            hashed_password=hash_password("User@Sahaya2026"),
            role="user",
            age_group="young_adult_18_25",
            city_district="Hubballi",
            state="Karnataka",
        )
        db.add_all([admin, demo_user])
        db.flush()

    # 2. Seed Problem Categories (Aligned with Sahaya Spec & SAHAYA Demo)
    categories_data = [
        {
            "code": "DOMESTIC_VIOLENCE",
            "name": "Domestic Violence & Dowry Harassment",
            "icon": "🏠",
            "description": "Physical, emotional, economic abuse, or dowry-related harassment at home.",
            "default_urgency": "P0",
            "steps": [
                "If you are in immediate physical danger, call 112 right away and move to a safe room or trusted neighbour's house.",
                "Contact Women Helpline 181 or your nearest Sakhi One Stop Centre (OSC) for immediate shelter, medical aid, and police support.",
                "Keep essential identity documents (Aadhaar, bank passbook, medical records) and emergency phone numbers accessible.",
                "You can request a Protection Officer or free legal aid through the District Legal Services Authority (DLSA)."
            ]
        },
        {
            "code": "SEXUAL_HARASSMENT_ASSAULT",
            "name": "Physical & Sexual Harassment / Assault",
            "icon": "🛡️",
            "description": "Unwanted physical contact, sexual assault, public harassment, or workplace harassment.",
            "default_urgency": "P0",
            "steps": [
                "Move immediately to a safe, well-lit, or populated area and call 112 or Women Police Helpline 1091.",
                "Seek prompt medical attention; Sakhi One Stop Centres provide integrated medical, police, and counselling assistance under one roof.",
                "Preserve physical or digital evidence (clothing, messages, CCTV location details, witness names).",
                "For workplace harassment, document dates, times, and witnesses to file a complaint with the Internal Committee (POSH) or SHe-Box."
            ]
        },
        {
            "code": "CYBERCRIME_STALKING",
            "name": "Cybercrime, Cyberstalking & Online Blackmail",
            "icon": "📱",
            "description": "Online harassment, non-consensual image sharing, blackmail, morphing, or financial cyber fraud.",
            "default_urgency": "P1",
            "steps": [
                "Do NOT delete messages, emails, call logs, or profiles—capture clear screenshots showing URLs, usernames, and timestamps.",
                "Do not engage with or pay blackmailers; block further contact after preserving evidence.",
                "Call the National Cyber Crime Helpline 1930 or file an official complaint at cybercrime.gov.in (supports anonymous reporting for women/children).",
                "Enable two-factor authentication (2FA) and change passwords on all email and social media accounts."
            ]
        },
        {
            "code": "STALKING_THREATS",
            "name": "Stalking, Intimidation & Personal Threats",
            "icon": "🚶‍♀️",
            "description": "Being followed, monitored, threatened, or intimidated in person or via phone.",
            "default_urgency": "P1",
            "steps": [
                "If you are actively being followed right now, enter a crowded public place or police booth and call 112.",
                "Keep a dated log of every incident, vehicle number, phone number, and location.",
                "Inform trusted family members, colleagues, or campus/workplace security.",
                "Report the pattern of stalking to Women Helpline 181 or the local Police Station (1091)."
            ]
        },
        {
            "code": "CHILD_EXPLOITATION",
            "name": "Child Safety & Minor Protection",
            "icon": "🧒",
            "description": "Any form of abuse, exploitation, trafficking, child marriage, or danger involving a minor under 18.",
            "default_urgency": "P0",
            "steps": [
                "If a child is in immediate danger, call 112 immediately.",
                "Call Childline India at 1098 (24x7 toll-free emergency service for children in distress).",
                "Ensure the child stays with a trusted, safe adult until Child Welfare Committee (CWC) or police responders arrive.",
                "Under POCSO laws, authorities are obligated to protect the minor's identity and provide child-friendly support."
            ]
        },
        {
            "code": "LEGAL_RIGHTS_AID",
            "name": "Legal Rights, Protection Orders & Free Legal Aid",
            "icon": "⚖️",
            "description": "Guidance on filing an FIR, protection orders, maintenance, or accessing free legal representation.",
            "default_urgency": "P2",
            "steps": [
                "Write down a clear chronological summary of events, dates, and any prior complaints.",
                "Women and children are legally entitled to free legal aid under Section 12 of the Legal Services Authorities Act.",
                "Contact NALSA Helpline 15100 or visit your District Legal Services Authority (DLSA) to meet a panel advocate."
            ]
        },
        {
            "code": "EMOTIONAL_TRAUMA_SUPPORT",
            "name": "Trauma Counselling & Mental Wellbeing",
            "icon": "💜",
            "description": "Confidential emotional support, crisis counselling, and trauma recovery guidance.",
            "default_urgency": "P2",
            "steps": [
                "You do not have to navigate trauma or distress alone—confidential support is available 24x7.",
                "Call Tele-MANAS (14416) or Women Helpline (181) to speak with a trained counsellor.",
                "If you also need medical or legal assistance, ask the counsellor to connect you with a nearby One Stop Centre."
            ]
        }
    ]

    cat_objs = {}
    for c in categories_data:
        obj = ProblemCategory(
            code=c["code"],
            name=c["name"],
            icon=c["icon"],
            description=c["description"],
            default_urgency=c["default_urgency"],
            actionable_steps_json=json.dumps(c["steps"]),
        )
        db.add(obj)
        db.flush()
        cat_objs[c["code"]] = obj

    # 3. Seed Verified Support Directory (National + Local Hubballi/Dharwad Karnataka examples)
    orgs_data = [
        {
            "key": "ERSS_112",
            "name": "Emergency Response Support System (ERSS – Police, Fire, Ambulance)",
            "category": "Police Authorities",
            "service_type": "24x7 Emergency Dispatch",
            "description": "Pan-India single emergency response number connecting directly to Police, Ambulance, and Fire services.",
            "address": "Pan-India Emergency Control Room",
            "city_district": None,
            "state": None,
            "is_national": True,
            "contact_number": "112",
            "official_url": "https://112.gov.in",
            "operating_hours": "24x7",
            "open_24x7": True,
            "approach_steps": "Dial 112 from any mobile or landline (even without balance) or use the 112 India app. State your location and emergency clearly.",
            "verification_status": "verified",
            "last_verified_date": "2026-11-01"
        },
        {
            "key": "WHL_181",
            "name": "Women Helpline (Universal 181)",
            "category": "Women Helplines",
            "service_type": "24x7 Crisis Guidance & Referral",
            "description": "24-hour toll-free telecom service providing immediate crisis intervention, counselling, and referral to police, hospitals, and One Stop Centres.",
            "address": "State Women & Child Development Helpline Centre",
            "city_district": None,
            "state": None,
            "is_national": True,
            "contact_number": "181",
            "official_url": "https://wcd.nic.in",
            "operating_hours": "24x7",
            "open_24x7": True,
            "approach_steps": "Dial 181 toll-free to speak confidentially with a trained responder who can coordinate local rescue, shelter, or legal referrals.",
            "verification_status": "verified",
            "last_verified_date": "2026-11-05"
        },
        {
            "key": "POLICE_1091",
            "name": "Women in Distress Police Helpline (1091)",
            "category": "Police Authorities",
            "service_type": "Dedicated Women Police Assistance",
            "description": "Direct police helpline dedicated to women facing harassment, stalking, assault, or domestic violence.",
            "address": "District Police Control Room",
            "city_district": None,
            "state": None,
            "is_national": True,
            "contact_number": "1091",
            "official_url": "https://ksp.karnataka.gov.in",
            "operating_hours": "24x7",
            "open_24x7": True,
            "approach_steps": "Call 1091 to request immediate women police patrol assistance or guidance on registering a Zero FIR at any police station.",
            "verification_status": "verified",
            "last_verified_date": "2026-11-05"
        },
        {
            "key": "CHILDLINE_1098",
            "name": "Childline India Foundation (1098)",
            "category": "Child Protection Authorities",
            "service_type": "24x7 Child Emergency & Protection",
            "description": "National 24-hour toll-free emergency phone outreach service for children under 18 in need of care and protection.",
            "address": "National & District Childline Nodal Units",
            "city_district": None,
            "state": None,
            "is_national": True,
            "contact_number": "1098",
            "official_url": "https://www.childlineindia.org",
            "operating_hours": "24x7",
            "open_24x7": True,
            "approach_steps": "Dial 1098 from any phone. Trained child protection responders coordinate with the Child Welfare Committee (CWC) and Special Juvenile Police Unit.",
            "verification_status": "verified",
            "last_verified_date": "2026-11-10"
        },
        {
            "key": "CYBER_1930",
            "name": "National Cyber Crime Reporting Portal & Helpline (1930)",
            "category": "Cybercrime Reporting Authorities",
            "service_type": "Cybercrime & Online Abuse Reporting",
            "description": "Ministry of Home Affairs portal and 24x7 helpline for reporting cyberstalking, online blackmail, morphed content, and financial cyber fraud.",
            "address": "Indian Cyber Crime Coordination Centre (I4C)",
            "city_district": None,
            "state": None,
            "is_national": True,
            "contact_number": "1930",
            "official_url": "https://cybercrime.gov.in",
            "operating_hours": "24x7",
            "open_24x7": True,
            "approach_steps": "Call 1930 or visit cybercrime.gov.in -> 'Report Women/Child Related Crime'. Upload screenshots/URLs; you may opt for anonymous reporting.",
            "verification_status": "verified",
            "last_verified_date": "2026-11-12"
        },
        {
            "key": "NALSA_15100",
            "name": "National Legal Services Authority (NALSA – Free Legal Aid)",
            "category": "District Legal Services Authorities (DLSA)",
            "service_type": "Free Legal Aid & Representation",
            "description": "Provides free legal representation, court fee waivers, and legal advice to all women and children regardless of income.",
            "address": "DLSA Court Complex / National Legal Aid Desk",
            "city_district": None,
            "state": None,
            "is_national": True,
            "contact_number": "15100",
            "official_url": "https://nalsa.gov.in",
            "operating_hours": "10:00 AM – 6:00 PM (Mon–Sat)",
            "open_24x7": False,
            "approach_steps": "Call 15100 or visit the Legal Aid Clinic at your District Court Complex with a brief written application and ID proof.",
            "verification_status": "verified",
            "last_verified_date": "2026-10-28"
        },
        {
            "key": "TELEMANAS_14416",
            "name": "Tele-MANAS National Mental Health Helpline",
            "category": "NGOs and Women's Support Organisations",
            "service_type": "24x7 Confidential Trauma & Mental Health Counselling",
            "description": "Government of India 24x7 tele-mental health service offering free, confidential psychological counselling in regional languages including Kannada, Hindi, and English.",
            "address": "NIMHANS Nodal Tele-Mental Health Network",
            "city_district": None,
            "state": None,
            "is_national": True,
            "contact_number": "14416",
            "official_url": "https://telemanas.mohfw.gov.in",
            "operating_hours": "24x7",
            "open_24x7": True,
            "approach_steps": "Call 14416 or 1800-891-4416, select your preferred language, and connect directly with a trained counsellor.",
            "verification_status": "verified",
            "last_verified_date": "2026-11-08"
        },
        {
            "key": "OSC_HUBBALLI",
            "name": "Sakhi One Stop Centre (OSC) – Hubballi-Dharwad",
            "category": "One Stop Centres (OSCs)",
            "service_type": "Integrated Shelter, Medical, Police & Legal Support",
            "description": "Government-run Sakhi Centre offering temporary shelter, emergency medical aid, police facilitation, psycho-social counselling, and legal aid under one roof.",
            "address": "District Hospital Campus / KIMS Vicinity, Hubballi-Dharwad, Karnataka",
            "city_district": "Hubballi",
            "state": "Karnataka",
            "is_national": False,
            "contact_number": "0836-2447181",
            "official_url": "https://dwcd.karnataka.gov.in",
            "operating_hours": "24x7",
            "open_24x7": True,
            "approach_steps": "Walk in directly or call 181 / 0836-2447181 to request immediate intake, temporary shelter, or medical-legal assistance.",
            "verification_status": "verified",
            "last_verified_date": "2026-11-15"
        },
        {
            "key": "DLSA_DHARWAD",
            "name": "District Legal Services Authority (DLSA) – Dharwad / Hubballi",
            "category": "District Legal Services Authorities (DLSA)",
            "service_type": "Local Free Legal Aid & Domestic Violence Protection Officer Link",
            "description": "Provides free advocates for Domestic Violence Act (PWDVA) applications, maintenance petitions, and victim compensation schemes in Hubballi-Dharwad.",
            "address": "District Court Complex, Dharwad / Hubballi Court Legal Aid Clinic, Karnataka",
            "city_district": "Hubballi",
            "state": "Karnataka",
            "is_national": False,
            "contact_number": "0836-2740155",
            "official_url": "https://kslsa.kar.nic.in",
            "operating_hours": "10:00 AM – 5:30 PM (Working Days)",
            "open_24x7": False,
            "approach_steps": "Visit the Front Office at the District Court Complex or call to schedule a free consultation with a duty panel lawyer.",
            "verification_status": "verified",
            "last_verified_date": "2026-11-14"
        },
        {
            "key": "SHEBOX_INDIA",
            "name": "SHe-Box (Sexual Harassment Electronic Box – WCD)",
            "category": "Relevant Government Support Services",
            "service_type": "Workplace Sexual Harassment (POSH) Complaint Portal",
            "description": "Official Ministry of Women & Child Development online complaint management system for women facing sexual harassment at public or private workplaces.",
            "address": "Ministry of Women & Child Development, New Delhi (Online Portal)",
            "city_district": None,
            "state": None,
            "is_national": True,
            "contact_number": "181",
            "official_url": "https://shebox.wcd.gov.in",
            "operating_hours": "24x7 Online Portal",
            "open_24x7": True,
            "approach_steps": "Visit shebox.wcd.gov.in, register your workplace details and incident summary; the portal forwards it directly to the concerned ICC/LCC.",
            "verification_status": "verified",
            "last_verified_date": "2026-11-02"
        }
    ]

    org_objs = {}
    for o in orgs_data:
        key = o.pop("key")
        obj = SupportOrganisation(**o)
        db.add(obj)
        db.flush()
        org_objs[key] = obj

    # 4. Seed Deterministic Matching Rules
    rules_spec = [
        # Domestic Violence
        ("DV - General & Urgent", "DOMESTIC_VIOLENCE", None, None, 30, [
            ("OSC_HUBBALLI", 1, "Provides integrated emergency shelter, medical aid, counselling, and legal support for domestic violence."),
            ("WHL_181", 2, "24x7 Women Helpline for immediate crisis guidance and Protection Officer referral."),
            ("POLICE_1091", 3, "Dedicated women's police helpline for immediate intervention and FIR support."),
            ("DLSA_DHARWAD", 4, "Local free legal aid for Domestic Violence Act protection and residence orders."),
            ("NALSA_15100", 5, "National free legal aid helpline for women seeking protection orders.")
        ]),
        # Sexual Harassment / Assault
        ("Harassment - General", "SEXUAL_HARASSMENT_ASSAULT", None, None, 30, [
            ("POLICE_1091", 1, "Dedicated Women Police Helpline for immediate response and complaint registration."),
            ("WHL_181", 2, "24x7 Women Helpline offering crisis support and referral to medical/legal services."),
            ("OSC_HUBBALLI", 3, "Integrated medical examination, counselling, and police support under one roof."),
            ("SHEBOX_INDIA", 4, "Official government portal for workplace sexual harassment (POSH) complaints.")
        ]),
        # Cybercrime & Online Blackmail
        ("Cybercrime - Primary", "CYBERCRIME_STALKING", None, None, 35, [
            ("CYBER_1930", 1, "Official National Cyber Crime Helpline (1930) & portal for cyberstalking, blackmail, and online abuse."),
            ("WHL_181", 2, "24x7 support and counselling for women experiencing online harassment or threats."),
            ("POLICE_1091", 3, "Local police assistance if online threats escalate to physical intimidation.")
        ]),
        # Stalking & Threats
        ("Stalking - Primary", "STALKING_THREATS", None, None, 30, [
            ("POLICE_1091", 1, "Immediate women's police helpline for stalking and personal safety threats."),
            ("WHL_181", 2, "24x7 crisis guidance and safety planning assistance."),
            ("OSC_HUBBALLI", 3, "Local support centre for legal and psycho-social assistance.")
        ]),
        # Child Exploitation
        ("Child Protection - Primary", "CHILD_EXPLOITATION", None, "minor_under_18", 50, [
            ("CHILDLINE_1098", 1, "National 24x7 emergency protection helpline specifically for minors under 18."),
            ("ERSS_112", 2, "Immediate police and emergency rescue dispatch for a child in danger."),
            ("WHL_181", 3, "Support and referral coordination with Child Welfare Committees.")
        ]),
        ("Child Protection - Adult Reporting", "CHILD_EXPLOITATION", None, None, 40, [
            ("CHILDLINE_1098", 1, "Report child abuse or exploitation immediately to 24x7 Childline responders."),
            ("ERSS_112", 2, "Emergency police intervention for immediate child safety threats.")
        ]),
        # Legal Rights & Aid
        ("Legal Aid - Primary", "LEGAL_RIGHTS_AID", None, None, 30, [
            ("DLSA_DHARWAD", 1, "Local District Legal Services Authority offering free panel advocates in Hubballi-Dharwad."),
            ("NALSA_15100", 2, "National Legal Services Authority toll-free legal aid helpline."),
            ("WHL_181", 3, "Guidance on legal procedures, FIR registration, and women's rights.")
        ]),
        # Emotional & Trauma Support
        ("Counselling - Primary", "EMOTIONAL_TRAUMA_SUPPORT", None, None, 30, [
            ("TELEMANAS_14416", 1, "24x7 free, confidential mental health and trauma counselling in regional languages."),
            ("WHL_181", 2, "24x7 empathetic support and referral to local women's centres."),
            ("OSC_HUBBALLI", 3, "In-person psycho-social counselling at your local One Stop Centre.")
        ])
    ]

    for rule_name, cat_code, urgency, age_grp, weight, org_links in rules_spec:
        rule = MatchingRule(
            rule_name=rule_name,
            category_id=cat_objs[cat_code].id,
            urgency_level=urgency,
            age_group=age_grp,
            priority_weight=weight,
        )
        db.add(rule)
        db.flush()
        for org_key, rank, reason in org_links:
            db.execute(
                rule_organisation_map.insert().values(
                    rule_id=rule.id,
                    organisation_id=org_objs[org_key].id,
                    priority_rank=rank,
                    relevance_reason=reason,
                )
            )

    db.commit()
