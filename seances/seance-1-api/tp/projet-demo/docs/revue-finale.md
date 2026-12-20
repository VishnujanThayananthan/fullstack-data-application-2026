# Revue finale du projet (20 décembre)

Avant le rendu, j'ai fait relire l'ensemble du dépôt par un assistant IA dans une conversation neuve. Voici ce qu'il a relevé et ce que j'en ai fait.

| Défaut relevé | Décision | Ce qui a été fait |
|---|---|---|
| `GET /reservations` et `GET /reservations/{id}` renvoyaient les réservations de tout le monde à n'importe quel utilisateur connecté | Corrigé | Un utilisateur ne voit plus que ses emprunts et les réservations de ses objets ; lire la réservation d'un autre donne 403. 4 tests ajoutés. |
| `main.py` : imports en double, routers inclus deux fois | Corrigé | Doublons supprimés. |
| `PATCH /items` avec `{"titre": null}` → erreur 500 | Corrigé | `titre`, `tarif_jour` et `disponible` refusent `null` avec 422. 3 tests ajoutés. |
| Pas de CI | Corrigé | Workflow GitHub Actions : démarrage avec `cp .env.example .env`, tests et `alembic check`. |
| Pas de lint (ruff : remarques surtout cosmétiques) | Écarté faute de temps | À ajouter dans la CI. |
| Chevauchement de réservations vérifié seulement dans le code | Écarté (limite connue) | Deux réservations simultanées peuvent passer. La vraie correction est une contrainte d'exclusion PostgreSQL ; je ne l'ai pas ajoutée la veille du rendu pour ne pas risquer une migration sur des données existantes. |
| Identifiant de migration `a1b2c3d4e5f6` inventé par l'agent | Écarté | La migration est déjà appliquée ; changer l'identifiant d'une révision appliquée casserait les bases existantes. |
| `AGENTS.md` ignoré par le `.gitignore`, PostgreSQL 16 écrit au lieu de 17, lien cassé vers les traces, mise en forme de ce fichier | Corrigé | Détails relevés par une seconde relecture. |

## Ce que cette revue m'a appris

Je pensais avoir relu les diffs, mais les doublons de `main.py` et surtout la lecture des réservations sans contrôle de propriété étaient passés. J'avais protégé toutes les **écritures**, mais pas les **lectures** : c'est exactement l'oubli d'autorisation vu en séance 5.

Code de ces corrections produit avec Claude (chat), relu et testé par moi (90 tests verts).
