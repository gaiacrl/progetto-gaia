# Una classe per tabella. Ricopia db/schema.sql, che resta la fonte di verità.
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    TIMESTAMP,
    Column,
    ForeignKey,
    Numeric,
    Table,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

# Tabella ponte reti <-> tag (molti a molti): non ha dati propri, quindi niente classe.
reti_tag = Table(
    "reti_tag",
    Base.metadata,
    Column("rete_id", ForeignKey("reti.id", ondelete="CASCADE"), primary_key=True),
    Column("tag_id", ForeignKey("tag.id", ondelete="CASCADE"), primary_key=True),
)


class UtenteDB(Base):
    __tablename__ = "utenti"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(Text, unique=True)
    nome: Mapped[str] = mapped_column(Text)
    password_hash: Mapped[str] = mapped_column(Text)
    ruolo: Mapped[str] = mapped_column(Text, server_default="utente")
    registrato_il: Mapped[datetime] = mapped_column(TIMESTAMP, server_default=func.now())


class DominioDB(Base):
    __tablename__ = "domini"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(Text, unique=True)
    descrizione: Mapped[str] = mapped_column(Text)

    reti: Mapped[list["ReteDB"]] = relationship(back_populates="dominio")


class TagDB(Base):
    __tablename__ = "tag"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(Text, unique=True)


class ReteDB(Base):
    __tablename__ = "reti"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(Text, unique=True)
    titolo: Mapped[str] = mapped_column(Text)
    descrizione: Mapped[str] = mapped_column(Text)
    fonte_url: Mapped[str] = mapped_column(Text)
    dominio_id: Mapped[int] = mapped_column(ForeignKey("domini.id"))
    stato: Mapped[str] = mapped_column(Text, server_default="da_importare")
    cosa_nodi: Mapped[str | None] = mapped_column(Text)            # cosa rappresenta un nodo
    cosa_collegamenti: Mapped[str | None] = mapped_column(Text)    # cosa vuol dire un collegamento

    # metriche: None finché la rete non è importata
    n_nodi: Mapped[int | None]
    n_archi: Mapped[int | None]
    grado_medio: Mapped[Decimal | None] = mapped_column(Numeric(10, 3))
    grado_massimo: Mapped[int | None]
    n_componenti: Mapped[int | None]
    quota_componente_gigante: Mapped[Decimal | None] = mapped_column(Numeric(4, 3))
    clustering: Mapped[Decimal | None] = mapped_column(Numeric(4, 3))
    clustering_casuale: Mapped[Decimal | None] = mapped_column(Numeric(4, 3))
    assortativita: Mapped[Decimal | None] = mapped_column(Numeric(4, 3))
    n_comunita: Mapped[int | None]
    densita: Mapped[Decimal | None] = mapped_column(Numeric(7, 6))
    modularita: Mapped[Decimal | None] = mapped_column(Numeric(4, 3))
    distanza_media: Mapped[Decimal | None] = mapped_column(Numeric(6, 2))

    spiegazione: Mapped[str | None] = mapped_column(Text)
    # Il disegno è grande (migliaia di numeri): deferred = si legge dal database solo quando serve,
    # cioè nella rotta /reti/{id}/disegno, non nel catalogo o nella scheda.
    disegno: Mapped[dict | None] = mapped_column(JSONB, deferred=True)
    storia: Mapped[str | None] = mapped_column(Text)
    storia_fonti: Mapped[str | None] = mapped_column(Text)   # una fonte per riga
    hub: Mapped[list | None] = mapped_column(JSONB)          # i 10 nodi più collegati (scripts/metriche.py)
    importata_il: Mapped[datetime | None] = mapped_column(TIMESTAMP)

    dominio: Mapped[DominioDB] = relationship(back_populates="reti")
    tag: Mapped[list[TagDB]] = relationship(secondary=reti_tag, order_by=TagDB.nome)


class ReteUtenteDB(Base):
    """Una rete analizzata e pubblicata da chi usa il sito (sezione "Reti degli utenti")."""
    __tablename__ = "reti_utenti"

    id: Mapped[int] = mapped_column(primary_key=True)
    utente_id: Mapped[int] = mapped_column(ForeignKey("utenti.id", ondelete="CASCADE"))
    titolo: Mapped[str] = mapped_column(Text)
    descrizione: Mapped[str] = mapped_column(Text, server_default="")
    pseudonimo: Mapped[str | None] = mapped_column(Text)
    tipo: Mapped[str] = mapped_column(Text, server_default="altro")   # argomenti, persone, biologia, altro
    testo: Mapped[str] = mapped_column(Text, deferred=True)          # i collegamenti, come li ha scritti
    analisi: Mapped[dict] = mapped_column(JSONB, deferred=True)      # metriche, spiegazione, disegno, hub
    definizioni: Mapped[dict] = mapped_column(JSONB, server_default="{}")
    n_nodi: Mapped[int]
    n_archi: Mapped[int]
    pubblicata_il: Mapped[datetime] = mapped_column(TIMESTAMP, server_default=func.now())

    @property
    def autore(self) -> str:
        return self.pseudonimo or "Anonimo"


class PreferitoDB(Base):
    __tablename__ = "preferiti"
    __table_args__ = (UniqueConstraint("utente_id", "rete_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    utente_id: Mapped[int] = mapped_column(ForeignKey("utenti.id", ondelete="CASCADE"))
    rete_id: Mapped[int] = mapped_column(ForeignKey("reti.id", ondelete="CASCADE"))
    salvato_il: Mapped[datetime] = mapped_column(TIMESTAMP, server_default=func.now())

    rete: Mapped[ReteDB] = relationship()
