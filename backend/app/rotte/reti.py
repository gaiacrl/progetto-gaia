from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.confronto import frasi_confronto, metriche_confrontate
from app.database import get_db
from app.modelli import ReteDB, TagDB
from app.schemi import Confronto, Disegno, ReteBreve, ReteDettaglio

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
# Deve stare PRIMA di /{rete_id}: altrimenti "confronta" verrebbe letto come un id.
@router.get("/confronta", response_model=Confronto)
def confronta_reti(a: int, b: int, db: Session = Depends(get_db)):
    """Confronta due reti: /reti/confronta?a=1&b=2"""
    if a == b:
        raise HTTPException(status_code=400, detail="Scegli due reti diverse")
    rete_a, rete_b = db.get(ReteDB, a), db.get(ReteDB, b)
    if rete_a is None or rete_b is None:
        raise HTTPException(status_code=404, detail="Rete non trovata")
    return Confronto(
        a=ReteBreve.model_validate(rete_a),
        b=ReteBreve.model_validate(rete_b),
        metriche=metriche_confrontate(rete_a, rete_b),
        frasi=frasi_confronto(rete_a, rete_b),
    )


# login: no
@router.get("/{rete_id}", response_model=ReteDettaglio)
def dettaglio_rete(rete_id: int, db: Session = Depends(get_db)):
    rete = db.get(ReteDB, rete_id)
    if rete is None:
        raise HTTPException(status_code=404, detail="Rete non trovata")
    return rete


# login: no
@router.get("/{rete_id}/disegno", response_model=Disegno, response_model_exclude_none=True)
def disegno_rete(rete_id: int, db: Session = Depends(get_db)):
    """Posizioni e colori dei nodi, per disegnare la rete sul sito."""
    rete = db.get(ReteDB, rete_id)
    if rete is None:
        raise HTTPException(status_code=404, detail="Rete non trovata")
    if rete.disegno is None:
        raise HTTPException(status_code=404, detail="Questa rete non ha un disegno: è troppo grande, "
                                                    "oppure non è ancora stata importata")
    return rete.disegno
