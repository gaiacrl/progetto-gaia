from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.rotte import domini, preferiti, reti, tag, utenti

app = FastAPI(title="Catalogo di Reti")

# Permette al frontend Next.js (che gira su localhost:3000) di chiamare le API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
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
