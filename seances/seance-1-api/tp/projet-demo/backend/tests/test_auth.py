import pytest
from fastapi.testclient import TestClient

from app.models import User

INSCRIPTION = {"email": "carol@esiee.fr", "password": "motdepasse-carol", "display_name": "Carol"}


def test_inscription_valide_ne_renvoie_pas_le_mot_de_passe(client: TestClient) -> None:
    response = client.post("/auth/register", json=INSCRIPTION)

    assert response.status_code == 201
    corps = response.json()
    assert corps["email"] == "carol@esiee.fr"
    assert "password" not in corps
    assert "password_hash" not in corps


def test_inscription_email_deja_utilise(client: TestClient, alice: User) -> None:
    response = client.post("/auth/register", json={**INSCRIPTION, "email": alice.email})

    assert response.status_code == 409


@pytest.mark.parametrize(
    "modification",
    [{"email": "pas-un-email"}, {"password": "abcd"}, {"password": "a" * 200}],
)
def test_inscription_invalide(client: TestClient, modification: dict[str, str]) -> None:
    response = client.post("/auth/register", json={**INSCRIPTION, **modification})

    assert response.status_code == 422


def test_login_valide_renvoie_un_jeton(client: TestClient) -> None:
    client.post("/auth/register", json=INSCRIPTION)

    response = client.post(
        "/auth/login", data={"username": INSCRIPTION["email"], "password": INSCRIPTION["password"]}
    )

    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"
    assert response.json()["access_token"]


@pytest.mark.parametrize(
    ("email", "password"),
    [
        ("carol@esiee.fr", "mauvais-mot-de-passe"),  # mauvais mot de passe
        ("inconnu@esiee.fr", "motdepasse-carol"),  # email inexistant
    ],
)
def test_login_echec_meme_401_et_meme_corps(client: TestClient, email: str, password: str) -> None:
    client.post("/auth/register", json=INSCRIPTION)

    response = client.post("/auth/login", data={"username": email, "password": password})

    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "Bearer"
    assert response.json() == {"detail": "Email ou mot de passe incorrect"}


def test_me_anonyme(client: TestClient) -> None:
    response = client.get("/auth/me")

    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "Bearer"


def test_me_jeton_invalide(client: TestClient) -> None:
    response = client.get("/auth/me", headers={"Authorization": "Bearer nimportequoi"})

    assert response.status_code == 401


def test_me_authentifie(client_alice: TestClient, alice: User) -> None:
    response = client_alice.get("/auth/me")

    assert response.status_code == 200
    assert response.json()["email"] == alice.email