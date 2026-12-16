import pytest

from app.pricing import PLANS, QuoteError, compute_quote


def test_catalogue_contient_4_plans():
    assert set(PLANS) == {"starter", "team", "enterprise", "edu"}


def test_devis_mensuel_team():
    q = compute_quote("team", 12)
    assert q.monthly_total == 90.0
    assert q.yearly_total == 1080.0


def test_devis_annuel_applique_la_remise():
    q = compute_quote("team", 12, billing="yearly")
    assert q.yearly_total == 918.0


def test_devis_arrondi_au_centime():
    q = compute_quote("enterprise", 7, billing="yearly")
    assert q.monthly_total == 42.0
    assert q.yearly_total == 428.4


@pytest.mark.parametrize(
    "plan, seats, billing",
    [("gold", 1, "monthly"), ("starter", 0, "monthly"), ("starter", 11, "monthly"), ("team", 1, "weekly")],
)
def test_devis_invalide(plan, seats, billing):
    with pytest.raises(QuoteError):
        compute_quote(plan, seats, billing)


def test_annuel_edu_30_sieges():
    q = compute_quote("edu", 30, billing="yearly")
    assert q.monthly_total == 120.0
    assert q.yearly_total == 1224.0
