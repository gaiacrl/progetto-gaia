import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# Legge il file .env (non sovrascrive variabili già impostate, ad esempio dai test)
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+psycopg:///catalogo_reti")

# Neon dà un indirizzo che comincia con "postgresql://": per SQLAlchemy vorrebbe dire
# psycopg2, ma noi usiamo psycopg 3. Così si può incollare l'indirizzo di Neon così com'è.
if DATABASE_URL.startswith("postgresql://"):
    DATABASE_URL = DATABASE_URL.replace("postgresql://", "postgresql+psycopg://", 1)

# pool_pre_ping: prima di usare una connessione controlla che sia viva
# (Neon si addormenta dopo 5 minuti senza richieste).
engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    pass


def get_db():
    """Apre una sessione col database per una richiesta e la chiude alla fine."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
