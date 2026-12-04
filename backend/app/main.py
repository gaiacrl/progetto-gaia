import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.rotte import analizza, domini, preferiti, reti, reti_utenti, tag, utenti

app = FastAPI(title="Catalogo di Reti")

# Gli indirizzi del sito che possono chiamare le API (CORS), separati da virgole.
# In locale basta il valore predefinito; online, su Vercel, si aggiunge l'indirizzo del sito.
ORIGINI = os.getenv("ORIGINI_CONSENTITE", "http://localhost:3000").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=ORIGINI,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/salute")
def salute():
    return {"stato": "ok"}


app.include_router(domini.router)
app.include_router(tag.router)
app.include_router(reti.router)
app.include_router(preferiti.router)
app.include_router(utenti.router)
app.include_router(analizza.router)
app.include_router(reti_utenti.router)
