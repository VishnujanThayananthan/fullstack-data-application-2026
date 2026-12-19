from datetime import date

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import Avis, Item, Reservation, User


@pytest.fixture
def resa_terminee(db: Session, item_velo: Item, bob: User) -> Reservation:
    """Bob a emprunté le vélo d'Alice, et Alice a clôturé le prêt."""
    reservation = Reservation(
        item_id=item_velo.id,
        borrower_id=bob.id,
        date_debut=date(2026, 9, 1),
        date_fin=date(2026, 9, 5),
        statut="terminee",
    )
    db.add(reservation)
    db.flush()
    return reservation


@pytest.fixture
def resa_active(db: Session, item_velo: Item, bob: User) -> Reservation:
    reservation = Reservation(
        item_id=item_velo.id,
        borrower_id=bob.id,
        date_debut=date(2026, 9, 1),
        date_fin=date(2026, 9, 5),
        statut="active",
    )
    db.add(reservation)
    db.flush()
    return reservation


def _assert_no_avis(db: Session, reservation_id: int) -> None:
    assert db.scalar(select(Avis).where(Avis.reservation_id == reservation_id)) is None


# --- Étape 2 : les contraintes sont garanties par la base -------------------


@pytest.mark.parametrize("note", [0, 6])
def test_base_refuse_note_hors_bornes(db: Session, resa_terminee: Reservation, note: int) -> None:
    # begin_nested : l'erreur annule seulement ce point de sauvegarde, pas tout le test
    with pytest.raises(IntegrityError, match="ck_avis_note_1_5"), db.begin_nested():
        db.add(Avis(reservation_id=resa_terminee.id, note=note))


def test_base_refuse_deux_avis_par_reservation(db: Session, resa_terminee: Reservation) -> None:
    db.add(Avis(reservation_id=resa_terminee.id, note=4))
    db.flush()

    with pytest.raises(IntegrityError, match="uq_avis_reservation_id"), db.begin_nested():
        db.add(Avis(reservation_id=resa_terminee.id, note=2))


# --- Étape 3 : dépôt d'un avis par l'emprunteur ------------------------------


@pytest.mark.parametrize(
    "commentaire", ["Materiel conforme.", None], ids=["avec-commentaire", "sans-commentaire"]
)
def test_ac_02_1_emprunteur_depose_un_avis_valide(
    client_bob: TestClient,
    db: Session,
    resa_terminee: Reservation,
    commentaire: str | None,
) -> None:
    response = client_bob.post(
        f"/reservations/{resa_terminee.id}/avis",
        json={"note": 5, "commentaire": commentaire},
    )

    assert response.status_code == 201
    assert response.json()["reservation_id"] == resa_terminee.id
    assert response.json()["note"] == 5
    assert response.json()["commentaire"] == commentaire
    assert db.scalar(select(Avis).where(Avis.reservation_id == resa_terminee.id)) is not None


def test_ac_02_2_depot_anonyme_refuse(
    client: TestClient, db: Session, resa_terminee: Reservation
) -> None:
    response = client.post(
        f"/reservations/{resa_terminee.id}/avis",
        json={"note": 4},
    )

    assert response.status_code == 401
    _assert_no_avis(db, resa_terminee.id)


def test_ac_02_3_depot_par_un_non_emprunteur_refuse(
    client_alice: TestClient, db: Session, resa_terminee: Reservation
) -> None:
    response = client_alice.post(
        f"/reservations/{resa_terminee.id}/avis",
        json={"note": 4},
    )

    assert response.status_code == 403
    _assert_no_avis(db, resa_terminee.id)


def test_ac_02_4_depot_sur_un_pret_non_termine_refuse(
    client_bob: TestClient, db: Session, resa_active: Reservation
) -> None:
    response = client_bob.post(
        f"/reservations/{resa_active.id}/avis",
        json={"note": 4},
    )

    assert response.status_code == 409
    _assert_no_avis(db, resa_active.id)


def test_ac_02_5_depot_d_un_second_avis_refuse(
    client_bob: TestClient, db: Session, resa_terminee: Reservation
) -> None:
    url = f"/reservations/{resa_terminee.id}/avis"
    first = client_bob.post(url, json={"note": 5, "commentaire": "Tres bien."})
    second = client_bob.post(url, json={"note": 2, "commentaire": "A remplacer."})

    assert first.status_code == 201
    assert second.status_code == 409
    avis = db.scalar(select(Avis).where(Avis.reservation_id == resa_terminee.id))
    assert avis is not None
    assert avis.note == 5
    assert avis.commentaire == "Tres bien."


@pytest.mark.parametrize("note", [0, 6, 3.5, "3", True])
def test_ac_02_6_note_non_entiere_ou_hors_bornes_refusee(
    client_bob: TestClient, db: Session, resa_terminee: Reservation, note: object
) -> None:
    response = client_bob.post(
        f"/reservations/{resa_terminee.id}/avis",
        json={"note": note},
    )

    assert response.status_code == 422
    _assert_no_avis(db, resa_terminee.id)


def test_ac_02_7_depot_sur_une_reservation_inexistante_refuse(
    client_bob: TestClient, db: Session
) -> None:
    response = client_bob.post(
        "/reservations/1000000000000/avis",
        json={"note": 4},
    )

    assert response.status_code == 404
    assert list(db.scalars(select(Avis))) == []


# --- Étape 4 : réputation calculée à la lecture de l'annonce -----------------


def test_ac_03_1_annonce_affiche_moyenne_et_nombre_avis(
    client: TestClient, db: Session, item_velo: Item, resa_terminee: Reservation
) -> None:
    autre_reservation = Reservation(
        item_id=item_velo.id,
        borrower_id=resa_terminee.borrower_id,
        date_debut=date(2026, 9, 6),
        date_fin=date(2026, 9, 10),
        statut="terminee",
    )
    db.add(autre_reservation)
    db.flush()
    db.add_all(
        [
            Avis(reservation_id=resa_terminee.id, note=5),
            Avis(reservation_id=autre_reservation.id, note=3),
        ]
    )
    db.flush()

    response = client.get(f"/items/{item_velo.id}")

    assert response.status_code == 200
    assert response.json()["note_moyenne"] == 4.0
    assert response.json()["nombre_avis"] == 2


def test_ac_03_2_annonce_sans_avis_indique_absence_sans_moyenne(
    client: TestClient, item_velo: Item
) -> None:
    response = client.get(f"/items/{item_velo.id}")

    assert response.status_code == 200
    assert response.json()["note_moyenne"] is None
    assert response.json()["nombre_avis"] == 0


def test_ac_03_3_annonce_reflete_avis_nouvellement_cree(
    client_bob: TestClient, item_velo: Item, resa_terminee: Reservation
) -> None:
    creation = client_bob.post(
        f"/reservations/{resa_terminee.id}/avis",
        json={"note": 5},
    )
    lecture = client_bob.get(f"/items/{item_velo.id}")

    assert creation.status_code == 201
    assert lecture.status_code == 200
    assert lecture.json()["note_moyenne"] == 5.0
    assert lecture.json()["nombre_avis"] == 1


def test_liste_items_ne_contient_pas_nombre_avis(client: TestClient, item_velo: Item) -> None:
    response = client.get("/items")

    assert response.status_code == 200
    assert "nombre_avis" not in response.json()[0]