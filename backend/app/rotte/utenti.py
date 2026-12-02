from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.modelli import UtenteDB
from app.schemi import Biglietto, Credenziali, UtenteNuovo, UtenteOut
from app.sicurezza import calcola_hash, crea_biglietto, password_giusta, utente_corrente

router = APIRouter(tags=["utenti"])


# login: no — è la registrazione
@router.post("/utenti", response_model=UtenteOut, status_code=201)
def registra(dati: UtenteNuovo, db: Session = Depends(get_db)):
    email = dati.email.lower()
    if db.scalar(select(UtenteDB).where(UtenteDB.email == email)) is not None:
        raise HTTPException(status_code=409, detail="Email già registrata")
    utente = UtenteDB(email=email, nome=dati.nome, password_hash=calcola_hash(dati.password))
    db.add(utente)
    db.commit()
    db.refresh(utente)
    return utente  # UtenteOut non ha la password: non esce mai dall'API


# login: no — è il login
@router.post("/login", response_model=Biglietto)
def login(dati: Credenziali, db: Session = Depends(get_db)):
    utente = db.scalar(select(UtenteDB).where(UtenteDB.email == dati.email.lower()))
    # Stesso messaggio per email sbagliata e password sbagliata: non diciamo quale dei due
    if utente is None or not password_giusta(dati.password, utente.password_hash):
        raise HTTPException(status_code=401, detail="Email o password sbagliate")
    return Biglietto(access_token=crea_biglietto(utente.id))


# login: sì
@router.get("/me", response_model=UtenteOut)
def chi_sono(utente: UtenteDB = Depends(utente_corrente)):
    return utente
