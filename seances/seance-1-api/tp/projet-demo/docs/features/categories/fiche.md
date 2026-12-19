# Fiche feature — Catégories d’objets

**Statut** : validée  
**Auteurs** : Vishnujan Thayananthan  
**Date** : 2026-12-19

## 1. Le problème

Les emprunteurs doivent parcourir une liste d’objets de plus en plus longue pour trouver le type de matériel dont ils ont besoin. Ils mettent du temps à distinguer les annonces correspondant au bricolage, au sport, au high-tech ou aux autres usages.

## 2. L’hypothèse et la métrique

> Si les objets sont rangés dans une catégorie unique choisie dans une liste commune, alors les emprunteurs identifient plus rapidement les matériels correspondant à leur besoin.

- **Métrique principale** : temps médian entre l’arrivée sur la liste des objets et la première ouverture d’une annonce pertinente. Cette métrique sera mesurée avant puis après la mise à disposition du filtre.
- **Métrique complémentaire** : taux de consultation d’une liste filtrée ayant conduit à l’ouverture d’une annonce.

## 3. Les utilisateurs concernés

- **Emprunteur** : trouver rapidement les objets correspondant à un type de matériel précis et consulter leur catégorie.
- **Prêteur** : attribuer une catégorie claire à ses objets afin qu’ils soient trouvés par les personnes concernées.
- **Utilisateur anonyme** : consulter les catégories et filtrer la liste sans obligation de création de compte.

## 4. User stories et critères d’acceptation

### US-01 — Assigner une catégorie lors de la publication

En tant que prêteur connecté, je veux choisir une catégorie valide lors de la création d’un objet afin qu’il soit identifiable par les emprunteurs.

```text
AC-01.1  Given que je suis connecté et que je saisis les données d’un nouvel objet
         When  je sélectionne une catégorie de la liste puis je publie l’objet
         Then  l’objet est publié avec cette catégorie

AC-01.2  Given que je suis connecté
         When  je tente de publier un objet sans sélectionner de catégorie
         Then  la publication est refusée et aucun objet n’est créé

AC-01.3  Given que je suis connecté
         When  je tente de publier un objet avec une catégorie qui ne fait pas partie de la liste
         Then  la publication est refusée et aucun objet n’est créé

AC-01.4  Given que je ne suis pas connecté
         When  je tente de publier un objet avec une catégorie valide
         Then  la publication est refusée et aucun objet n’est créé
```

### US-02 — Modifier la catégorie d’un objet

En tant que propriétaire d’un objet, je veux modifier sa catégorie afin de corriger son classement.

```text
AC-02.1  Given que je suis connecté et propriétaire d’un objet
         When  je sélectionne une catégorie valide puis j’enregistre la modification
         Then  l’objet conserve son identité et affiche la nouvelle catégorie

AC-02.2  Given que je suis connecté mais ne suis pas propriétaire de l’objet
         When  je tente de modifier sa catégorie
         Then  la modification est refusée et la catégorie reste inchangée

AC-02.3  Given que je suis propriétaire d’un objet
         When  je tente de retirer sa catégorie
         Then  la modification est refusée et la catégorie reste inchangée

AC-02.4  Given que je suis propriétaire d’un objet
         When  je tente de lui attribuer une catégorie invalide
         Then  la modification est refusée et la catégorie reste inchangée

AC-02.5  Given que je tente de modifier un objet inexistant
         When  je soumets une nouvelle catégorie
         Then  la modification est refusée et aucun objet n’est modifié

AC-02.6  Given que je ne suis pas connecté
         When  je tente de modifier la catégorie d’un objet
         Then  la modification est refusée et la catégorie reste inchangée
```

### US-03 — Filtrer la liste des objets par catégorie

En tant qu’emprunteur, je veux filtrer la liste avec une catégorie afin de réduire les objets à examiner.

```text
AC-03.1  Given que des objets appartiennent à plusieurs catégories
         When  je sélectionne une catégorie dans la liste des filtres
         Then  seuls les objets appartenant à cette catégorie sont affichés

AC-03.2  Given que je suis en train de filtrer la liste
         When  je sélectionne une autre catégorie
         Then  le filtre précédent est remplacé et la liste correspond uniquement à la nouvelle catégorie

AC-03.3  Given que je suis en train de filtrer la liste
         When  je retire le filtre actif
         Then  tous les objets disponibles selon les autres critères habituels sont affichés

AC-03.4  Given qu’aucun objet n’appartient à la catégorie sélectionnée
         When  j’applique ce filtre
         Then  la liste indique qu’aucun objet ne correspond et permet de retirer le filtre

AC-03.5  Given que je consulte la liste sans filtre
         When  je consulte la page
         Then  tous les objets restants sont affichés comme avant l’ajout des catégories

AC-03.6  Given une catégorie qui ne fait pas partie de la liste
         When  je tente de filtrer la liste avec cette catégorie
         Then  le filtre est refusé avec un message compréhensible
```

### US-04 — Afficher la catégorie d’un objet

En tant qu’emprunteur, je veux voir la catégorie d’un objet afin d’en comprendre rapidement le type.

```text
AC-04.1  Given qu’un objet possède une catégorie valide
         When  je consulte la liste ou son annonce
         Then  le nom de sa catégorie est affiché

AC-04.2  Given qu’un objet existant n’a pas encore été classé
         When  je consulte sa fiche après la migration
         Then  il est affiché dans la catégorie « Autre »

```

## 5. Hors périmètre

- Sous-catégories et hiérarchie de catégories.
- Attribution de plusieurs catégories à un objet.
- Création de catégories personnalisées par les utilisateurs.
- Sélection ou combinaison de plusieurs filtres simultanément.
- Recherche d’objets par mot-clé.
- Icônes ou illustrations propres à chaque catégorie.
- Création, renommage ou suppression de catégories par un administrateur dans cette version.
- Traduction ou personnalisation de la liste de catégories.
- Classement automatique des objets existants par reconnaissance du titre ou de la description.

## 6. Évaluation technique

### 6.1. Impacts par couche

| Couche | Impact |
|---|---|
| Base de données (tables, contraintes, migration) | Ajouter une catégorie à la ressource objet sous forme de valeur contrôlée. Prévoir une migration qui ajoute la catégorie aux objets existants avec une valeur par défaut correspondant à « Autre », ainsi qu’une contrainte d’intégrité empêchant une catégorie hors liste. |
| Modèle métier (règles, où elles sont vérifiées) | Exiger une catégorie valide à la création et lors des modifications. Garantir qu’un objet possède toujours une seule catégorie. La vérification métier doit rester défendue côté serveur, même si le formulaire propose une liste prédéfinie. |
| API (routes, codes de statut) | Étendre les données de création, modification et lecture d’un objet avec sa catégorie. Étendre la liste des objets pour accepter un filtre portant sur une seule catégorie. Refuser les données de catégorie absentes ou invalides et conserver les refus d’accès existants. |
| Autorisation (qui a le droit de quoi) | Seul le propriétaire connecté peut modifier la catégorie d’un objet. La lecture de la catégorie et le filtrage restent publics. |
| Frontend (écrans, formulaires) | Ajouter une sélection obligatoire de catégorie au formulaire de création, afficher la catégorie dans la liste et sur l’annonce, ajouter un filtre unique sur la liste et afficher un état vide. Prévoir l’affichage du contrôle de modification pour le propriétaire selon les mécanismes existants. |
| Prérequis absents de l’existant | Aucun champ de catégorie n’existe sur `Item`. Les schémas Pydantic actuels ne déclarent ni catégorie obligatoire ni filtre de catégorie. Les écrans Jinja n’affichent pas de catégorie et ne disposent pas encore de liste de filtres. Une migration Alembic est nécessaire pour les objets existants. |

### 6.2. Risques

- **Sécurité** : la catégorie doit être validée côté serveur; le client ne peut pas être considéré comme garant de la valeur.
- **Données existantes** : tous les objets existants doivent recevoir une valeur compatible avant ou pendant la migration; « Autre » évite qu’ils soient absents des listes ou non publiables.
- **Performance** : le filtre nécessite une recherche sur la catégorie; un index pourra devenir nécessaire si le volume d’objets augmente. La pagination doit continuer à appliquer le filtre avant le calcul des objets retournés.
- **Qualité des données** : une taxonomie mal choisie peut conduire à une forte proportion d’objets « Autre ». Il faut prévoir des listes de catégories stables pour éviter les migrations fréquentes.

### 6.3. Taille estimée

**M** — la fonctionnalité couvre un champ métier, une migration de données existantes, une validation, un filtre unique et plusieurs adaptations d’écrans. Elle reste limitée à une catégorie unique sans sous-taxonomie ni administration des catégories.

## 7. Options et compromis

| Question | Option A | Option B | Décision et raison |
|---|---|---|---|
| Nombre de catégories par objet | Une seule catégorie | Plusieurs catégories | **A** : un seul champ, un seul filtre, moins de tests. Plusieurs catégories → V2. |
| Source de la taxonomie | Liste technique prédéfinie | Catégories administrables ou créées par les utilisateurs | **A** : il n'existe pas de rôle administrateur ; une liste fixe suffit pour tester l'hypothèse. |
| Comportement du filtre avec plusieurs sélections | Une catégorie active à la fois | Filtres cumulatifs en union ou intersection | **A** : un seul paramètre dans l'URL et un seul menu ; les filtres cumulés → V2. |
| Traitement des objets existants | Valeur par défaut « Autre » | Classification automatique probable puis correction manuelle | **A** : simple, sans risque d'erreur de classement ; le propriétaire peut corriger ensuite. |
| Stockage de la catégorie | Valeur dans l'objet | Ressource catégorie liée à l'objet | **A** : une colonne avec un CHECK sur la liste ; une table séparée n'apporte rien tant que la liste est fixe. |
| Modification de catégorie | Par le propriétaire seulement | Accessible aux administrateurs ou à tout utilisateur connecté | **A** : même règle que la modification d'un objet (403 sinon), déjà en place. |

## 8. MVP et itérations suivantes

- **MVP** : US-01 catégorisation obligatoire à la publication; US-02 modification par le propriétaire; US-03 filtre unique public sur la liste; US-04 affichage de la catégorie sur la liste et l’annonce, avec « Autre » pour les objets existants non classés.
- **V2** : ajouter des sous-catégories; permettre plusieurs catégories par objet; ajouter plusieurs filtres simultanés; améliorer la taxonomie à partir de l’usage.
- **Plus tard / backlog** : permettre la recherche textuelle; ajouter des icônes ou illustrations; offrir une administration des catégories; proposer une classification assistée des objets existants.

## 9. Questions ouvertes

- Liste des catégories (décidé pour le MVP) : `bricolage`, `sport`, `high-tech`, `cuisine`, `jardin`, `autre`.
- « Autre » est visible à la création : il sert quand aucune catégorie ne convient.
- Les objets existants passent en « autre » par la migration ; leur propriétaire peut les reclasser (US-02).
- Mesure de base et seuil d'objets « autre » : à définir avant la mesure (hors module).