from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.finto import UTENTE_FINTO  # FINTO: da sostituire con l'utente del token JWT
from app.modelli import PreferitoDB, ReteDB
from app.schemi import PreferitoOut

router = APIRouter(tags=["preferiti"])


def _trova_preferito(db: Session, utente_id: int, rete_id: int) -> PreferitoDB | None:
    return db.scalar(
        select(PreferitoDB).where(
            PreferitoDB.utente_id == utente_id,
            PreferitoDB.rete_id == rete_id,
        )
    )


# login: sì
@router.get("/preferiti", response_model=list[PreferitoOut])
def i_miei_preferiti(db: Session = Depends(get_db)):
    utente_id = UTENTE_FINTO  # FINTO
    query = (
        select(PreferitoDB)
        .where(PreferitoDB.utente_id == utente_id)
        .order_by(PreferitoDB.salvato_il.desc())
    )
    return db.scalars(query).all()


# login: sì
@router.post("/reti/{rete_id}/preferito", response_model=PreferitoOut, status_code=201)
def aggiungi_preferito(rete_id: int, db: Session = Depends(get_db)):
    utente_id = UTENTE_FINTO  # FINTO
    if db.get(ReteDB, rete_id) is None:
        raise HTTPException(status_code=404, detail="Rete non trovata")
    if _trova_preferito(db, utente_id, rete_id) is not None:
        raise HTTPException(status_code=409, detail="La rete è già nei preferiti")

    preferito = PreferitoDB(utente_id=utente_id, rete_id=rete_id)
    db.add(preferito)
    db.commit()
    db.refresh(preferito)
    return preferito


# login: sì
@router.delete("/reti/{rete_id}/preferito", status_code=204)
def togli_preferito(rete_id: int, db: Session = Depends(get_db)):
    utente_id = UTENTE_FINTO  # FINTO
    preferito = _trova_preferito(db, utente_id, rete_id)
    if preferito is None:
        raise HTTPException(status_code=404, detail="La rete non è nei preferiti")
    db.delete(preferito)
    db.commit()
    return Response(status_code=204)
