INSERT INTO users (id, email, password_hash, display_name) VALUES
    (1, 'alice@esiee.fr', '$pbkdf2-sha256$...', 'Alice'),
    (2, 'bob@esiee.fr', '$pbddf2-sha256$...', 'Bob'),
    (3, 'chloe@esiee.fr', '$psdf2-sha256$...', 'Chloé');

INSERT INTO items (id, owner_id, titre, description, tarif_jour) VALUES
    (1, 1, 'Vélo de ville', 'Cadre alu, panier avant', 8.50),
    (2, 1, 'Perceuse', 'Avec jeu de mèches', 5.00),
    (3, 2, 'Tente 2 places', NULL, 12.00),
    (4, 2, 'Appareil photo', 'Reflex + objectif 50mm', 12.00);


INSERT INTO reservations (id, item_id, borrower_id, date_debut, date_fin, statut) VALUES
    (1, 1, 2, '2026-09-01', '2026-09-05', 'terminee'),
    (2, 3, 1, '2026-09-10', '2026-09-12', 'active'),
    (3, 4, 3, '2026-09-15', '2026-09-20', 'active');