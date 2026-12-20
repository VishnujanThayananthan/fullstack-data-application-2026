# AGENTS.md — GearShare

Application de prêt de matériel entre étudiants.
Stack : FastAPI, SQLAlchemy 2.0, PostgreSQL 16, Alembic, Jinja2, Docker Compose.

## Arborescence
- `backend/app/routers/` : HTTP uniquement (schémas, codes de statut, `CurrentUser`)
- `backend/app/services/` : logique métier et vérification de propriété
- `backend/app/repositories/` : accès SQLAlchemy, `flush()` jamais `commit()`
- `backend/app/models/` : modèles SQLAlchemy, tous importés dans `models/__init__.py`
- `backend/app/schemas/` : schémas Pydantic (la validation se fait ici)
- `backend/alembic/versions/` : migrations
- `backend/tests/` : tests pytest (fixtures dans `conftest.py`)
- `frontend/app/` : routers, `api_client.py`, templates Jinja2
- `docs/features/<nom>/` : fiche et plan de chaque feature

## Commandes
- Démarrer : `docker compose up -d --build` (backend :8000, frontend :8080)
- Tests : `docker compose run --rm backend pytest`
- Créer une migration : `docker compose run --rm backend alembic revision --autogenerate -m "message"`
- Appliquer les migrations : `docker compose run --rm migrate`

## Conventions
- La logique métier vit dans les services, jamais dans les routers.
- Erreurs métier : `RessourceIntrouvable` → 404, `ConflitMetier` → 409, `AccesRefuse` → 403.
- Codes HTTP : 201 création, 204 suppression, 401 non connecté, 422 données invalides.
- Les règles qui peuvent l'être sont des contraintes en base (UNIQUE, CHECK, FK), et elles sont nommées.
- Chaque migration a un `downgrade` qui fonctionne.
- Un test par critère d'acceptation : `test_ac_<story>_<critère>_<description>`
  (exemple : `test_ac_02_3_avis_en_double_refuse`).
- Code, messages et documentation en français.

## Interdits
- Aucun secret dans le code. Ne jamais lire ni commiter `.env` ; les valeurs factices vont dans `.env.example`.
- Ne jamais modifier une migration déjà appliquée : en créer une nouvelle.
- Ne jamais lire l'identité dans le corps d'une requête (`owner_id`, `borrower_id`…) : elle vient du jeton (`CurrentUser`).
- Ne jamais supprimer le volume `pgdata`.
- Ne pas sortir du périmètre de l'étape du plan en cours.