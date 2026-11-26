from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.modelli import TagDB
from app.schemi import TagOut

router = APIRouter(prefix="/tag", tags=["tag"])


# login: no
@router.get("", response_model=list[TagOut])
def elenco_tag(db: Session = Depends(get_db)):
    return db.scalars(select(TagDB).order_by(TagDB.nome)).all()
