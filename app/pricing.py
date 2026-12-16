"""Calcul des devis d'abonnement de la plateforme TLC."""

from dataclasses import dataclass

PLANS: dict[str, dict] = {
    "starter": {"code": "starter", "name": "Starter", "price_per_seat": 9.0, "max_seats": 10},
    "team": {"code": "team", "name": "Team", "price_per_seat": 7.5, "max_seats": 100},
    "enterprise": {"code": "enterprise", "name": "Enterprise", "price_per_seat": 6.0, "max_seats": 5000},
    "edu": {"code": "edu", "price_per_seat": 4.0, "max_seats": 500},
}

YEARLY_DISCOUNT = 0.15  # 15 % de remise pour un engagement annuel


@dataclass(frozen=True)
class Quote:
    plan: str
    seats: int
    billing: str
    monthly_total: float
    yearly_total: float


class QuoteError(ValueError):
    """Demande de devis invalide."""


def compute_quote(plan_code: str, seats: int, billing: str = "monthly") -> Quote:
    """Calcule un devis pour un plan, un nombre de sièges et un mode de facturation.

    - `billing` vaut "monthly" ou "yearly".
    - Le mode annuel applique une remise de 15 % sur douze mois.
    - Les montants sont arrondis au centime.
    """
    plan = PLANS.get(plan_code)
    if plan is None:
        raise QuoteError(f"plan inconnu : {plan_code}")
    if seats < 1:
        raise QuoteError("le nombre de sièges doit être au moins 1")
    if seats > plan["max_seats"]:
        raise QuoteError(f"le plan {plan['name']} est limité à {plan['max_seats']} sièges")
    if billing not in ("monthly", "yearly"):
        raise QuoteError("le mode de facturation doit être monthly ou yearly")

    monthly = round(plan["price_per_seat"] * seats, 2)
    yearly = round(monthly * 12, 2)
    if billing == "yearly":
        yearly = round(yearly * (1 - YEARLY_DISCOUNT), 2)
    return Quote(plan=plan_code, seats=seats, billing=billing, monthly_total=monthly, yearly_total=yearly)
