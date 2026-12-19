# Plan d'implémentation — Avis et réputation

**Fiche** : [fiche.md](fiche.md)  
**Statut** : validé

## 1. Rappel du périmètre

- User stories couvertes par ce plan : US-01 (clôturer une réservation), US-02 (déposer un avis unique sur un prêt terminé) et US-03 (afficher la réputation sur une annonce).
- Hors plan : notation de l'emprunteur par le prêteur, modification ou suppression d'un avis, modération, signalement, réponse, photos, profil public et tri par note.

## 2. Décisions retenues

- Livrer d'abord la clôture d'une réservation par le propriétaire : c'est le prérequis à la création d'avis. Le statut `terminee` existe déjà dans `reservations`, donc cette étape ne nécessite pas de migration.
- La clôture est une action dédiée `POST /reservations/{reservation_id}/cloture`, autorisée uniquement au propriétaire du matériel et uniquement pour une réservation `active`. Les refus ne modifient pas la réservation.
- Créer `avis` avec `id`, `reservation_id`, `note` et `commentaire` facultatif limité à 500 caractères. L'emprunteur est déterminé depuis la réservation, jamais depuis le corps de la requête.
- Nommer les contraintes `uq_avis_reservation_id` (UNIQUE sur `reservation_id`) et `ck_avis_note_1_5` (CHECK sur `note` entre 1 et 5). La clé étrangère vers la réservation utilise `ON DELETE CASCADE`. Les contraintes sont déclarées à la fois dans la migration et dans `__table_args__` du modèle, car les tests créent le schéma avec `Base.metadata.create_all`.
- Créer un avis via `POST /reservations/{reservation_id}/avis`. Le service vérifie l'existence de la réservation, l'identité de l'emprunteur, le statut `terminee` et l'unicité de l'avis. La note (entier de 1 à 5) et la longueur du commentaire sont validées par le schéma Pydantic.
- Calculer la moyenne et le nombre d'avis à la lecture, sans stocker d'agrégat. Compléter `GET /items/{item_id}` avec `note_moyenne` (nullable) et `nombre_avis` (zéro en l'absence d'avis) ; une création est ainsi visible dès la lecture suivante.
- La validation d'accès et d'état reste dans le service métier ; le routeur traduit les exceptions métier selon les gestionnaires existants. Les routes gardent leurs `response_model` et les repositories ne font pas de `commit()`.
- Chaque étape ci-dessous correspond à un commit indépendant, avec ses tests et sa commande de vérification. La séquence va du backend (prérequis, base, métier, API) vers le frontend.

## 3. Étapes

### Étape 1 — Clôturer une réservation par son propriétaire (backend)

- **Objectif** : permettre au propriétaire du matériel de marquer comme terminée une réservation active, prérequis à US-02.
- **Fichiers touchés** :
  - `backend/app/services/reservation.py`
  - `backend/app/routers/reservations.py`
  - `backend/tests/test_reservations.py`
- **Changements** :
  - Ajouter une opération métier de clôture vérifiant d'abord l'existence de la réservation, puis le propriétaire du matériel, puis le statut `active`.
  - Ajouter l'endpoint de clôture dédié et renvoyer la réservation mise à jour. Répondre par 401 sans authentification, 403 si l'utilisateur n'est pas propriétaire, 404 si la réservation n'existe pas et 409 si elle n'est pas active.
  - Ne pas modifier l'endpoint d'annulation existant ni ses règles.
- **Tests à écrire** :
  - `test_ac_01_1_cloture_par_le_proprietaire` : la réservation active devient `terminee`.
  - `test_ac_01_2_cloture_anonyme_refusee` : 401, réservation inchangée.
  - `test_ac_01_3_cloture_par_un_non_proprietaire_refusee` : 403, réservation inchangée.
  - `test_ac_01_4_cloture_d_une_reservation_non_active_refusee` : 409, statut inchangé.
  - `test_ac_01_5_cloture_d_une_reservation_inexistante_refusee` : 404, aucune modification.
- **Critères d'acceptation couverts** : AC-01.1 à AC-01.5.
- **Vérification** :

  ```bash
  docker compose run --rm backend pytest -q tests/test_reservations.py -k test_ac_01
  ```

### Étape 2 — Ajouter la table et le modèle Avis

- **Objectif** : persister un avis par réservation avec les contraintes de données requises et une migration réversible.
- **Fichiers touchés** :
  - `backend/app/models/avis.py`
  - `backend/app/models/__init__.py`
  - `backend/alembic/versions/<revision>_create_avis.py`
  - `backend/tests/test_avis.py`
- **Changements** :
  - Définir le modèle SQLAlchemy `Avis`, lié à `reservations.id` ; la réservation porte déjà `borrower_id`, qui est la source de l'identité de l'auteur.
  - Ajouter la migration Alembic créant `avis`, sa clé étrangère avec cascade, la contrainte UNIQUE nommée `uq_avis_reservation_id` sur `reservation_id` et le CHECK nommé `ck_avis_note_1_5` sur `note`.
  - Ajouter le `downgrade()` qui supprime la table `avis`. Ne pas modifier ni migrer les données des réservations existantes.
- **Tests à écrire** (insertion directe en base, sans passer par l'API) :
  - `test_base_refuse_note_hors_bornes` : le CHECK `ck_avis_note_1_5` refuse une note de 0 et de 6.
  - `test_base_refuse_deux_avis_par_reservation` : l'UNIQUE `uq_avis_reservation_id` refuse le doublon.
- **Critères d'acceptation couverts** : aucun directement ; cette étape fournit le stockage nécessaire aux US-02 et US-03.
- **Vérification** :

  ```bash
  docker compose run --rm backend pytest -q tests/test_avis.py -k test_base
  docker compose run --rm backend alembic upgrade head
  docker compose run --rm backend alembic downgrade -1
  docker compose run --rm backend alembic upgrade head
  ```

### Étape 3 — Créer un avis sur une réservation terminée

- **Objectif** : permettre uniquement à l'emprunteur authentifié de déposer une fois un avis valide sur sa réservation terminée.
- **Fichiers touchés** :
  - `backend/app/schemas/avis.py`
  - `backend/app/repositories/avis.py`
  - `backend/app/services/avis.py`
  - `backend/app/routers/reservations.py`
  - `backend/tests/test_avis.py`
- **Changements** :
  - Ajouter les schémas de création/lecture ; refuser les notes non entières ou hors de 1 à 5 et les commentaires de plus de 500 caractères.
  - Ajouter les opérations repository nécessaires à la lecture et à la création, sans `commit()`.
  - Ajouter le service qui vérifie existence, identité de l'emprunteur, statut `terminee` et absence d'avis précédent avant insertion. Le corps de requête ne reçoit ni `borrower_id` ni `reservation_id`.
  - Exposer `POST /reservations/{reservation_id}/avis` avec authentification et `response_model` ; traduire les cas d'accès interdit, de ressource absente, d'état invalide et de doublon avec les erreurs métier existantes.
- **Tests à écrire** :
  - `test_ac_02_1_emprunteur_depose_un_avis_valide` : création avec commentaire facultatif et note valide.
  - `test_ac_02_2_depot_anonyme_refuse` : 401, aucun avis créé.
  - `test_ac_02_3_depot_par_un_non_emprunteur_refuse` : 403, aucun avis créé.
  - `test_ac_02_4_depot_sur_un_pret_non_termine_refuse` : 409, aucun avis créé.
  - `test_ac_02_5_depot_d_un_second_avis_refuse` : 409, le premier avis reste inchangé.
  - `test_ac_02_6_note_non_entiere_ou_hors_bornes_refusee` : 422, aucun avis créé.
  - `test_ac_02_7_depot_sur_une_reservation_inexistante_refuse` : 404, aucun avis créé.
- **Critères d'acceptation couverts** : AC-02.1 à AC-02.7.
- **Vérification** :

  ```bash
  docker compose run --rm backend pytest -q tests/test_avis.py -k test_ac_02
  ```

### Étape 4 — Calculer la réputation à la lecture de l'annonce

- **Objectif** : exposer sur l'annonce une moyenne et un nombre d'avis calculés à partir des avis persistés, sans agrégat stocké.
- **Fichiers touchés** :
  - `backend/app/repositories/item.py`
  - `backend/app/services/item.py`
  - `backend/app/schemas/item.py`
  - `backend/app/routers/items.py`
  - `backend/tests/test_avis.py`
- **Changements** :
  - Ajouter à la lecture d'un matériel une agrégation en base (`AVG`, `COUNT`) qui renvoie la moyenne et le nombre d'avis sans requête par avis.
  - Ajouter `note_moyenne` (nullable) et `nombre_avis` au schéma de lecture. En l'absence d'avis, renvoyer `null` et `0`, jamais une note fictive.
- **Tests à écrire** :
  - `test_ac_03_1_annonce_affiche_moyenne_et_nombre_avis` : plusieurs avis donnent la moyenne et le nombre attendus.
  - `test_ac_03_2_annonce_sans_avis_indique_absence_sans_moyenne` : `note_moyenne` vaut `null` et `nombre_avis` vaut 0.
  - `test_ac_03_3_annonce_reflete_avis_nouvellement_cree` : une lecture juste après la création d'un avis l'inclut.
- **Critères d'acceptation couverts** : AC-03.1 à AC-03.3.
- **Vérification** :

  ```bash
  docker compose run --rm backend pytest -q tests/test_avis.py -k test_ac_03
  curl http://localhost:8000/items/1
  ```

### Étape 5 — Frontend : clôturer, laisser un avis, voir la réputation

- **Objectif** : rendre les trois stories utilisables dans le navigateur.
- **Fichiers touchés** :
  - `frontend/app/api_client.py`
  - `frontend/app/routers/reservations.py`
  - `frontend/app/templates/items/detail.html`
- **Changements** :
  - Ajouter au client API la clôture d'une réservation et le dépôt d'un avis (jeton passé en paramètre).
  - Afficher la note moyenne et le nombre d'avis sur le détail du matériel ; afficher « Aucun avis pour l'instant » quand `nombre_avis` vaut zéro.
  - Afficher le bouton « Clôturer » sur une réservation active ; l'API reste seule juge de l'autorisation (un non-propriétaire reçoit le message d'erreur 403).
  - Sur une réservation terminée, afficher le formulaire de note (1 à 5) et de commentaire facultatif ; afficher les messages d'erreur de l'API (doublon, non-emprunteur, note invalide).
- **Tests à écrire** : aucun test automatisé (les règles sont testées côté API) ; recette manuelle de la section 6.
- **Critères d'acceptation couverts** : affichage de AC-01.1, AC-02.1 et AC-03.1 à AC-03.3, vérifié par la recette.
- **Vérification** : recette manuelle de la section 6, puis `docker compose run --rm backend pytest` (suite complète au vert).

## 4. Traçabilité critères → tests

| Critère | Test | Étape |
|---|---|---:|
| AC-01.1 | `test_ac_01_1_cloture_par_le_proprietaire` | 1 |
| AC-01.2 | `test_ac_01_2_cloture_anonyme_refusee` | 1 |
| AC-01.3 | `test_ac_01_3_cloture_par_un_non_proprietaire_refusee` | 1 |
| AC-01.4 | `test_ac_01_4_cloture_d_une_reservation_non_active_refusee` | 1 |
| AC-01.5 | `test_ac_01_5_cloture_d_une_reservation_inexistante_refusee` | 1 |
| AC-02.1 | `test_ac_02_1_emprunteur_depose_un_avis_valide` | 3 |
| AC-02.2 | `test_ac_02_2_depot_anonyme_refuse` | 3 |
| AC-02.3 | `test_ac_02_3_depot_par_un_non_emprunteur_refuse` | 3 |
| AC-02.4 | `test_ac_02_4_depot_sur_un_pret_non_termine_refuse` | 3 |
| AC-02.5 | `test_ac_02_5_depot_d_un_second_avis_refuse` | 3 |
| AC-02.6 | `test_ac_02_6_note_non_entiere_ou_hors_bornes_refusee` | 3 |
| AC-02.7 | `test_ac_02_7_depot_sur_une_reservation_inexistante_refuse` | 3 |
| AC-03.1 | `test_ac_03_1_annonce_affiche_moyenne_et_nombre_avis` | 4 |
| AC-03.2 | `test_ac_03_2_annonce_sans_avis_indique_absence_sans_moyenne` | 4 |
| AC-03.3 | `test_ac_03_3_annonce_reflete_avis_nouvellement_cree` | 4 |

## 5. Migration et retour arrière

- La migration est réversible : `downgrade()` supprime la table `avis` créée par cette migration. L'aller-retour `upgrade` / `downgrade -1` / `upgrade` est joué à l'étape 2.
- Les réservations déjà `terminee` restent admissibles à un avis ; aucune reprise ni migration de données existantes n'est nécessaire.
- Annuler la migration après livraison supprime les avis et leurs commentaires ; elle ne modifie pas les réservations.
- La cascade de suppression garantit qu'un avis ne subsiste pas à la suppression de sa réservation ou du matériel qui la possède.

## 6. Recette manuelle

1. Démarrer l'application et créer un matériel avec un compte prêteur ; réserver ce matériel avec un compte emprunteur.
2. Ouvrir la page du matériel en tant que prêteur, clôturer la réservation et vérifier qu'elle apparaît comme terminée. Tenter la clôture avec un autre compte et vérifier le refus.
3. Ouvrir la page avec le compte emprunteur, déposer une note entière valide et un commentaire facultatif ; vérifier le retour de succès.
4. Recharger l'annonce et vérifier la moyenne et le nombre mis à jour immédiatement. Vérifier également une annonce sans avis : absence indiquée, aucune moyenne fictive.
5. Tenter de déposer un second avis pour la même réservation et vérifier le message de refus, sans altération du premier avis.

## 7. Corrections apportées à la relecture du plan

Le plan rendu par l'agent planificateur a été relu et corrigé à la main avant validation :

1. **Ordre des couches** : l'étape 1 modifiait aussi le frontend, alors que le frontend est refait à l'étape 5. Le bouton « Clôturer » est déplacé à l'étape 5, pour aller du backend vers le frontend.
2. **Test de migration** : le test `test_avis_migration.py` qui lançait Alembic depuis pytest était lourd. Il est remplacé par des tests de contraintes en base (`test_base_...`) et par l'aller-retour `upgrade` / `downgrade -1` / `upgrade` en commandes de vérification. Les contraintes sont aussi déclarées dans le modèle, car les tests créent le schéma avec `create_all`.
3. **Tests de AC-03** : ils étaient prévus côté frontend avec `unittest` et des doubles du client API (nouvelle infrastructure de test). Ils sont déplacés côté API (étape 4), où le comportement « moyenne et nombre affichés » est vérifiable simplement ; le frontend est vérifié par la recette.
4. **Fichiers hors besoin** : `backend/app/main.py`, `repositories/reservation.py`, `static/style.css` et `frontend/tests/test_avis.py` retirés des fichiers touchés.