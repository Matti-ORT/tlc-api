from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_liste_des_plans():
    r = client.get("/api/plans")
    assert r.status_code == 200
    assert [p["code"] for p in r.json()] == ["starter", "team", "enterprise", "edu"]


def test_plan_inconnu():
    assert client.get("/api/plans/gold").status_code == 404


def test_devis_ok():
    r = client.post("/api/quote", json={"plan": "team", "seats": 12, "billing": "yearly"})
    assert r.status_code == 200
    assert r.json()["yearly_total"] == 918.0


def test_devis_refuse():
    r = client.post("/api/quote", json={"plan": "starter", "seats": 50})
    assert r.status_code == 400
    assert "limité" in r.json()["detail"]
