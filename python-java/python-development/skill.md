---
name: python-development
description: Développement Python professionnel avec FastAPI, packaging, tests, typage et sécurité. Utiliser pour créer des APIs, des workers, des scripts de données ou des services ML en Python.
---

# Python Development

## Quand utiliser

- Créer une API REST ou asynchrone (FastAPI, Django)
- Développer des workers, scripts de données ou pipelines ML
- Packager un module Python réutilisable
- Mettre en place tests, typage et qualité de code

## Environnement recommandé

```bash
# Gestionnaire de projet : uv (rapide, moderne)
pip install uv
uv venv && source .venv/bin/activate
uv add fastapi uvicorn pydantic
uv add --dev pytest ruff mypy

# Alternative : pip + venv classique
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

## Structure de projet

```
mon_projet/
├── src/
│   └── mon_projet/
│       ├── __init__.py
│       ├── api/          # routes FastAPI
│       ├── domain/       # logique métier
│       ├── io/           # accès données, DB, fichiers
│       └── config.py     # OmegaConf ou Pydantic Settings
├── tests/
├── pyproject.toml
└── .env.example
```

## FastAPI — API minimale

```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

class Item(BaseModel):
    name: str
    value: float

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/items", status_code=201)
def create_item(item: Item):
    # Validation automatique via Pydantic
    return {"id": 1, **item.model_dump()}
```

## Typage et qualité

```python
# Toujours typer les signatures
def process(data: list[dict[str, float]]) -> float:
    return sum(d.get("value", 0.0) for d in data)

# ruff pour lint + format
# mypy pour vérification statique
```

## Tests

```python
from fastapi.testclient import TestClient
client = TestClient(app)

def test_health():
    r = client.get("/health")
    assert r.status_code == 200
```

## Sécurité

```python
import os
DB_URL = os.environ["DATABASE_URL"]  # jamais de secret en dur
# Valider toute entrée Pydantic ; requêtes SQL paramétrées
```

## Règles

- `pyproject.toml` source unique de vérité ; versions épinglées
- `.env.example` documenté, jamais de `.env` versionné
