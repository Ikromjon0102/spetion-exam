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
    assert rows == [{"id": s.id, "full_name": "Aliyev Vali", "username": "a.b", "class_name": "5-R", "is_active": True}]


def test_dynamics_without_rank(client, db_session, key):
    s = make_student(db_session, make_class(db_session, "R", 5))
    db_session.commit()
    r = client.get(f"/api/v1/integration/students/{s.id}/dynamics", headers=H)
    assert r.status_code == 200
    body = r.json()
    assert body["show_rank"] is False and body["overall"]["rank"] is None
    assert client.get("/api/v1/integration/students/99999/dynamics", headers=H).status_code == 404
