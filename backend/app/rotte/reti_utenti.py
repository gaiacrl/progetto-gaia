# La sezione "Reti degli utenti": reti analizzate e pubblicate da chi usa il sito.
# Leggere è libero; pubblicare, cambiare le definizioni e cancellare chiedono il login.
from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.modelli import ReteUtenteDB, UtenteDB
from app.rotte.analizza import esegui_analisi
from app.schemi import (
    Definizioni,
    ReteUtenteBreve,
    ReteUtenteDettaglio,
    ReteUtenteNuova,
)
from app.sicurezza import utente_corrente

router = APIRouter(prefix="/reti-utenti", tags=["reti degli utenti"])

MAX_RETI_PER_UTENTE = 20
MAX_DEFINIZIONI = 200
MAX_LUNGHEZZA_DEFINIZIONE = 1500


def _pulisci_definizioni(definizioni: dict[str, str], nomi: list[str]) -> dict[str, str]:
    """Tiene solo le definizioni di nodi che esistono davvero, non vuote e non troppo lunghe."""
    esistenti = set(nomi)
    pulite = {
        nome: testo.strip()
        for nome, testo in definizioni.items()
        if nome in esistenti and testo.strip()
    }
    if len(pulite) > MAX_DEFINIZIONI:
        raise HTTPException(status_code=400, detail=f"Al massimo {MAX_DEFINIZIONI} definizioni.")
    if any(len(t) > MAX_LUNGHEZZA_DEFINIZIONE for t in pulite.values()):
        raise HTTPException(status_code=400,
                            detail=f"Ogni definizione può avere al massimo {MAX_LUNGHEZZA_DEFINIZIONE} caratteri.")
    return pulite


def _trova(db: Session, rete_id: int) -> ReteUtenteDB:
    rete = db.get(ReteUtenteDB, rete_id)
    if rete is None:
        raise HTTPException(status_code=404, detail="Rete non trovata")
    return rete


def _controlla_permesso(rete: ReteUtenteDB, utente: UtenteDB) -> None:
    """Solo chi ha pubblicato la rete, oppure un admin, la può modificare o cancellare."""
    if rete.utente_id != utente.id and utente.ruolo != "admin":
        raise HTTPException(status_code=403, detail="Questa rete l'ha pubblicata un altro utente")


# login: no
@router.get("", response_model=list[ReteUtenteBreve])
def elenco(tipo: str | None = None, db: Session = Depends(get_db)):
    """Tutte le reti pubblicate, dalla più recente. Filtro facoltativo: /reti-utenti?tipo=argomenti"""
    query = select(ReteUtenteDB).order_by(ReteUtenteDB.pubblicata_il.desc())
    if tipo is not None:
        query = query.where(ReteUtenteDB.tipo == tipo)
    return db.scalars(query).all()


# login: no
@router.get("/{rete_id}", response_model=ReteUtenteDettaglio)
def dettaglio(rete_id: int, db: Session = Depends(get_db)):
    return _trova(db, rete_id)


# login: sì
@router.post("", response_model=ReteUtenteDettaglio, status_code=201)
def pubblica(dati: ReteUtenteNuova, utente: UtenteDB = Depends(utente_corrente), db: Session = Depends(get_db)):
    """Analizza la rete (di nuovo, sul server: non ci si fida dei numeri mandati dal sito) e la salva."""
    gia_pubblicate = db.scalar(select(func.count()).where(ReteUtenteDB.utente_id == utente.id))
    if gia_pubblicate >= MAX_RETI_PER_UTENTE:
        raise HTTPException(status_code=400, detail=f"Puoi pubblicare al massimo {MAX_RETI_PER_UTENTE} reti.")

    analisi = esegui_analisi(dati.testo, dati.intestazione)
    rete = ReteUtenteDB(
        utente_id=utente.id,
        titolo=dati.titolo.strip(),
        descrizione=dati.descrizione.strip(),
        pseudonimo=(dati.pseudonimo or "").strip() or None,
        tipo=dati.tipo,
        testo=dati.testo,
        analisi=analisi.model_dump(),
        definizioni=_pulisci_definizioni(dati.definizioni, analisi.nomi),
        n_nodi=int(analisi.metriche["n_nodi"]),
        n_archi=int(analisi.metriche["n_archi"]),
    )
    db.add(rete)
    db.commit()
    db.refresh(rete)
    return rete


# login: sì
@router.put("/{rete_id}/definizioni", response_model=ReteUtenteDettaglio)
def cambia_definizioni(
    rete_id: int, dati: Definizioni, utente: UtenteDB = Depends(utente_corrente), db: Session = Depends(get_db)
):
    """Sostituisce le definizioni (per aggiungerne altre dopo la pubblicazione)."""
    rete = _trova(db, rete_id)
    _controlla_permesso(rete, utente)
    rete.definizioni = _pulisci_definizioni(dati.definizioni, rete.analisi["nomi"])
    db.commit()
    db.refresh(rete)
    return rete


# login: sì
@router.delete("/{rete_id}", status_code=204)
def cancella(rete_id: int, utente: UtenteDB = Depends(utente_corrente), db: Session = Depends(get_db)):
    rete = _trova(db, rete_id)
    _controlla_permesso(rete, utente)
    db.delete(rete)
    db.commit()
    return Response(status_code=204)
