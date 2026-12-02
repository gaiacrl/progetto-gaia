# Gli "stampi" Pydantic: decidono cosa esce dalle API, in formato JSON.
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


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
    clustering_casuale: float | None
    assortativita: float | None
    n_comunita: int | None
    densita: float | None
    modularita: float | None
    distanza_media: float | None
    spiegazione: str | None
    importata_il: datetime | None


class MetricaConfrontata(BaseModel):
    """Una riga della tabella di confronto: la stessa metrica per le due reti."""
    nome: str                 # nome della colonna, es. "clustering"
    etichetta: str            # come la mostra il sito, es. "Clustering"
    a: float | None
    b: float | None
    piu_alta: str | None      # "a", "b", "uguale", oppure None se manca un valore


class Confronto(BaseModel):
    a: ReteBreve
    b: ReteBreve
    metriche: list[MetricaConfrontata]
    frasi: list[str]          # le differenze più importanti, in parole semplici


class PreferitoOut(Stampo):
    rete: ReteBreve
    salvato_il: datetime


# --- Utenti e login ---

class UtenteNuovo(BaseModel):
    """Quello che arriva alla registrazione."""
    email: EmailStr
    nome: str = Field(min_length=1, max_length=80)
    password: str = Field(min_length=8)   # 422 se è più corta di 8 caratteri


class UtenteOut(Stampo):
    """Quello che esce: niente password, nemmeno l'impronta."""
    id: int
    email: str
    nome: str


class Credenziali(BaseModel):
    email: str
    password: str


class Biglietto(BaseModel):
    access_token: str
    token_type: str = "bearer"
