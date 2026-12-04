# Gli "stampi" Pydantic: decidono cosa esce dalle API, in formato JSON.
from datetime import datetime
from typing import Literal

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


class Hub(BaseModel):
    """Uno dei nodi più collegati di una rete analizzata."""
    nome: str
    grado: int        # quanti collegamenti ha
    ponte: float      # betweenness: quanto fa da ponte tra parti diverse della rete (da 0 a 1)
    tipo: str | None = None     # nelle reti con due tipi di nodo, es. "malattia" o "gene"
    gruppo: str | None = None   # il gruppo vero del nodo, se i dati lo hanno
    cerca: bool = True          # il nome si può cercare su Wikipedia (False per nomi come "neurone 51")
    definizione: str | None = None   # solo nel catalogo: scritta in scripts/definizioni_hub.py


class ReteDettaglio(ReteBreve):
    """La pagina completa di una rete."""
    descrizione: str
    cosa_nodi: str | None
    cosa_collegamenti: str | None
    fonte_url: str
    grado_medio: float | None
    grado_massimo: int | None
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
    storia: str | None
    storia_fonti: str | None
    hub: list[Hub] | None
    importata_il: datetime | None



class Disegno(BaseModel):
    """Il disegno di una rete. Ogni nodo è [x, y, comunità, grado]: x e y da 0 a 1,
    comunità da 0 a 7 (0 = la più grande) oppure -1 (grigio). Ogni collegamento è
    [i, j]: le posizioni dei due nodi nella lista "nodi"."""
    nodi: list[list[float]]
    archi: list[list[int]]
    nomi: list[str] | None = None              # il nome di ogni nodo, se i dati lo hanno
    tipi: list[str] | None = None              # nelle reti con due tipi di nodo: il tipo di ognuno
    gruppi: list[str | None] | None = None     # un gruppo vero di ogni nodo (dai dati), se c'è
    titolo_gruppo: str | None = None           # cosa sono i gruppi, es. "Schieramento"


class ReteCaricata(BaseModel):
    """Una rete scritta o caricata da chi usa il sito: un collegamento per riga."""
    testo: str = Field(max_length=1_000_000)   # circa 1 MB
    intestazione: bool = False                 # True se la prima riga sono i nomi delle colonne


class Analisi(BaseModel):
    """Il risultato della pagina "Analizza la tua rete"."""
    metriche: dict[str, float | None]
    spiegazione: str
    disegno: Disegno | None
    nomi: list[str]   # il nome di ogni nodo, nello stesso ordine dei nodi del disegno
    hub: list[Hub]
    avvisi: list[str]


# I tipi di rete che si possono pubblicare (lo stesso elenco del CHECK in db/schema.sql)
TipoRete = Literal["argomenti", "persone", "biologia", "altro"]


class ReteUtenteNuova(ReteCaricata):
    """Una rete da pubblicare nella sezione "Reti degli utenti"."""
    titolo: str = Field(min_length=1, max_length=120)
    descrizione: str = Field(default="", max_length=2000)
    pseudonimo: str | None = Field(default=None, max_length=40)   # vuoto = anonimo
    tipo: TipoRete = "altro"
    definizioni: dict[str, str] = {}                              # nome del nodo -> definizione


class Definizioni(BaseModel):
    definizioni: dict[str, str]


class ReteUtenteBreve(Stampo):
    id: int
    titolo: str
    descrizione: str
    autore: str          # lo pseudonimo, oppure "Anonimo"
    tipo: str
    n_nodi: int
    n_archi: int
    pubblicata_il: datetime


class ReteUtenteDettaglio(ReteUtenteBreve):
    utente_id: int       # serve al sito per mostrare "Elimina" solo a chi l'ha pubblicata
    analisi: Analisi
    definizioni: dict[str, str]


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
