import hashlib

from app.core.security import hash_password, verify_password


def test_deux_hachages_du_meme_mot_de_passe_sont_differents() -> None:
    assert hash_password("motdepasse-alice") != hash_password("motdepasse-alice")


def test_bon_mot_de_passe_accepte_mauvais_refuse() -> None:
    condensat = hash_password("motdepasse-alice")
    assert verify_password("motdepasse-alice", condensat) is True
    assert verify_password("mauvais-mot-de-passe", condensat) is False


def test_condensat_malforme_refuse_sans_erreur() -> None:
    assert verify_password("motdepasse-alice", "x") is False


def test_condensat_avec_autre_nombre_d_iterations_reste_verifiable() -> None:
    salt = b"0123456789abcdef"
    dk = hashlib.pbkdf2_hmac("sha256", b"motdepasse-alice", salt, 1_000)
    stocke = f"pbkdf2_sha256$1000${salt.hex()}${dk.hex()}"
    assert verify_password("motdepasse-alice", stocke) is True