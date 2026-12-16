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

PROMO_CODES: dict[str, dict] = {
    "LANCEMENT10": {"rate": 0.10, "plans": ("starter", "team"), "min_seats": 5},
    "PARTENAIRE20": {"rate": 0.20, "plans": ("team", "enterprise"), "min_seats": 20},
}
 
MAX_TOTAL_DISCOUNT = 0.30  # remise annuelle et code promotionnel cumulés
 
 
def apply_promo(quote: Quote, code: str | None) -> Quote:
    """Applique un code promotionnel à un devis annuel.
 
    - Le code est insensible à la casse et aux espaces.
    - Il ne s'applique qu'à une facturation annuelle, aux plans autorisés, à partir d'un nombre
      minimal de sièges.
    - La remise cumulée (annuelle + code) ne dépasse pas 30 %.
    """
    if code is None or code.strip() == "":
        return quote
    normalized = code.strip().upper()
    promo = PROMO_CODES.get(normalized)
    if promo is None:
        raise QuoteError(f"code promotionnel inconnu : {code}")
    if quote.billing != "yearly":
        raise QuoteError("un code promotionnel s'applique à une facturation annuelle")
    if quote.plan not in promo["plans"]:
        raise QuoteError(f"le code {normalized} ne s'applique pas au plan {quote.plan}")
    if quote.seats < promo["min_seats"]:
        minimum = promo["min_seats"]
        raise QuoteError(f"le code {normalized} demande au moins {minimum} sièges")
    base_yearly = round(quote.monthly_total * 12, 2)
    total_rate = YEARLY_DISCOUNT + promo["rate"]
    if total_rate > MAX_TOTAL_DISCOUNT:
        total_rate = MAX_TOTAL_DISCOUNT
    yearly = round(base_yearly * (1 - total_rate), 2)
    return Quote(
        plan=quote.plan,
        seats=quote.seats,
        billing=quote.billing,
        monthly_total=quote.monthly_total,
        yearly_total=yearly,
    )

