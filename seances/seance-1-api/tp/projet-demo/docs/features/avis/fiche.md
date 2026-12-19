# Fiche feature — Avis et réputation

**Statut** : validée  
**Auteurs** : Vishnujan Thayananthan  
**Date** : 2026-12-17

## 1. Le problème

Lors d'une enquête auprès des utilisateurs de GearShare, six utilisateurs sur dix disent hésiter
à emprunter du matériel à quelqu'un qu'ils ne connaissent pas. Ce sont les emprunteurs qui
hésitent à faire confiance à un prêteur inconnu; ils n'ont pas de signal issu des échanges
précédents pour éclairer leur décision.

## 2. L'hypothèse et la métrique

> Si les emprunteurs peuvent consulter la note moyenne et le nombre d'avis sur une annonce,
> alors ils réserveront plus souvent après avoir consulté cette annonce.

- **Métrique principale** : taux de réservation des annonces consultées, mesuré avant et après
  l'affichage de la note moyenne et du nombre d'avis.

## 3. Les utilisateurs concernés

- **Prêteur** : clôturer une réservation active une fois le prêt terminé.
- **Emprunteur** : laisser un avis sur un prêt terminé et consulter la réputation associée à
  l'annonce d'un matériel.

## 4. User stories et critères d'acceptation

### US-01 — Clôturer un prêt

En tant que prêteur, je veux clôturer un prêt afin de le marquer comme terminé.

```text
AC-01.1  Given que je suis connecté et propriétaire du matériel d'une réservation active
         When  je clôture le prêt
         Then  la réservation est marquée comme terminée

AC-01.2  Given que je ne suis pas connecté
         When  je tente de clôturer un prêt
         Then  la clôture est refusée et la réservation reste inchangée

AC-01.3  Given que je suis connecté mais ne suis pas propriétaire du matériel
         When  je tente de clôturer le prêt
         Then  la clôture est refusée et la réservation reste inchangée

AC-01.4  Given une réservation qui n'est pas active
         When  son propriétaire tente de la clôturer
         Then  la clôture est refusée et son statut ne change pas

AC-01.5  Given une réservation inexistante
         When  je tente de la clôturer
         Then  la clôture est refusée et aucune modification n'est effectuée
```

### US-02 — Laisser un avis sur un prêt terminé

En tant qu'emprunteur, je veux laisser une note et un commentaire facultatif sur un prêt terminé
afin de partager mon expérience.

```text
AC-02.1  Given que je suis connecté et emprunteur d'un prêt terminé sans avis
         When  je soumets une note entière de 1 à 5 avec un commentaire facultatif
         Then  mon avis est enregistré et pris en compte immédiatement sur l'annonce du matériel

AC-02.2  Given que je ne suis pas connecté
         When  je tente de laisser un avis
         Then  l'avis est refusé et aucun avis n'est créé

AC-02.3  Given que je suis connecté mais ne suis pas l'emprunteur de cette réservation
         When  je tente de laisser un avis
         Then  l'avis est refusé et aucun avis n'est créé

AC-02.4  Given un prêt qui n'est pas terminé
         When  son emprunteur tente de laisser un avis
         Then  l'avis est refusé et aucun avis n'est créé

AC-02.5  Given que j'ai déjà laissé un avis pour cette réservation
         When  je tente d'en laisser un autre
         Then  le nouvel avis est refusé et le premier reste inchangé

AC-02.6  Given une note qui n'est pas un entier compris entre 1 et 5
         When  je tente de la soumettre
         Then  l'avis est refusé et aucun avis n'est créé

AC-02.7  Given une réservation inexistante
         When  je tente d'y laisser un avis
         Then  l'avis est refusé et aucun avis n'est créé
```

### US-03 — Consulter la réputation sur une annonce

En tant qu'emprunteur, je veux voir la note moyenne et le nombre d'avis sur l'annonce d'un
matériel afin d'évaluer la réputation du prêteur avant de réserver.

```text
AC-03.1  Given qu'un matériel a reçu des avis
         When  un emprunteur consulte son annonce
         Then  la note moyenne et le nombre d'avis sont affichés

AC-03.2  Given qu'un matériel n'a encore reçu aucun avis
         When  un emprunteur consulte son annonce
         Then  l'absence d'avis est indiquée et aucune moyenne fictive n'est affichée

AC-03.3  Given un avis qui vient d'être créé pour un matériel
         When  un emprunteur consulte son annonce
         Then  cet avis est déjà pris en compte dans la note moyenne et le nombre affichés
```

## 5. Hors périmètre

- Modifier ou supprimer un avis.
- Noter l'emprunteur par le prêteur.
- Modérer ou signaler un avis.
- Répondre aux avis.
- Ajouter des photos aux avis.
- Créer un profil public.
- Trier les avis par note.

## 6. Évaluation technique

### 6.1. Impacts par couche

| Couche | Impact |
|---|---|
| Base de données (tables, contraintes, migration) | Ajouter une ressource d'avis liée à une réservation et à l'emprunteur, avec note entière de 1 à 5 et commentaire facultatif. Ajouter une contrainte d'unicité sur la réservation pour garantir un seul avis par prêt. La moyenne peut être calculée à la lecture ou stockée sur l'annonce, selon la décision retenue. |
| Modèle métier (règles, où elles sont vérifiées) | Autoriser la clôture uniquement au propriétaire du matériel et uniquement si la réservation est active. Autoriser la création d'un avis uniquement à l'emprunteur d'une réservation terminée, une seule fois, sans modification ultérieure. Inclure immédiatement chaque avis dans l'agrégat affiché sur l'annonce. |
| API (routes, codes de statut) | Ajouter la clôture authentifiée d'une réservation, la création authentifiée d'un avis et la lecture de la note moyenne et du nombre d'avis pour une annonce. Refuser les cas d'accès interdit, de réservation absente ou d'état invalide. |
| Autorisation (qui a le droit de quoi) | Seul le propriétaire du matériel peut clôturer une réservation active. Seul l'emprunteur connecté peut laisser un avis sur une réservation terminée. Les avis ne sont pas modifiables. |
| Frontend (écrans, formulaires) | Ajouter l'action de clôture pour le prêteur, le formulaire de note et de commentaire pour l'emprunteur après la clôture, et l'affichage de la moyenne et du nombre d'avis sur l'annonce. |
| Prérequis absents de l'existant | Le statut `terminee` existe dans le modèle de réservation, mais aucun service ni écran ne clôture un prêt. La fiche du matériel n'affiche pas encore la note moyenne ni le nombre d'avis. Le projet utilise déjà l'authentification nécessaire pour distinguer l'emprunteur et le propriétaire du matériel. |

### 6.2. Risques

- **Sécurité** : vérifier côté serveur l'identité du propriétaire ou de l'emprunteur, ainsi que l'état de la réservation; ne jamais se fier aux informations fournies par le client.
- **Données existantes** : définir la conservation d'un avis si une réservation ou un matériel est supprimé. Les réservations déjà marquées comme terminées pourraient rendre des avis immédiatement admissibles.
- **Performance** : le calcul à la lecture peut devenir coûteux si une annonce a beaucoup d'avis; le stockage de l'agrégat introduit en contrepartie un risque de désynchronisation.

### 6.3. Taille estimée

**M** — le périmètre est limité à trois stories, mais couvre la clôture d'une réservation, la
création sécurisée d'avis, l'agrégation des notes et leur affichage sur les annonces.

## 7. Options et compromis

Une ligne par choix structurant. La colonne « Décision » est remplie par vous, pas par l'agent.

| Question | Option A | Option B | Décision et raison |
|---|---|---|---|
| Comment un prêt devient-il terminé ? | Clôture par le prêteur | Automatiquement à `date_fin` | **A** : C'est simple à coder et à tester. |
| Comment calculer la moyenne ? | Calculée à la lecture | Stockée sur l'annonce | **A** : Il y a peu d'avis, donc on n'a pas besoin de la stocker. |
| Un avis est-il modifiable ? | Non | Oui | **Non** : ce serait compliqué à implémenter on garde pour plus tard. Reporté en V2. |
| Qui peut noter qui ? | L'emprunteur seul | Dans les deux sens | **L'emprunteur seul** : Noter dans les deux sens doble le travail. Reporté en V2. |

## 8. MVP et itérations suivantes

- **MVP** : US-01 clôturer un prêt actif par son propriétaire; US-02 permettre à l'emprunteur
  connecté de déposer un avis unique et non modifiable sur un prêt terminé; US-03 afficher
  immédiatement la note moyenne et le nombre d'avis sur l'annonce.
- **V2** : notation de l'emprunteur par le prêteur ; modification d'un avis pendant 48 h ; tri des annonces par note.
- **Plus tard / backlog** : les éléments listés dans « Hors périmètre » pourront être réévalués
  séparément.

## 9. Questions ouvertes

- Commentaire : 500 caractères au maximum (décidé pour le MVP).
- Suppression : si une réservation est supprimée, son avis est supprimé avec elle (ON DELETE CASCADE).
- Objectif chiffré du taux de réservation : à fixer avant la mesure (hors module).