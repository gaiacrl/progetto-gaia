import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# Legge il file .env (non sovrascrive variabili già impostate, ad esempio dai test)
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+psycopg:///catalogo_reti")

engine = create_engine(DATABASE_URL)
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
