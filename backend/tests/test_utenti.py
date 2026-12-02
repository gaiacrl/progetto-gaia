from datetime import UTC, datetime, timedelta

import jwt

from app.sicurezza import ALGORITMO, SECRET_KEY

NUOVA = {"email": "gaia@esempio.it", "nome": "Gaia", "password": "password-di-prova"}


def test_registrazione(client):
    risposta = client.post("/utenti", json=NUOVA)
    assert risposta.status_code == 201
    assert risposta.json()["email"] == "gaia@esempio.it"
    assert "password" not in risposta.text      # la password non esce mai
    assert "password_hash" not in risposta.text  # e nemmeno l'impronta


def test_email_gia_registrata_409(client):
    client.post("/utenti", json=NUOVA)
    assert client.post("/utenti", json=NUOVA).status_code == 409


def test_password_troppo_corta_422(client):
    assert client.post("/utenti", json={**NUOVA, "password": "corta"}).status_code == 422


def test_login_giusto_da_un_biglietto(client):
    client.post("/utenti", json=NUOVA)
    risposta = client.post("/login", json={"email": NUOVA["email"], "password": NUOVA["password"]})
    assert risposta.status_code == 200
    assert risposta.json()["token_type"] == "bearer"


def test_password_sbagliata_401(client):
    client.post("/utenti", json=NUOVA)
    risposta = client.post("/login", json={"email": NUOVA["email"], "password": "sbagliata!"})
    assert risposta.status_code == 401


def test_email_inesistente_401(client):
    risposta = client.post("/login", json={"email": "nessuno@esempio.it", "password": "qualsiasi"})
    assert risposta.status_code == 401


def test_me_con_biglietto(client, entra):
    risposta = client.get("/me", headers=entra())
    assert risposta.status_code == 200
    assert risposta.json()["email"] == "gaia@esempio.it"


def test_me_senza_biglietto_401(client):
    assert client.get("/me").status_code == 401


def test_biglietto_falso_401(client):
    falso = jwt.encode({"sub": "1", "exp": datetime.now(UTC) + timedelta(minutes=30)},
                       "una-chiave-sbagliata-ma-lunga-abbastanza-per-hs256", algorithm=ALGORITMO)
    assert client.get("/me", headers={"Authorization": f"Bearer {falso}"}).status_code == 401


def test_biglietto_scaduto_401(client, entra):
    entra()  # crea l'utente 1
    scaduto = jwt.encode({"sub": "1", "exp": datetime.now(UTC) - timedelta(minutes=1)},
                         SECRET_KEY, algorithm=ALGORITMO)
    assert client.get("/me", headers={"Authorization": f"Bearer {scaduto}"}).status_code == 401
