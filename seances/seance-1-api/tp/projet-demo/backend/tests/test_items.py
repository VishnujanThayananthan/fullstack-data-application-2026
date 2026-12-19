import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.exceptions import AccesRefuse
from app.models import Item, User
from app.repositories.item import ItemRepository
from app.repositories.user import UserRepository
from app.services.item import ItemService

VELO = {"titre": "Vélo", "tarif_jour": 8.5}


# --- Lister / consulter : public ---------------------------------------------


def test_lister_items_anonyme(client: TestClient, item_velo: Item) -> None:
    response = client.get("/items")

    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == [item_velo.id]


def test_consulter_item_anonyme(client: TestClient, item_velo: Item) -> None:
    response = client.get(f"/items/{item_velo.id}")

    assert response.status_code == 200
    assert response.json()["owner"]["display_name"] == "Alice"


# --- Publier : authentifié ------------------------------------------------------


def test_creer_item_anonyme(client: TestClient) -> None:
    response = client.post("/items", json=VELO)

    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "Bearer"


def test_creer_item_authentifie(client_alice: TestClient, alice: User) -> None:
    response = client_alice.post("/items", json=VELO)

    assert response.status_code == 201
    assert response.json()["owner_id"] == alice.id


def test_creer_item_ignore_owner_id_du_corps(
    client_alice: TestClient, alice: User, bob: User
) -> None:
    response = client_alice.post("/items", json={**VELO, "owner_id": bob.id})

    assert response.status_code == 201
    assert response.json()["owner_id"] == alice.id


# --- Modifier : propriétaire uniquement -----------------------------------------


def test_modifier_item_anonyme(client: TestClient, item_velo: Item) -> None:
    response = client.patch(f"/items/{item_velo.id}", json={"titre": "Pirate"})

    assert response.status_code == 401


def test_modifier_item_proprietaire(client_alice: TestClient, item_velo: Item) -> None:
    response = client_alice.patch(f"/items/{item_velo.id}", json={"titre": "Vélo bleu"})

    assert response.status_code == 200
    assert response.json()["titre"] == "Vélo bleu"


def test_modifier_item_autre_utilisateur(client_bob: TestClient, item_velo: Item) -> None:
    response = client_bob.patch(f"/items/{item_velo.id}", json={"titre": "Pirate"})

    assert response.status_code == 403


# --- Supprimer : propriétaire uniquement ----------------------------------------


def test_supprimer_item_anonyme(client: TestClient, item_velo: Item) -> None:
    response = client.delete(f"/items/{item_velo.id}")

    assert response.status_code == 401


def test_supprimer_item_proprietaire(client_alice: TestClient, item_velo: Item) -> None:
    response = client_alice.delete(f"/items/{item_velo.id}")

    assert response.status_code == 204
    assert client_alice.get(f"/items/{item_velo.id}").status_code == 404


def test_supprimer_item_autre_utilisateur(client_bob: TestClient, item_velo: Item) -> None:
    response = client_bob.delete(f"/items/{item_velo.id}")

    assert response.status_code == 403


# --- La règle de propriété testée dans le service, sans HTTP --------------------


@pytest.fixture
def item_service(db: Session) -> ItemService:
    return ItemService(ItemRepository(db), UserRepository(db))


def test_supprimer_l_item_d_un_autre_leve_acces_refuse(
    item_service: ItemService, item_velo: Item, bob: User
) -> None:
    with pytest.raises(AccesRefuse):
        item_service.delete(item_velo.id, current_user_id=bob.id)