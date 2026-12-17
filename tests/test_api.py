import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_root():
    r = client.get("/")
    assert r.status_code == 200
    assert r.json()["service"] == "tlc-api"


def test_liste_des_plans():
    r = client.get("/api/plans")
    assert r.status_code == 200
    assert [p["code"] for p in r.json()] == ["starter", "team", "enterprise", "edu"]


def test_liste_des_promos():
    r = client.get("/api/promos")
    assert r.status_code == 200
    assert [promo["code"] for promo in r.json()] == ["LANCEMENT10", "PARTENAIRE20"]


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


def test_devis_applique_code_promo_insensible_a_la_casse_et_aux_espaces():
    r = client.post(
        "/api/quote",
        json={"plan": "team", "seats": 12, "billing": "yearly", "promo": " lancement10 "},
    )
    assert r.status_code == 200
    assert r.json()["yearly_total"] == 810.0


def test_devis_code_promo_vide_ne_change_pas_le_prix():
    r = client.post(
        "/api/quote",
        json={"plan": "team", "seats": 12, "billing": "yearly", "promo": " "},
    )
    assert r.status_code == 200
    assert r.json()["yearly_total"] == 918.0


def test_devis_code_partenaire_plafonne_la_remise_cumulee():
    r = client.post(
        "/api/quote",
        json={"plan": "team", "seats": 20, "billing": "yearly", "promo": "PARTENAIRE20"},
    )
    assert r.status_code == 200
    assert r.json()["yearly_total"] == 1260.0


@pytest.mark.parametrize(
    "payload",
    [
        {"plan": "team", "seats": 12, "billing": "yearly", "promo": "UNKNOWN"},
        {"plan": "team", "seats": 12, "billing": "monthly", "promo": "LANCEMENT10"},
        {"plan": "edu", "seats": 30, "billing": "yearly", "promo": "PARTENAIRE20"},
        {"plan": "team", "seats": 4, "billing": "yearly", "promo": "LANCEMENT10"},
    ],
)
def test_devis_code_promo_invalide(payload):
    assert client.post("/api/quote", json=payload).status_code == 400
