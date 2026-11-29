# AI BI Assistant : API

![Tests](https://github.com/YoussefBecher/ai-bi-api/actions/workflows/tests.yml/badge.svg)

API REST de gestion des ventes pour l'application [AI BI Assistant](https://github.com/YoussefBecher/ai-bi-web). Développée avec FastAPI, SQLAlchemy et SQLite.

> Les données de démonstration sont fictives.

## Lancer l'API

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn main:app
```

L'API tourne sur http://127.0.0.1:8000 et sa documentation interactive sur http://127.0.0.1:8000/docs.

La base SQLite (`ai_bi.db`) est créée automatiquement au premier démarrage.

## Routes

| Méthode | Route | Rôle |
|---|---|---|
| GET | `/health` | État du service |
| GET | `/sales` | Lister les ventes |
| POST | `/sales` | Ajouter une vente |
| POST | `/sales/bulk` | Importer plusieurs ventes |
| PUT | `/sales/{id}` | Modifier une vente |
| DELETE | `/sales/{id}` | Supprimer une vente |
| DELETE | `/sales` | Supprimer toutes les ventes |

## Entrepôt de données

`etl_dwh.py` lit les ventes via l'API et alimente un entrepôt SQLite en étoile (`entrepot.db`), utilisé par le rapport Power BI.

```powershell
python etl_dwh.py
```

## Tests

```powershell
pip install -r requirements-dev.txt
python -m pytest -v
```

Les tests utilisent une base SQLite en mémoire : la vraie base n'est jamais modifiée.

## Limites connues

- Pas d'authentification : à ne pas exposer avec de vraies données.
- `DELETE /sales` efface toutes les ventes.
- CORS limité à http://localhost:5173.
