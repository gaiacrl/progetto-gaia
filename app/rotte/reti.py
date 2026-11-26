from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.database import get_db
from app.modelli import ReteDB, TagDB
from app.schemi import ReteBreve, ReteDettaglio

router = APIRouter(prefix="/reti", tags=["reti"])


# login: no
@router.get("", response_model=list[ReteBreve])
def elenco_reti(
    dominio_id: int | None = None,
    tag: str | None = None,
    db: Session = Depends(get_db),
):
    """Il catalogo. Filtri facoltativi: /reti?dominio_id=1  oppure  /reti?tag=proteine"""
    query = (
        select(ReteDB)
        # carica dominio e tag in poche query, invece di una per ogni rete
        .options(selectinload(ReteDB.dominio), selectinload(ReteDB.tag))
        .order_by(ReteDB.titolo)
    )
    if dominio_id is not None:
        query = query.where(ReteDB.dominio_id == dominio_id)
    if tag is not None:
        query = query.where(ReteDB.tag.any(TagDB.nome == tag))
    return db.scalars(query).all()


# login: no
@router.get("/{rete_id}", response_model=ReteDettaglio)
def dettaglio_rete(rete_id: int, db: Session = Depends(get_db)):
    rete = db.get(ReteDB, rete_id)
    if rete is None:
        raise HTTPException(status_code=404, detail="Rete non trovata")
    return rete
