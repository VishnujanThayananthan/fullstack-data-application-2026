CREATE EXTENSION IF NOT EXISTS btree_gist;

ALTER TABLE reservations
ADD CONSTRAINT sans_chevauchement_actif
EXCLUDE USING gist (
    item_id WITH =,
    daterange(date_debut, date_fin, '[]') WITH &&
)
WHERE (statut = 'active');

CREATE TABLE tags (
    id BIGSERIAL PRIMARY KEY,
    libelle VARCHAR(50) NOT NULL,
    CONSTRAINT tag_libelle_unique UNIQUE (libelle),
    CONSTRAINT tag_libelle_minuscule CHECK (libelle = lower(libelle))
);


CREATE TABLE item_tags (
    item_id BIGINT NOT NULL,
    tag_id BIGINT NOT NULL,
    CONSTRAINT pk_item_tags PRIMARY KEY (item_id, tag_id),
    CONSTRAINT fk_item_tags_item FOREIGN KEY (item_id) REFERENCES items(id) ON DELETE CASCADE,
    CONSTRAINT fk_item_tags_tag FOREIGN KEY (tag_id) REFERENCES tags(id) ON DELETE CASCADE
);

CREATE INDEX idx_item_tags_item_id ON item_tags(item_id);
CREATE INDEX idx_item_tags_tag_id ON item_tags(tag_id);


CREATE TABLE avis (
    id BIGSERIAL PRIMARY KEY,
    reservation_id BIGINT NOT NULL,
    note SMALLINT NOT NULL,
    commentaire TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_avis_reservation FOREIGN KEY (reservation_id) REFERENCES reservations(id) ON DELETE CASCADE,

    CONSTRAINT un_seul_avis_par_resa UNIQUE (reservation_id),

    CONSTRAINT note_valide CHECK (note >= 1 AND note <= 5)
);