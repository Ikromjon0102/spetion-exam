"""ERP read API: key-protected, off by default, no rank in dynamics."""

import pytest

from app.config import settings
from app.tests.factories import make_class, make_student

H = {"X-Integration-Key": "k-123"}


@pytest.fixture()
def key(monkeypatch):
    monkeypatch.setattr(settings, "erp_api_key", "k-123")


def test_disabled_without_key(client, db_session):
    monkey = settings.erp_api_key
    assert monkey is None
    assert client.get("/api/v1/integration/students", headers=H).status_code == 404


def test_wrong_or_missing_key(client, key):
    assert client.get("/api/v1/integration/students").status_code == 401
    assert client.get("/api/v1/integration/students", headers={"X-Integration-Key": "x"}).status_code == 401


def test_list_students(client, db_session, key):
    s = make_student(db_session, make_class(db_session, "R", 5), username="a.b", full_name="Aliyev Vali")
    db_session.commit()
    rows = client.get("/api/v1/integration/students", headers=H).json()
    assert rows == [{"id": s.id, "full_name": "Aliyev Vali", "username": "a.b", "class_name": "5-R", "school_id": s.klass.school_id, "school_name": rows[0]["school_name"], "is_active": True}]


def test_dynamics_without_rank(client, db_session, key):
    s = make_student(db_session, make_class(db_session, "R", 5))
    db_session.commit()
    r = client.get(f"/api/v1/integration/students/{s.id}/dynamics", headers=H)
    assert r.status_code == 200
    body = r.json()
    assert body["show_rank"] is False and body["overall"]["rank"] is None
    assert client.get("/api/v1/integration/students/99999/dynamics", headers=H).status_code == 404


def test_multi_school_classes_and_login_listing(client, db_session):
    from app.tests.factories import make_admin
    make_admin(db_session, username="boss")
    db_session.commit()
    tok = client.post("/api/v1/auth/login", json={"username": "boss", "password": "secret123"}).json()["access_token"]
    h = {"Authorization": f"Bearer {tok}"}
    first = client.post("/api/v1/admin/classes", json={"grade_level": 5, "label": "A", "display_name": "5-A"}, headers=h)
    assert first.status_code == 201
    sid = client.post("/api/v1/admin/schools", json={"name": "O'quv markaz"}, headers=h).json()["id"]
    assert client.post("/api/v1/admin/schools", json={"name": "o'quv MARKAZ"}, headers=h).status_code == 409
    r = client.post("/api/v1/admin/classes", json={"grade_level": 5, "label": "A", "display_name": "5-A", "school_id": sid}, headers=h)
    assert r.status_code == 201 and r.json()["school_id"] == sid and r.json()["school_name"] == "O'quv markaz"
    # same grade/label in ANOTHER school is allowed (separate academic year per school)
    assert first.json()["school_id"] != sid
    assert client.post("/api/v1/admin/classes", json={"grade_level": 5, "label": "A", "display_name": "5-A"}, headers=h).status_code == 409
    assert client.post("/api/v1/admin/classes", json={"grade_level": 5, "label": "B", "display_name": "5-B", "school_id": 9999}, headers=h).status_code == 404
    login_list = client.get("/api/v1/auth/classes").json()
    assert {c["school_name"] for c in login_list} >= {"O'quv markaz"}
    assert any(s["name"] == "O'quv markaz" and s["class_count"] == 1 for s in client.get("/api/v1/admin/schools", headers=h).json())
