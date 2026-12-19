# Plan d'implémentation — Catégories d'objets

**Fiche** : [fiche.md](fiche.md)  
**Statut** : validé

## 1. Rappel du périmètre

- User stories couvertes par ce plan : US-01 (catégorie obligatoire à la publication), US-02 (modification par le propriétaire), US-03 (filtre public à catégorie unique) et US-04 (affichage de la catégorie).
- Hors plan : sous-catégories, catégories multiples ou personnalisables, filtres combinés, recherche textuelle, icônes, administration des catégories et classement automatique.

## 2. Décisions retenues

- Les valeurs autorisées sont exactement `bricolage`, `sport`, `high-tech`, `cuisine`, `jardin` et `autre`. Elles sont définies comme un `Literal` Pydantic réutilisé dans les schémas de création, modification, lecture et dans le paramètre de filtre.
- La migration ajoute `items.categorie` non nullable, avec la valeur par défaut serveur `autre` et le CHECK nommé `ck_items_categorie_valide`. L'ajout avec cette valeur initialise les lignes existantes. Le modèle SQLAlchemy déclare également le CHECK afin que les tests utilisant `Base.metadata.create_all` gardent les mêmes garanties.
- La création exige `categorie`. La modification permet d'omettre ce champ ; si le champ est fourni, une valeur valide est exigée et `null` est refusé. Les règles d'authentification et de propriété restent celles des endpoints actuels.
- Le filtre est le paramètre optionnel `?categorie=` de `GET /items`. Une valeur invalide est refusée par la validation FastAPI/Pydantic (422) ; sans paramètre, la liste et ses autres critères habituels restent inchangés.
- Chaque étape est un commit autonome et conserve une application exécutable. Les tests automatisés sont tous côté API (service `backend`) ; le frontend est vérifié par la recette manuelle.

## 3. Étapes

### Étape 1 — Ajouter la catégorie en base

- **Objectif** : stocker une catégorie valide pour chaque objet, y compris les objets déjà présents, avec un retour arrière réversible.
- **Fichiers touchés** :
  - `backend/alembic/versions/<revision>_ajouter_categorie_items.py`
- **Changements** :
  - Ajouter `categorie` à `items`, non nullable, avec `server_default='autre'` pour initialiser les lignes existantes et fournir une valeur compatible à l'insertion.
  - Créer le CHECK nommé `ck_items_categorie_valide` qui n'accepte que `bricolage`, `sport`, `high-tech`, `cuisine`, `jardin` et `autre`.
  - Implémenter `downgrade()` en supprimant d'abord le CHECK, puis la colonne `categorie`.
- **Tests à écrire** : aucun critère fonctionnel n'est livré à cette étape ; l'aller-retour Alembic est la vérification de migration.
- **Critères d'acceptation couverts** : aucun directement.
- **Vérification** :

  ```bash
  docker compose up -d db
  docker compose run --rm --no-deps backend alembic upgrade head
  docker compose exec -T db sh -c 'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "\d+ items"'
  docker compose run --rm --no-deps backend alembic downgrade -1
  docker compose run --rm --no-deps backend alembic upgrade head
  ```

  La sortie de `\d+ items` doit montrer la colonne, son défaut et `ck_items_categorie_valide`. La migration doit réussir avec des lignes préexistantes, qui prennent `autre`.

### Étape 2 — Valider et exposer les catégories à la création et à la modification

- **Objectif** : prendre en charge les catégories dans le modèle, les schémas et les opérations API de création et de modification, sans changer les règles d'accès existantes.
- **Fichiers touchés** :
  - `backend/app/models/item.py`
  - `backend/app/schemas/item.py`
  - `backend/app/repositories/item.py`
  - `backend/app/services/item.py`
  - `backend/app/routers/items.py`
  - `backend/tests/test_items.py`
- **Changements** :
  - Ajouter `categorie` au modèle et déclarer le même CHECK nommé que dans la migration.
  - Définir un alias Pydantic `Categorie = Literal[...]`. Exiger ce type dans `ItemCreate`, le rendre facultatif dans `ItemUpdate`, et l'inclure dans les schémas de lecture.
  - Refuser explicitement `null` si `categorie` est fourni à la modification ; son omission ne change pas la catégorie.
  - Faire persister et retourner la catégorie. Conserver l'authentification à la création et la vérification de propriété à la modification.
  - Vérifier également la contrainte SQL en insérant directement une valeur hors liste ; le CHECK doit la refuser.
- **Tests à écrire** :
  - `test_ac_01_1_creation_avec_categorie_valide` : l'item créé et relu porte la catégorie envoyée.
  - `test_ac_01_2_creation_sans_categorie_refusee` : réponse 422 et aucun item créé.
  - `test_ac_01_3_creation_avec_categorie_invalide_refusee` : réponse 422 et aucun item créé.
  - `test_ac_01_4_creation_anonyme_refusee` : réponse 401 et aucun item créé.
  - `test_ac_02_1_proprietaire_modifie_categorie_sans_changer_identite` : la catégorie change et l'identifiant reste identique.
  - `test_ac_02_2_non_proprietaire_ne_peut_pas_modifier_categorie` : réponse 403 et catégorie inchangée.
  - `test_ac_02_3_categorie_null_a_la_modification_refusee` : réponse 422 et catégorie inchangée.
  - `test_ac_02_4_categorie_invalide_a_la_modification_refusee` : réponse 422 et catégorie inchangée.
  - `test_ac_02_5_modification_categorie_item_inexistant_refusee` : réponse 404 et aucun item modifié.
  - `test_ac_02_6_modification_categorie_anonyme_refusee` : réponse 401 et catégorie inchangée.
  - `test_base_refuse_categorie_hors_liste` : une insertion SQL directe hors des six valeurs échoue sur le CHECK.
- **Critères d'acceptation couverts** : AC-01.1 à AC-01.4 et AC-02.1 à AC-02.6.
- **Vérification** :

  ```bash
  docker compose run --rm backend pytest -q tests/test_items.py -k "test_ac_01 or test_ac_02 or test_base_refuse_categorie"
  ```

### Étape 3 — Filtrer la liste API par catégorie

- **Objectif** : rendre le filtre unique disponible sur `GET /items` et préserver le comportement de la liste sans filtre.
- **Fichiers touchés** :
  - `backend/app/repositories/item.py`
  - `backend/app/services/item.py`
  - `backend/app/routers/items.py`
  - `backend/tests/test_items.py`
- **Changements** :
  - Ajouter le paramètre optionnel `categorie` à `GET /items`, typé avec `Categorie`.
  - Appliquer le filtre dans la requête du repository avant les limites/pagination existantes ; ne pas altérer les autres filtres.
  - Sans catégorie, retourner les items comme avant. Une catégorie valide sans résultat retourne une liste vide ; une valeur hors liste est rejetée avec une erreur de validation compréhensible.
- **Tests à écrire** :
  - `test_ac_03_1_filtre_retourne_uniquement_la_categorie_demandee` : aucun item d'une autre catégorie n'est inclus.
  - `test_ac_03_5_liste_sans_filtre_conserve_tous_les_items` : la requête sans paramètre conserve le comportement habituel.
  - `test_ac_03_6_filtre_categorie_invalide_refuse` : valeur hors liste rejetée avec réponse 422.
- **Critères d'acceptation couverts** : AC-03.1, AC-03.5 et AC-03.6.
- **Vérification** :

  ```bash
  docker compose run --rm backend pytest -q tests/test_items.py -k "test_ac_03_1 or test_ac_03_5 or test_ac_03_6"
  ```

### Étape 4 — Comportements de liste et d'affichage côté API

- **Objectif** : prouver par des tests API les critères de filtre et d'affichage restants.
- **Fichiers touchés** :
  - `backend/tests/test_items.py`
- **Changements** : aucun code applicatif ; uniquement des tests sur ce que l'API renvoie.
- **Tests à écrire** :
  - `test_ac_03_2_nouveau_choix_remplace_le_filtre_precedent` : deux requêtes successives avec deux catégories différentes ne renvoient chacune que leur catégorie.
  - `test_ac_03_3_retrait_du_filtre_reaffiche_tous_les_items` : après une requête filtrée, une requête sans `categorie` renvoie tous les items.
  - `test_ac_03_4_categorie_sans_objet_renvoie_liste_vide` : une catégorie valide sans objet renvoie 200 et une liste vide.
  - `test_ac_04_1_categorie_presente_sur_liste_et_detail` : `GET /items` et `GET /items/{id}` contiennent la catégorie.
  - `test_ac_04_2_item_sans_categorie_choisie_vaut_autre` : un item inséré en base sans catégorie prend `autre` (défaut serveur, comme les objets existants à la migration).
- **Critères d'acceptation couverts** : AC-03.2 à AC-03.4, AC-04.1 et AC-04.2.
- **Vérification** :

  ```bash
  docker compose run --rm backend pytest -q tests/test_items.py -k "test_ac_03 or test_ac_04"
  ```

### Étape 5 — Frontend : choisir, filtrer et afficher la catégorie

- **Objectif** : rendre les quatre stories utilisables dans le navigateur.
- **Fichiers touchés** :
  - `frontend/app/api_client.py`
  - `frontend/app/routers/items.py`
  - `frontend/app/templates/items/form.html`
  - `frontend/app/templates/items/list.html`
  - `frontend/app/templates/items/detail.html`
- **Changements** :
  - Menu déroulant des six catégories dans le formulaire de création ; erreurs de validation affichées sans perdre la saisie.
  - Un seul filtre sur la liste (menu + lien « Toutes les catégories ») qui transmet `categorie` au client API et garde la sélection active.
  - État vide « Aucun objet dans cette catégorie » avec un lien pour retirer le filtre.
  - Catégorie affichée sur la liste et sur le détail.
- **Tests à écrire** : aucun test automatisé (règles testées côté API) ; recette manuelle de la section 6.
- **Critères d'acceptation couverts** : affichage de AC-01.1, AC-03.1 à AC-03.4 et AC-04.1, vérifié par la recette.
- **Vérification** : recette manuelle, puis `docker compose run --rm backend pytest` (suite complète au vert).

## 4. Traçabilité critères → tests

| Critère | Test | Étape |
|---|---|---:|
| AC-01.1 | `test_ac_01_1_creation_avec_categorie_valide` | 2 |
| AC-01.2 | `test_ac_01_2_creation_sans_categorie_refusee` | 2 |
| AC-01.3 | `test_ac_01_3_creation_avec_categorie_invalide_refusee` | 2 |
| AC-01.4 | `test_ac_01_4_creation_anonyme_refusee` | 2 |
| AC-02.1 | `test_ac_02_1_proprietaire_modifie_categorie_sans_changer_identite` | 2 |
| AC-02.2 | `test_ac_02_2_non_proprietaire_ne_peut_pas_modifier_categorie` | 2 |
| AC-02.3 | `test_ac_02_3_categorie_null_a_la_modification_refusee` | 2 |
| AC-02.4 | `test_ac_02_4_categorie_invalide_a_la_modification_refusee` | 2 |
| AC-02.5 | `test_ac_02_5_modification_categorie_item_inexistant_refusee` | 2 |
| AC-02.6 | `test_ac_02_6_modification_categorie_anonyme_refusee` | 2 |
| AC-03.1 | `test_ac_03_1_filtre_retourne_uniquement_la_categorie_demandee` | 3 |
| AC-03.2 | `test_ac_03_2_nouveau_choix_remplace_le_filtre_precedent` | 4 |
| AC-03.3 | `test_ac_03_3_retrait_du_filtre_reaffiche_tous_les_items` | 4 |
| AC-03.4 | `test_ac_03_4_categorie_sans_objet_renvoie_liste_vide` | 4 |
| AC-03.5 | `test_ac_03_5_liste_sans_filtre_conserve_tous_les_items` | 3 |
| AC-03.6 | `test_ac_03_6_filtre_categorie_invalide_refuse` | 3 |
| AC-04.1 | `test_ac_04_1_categorie_presente_sur_liste_et_detail` | 4 |
| AC-04.2 | `test_ac_04_2_item_sans_categorie_choisie_vaut_autre` | 4 |

## 5. Migration et retour arrière

- La migration est réversible : `downgrade()` supprime `ck_items_categorie_valide`, puis la colonne `categorie`. L'étape 1 exécute un aller-retour `upgrade` / `downgrade` / `upgrade`.
- Lors de l'upgrade, tous les items déjà présents reçoivent `autre`. Le défaut serveur est conservé pour les insertions SQL qui omettent la colonne ; l'API, elle, exige une catégorie à la création.
- Un downgrade après livraison supprime la catégorie et donc les classements enregistrés. Cette perte est inhérente au retrait de la colonne ; toute donnée à conserver doit être exportée avant ce retour arrière.

## 6. Recette manuelle

1. Démarrer l'application et créer un item connecté pour chacune des catégories ; vérifier que la publication sans catégorie et avec une valeur invalide est refusée.
2. Vérifier qu'un item créé avant la migration est affiché sous `autre`.
3. Modifier la catégorie d'un item comme son propriétaire ; vérifier qu'un utilisateur anonyme ou un autre utilisateur ne peut pas la modifier.
4. Sur la liste publique, choisir une catégorie, en choisir une autre, puis retirer le filtre ; vérifier à chaque fois le contenu affiché et l'état vide si aucun résultat ne correspond.
5. Vérifier la catégorie sur la liste et le détail, puis envoyer une valeur de filtre invalide et vérifier le message de refus.

## 7. Corrections apportées à la relecture du plan

1. **Tests frontend** : l'étape 4 prévoyait des tests `unittest` du rendu frontend (nouvelle infrastructure de test). Comme pour la feature avis, les critères AC-03.2 à AC-04.2 sont prouvés par des tests API, et l'affichage par la recette.
2. **Découpage** : l'ancienne étape 4 mélangeait tests et frontend ; elle devient une étape 4 (tests API) et une étape 5 (frontend), chacune vérifiable seule.
3. **Test redondant retiré** : `test_filtre_categorie_sans_resultat_retourne_liste_vide` faisait doublon avec AC-03.4.