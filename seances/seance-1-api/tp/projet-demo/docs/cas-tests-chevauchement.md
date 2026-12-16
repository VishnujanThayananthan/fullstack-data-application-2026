# Cas de tests : chevauchement de réservations

## La règle
Deux créneaux se chevauchent si :
    existante.date_debut < demandee.date_fin  ET  existante.date_fin > demandee.date_debut
Il n'y a pas de conflit si l'existante finit avant le début demandé, ou commence après
la fin demandée. La règle de conflit est l'inverse. Seules les réservations `active`
comptent.

## Décision : réservations jointives
Deux réservations jointives (l'une finit le jour où l'autre commence) ne sont pas en
conflit : l'objet peut être rendu et reprêté le même jour. D'où les inégalités strictes.

## Les cas
Réservation existante : du 2026-09-10 au 2026-09-15 (active), item 1.

| # | Cas | Créneau demandé | Attendu | Obtenu |
|---|---|---|---|---|
| 1 | Avant | 01/09 → 05/09 | 201 | 201 |
| 2 | Après | 20/09 → 25/09 | 201 | 201 |
| 3 | Partiel au début | 08/09 → 12/09 | 409 | 409  |
| 4 | Partiel à la fin | 13/09 → 18/09 | 409 | 409 |
| 5 | Englobant | 05/09 → 20/09 | 409 | 409 |
| 6 | Jointif | 15/09 → 18/09 | 201 | 201  |

## Autres cas
| Cas | Attendu | Obtenu |
|---|---|---|
| Item inexistant | 404 | 404  |
| Fin avant début | 422 | 422 |