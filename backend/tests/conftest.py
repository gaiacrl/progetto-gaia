import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy.engine import make_url

# Prima di importare l'app: i test usano un database separato, così i tuoi dati restano intatti.
# Il suo indirizzo è quello del tuo .env, con "_test" in fondo al nome
# (es. catalogo_reti -> catalogo_reti_test), così utente e password restano gli stessi.
load_dotenv()
URL_PRINCIPALE = make_url(os.getenv("DATABASE_URL", "postgresql+psycopg:///catalogo_reti"))
URL_TEST = URL_PRINCIPALE.set(database=URL_PRINCIPALE.database + "_test")
os.environ["DATABASE_URL"] = URL_TEST.render_as_string(hide_password=False)
# Se nel .env manca SECRET_KEY (per esempio sul computer della CI), ne usiamo una di prova
os.environ.setdefault("SECRET_KEY", "solo-per-i-test")

# Queste import stanno qui sotto apposta: prima va impostato DATABASE_URL (righe sopra),
# altrimenti l'app si collegherebbe al database vero. "noqa: E402" lo dice a ruff.
import psycopg  # noqa: E402
import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.database import engine  # noqa: E402
from app.main import app  # noqa: E402

CARTELLA_DB = Path(__file__).parent.parent / "db"


def _per_psycopg(url):
    """psycopg vuole 'postgresql://...' senza il '+psycopg' che usa SQLAlchemy."""
    return url.set(drivername="postgresql").render_as_string(hide_password=False)


@pytest.fixture(scope="session", autouse=True)
def database_di_test():
    # Una volta per sessione: crea il database dei test se non esiste ancora
    url_admin = _per_psycopg(URL_PRINCIPALE.set(database="postgres"))
    with psycopg.connect(url_admin, autocommit=True) as connessione:
        esiste = connessione.execute(
            "SELECT 1 FROM pg_database WHERE datname = %s", (URL_TEST.database,)
        ).fetchone()
        if esiste is None:
            connessione.execute(f'CREATE DATABASE "{URL_TEST.database}"')


@pytest.fixture
def client():
    # Prima di ogni test: ricrea le tabelle e ricarica i dati iniziali
    sql = (CARTELLA_DB / "schema.sql").read_text(encoding="utf-8") + "\n" + \
          (CARTELLA_DB / "seed.sql").read_text(encoding="utf-8")
    connessione = engine.raw_connection()
    try:
        connessione.cursor().execute(sql)
        connessione.commit()
    finally:
        connessione.close()

    with TestClient(app) as c:
        yield c


@pytest.fixture
def entra(client):
    """Registra un utente di prova e fa il login.

    Restituisce le intestazioni da mandare con le richieste che chiedono il login:
        client.get("/preferiti", headers=entra())
    """
    def _entra(email="gaia@esempio.it", password="password-di-prova"):
        client.post("/utenti", json={"email": email, "nome": "Prova", "password": password})
        risposta = client.post("/login", json={"email": email, "password": password})
        return {"Authorization": f"Bearer {risposta.json()['access_token']}"}
    return _entra
