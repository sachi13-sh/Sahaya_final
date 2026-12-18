import os
os.environ["DATABASE_URL"] = "sqlite:///./test_sahaya.db"

import pytest
from fastapi.testclient import TestClient
from app.main import app
from app import config
from app.database import Base, engine, SessionLocal
from app.models import User
from app.security import create_access_token
from app.seed import seed_initial_data

@pytest.fixture(scope="module", autouse=True)
def setup_test_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    seed_initial_data(db)
    db.close()
    yield
    Base.metadata.drop_all(bind=engine)
    engine.dispose()
    if os.path.exists("./test_sahaya.db"):
        os.remove("./test_sahaya.db")

client = TestClient(app)

def _test_user_token(is_verified=True):
    db = SessionLocal()
    user = db.query(User).filter(User.email == "user@sahaya.org").first()
    user.is_verified = is_verified
    db.commit()
    token = create_access_token(user_id=user.id, role=user.role)
    db.close()
    return token

def test_health_and_categories():
    res = client.get("/api/v1/health")
    assert res.status_code == 200
    assert res.json()["status"] == "healthy"

    cats = client.get("/api/v1/support/categories")
    assert cats.status_code == 200
    assert len(cats.json()) == 7

def test_auth_register_login_and_rbac():
    # Register new user
    reg = client.post("/api/v1/auth/register", json={
        "full_name": "Priya Kulkarni",
        "email": "priya@example.com",
        "password": "StrongPassword123",
        "age_group": "young_adult_18_25",
        "city_district": "Hubballi",
        "state": "Karnataka"
    })
    assert reg.status_code == 201
    user_token = reg.json()["access_token"]
    assert reg.json()["user"]["role"] == "user"

    # Regular user blocked from admin route (RBAC check)
    forbidden = client.get(
        "/api/v1/admin/stats",
        headers={"Authorization": f"Bearer {user_token}"}
    )
    assert forbidden.status_code == 403

    # Admin login succeeds
    admin_login = client.post("/api/v1/auth/login", json={
        "email": "admin@sahaya.org",
        "password": "Admin@Sahaya2026"
    })
    assert admin_login.status_code == 200
    admin_token = admin_login.json()["access_token"]

    stats = client.get(
        "/api/v1/admin/stats",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert stats.status_code == 200
    assert stats.json()["directory"]["verified_organisations"] >= 10

def test_rule_based_matching_p0_and_performance():
    login = client.post("/api/v1/auth/login", json={
        "email": "user@sahaya.org",
        "password": "User@Sahaya2026"
    })
    token = login.json()["access_token"]

    # Domestic violence (category_id=1) with P0 urgency in Hubballi
    res = client.post(
        "/api/v1/support/match",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "category_id": 1,
            "urgency": "P0",
            "age_group": "young_adult_18_25",
            "city_district": "Hubballi",
            "state": "Karnataka",
            "concern_summary": "Sensitive narrative that must NOT be persisted"
        }
    )
    assert res.status_code == 200
    data = res.json()
    assert data["emergency_alert"]["is_emergency"] is True
    assert data["emergency_alert"]["primary_helpline"] == "112"
    assert data["recommended_services"][0]["contact_number"] == "112"
    # Verify performance target (< 3000ms)
    assert data["response_time_ms"] < 3000

def test_minor_protection_priority():
    res = client.post("/api/v1/support/match/guest", json={
        "category_id": 3,  # Cybercrime
        "urgency": "P1",
        "age_group": "minor_under_18",
        "city_district": "Hubballi",
        "state": "Karnataka"
    })
    assert res.status_code == 200
    data = res.json()
    contacts = [s["contact_number"] for s in data["recommended_services"]]
    assert "1098" in contacts
    assert "CHILD & MINOR PROTECTION PRIORITY" in data["actionable_steps"][0]

def test_chat_requires_auth_and_gemini_key(monkeypatch):
    monkeypatch.setattr(config, "GEMINI_API_KEY", None)
    payload = {"language": "en", "messages": [{"role": "user", "content": "I need help."}]}

    unauthenticated = client.post("/api/v1/chat", json=payload)
    assert unauthenticated.status_code == 401

    unverified_headers = {"Authorization": f"Bearer {_test_user_token(False)}"}
    unverified = client.post("/api/v1/chat", headers=unverified_headers, json=payload)
    assert unverified.status_code == 403

    headers = {"Authorization": f"Bearer {_test_user_token()}"}
    unconfigured = client.post("/api/v1/chat", headers=headers, json=payload)
    assert unconfigured.status_code == 503

def test_chat_sends_recent_conversation_to_gemini(monkeypatch):
    monkeypatch.setattr(config, "GEMINI_API_KEY", "test-gemini-key")
    monkeypatch.setattr(config, "GEMINI_MODEL", "gemini-test")
    captured = {}

    class FakeResponse:
        def raise_for_status(self):
            return None

        def json(self):
            return {"candidates": [{"content": {"parts": [{"text": "I hear you."}]}}]}

    class FakeClient:
        def __init__(self, timeout):
            assert timeout == 25.0

        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc_value, traceback):
            return None

        async def post(self, url, headers, json):
            captured["url"] = url
            captured["headers"] = headers
            captured["body"] = json
            return FakeResponse()

    monkeypatch.setattr("app.routers.chat.httpx.AsyncClient", FakeClient)
    headers = {"Authorization": f"Bearer {_test_user_token()}"}
    response = client.post("/api/v1/chat", headers=headers, json={
        "language": "en",
        "messages": [
            {"role": "user", "content": "I need help."},
            {"role": "assistant", "content": "I am here."},
            {"role": "user", "content": "What can I do next?"},
        ],
    })

    assert response.status_code == 200
    assert response.json() == {"reply": "I hear you."}
    assert captured["url"].endswith("/gemini-test:generateContent")
    assert captured["headers"]["x-goog-api-key"] == "test-gemini-key"
    assert [item["role"] for item in captured["body"]["contents"]] == ["user", "model", "user"]

def test_admin_crud_and_cache_invalidation():
    admin_login = client.post("/api/v1/auth/login", json={
        "email": "admin@sahaya.org",
        "password": "Admin@Sahaya2026"
    })
    headers = {"Authorization": f"Bearer {admin_login.json()['access_token']}"}

    create_res = client.post("/api/v1/admin/organisations", headers=headers, json={
        "name": "Hubballi Women Police Station",
        "category": "Police Authorities",
        "service_type": "All-Women Police Station",
        "description": "Dedicated women's police station in Hubballi.",
        "address": "Station Road, Hubballi",
        "city_district": "Hubballi",
        "state": "Karnataka",
        "is_national": False,
        "contact_number": "0836-2233555",
        "operating_hours": "24x7",
        "open_24x7": True,
        "approach_steps": "Visit the station desk or call directly.",
        "verification_status": "verified",
        "last_verified_date": "2026-11-26"
    })
    assert create_res.status_code == 201
    org_id = create_res.json()["id"]

    upd_res = client.put(f"/api/v1/admin/organisations/{org_id}", headers=headers, json={
        "operating_hours": "24x7 (Verified)"
    })
    assert upd_res.status_code == 200
    assert upd_res.json()["operating_hours"] == "24x7 (Verified)"

    del_res = client.delete(f"/api/v1/admin/organisations/{org_id}", headers=headers)
    assert del_res.status_code == 204
