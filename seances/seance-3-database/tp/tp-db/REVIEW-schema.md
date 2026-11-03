# Review du schéma


1. Réponse à l'étape 2

Si on supprime un compte utilisateur, je déciderais de ne pas effacer l'historique des prêts. En effet supprimer en c
cascade pourrait nous enlever des informations, par exemple dans l'historique des autres
utilisateurs. On pourrait faire " on delete set null".

2. Grille de relecture
| Point de contrôle | OK / KO | Ce que j'ai corrigé |
| :--- | :---: | :--- |
| Chaque table a une clé primaire | **OK** | |
| Les clés étrangères sont déclarées avec REFERENCES | **OK** | |
| Les ON DELETE sont explicites et cohérents avec le métier | **OK** | |
| La règle « un seul avis par réservation » est garantie par une contrainte UNIQUE | **OK** | Contrainte `un_seul_avis_par_resa` ajoutée sur `reservation_id`. |
| La note est bornée par un CHECK (note BETWEEN 1 AND 5) | **OK** | Contrainte `note_valide` ajoutée. |
| La table de liaison item/tag a une clé primaire composite | **OK** | `PRIMARY KEY (item_id, tag_id)` sur `item_tags`. |
| Le libellé de tag est UNIQUE | **OK** | Contrainte `tag_libelle_unique` ajoutée. |
| Les contraintes sont nommées | **OK** | Toutes les contraintes portent un nom explicite (ex: `fk_avis_reservation`). |
| Des index existent sur les clés étrangères | **OK** | Création des index sur `item_id` et `tag_id` dans la table de liaison. |
| Le non-chevauchement est réellement garanti (contrainte) ou explicitement laissé à l'applicatif | **OK** | Garanti en base via une contrainte `EXCLUDE` (voir détails ci-dessous). |
| Aucun type flottant pour un montant, aucun TIMESTAMP sans fuseau | **OK** | Utilisation de `DECIMAL(10,2)` et `TIMESTAMPTZ`. |



Je ne choisis pas de laisser le non-chevauchement à l'applicatif. Elle est garantie par une contrainte d'exclusion
(`EXCLUDE USING gist`) sur la table `reservations'.


On ne peut pas faire de règle sur le statut de réservation pour les avis car les informations sur la réservation et avis d
sont dans deux tables différents. On ne peut pas faire un simple CHECK, il faudrait l'applicatif gérer.
