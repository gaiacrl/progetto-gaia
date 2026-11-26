# Gli "stampi" Pydantic: decidono cosa esce dalle API, in formato JSON.
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class Stampo(BaseModel):
    # permette di creare lo stampo direttamente da un oggetto SQLAlchemy
    model_config = ConfigDict(from_attributes=True)


class DominioOut(Stampo):
    id: int
    nome: str
    descrizione: str


class TagOut(Stampo):
    id: int
    nome: str


class ReteBreve(Stampo):
    """Quello che serve per una scheda nel catalogo."""
    id: int
    nome: str
    titolo: str
    stato: str
    dominio: DominioOut
    tag: list[TagOut]
    n_nodi: int | None
    n_archi: int | None


class ReteDettaglio(ReteBreve):
    """La pagina completa di una rete."""
    descrizione: str
    fonte_url: str
    grado_medio: float | None
    n_componenti: int | None
    quota_componente_gigante: float | None
    clustering: float | None
    assortativita: float | None
    n_comunita: int | None
    spiegazione: str | None
    importata_il: datetime | None


class PreferitoOut(Stampo):
    rete: ReteBreve
    salvato_il: datetime
