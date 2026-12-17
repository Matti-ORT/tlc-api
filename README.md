# tlc-api

[![CI](https://github.com/Matti-ORT/tlc-api/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Matti-ORT/tlc-api/actions/workflows/ci.yml)

API de la plateforme TLC : catalogue des plans d'abonnement et calcul de devis.

## Lancer en local

```bash
python -m venv .venv
source .venv/bin/activate       
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```

Puis ouvrir http://127.0.0.1:8000/docs.

## Vérifier

```bash
ruff check .
ruff format --check .
pytest --cov=app
```

## Points d'entrée

| Méthode | Chemin | Rôle |
|---|---|---|
| GET | /health | État du service, version, environnement |
| GET | /api/plans | Liste des plans |
| GET | /api/plans/{code} | Détail d'un plan |
| GET | /api/promos | Liste des codes promotionnels |
| POST | /api/quote | Devis : `{"plan": "team", "seats": 12, "billing": "yearly", "promo": "LANCEMENT10"}` |
