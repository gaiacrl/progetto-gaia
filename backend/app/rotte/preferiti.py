from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.modelli import PreferitoDB, ReteDB, UtenteDB
from app.schemi import PreferitoOut
from app.sicurezza import utente_corrente

router = APIRouter(tags=["preferiti"])

# Tutte le rotte qui chiedono il login: Depends(utente_corrente) legge il biglietto.
# L'utente lo decide il SERVER dal biglietto, mai il sito: così nessuno tocca
# i preferiti di un altro.


def _trova_preferito(db: Session, utente_id: int, rete_id: int) -> PreferitoDB | None:
    return db.scalar(
        select(PreferitoDB).where(
            PreferitoDB.utente_id == utente_id,
            PreferitoDB.rete_id == rete_id,
        )
    )


# login: sì
@router.get("/preferiti", response_model=list[PreferitoOut])
def i_miei_preferiti(
    utente: UtenteDB = Depends(utente_corrente), db: Session = Depends(get_db)
):
    query = (
        select(PreferitoDB)
        .where(PreferitoDB.utente_id == utente.id)
        .order_by(PreferitoDB.salvato_il.desc())
    )
    return db.scalars(query).all()


# login: sì
@router.post("/reti/{rete_id}/preferito", response_model=PreferitoOut, status_code=201)
def aggiungi_preferito(
    rete_id: int, utente: UtenteDB = Depends(utente_corrente), db: Session = Depends(get_db)
):
    if db.get(ReteDB, rete_id) is None:
        raise HTTPException(status_code=404, detail="Rete non trovata")
    if _trova_preferito(db, utente.id, rete_id) is not None:
        raise HTTPException(status_code=409, detail="La rete è già nei preferiti")

    preferito = PreferitoDB(utente_id=utente.id, rete_id=rete_id)
    db.add(preferito)
    db.commit()
    db.refresh(preferito)
    return preferito


# login: sì
@router.delete("/reti/{rete_id}/preferito", status_code=204)
def togli_preferito(
    rete_id: int, utente: UtenteDB = Depends(utente_corrente), db: Session = Depends(get_db)
):
    preferito = _trova_preferito(db, utente.id, rete_id)
    if preferito is None:
        raise HTTPException(status_code=404, detail="La rete non è nei preferiti")
    db.delete(preferito)
    db.commit()
    return Response(status_code=204)
