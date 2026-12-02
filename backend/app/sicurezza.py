# Tutto quello che tocca password e biglietti (token JWT) sta qui, come nel Giorno 10.
# Nel resto del progetto nessun file legge una password o firma un biglietto.
import os
from datetime import datetime, timedelta, timezone

import jwt
from dotenv import load_dotenv
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pwdlib import PasswordHash
from sqlalchemy.orm import Session

from app.database import get_db
from app.modelli import UtenteDB

load_dotenv()
SECRET_KEY = os.getenv("SECRET_KEY")  # nel .env: mai nel codice, mai su GitHub
if not SECRET_KEY:
    raise RuntimeError("Manca SECRET_KEY nel file .env (vedi .env.example)")
ALGORITMO = "HS256"
DURATA_BIGLIETTO = timedelta(minutes=30)

# --- Le password: nel database finisce solo l'impronta (hash), mai il testo ---

password_hash = PasswordHash.recommended()


def calcola_hash(password: str) -> str:
    return password_hash.hash(password)


def password_giusta(password: str, impronta: str) -> bool:
    return password_hash.verify(password, impronta)


# --- Il biglietto: dice "sono l'utente con questo id", firmato con SECRET_KEY ---

def crea_biglietto(utente_id: int) -> str:
    scadenza = datetime.now(timezone.utc) + DURATA_BIGLIETTO
    dati = {"sub": str(utente_id), "exp": scadenza}
    return jwt.encode(dati, SECRET_KEY, algorithm=ALGORITMO)


# --- Il controllore: legge "Authorization: Bearer <biglietto>" e restituisce l'utente ---

controllore = HTTPBearer(auto_error=False)


def utente_corrente(
    header: HTTPAuthorizationCredentials | None = Depends(controllore),
    db: Session = Depends(get_db),
) -> UtenteDB:
    if header is None:
        raise HTTPException(status_code=401, detail="Manca il biglietto")
    try:
        # jwt.decode controlla la firma e la scadenza: falso o scaduto -> InvalidTokenError
        dati = jwt.decode(header.credentials, SECRET_KEY, algorithms=[ALGORITMO])
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Biglietto non valido")
    utente = db.get(UtenteDB, int(dati["sub"]))
    if utente is None:  # biglietto giusto, ma l'utente nel frattempo è stato cancellato
        raise HTTPException(status_code=401, detail="Biglietto non valido")
    return utente
