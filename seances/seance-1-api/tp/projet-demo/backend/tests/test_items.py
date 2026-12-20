from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import AccesRefuse
from app.models import Item, User
from app.repositories.item import ItemRepository
from app.repositories.user import UserRepository
from app.services.item import ItemService

VELO = {"titre": "Vélo", "tarif_jour": 8.5, "categorie": "sport"}


# --- Lister / consulter : public ---------------------------------------------


def test_lister_items_anonyme(client: TestClient, item_velo: Item) -> None:
    response = client.get("/items")

    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == [item_velo.id]


def test_ac_03_1_filtre_retourne_uniquement_la_categorie_demandee(
    client_alice: TestClient, item_velo: Item
) -> None:
    autre_categorie = client_alice.post("/items", json=VELO)
    assert autre_categorie.status_code == 201

    response = client_alice.get("/items?categorie=sport")

    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == [autre_categorie.json()["id"]]
    assert all(item["categorie"] == "sport" for item in response.json())


def test_ac_03_5_liste_sans_filtre_conserve_tous_les_items(
    client_alice: TestClient, item_velo: Item
) -> None:
    autre_categorie = client_alice.post("/items", json=VELO)
    assert autre_categorie.status_code == 201

    response = client_alice.get("/items")

    assert response.status_code == 200
    assert {item["id"] for item in response.json()} == {
        item_velo.id,
        autre_categorie.json()["id"],
    }


def test_ac_03_6_filtre_categorie_invalide_refuse(client: TestClient) -> None:
    response = client.get("/items?categorie=musique")

    assert response.status_code == 422
    assert response.json()["detail"]


def test_ac_03_2_nouveau_choix_remplace_le_filtre_precedent(
    client_alice: TestClient, item_velo: Item
) -> None:
    item_sport = client_alice.post("/items", json=VELO)
    assert item_sport.status_code == 201

    response_sport = client_alice.get("/items?categorie=sport")
    response_autre = client_alice.get("/items?categorie=autre")

    assert response_sport.status_code == 200
    assert [item["categorie"] for item in response_sport.json()] == ["sport"]
    assert response_autre.status_code == 200
    assert [item["categorie"] for item in response_autre.json()] == ["autre"]
    assert [item["id"] for item in response_sport.json()] == [item_sport.json()["id"]]
    assert [item["id"] for item in response_autre.json()] == [item_velo.id]


def test_ac_03_3_retrait_du_filtre_reaffiche_tous_les_items(
    client_alice: TestClient, item_velo: Item
) -> None:
    item_sport = client_alice.post("/items", json=VELO)
    assert item_sport.status_code == 201

    response_filtre = client_alice.get("/items?categorie=sport")
    response_sans_filtre = client_alice.get("/items")

    assert response_filtre.status_code == 200
    assert [item["id"] for item in response_filtre.json()] == [item_sport.json()["id"]]
    assert response_sans_filtre.status_code == 200
    assert {item["id"] for item in response_sans_filtre.json()} == {
        item_velo.id,
        item_sport.json()["id"],
    }


def test_ac_03_4_categorie_sans_objet_renvoie_liste_vide(
    client: TestClient,
) -> None:
    response = client.get("/items?categorie=cuisine")

    assert response.status_code == 200
    assert response.json() == []


def test_ac_04_1_categorie_presente_sur_liste_et_detail(
    client: TestClient, item_velo: Item
) -> None:
    response_liste = client.get("/items")
    response_detail = client.get(f"/items/{item_velo.id}")

    assert response_liste.status_code == 200
    assert response_liste.json()[0]["categorie"] == "autre"
    assert response_detail.status_code == 200
    assert response_detail.json()["categorie"] == "autre"


def test_ac_04_2_item_sans_categorie_choisie_vaut_autre(
    db: Session, alice: User
) -> None:
    item = Item(
        owner_id=alice.id,
        titre="Objet sans catégorie",
        tarif_jour=Decimal("8.50"),
    )
    db.add(item)
    db.flush()
    db.refresh(item)

    assert item.categorie == "autre"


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


def test_ac_01_1_creation_avec_categorie_valide(
    client_alice: TestClient,
) -> None:
    response = client_alice.post("/items", json=VELO)

    assert response.status_code == 201
    item_id = response.json()["id"]
    assert response.json()["categorie"] == "sport"
    lecture = client_alice.get(f"/items/{item_id}")
    assert lecture.status_code == 200
    assert lecture.json()["categorie"] == "sport"


def test_ac_01_2_creation_sans_categorie_refusee(
    client_alice: TestClient, db: Session
) -> None:
    response = client_alice.post("/items", json={k: v for k, v in VELO.items() if k != "categorie"})

    assert response.status_code == 422
    assert db.scalar(select(func.count()).select_from(Item)) == 0


def test_ac_01_3_creation_avec_categorie_invalide_refusee(
    client_alice: TestClient, db: Session
) -> None:
    response = client_alice.post("/items", json={**VELO, "categorie": "musique"})

    assert response.status_code == 422
    assert db.scalar(select(func.count()).select_from(Item)) == 0


def test_ac_01_4_creation_anonyme_refusee(client: TestClient, db: Session) -> None:
    response = client.post("/items", json=VELO)

    assert response.status_code == 401
    assert db.scalar(select(func.count()).select_from(Item)) == 0


def test_ac_02_1_proprietaire_modifie_categorie_sans_changer_identite(
    client_alice: TestClient, item_velo: Item
) -> None:
    response = client_alice.patch(
        f"/items/{item_velo.id}", json={"categorie": "jardin"}
    )

    assert response.status_code == 200
    assert response.json()["id"] == item_velo.id
    assert response.json()["categorie"] == "jardin"


def test_ac_02_2_non_proprietaire_ne_peut_pas_modifier_categorie(
    client_bob: TestClient, item_velo: Item
) -> None:
    response = client_bob.patch(
        f"/items/{item_velo.id}", json={"categorie": "jardin"}
    )

    assert response.status_code == 403
    assert item_velo.categorie == "autre"


def test_ac_02_3_categorie_null_a_la_modification_refusee(
    client_alice: TestClient, item_velo: Item
) -> None:
    response = client_alice.patch(f"/items/{item_velo.id}", json={"categorie": None})

    assert response.status_code == 422
    assert item_velo.categorie == "autre"


def test_ac_02_4_categorie_invalide_a_la_modification_refusee(
    client_alice: TestClient, item_velo: Item
) -> None:
    response = client_alice.patch(
        f"/items/{item_velo.id}", json={"categorie": "musique"}
    )

    assert response.status_code == 422
    assert item_velo.categorie == "autre"


def test_ac_02_5_modification_categorie_item_inexistant_refusee(
    client_alice: TestClient, db: Session
) -> None:
    response = client_alice.patch("/items/999999", json={"categorie": "jardin"})

    assert response.status_code == 404
    assert db.scalar(select(func.count()).select_from(Item)) == 0


def test_ac_02_6_modification_categorie_anonyme_refusee(
    client: TestClient, item_velo: Item
) -> None:
    response = client.patch(
        f"/items/{item_velo.id}", json={"categorie": "jardin"}
    )

    assert response.status_code == 401
    assert item_velo.categorie == "autre"


def test_base_refuse_categorie_hors_liste(db: Session, alice: User) -> None:
    with pytest.raises(IntegrityError):
        db.execute(
            text(
                "INSERT INTO items (owner_id, titre, tarif_jour, categorie) "
                "VALUES (:owner_id, :titre, :tarif_jour, :categorie)"
            ),
            {
                "owner_id": alice.id,
                "titre": "Objet invalide",
                "tarif_jour": 1,
                "categorie": "musique",
            },



        )




# --- Revue : un champ obligatoire mis à null donne 422, pas 500 ----------------


@pytest.mark.parametrize("champ", ["titre", "tarif_jour", "disponible"])
def test_modifier_item_champ_obligatoire_a_null_refuse(
    client_alice: TestClient, item_velo: Item, champ: str
) -> None:
    response = client_alice.patch(f"/items/{item_velo.id}", json={champ: None})

    assert response.status_code == 422