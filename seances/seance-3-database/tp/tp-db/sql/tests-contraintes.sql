-- =====================================================================
-- FICHIER : sql/tests-contraintes.sql, code écrit Par gemini
-- OBJECTIF : Prouver que les contraintes du schéma v2 bloquent les erreurs
-- =====================================================================

-- 1. Échec : Une note à 6 (Hors limite)
-- Doit échouer avec l'erreur : viol de la contrainte check "note_valide"
INSERT INTO avis (reservation_id, note, commentaire)
VALUES (1, 6, 'Exceptionnel mais illégal !');


-- 2. Échec : Deux avis sur la même réservation (Doublon)
-- On crée d'abord un premier avis valide (qui va réussir)
INSERT INTO avis (reservation_id, note, commentaire)
VALUES (1, 5, 'Premier avis valide.');

-- On tente d'en rajouter un deuxième sur la même réservation
-- Doit échouer avec l'erreur : viol de la contrainte unique "un_seul_avis_par_resa"
INSERT INTO avis (reservation_id, note, commentaire)
VALUES (1, 4, 'Tentative de triche avec un deuxième avis.');


-- 3. Échec : Deux tags avec le même libellé (Doublon)
-- On crée un premier tag valide
INSERT INTO tags (libelle)
VALUES ('bivouac');

-- On tente de recréer le même tag
-- Doit échouer avec l'erreur : viol de la contrainte unique "tag_libelle_unique"
INSERT INTO tags (libelle)
VALUES ('bivouac');


-- 4. Échec : Un avis sur une réservation inexistante (Clé étrangère)
-- Doit échouer avec l'erreur : viol de la contrainte de clé étrangère "fk_avis_reservation"
INSERT INTO avis (reservation_id, note, commentaire)
VALUES (999999, 4, 'Avis sur une réservation fantôme');