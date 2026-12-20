# GearShare — projet Fullstack data application (E5)

Projet réalisé **seul** par Vishnujan Thayananthan.

Ce dépôt est mon fork du dépôt du cours. Le projet évalué se trouve dans
**`seances/seance-1-api/tp/projet-demo/`**.

## Démarrer le projet

Depuis `seances/seance-1-api/tp/projet-demo/` :

```bash
cp .env.example .env        # PowerShell : Copy-Item .env.example .env
# Remplacer JWT_SECRET dans .env par une valeur aléatoire :
#   python -c "import secrets; print(secrets.token_hex(32))"
docker compose up -d --build
```

- Frontend : http://localhost:8080
- API et documentation : http://localhost:8000/docs
- Tests : `docker compose run --rm backend pytest`
- CI : à chaque push, GitHub Actions refait le démarrage (`cp .env.example .env`, `docker compose up`), lance les tests et `alembic check`.

La base de test `gearshare_test` est créée automatiquement au premier démarrage
(`db/init/01-base-de-test.sql`). Sur un ancien volume, repartir d'une base neuve avec
`docker compose down -v` (efface les données).

## Stack

FastAPI, SQLAlchemy 2.0, Alembic, PostgreSQL 17, frontend FastAPI + Jinja2 séparé
(il ne parle au backend que par l'API REST), authentification JWT, pytest, Docker Compose
(db, migrate, backend, frontend).

## Les fonctionnalités

| Feature | Origine | Documents | PR |
|---|---|---|---|
| Objets, réservations, comptes, authentification JWT | Socle (TP 1 à 5) | — | — |
| Avis sur les prêts terminés et réputation sur l'annonce | TP 6 | [fiche](seances/seance-1-api/tp/projet-demo/docs/features/avis/fiche.md), [plan](seances/seance-1-api/tp/projet-demo/docs/features/avis/plan.md), [revue](seances/seance-1-api/tp/projet-demo/docs/features/avis/revue.md), [traces](seances/seance-1-api/tp/projet-demo/docs/features/avis/traces/conversations.md) | #1 |
| Catégories des objets et filtre sur la liste | Projet (ma feature) | [fiche](seances/seance-1-api/tp/projet-demo/docs/features/categories/fiche.md), [plan](seances/seance-1-api/tp/projet-demo/docs/features/categories/plan.md), [revue](seances/seance-1-api/tp/projet-demo/docs/features/categories/revue.md), [traces](seances/seance-1-api/tp/projet-demo/docs/features/categories/traces/conversations.md) | #2 |
| Revue finale : contrôle d'accès en lecture des réservations, null refusé, CI | Correctifs | [revue finale](seances/seance-1-api/tp/projet-demo/docs/revue-finale.md) | #3 |

Chaque feature suit le flow de la séance 6 : fiche → plan validé → implémentation avec
l'agent → revue → pull request → merge. Chaque critère d'acceptation a un test
`test_ac_<story>_<critère>_...`.

## Travail avec l'agent

- Instructions du projet : `projet-demo/AGENTS.md`
- Skill `fiche-feature` et agents `planificateur` et `relecteur` : `projet-demo/.github/`
- Outils : GitHub Copilot (dans PyCharm) et Claude (chat).
- Retour d'expérience : [`docs/retour-experience.md`](seances/seance-1-api/tp/projet-demo/docs/retour-experience.md)

Comme je travaille seul, chaque PR est relue par l'agent **relecteur** (lecture seule,
conversation neuve), puis par moi. Les décisions sont dans les fichiers `revue.md`.
Une dernière relecture complète du dépôt a été faite avant le rendu (voir la revue finale).

## Historique du dépôt

Le TP 5 et les étapes 1 à 3 de la feature avis ont été commités en une fois, le
19 décembre, parce que j'avais oublié de commiter au fur et à mesure. Les étapes 4 et 5
d'avis, puis toute la feature catégories, ont été commitées étape par étape.

---
---
