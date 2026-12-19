# Revue de la feature avis

## Revue par l'agent relecteur (Copilot, conversation neuve)

| # | Défaut remonté | Décision | Raison |
|---|---|---|---|
| 1 | Les boutons « Clôturer » et « Avis » s'affichent pour tout le monde | Écarté | Décision du plan (étape 5) : l'API est seule juge de l'autorisation. La recette montre qu'un non-propriétaire reçoit un message d'erreur. Masquer les boutons demanderait de connaître l'utilisateur connecté côté frontend : V2. |
| 2 | 401 et 404 non gérés dans les routes du frontend | Écarté | Déjà gérés globalement dans `frontend/app/main.py` (TP 5) : 401 → `/connexion`, 404 → page d'erreur. |
| 3 | Deux avis simultanés → 500 au lieu de 409 | Corrigé | La contrainte UNIQUE bloque bien le doublon en base, mais l'utilisateur recevait une erreur 500. `IntegrityError` est maintenant traduite en `ConflitMetier` (409). |
| 4 | Fichier de migration nommé `7addf6463004_create_avis..py` | Corrigé | Renommé en `7addf6463004_create_avis.py`. Défaut trouvé uniquement par le relecteur. |
| 5 | `client_carol` aurait un en-tête « masqué » | Écarté (faux positif) | Le fichier utilise bien `create_access_token(carol.id)` ; c'est l'outil qui masque l'affichage des jetons. |
| 6 | Tests non lancés, Git introuvable | Limite de l'outil | Git n'est pas dans le PATH PowerShell de Copilot. Vérifié moi-même : 64 tests verts, `git diff --stat` à chaque étape. |

## Défauts trouvés par moi pendant l'implémentation

- **Étape 4** : `note_moyenne` et `nombre_avis` ajoutés à `ItemRead` avec des valeurs par défaut → la liste `GET /items` affichait « 0 avis » pour tous les objets. Tests verts, comportement faux. Trouvé en relisant le diff ; corrigé avec un schéma `ItemDetail` réservé au détail.
- **Étape 2** : la migration manquait dans `alembic/versions` alors que les tests étaient verts (ils créent le schéma avec `create_all`). Trouvé en listant le dossier ; vérifié ensuite avec `upgrade` / `downgrade -1` / `upgrade` et `alembic check`.

## Tests cassés exprès

| Règle cassée | Fichier | Test | Résultat |
|---|---|---|---|
| Vérification du propriétaire dans `cloturer` | `services/reservation.py` | `test_ac_01_3` | rouge |
| Vérification de l'emprunteur | `services/avis.py` | `test_ac_02_3` | rouge (201 au lieu de 403) |
| Vérification du prêt terminé | `services/avis.py` | `test_ac_02_4` | rouge (201 au lieu de 409) |

Après restauration : 64 passed.

## Recette manuelle

Jouée dans le navigateur avec deux comptes neufs (prêteur, emprunteur) : clôture par le prêteur, avis 4/5 affiché sur l'annonce, second avis refusé avec un message d'erreur. Tout est conforme.