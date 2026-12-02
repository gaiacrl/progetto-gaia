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

    # metriche: None finché la rete non è importata
    n_nodi: Mapped[int | None]
    n_archi: Mapped[int | None]
    grado_medio: Mapped[Decimal | None] = mapped_column(Numeric(10, 3))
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
    importata_il: Mapped[datetime | None] = mapped_column(TIMESTAMP)

    dominio: Mapped[DominioDB] = relationship(back_populates="reti")
    tag: Mapped[list[TagDB]] = relationship(secondary=reti_tag, order_by=TagDB.nome)


class PreferitoDB(Base):
    __tablename__ = "preferiti"
    __table_args__ = (UniqueConstraint("utente_id", "rete_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    utente_id: Mapped[int] = mapped_column(ForeignKey("utenti.id", ondelete="CASCADE"))
    rete_id: Mapped[int] = mapped_column(ForeignKey("reti.id", ondelete="CASCADE"))
    salvato_il: Mapped[datetime] = mapped_column(TIMESTAMP, server_default=func.now())

    rete: Mapped[ReteDB] = relationship()
