-- résultats à la fin :

-- 1. Les items disponibles à moins de 10 €/jour, triés par tarif croissant.
SELECT  * FROM ITEMS
WHERE disponible = TRUE AND tarif_jour < 10
ORDER BY tarif_jour ASC;


-- 2. Les items dont le titre contient « velo », insensible à la casse. Regardez le résultat de près.
SELECT * FROM items
WHERE titre ILIKE '%v_lo%';


-- Chaque item avec le nom de son propriétaire (jointure)
SELECT
    i.id,
    i.titre,
    i.tarif_jour,
    u.display_name AS proprietaire
FROM items AS i
JOIN users AS u ON u.id = i.owner_id
WHERE i.disponible = TRUE;


-- 4. Le nombre de réservations par item, y compris les items jamais réservés (le piège du cours).
SELECT i.titre, COUNT(r.id) AS nb_reservations
FROM items AS i
LEFT JOIN reservations AS r ON r.item_id = i.id
GROUP BY i.id, i.titre
ORDER BY nb_reservations DESC;

-- 5- Pour chaque utilisateur : son nom, son nombre d'items publiés, le tarif moyen de ses items. Uniquement ceux qui ont publié au moins un item.
SELECT
    COUNT(i.id),
    AVG(i.tarif_jour),
    u.display_name AS proprietaire
FROM items AS i
JOIN users AS u ON u.id = i.owner_id
GROUP BY u.id, u.display_name;

--6- Les réservations actives dont la date de début est postérieure au 1er septembre 2026, avec le titre du matériel et le nom de l'emprunteur.

SELECT
    i.titre AS materiel,
    u.display_name AS emprunteur
FROM reservations AS r
JOIN items AS i ON r.item_id = i.id
JOIN users AS u ON r.borrower_id = u.id
WHERE r.statut = 'active'
  AND r.date_debut > '2026-09-01';

-- 7. Les 2 items les plus chers en sautant le premier (pagination)
SELECT *
FROM items
ORDER BY tarif_jour DESC
LIMIT 2
OFFSET 1;

-- 8. Le chiffre d'affaires potentiel de chaque réservation active : tarif journalier × nombre de jours. (Indice : la différence de deux DATE donne un entier en PostgreSQL.)

SELECT
    r.id AS reservation_numero,
    i.titre AS materiel,
    (r.date_fin - r.date_debut) * i.tarif_jour AS chiffre_affaires
FROM reservations AS r
JOIN items AS i ON r.item_id = i.id
WHERE r.statut = 'active';



/*
     id | owner_id |     titre     |       description       | tarif_jour | disponible |          created_at
    ----+----------+---------------+-------------------------+------------+------------+-------------------------------
      2 |        1 | Perceuse      | Avec jeu de mèches      |       5.00 | t          | 2026-11-03 19:16:37.326205+00
      1 |        1 | Vélo de ville | Cadre alu, panier avant |       8.50 | t          | 2026-11-03 19:16:37.326205+00
    (2 rows)

     id | owner_id |     titre     |       description       | tarif_jour | disponible |          created_at
    ----+----------+---------------+-------------------------+------------+------------+-------------------------------
      1 |        1 | Vélo de ville | Cadre alu, panier avant |       8.50 | t          | 2026-11-03 19:16:37.326205+00
    (1 row)

     id |     titre      | tarif_jour | proprietaire
    ----+----------------+------------+--------------
      1 | Vélo de ville  |       8.50 | Alice
      2 | Perceuse       |       5.00 | Alice
      3 | Tente 2 places |      12.00 | Bob
      4 | Appareil photo |      12.00 | Bob
    (4 rows)

         titre      | nb_reservations
    ----------------+-----------------
     Tente 2 places |               1
     Appareil photo |               1
     Vélo de ville  |               1
     Perceuse       |               0
    (4 rows)

     count |         avg         | proprietaire
    -------+---------------------+--------------
         2 |  6.7500000000000000 | Alice
         2 | 12.0000000000000000 | Bob
    (2 rows)

        materiel    | emprunteur
    ----------------+------------
     Tente 2 places | Alice
     Appareil photo | Chloé
    (2 rows)

     id | owner_id |     titre      |       description       | tarif_jour | disponible |          created_at
    ----+----------+----------------+-------------------------+------------+------------+-------------------------------
      4 |        2 | Appareil photo | Reflex + objectif 50mm  |      12.00 | t          | 2026-11-03 19:16:37.326205+00
      1 |        1 | Vélo de ville  | Cadre alu, panier avant |       8.50 | t          | 2026-11-03 19:16:37.326205+00
    (2 rows)

     reservation_numero |    materiel    | chiffre_affaires
    --------------------+----------------+------------------
                      2 | Tente 2 places |            24.00
                      3 | Appareil photo |            60.00
    (2 rows)

*/
