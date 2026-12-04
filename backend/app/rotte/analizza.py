# Analizza una rete caricata da chi usa il sito: stesse metriche, spiegazione e disegno del catalogo.
# Non salva niente nel database: la rete resta solo nella risposta.
import re

import networkx as nx
from fastapi import APIRouter, HTTPException

from app.schemi import Analisi, Hub, ReteCaricata
from scripts.disegno import calcola_disegno
from scripts.metriche import calcola_metriche, genera_spiegazione

router = APIRouter(tags=["analizza"])

# Oltre questi numeri il calcolo diventerebbe troppo lento per una richiesta al sito
MAX_NODI = 5000
MAX_ARCHI = 20000


def leggi_rete(testo: str, intestazione: bool) -> tuple[nx.Graph, list[str]]:
    """Un collegamento per riga: due nomi di nodi separati da virgola, punto e virgola, tab o spazio.

    Restituisce la rete e gli avvisi da mostrare (righe doppie, collegamenti di un nodo con se stesso).
    """
    righe = [r.strip() for r in testo.splitlines()]
    righe = [r for r in righe if r and not r.startswith("#")]   # niente righe vuote o commenti
    if intestazione:
        righe = righe[1:]

    g = nx.Graph()
    ripetuti = anelli = 0
    for numero, riga in enumerate(righe, start=1):
        # Il separatore, in ordine: tab, punto e virgola, virgola, spazio. Si usa il primo che c'è nella riga,
        # così i nomi possono contenere gli altri: "sintesi proteica,DNA" oppure "ABC, sistema di secrezione;DNA".
        separatore = next((c for c in ("\t", ";", ",") if c in riga), None)
        pezzi = riga.split(separatore) if separatore else re.split(r" +", riga)
        parti = [p.strip().strip('"') for p in pezzi if p.strip()]
        if len(parti) < 2:
            raise HTTPException(
                status_code=400,
                detail=f"Riga {numero} («{riga[:40]}»): servono due nodi, separati da virgola, punto e virgola, "
                       "tab o spazio.",
            )
        a, b = parti[0], parti[1]
        if a == b:
            anelli += 1
            continue
        if g.has_edge(a, b):
            ripetuti += 1
            continue
        g.add_edge(a, b)
        if g.number_of_nodes() > MAX_NODI or g.number_of_edges() > MAX_ARCHI:
            raise HTTPException(
                status_code=413,
                detail=f"La rete è troppo grande per il sito: al massimo {MAX_NODI} nodi e {MAX_ARCHI} collegamenti.",
            )

    avvisi = []
    if ripetuti:
        avvisi.append(f"{ripetuti} collegamenti comparivano più di una volta: li ho contati una volta sola.")
    if anelli:
        avvisi.append(f"{anelli} righe collegavano un nodo con se stesso: le ho tolte.")
    return g, avvisi


def trova_hub(g: nx.Graph, quanti: int = 10) -> list[Hub]:
    """I nodi con più collegamenti (gli hub), con quanto fanno da ponte (betweenness, da 0 a 1).

    La betweenness dice quante delle strade più corte tra due nodi passano da quel nodo.
    Con le reti grandi si stima da un campione di 200 nodi, con un seme fisso: è molto più veloce.
    """
    campione = min(200, g.number_of_nodes())
    ponte = nx.betweenness_centrality(g, k=campione, seed=42)
    primi = sorted(g.degree, key=lambda coppia: (-coppia[1], str(coppia[0])))[:quanti]
    return [Hub(nome=str(nodo), grado=grado, ponte=round(ponte[nodo], 3)) for nodo, grado in primi]


def esegui_analisi(testo: str, intestazione: bool) -> Analisi:
    """Legge il testo e calcola tutto. La usano /analizza e la pubblicazione di una rete."""
    g, avvisi = leggi_rete(testo, intestazione)
    if g.number_of_edges() == 0:
        raise HTTPException(status_code=400, detail="Non ho trovato nessun collegamento nel testo.")

    metriche = calcola_metriche(g)
    disegno = calcola_disegno(g)
    if disegno is None:
        avvisi.append("La rete è troppo grande per essere disegnata, ma le metriche sono calcolate.")
    return Analisi(
        metriche=metriche,
        spiegazione=genera_spiegazione(metriche),
        disegno=disegno,
        nomi=[str(n) for n in g.nodes()],   # stesso ordine dei nodi del disegno
        hub=trova_hub(g),
        avvisi=avvisi,
    )


# login: no
@router.post("/analizza", response_model=Analisi)
def analizza_rete(dati: ReteCaricata):
    """Riceve l'elenco dei collegamenti come testo e restituisce metriche, spiegazione, hub e disegno."""
    return esegui_analisi(dati.testo, dati.intestazione)
