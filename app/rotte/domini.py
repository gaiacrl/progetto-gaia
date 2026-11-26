from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.modelli import DominioDB
from app.schemi import DominioOut

router = APIRouter(prefix="/domini", tags=["domini"])


# login: no
@router.get("", response_model=list[DominioOut])
def elenco_domini(db: Session = Depends(get_db)):
    return db.scalars(select(DominioDB).order_by(DominioDB.nome)).all()
