"""API de la plateforme TLC : catalogue des plans et devis d'abonnement."""

import os
import sys

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.pricing import PLANS, PROMO_CODES, QuoteError, apply_promo, compute_quote

APP_VERSION = os.environ.get("APP_VERSION", "dev")
APP_ENV = os.environ.get("APP_ENV", "local")

app = FastAPI(title="TLC API", version=APP_VERSION)


class QuoteRequest(BaseModel):
    plan: str = Field(examples=["team"])
    seats: int = Field(ge=1, examples=[12])
    billing: str = Field(default="monthly", examples=["yearly"])
    promo: str | None = Field(default=None, examples=["LANCEMENT10"])


@app.get("/")
def root() -> dict:
    return {"service": "tlc-api", "version": APP_VERSION, "env": APP_ENV, "docs": "/docs"}


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "version": APP_VERSION, "env": APP_ENV, "python": sys.version.split()[0]}


@app.get("/api/plans")
def list_plans() -> list[dict]:
    return list(PLANS.values())


@app.get("/api/plans/{code}")
def get_plan(code: str) -> dict:
    plan = PLANS.get(code)
    if plan is None:
        raise HTTPException(status_code=404, detail=f"plan inconnu : {code}")
    return plan


@app.get("/api/promos")
def list_promos() -> list[dict]:
    return [
        {
            "code": code,
            "rate": promo["rate"],
            "plans": list(promo["plans"]),
            "min_seats": promo["min_seats"],
        }
        for code, promo in PROMO_CODES.items()
    ]


@app.post("/api/quote")
def quote(req: QuoteRequest) -> dict:
    try:
        q = compute_quote(req.plan, req.seats, req.billing)
        q = apply_promo(q, req.promo)
    except QuoteError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {
        "plan": q.plan,
        "seats": q.seats,
        "billing": q.billing,
        "monthly_total": q.monthly_total,
        "yearly_total": q.yearly_total,
        "promo": req.promo,
    }
