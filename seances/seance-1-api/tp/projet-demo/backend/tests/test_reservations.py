from datetime import date

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.security import create_access_token
from app.main import app
from app.models import Item, Reservation, User


@pytest.fixture
def carol(db: Session) -> User:
    user = User(email="carol@esiee.fr", display_name="Carol", password_hash="x")
    db.add(user)
    db.flush()
    return user


@pytest.fixture
def client_carol(client: TestClient, carol: User) -> TestClient:
    return TestClient(app, headers={"Authorization": f"Bearer {create_access_token(carol.id)}"})


@pytest.fixture
def resa_de_bob(db: Session, item_velo: Item, bob: User) -> Reservation:
    """Bob emprunte le vélo d'Alice."""
    reservation = Reservation(
        item_id=item_velo.id,
        borrower_id=bob.id,
        date_debut=date(2026, 9, 10),
        date_fin=date(2026, 9, 15),
        statut="active",
    )
    db.add(reservation)
    db.flush()
    return reservation


def _creneau(item: Item, debut: str, fin: str) -> dict[str, object]:
    return {"item_id": item.id, "date_debut": debut, "date_fin": fin}


# --- Réserver : authentifié, l'emprunteur vient du jeton -----------------------


def test_reserver_anonyme(client: TestClient, item_velo: Item) -> None:
    response = client.post("/reservations", json=_creneau(item_velo, "2026-10-01", "2026-10-03"))

    assert response.status_code == 401


def test_reserver_authentifie(client_bob: TestClient, item_velo: Item, bob: User) -> None:
    response = client_bob.post(
        "/reservations", json=_creneau(item_velo, "2026-10-01", "2026-10-03")
    )

    assert response.status_code == 201
    assert response.json()["borrower_id"] == bob.id


def test_reserver_creneau_deja_pris(
    client_alice: TestClient, item_velo: Item, resa_de_bob: Reservation
) -> None:
    response = client_alice.post(
        "/reservations", json=_creneau(item_velo, "2026-09-12", "2026-09-14")
    )

    assert response.status_code == 409


# --- Consulter les réservations : authentifié ----------------------------------


def test_lister_reservations_anonyme(client: TestClient) -> None:
    assert client.get("/reservations").status_code == 401


def test_lister_reservations_authentifie(
    client_bob: TestClient, item_velo: Item, resa_de_bob: Reservation
) -> None:
    response = client_bob.get("/reservations", params={"item_id": item_velo.id})

    assert response.status_code == 200
    assert [r["id"] for r in response.json()] == [resa_de_bob.id]


def test_consulter_reservation_anonyme(client: TestClient, resa_de_bob: Reservation) -> None:
    assert client.get(f"/reservations/{resa_de_bob.id}").status_code == 401


def test_consulter_reservation_authentifie(
    client_bob: TestClient, resa_de_bob: Reservation
) -> None:
    assert client_bob.get(f"/reservations/{resa_de_bob.id}").status_code == 200


# --- Annuler : l'emprunteur ou le propriétaire du matériel ---------------------

ANNULER = {"statut": "annulee"}


def test_annuler_anonyme(client: TestClient, resa_de_bob: Reservation) -> None:
    response = client.patch(f"/reservations/{resa_de_bob.id}", json=ANNULER)

    assert response.status_code == 401


def test_annuler_par_l_emprunteur(client_bob: TestClient, resa_de_bob: Reservation) -> None:
    response = client_bob.patch(f"/reservations/{resa_de_bob.id}", json=ANNULER)

    assert response.status_code == 200
    assert response.json()["statut"] == "annulee"


def test_annuler_par_le_proprietaire_du_materiel(
    client_alice: TestClient, resa_de_bob: Reservation
) -> None:
    response = client_alice.patch(f"/reservations/{resa_de_bob.id}", json=ANNULER)

    assert response.status_code == 200


def test_annuler_par_un_autre_utilisateur(
    client_carol: TestClient, resa_de_bob: Reservation
) -> None:
    response = client_carol.patch(f"/reservations/{resa_de_bob.id}", json=ANNULER)

    assert response.status_code == 403


def test_annuler_deux_fois(client_bob: TestClient, resa_de_bob: Reservation) -> None:
    client_bob.patch(f"/reservations/{resa_de_bob.id}", json=ANNULER)

    response = client_bob.patch(f"/reservations/{resa_de_bob.id}", json=ANNULER)

    assert response.status_code == 409




# --- US-01 : clôturer un prêt (fiche avis) ----------------------------------


def test_ac_01_1_cloture_par_le_proprietaire(
    client_alice: TestClient, resa_de_bob: Reservation
) -> None:
    response = client_alice.post(f"/reservations/{resa_de_bob.id}/cloture")

    assert response.status_code == 200
    assert response.json()["statut"] == "terminee"


def test_ac_01_2_cloture_anonyme_refusee(
    client: TestClient, resa_de_bob: Reservation, db: Session
) -> None:
    response = client.post(f"/reservations/{resa_de_bob.id}/cloture")

    assert response.status_code == 401
    db.refresh(resa_de_bob)
    assert resa_de_bob.statut == "active"


def test_ac_01_3_cloture_par_un_non_proprietaire_refusee(
    client_bob: TestClient, resa_de_bob: Reservation, db: Session
) -> None:
    # Bob est l'emprunteur, pas le propriétaire : il ne peut pas clôturer
    response = client_bob.post(f"/reservations/{resa_de_bob.id}/cloture")

    assert response.status_code == 403
    db.refresh(resa_de_bob)
    assert resa_de_bob.statut == "active"


def test_ac_01_4_cloture_d_une_reservation_non_active_refusee(
    client_alice: TestClient, resa_de_bob: Reservation, db: Session
) -> None:
    resa_de_bob.statut = "annulee"
    db.flush()

    response = client_alice.post(f"/reservations/{resa_de_bob.id}/cloture")

    assert response.status_code == 409
    db.refresh(resa_de_bob)
    assert resa_de_bob.statut == "annulee"


def test_ac_01_5_cloture_d_une_reservation_inexistante_refusee(
    client_alice: TestClient,
) -> None:
    response = client_alice.post("/reservations/999999/cloture")

    assert response.status_code == 404

# --- Lecture : seulement l'emprunteur et le propriétaire de l'objet -------------

def test_consulter_reservation_par_le_proprietaire(
    client_alice: TestClient, resa_de_bob: Reservation
) -> None:
    assert client_alice.get(f"/reservations/{resa_de_bob.id}").status_code == 200


def test_consulter_reservation_d_un_autre_refuse(
    client_carol: TestClient, resa_de_bob: Reservation
) -> None:
    # Carol n'est ni l'emprunteuse ni la propriétaire
    assert client_carol.get(f"/reservations/{resa_de_bob.id}").status_code == 403


def test_lister_reservations_ne_montre_pas_celles_des_autres(
    client_carol: TestClient, item_velo: Item, resa_de_bob: Reservation
) -> None:
    assert client_carol.get("/reservations").json() == []
    assert client_carol.get("/reservations", params={"item_id": item_velo.id}).json() == []


def test_lister_reservations_proprietaire_voit_celles_de_son_objet(
    client_alice: TestClient, item_velo: Item, resa_de_bob: Reservation
) -> None:
    response = client_alice.get("/reservations", params={"item_id": item_velo.id})

    assert [r["id"] for r in response.json()] == [resa_de_bob.id]