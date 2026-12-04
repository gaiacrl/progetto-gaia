# Il disegno di una rete per la scheda del sito: dove mettere ogni nodo e di che colore.
# Si calcola una volta sola, nello script di importazione, come le metriche.
import math

import networkx as nx

SEME = 42                # stesso seme delle metriche: comunità e disegno restano uguali a ogni import
LIMITE_NODI = 2000       # oltre questi numeri il disegno nel browser diventa
LIMITE_ARCHI = 10000     # pesante e illeggibile: meglio non disegnare
N_COLORI = 8             # quante comunità colorare; le altre restano grigie


def _normalizza(posizioni: dict) -> dict:
    """Riporta le posizioni dentro un quadrato da 0 a 1, senza deformare il disegno."""
    xs = [float(p[0]) for p in posizioni.values()]
    ys = [float(p[1]) for p in posizioni.values()]
    x0, y0 = min(xs), min(ys)
    lato = max(max(xs) - x0, max(ys) - y0) or 1.0
    larghezza, altezza = (max(xs) - x0) / lato, (max(ys) - y0) / lato
    # centra il pezzo nel quadrato
    dx, dy = (1 - larghezza) / 2, (1 - altezza) / 2
    return {n: ((float(p[0]) - x0) / lato + dx, (float(p[1]) - y0) / lato + dy) for n, p in posizioni.items()}


def _posizioni_pezzo(pezzo: nx.Graph) -> dict:
    """Le posizioni di un pezzo con spring_layout. Per i pezzi da 500 nodi in su networkx usa scipy:
    sul sito online scipy non c'è (pagina "Analizza"), quindi lì si usa ForceAtlas2, che non ne ha bisogno."""
    try:
        return nx.spring_layout(pezzo, seed=SEME, iterations=100)
    except ImportError:
        return nx.forceatlas2_layout(pezzo, seed=SEME, max_iter=150)


def disponi(g: nx.Graph) -> dict:
    """Le posizioni dei nodi, da 0 a 1.

    Ogni pezzo separato (componente) è disegnato per conto suo con spring_layout:
    i nodi collegati si attirano, gli altri si respingono, così i gruppi fitti finiscono vicini.
    Poi i pezzi vengono messi in fila, dal più grande al più piccolo, come libri su degli scaffali.
    Disegnarli tutti insieme spingerebbe i pezzi piccoli lontanissimi, ai bordi.
    """
    pezzi = sorted(nx.connected_components(g), key=len, reverse=True)
    # lato del quadrato di ogni pezzo: i pezzi piccoli un po' più stretti, così il principale resta in evidenza
    lati = [math.sqrt(len(p)) * (1 if i == 0 else 0.6) for i, p in enumerate(pezzi)]
    larghezza = max(lati[0] * 1.5, math.sqrt(sum(lato ** 2 for lato in lati)) * 1.1)

    posizioni, x, y, altezza_riga = {}, 0.0, 0.0, 0.0
    for pezzo, lato in zip(pezzi, lati, strict=True):
        if len(pezzo) == 1:
            locali = {next(iter(pezzo)): (0.5, 0.5)}
        else:
            locali = _normalizza(_posizioni_pezzo(g.subgraph(pezzo)))
        if x + lato > larghezza + 1e-9:                     # non ci sta: nuova riga
            x, y, altezza_riga = 0.0, y + altezza_riga, 0.0
        margine = 0.15 * lato if len(pezzo) > 1 else 0.3
        for nodo, (px, py) in locali.items():
            posizioni[nodo] = (x + margine / 2 + px * (lato - margine), y + margine / 2 + py * (lato - margine))
        x += lato
        altezza_riga = max(altezza_riga, lato)
    return _normalizza(posizioni)


def calcola_disegno(g: nx.Graph) -> dict | None:
    """Posizioni e colori dei nodi, e l'elenco dei collegamenti.

    Restituisce {"nodi": [[x, y, comunita, grado], ...], "archi": [[i, j], ...]}, più "nomi" e "gruppi"
    (una voce per nodo) se i nodi hanno gli attributi "nome" e "gruppo":
    - x e y vanno da 0 a 1;
    - comunita va da 0 a N_COLORI-1 (0 = la comunità più grande), oppure -1 = grigio;
    - i e j sono le posizioni dei due nodi nella lista "nodi".
    None se la rete è troppo grande o non ha collegamenti.
    """
    if g.number_of_edges() == 0 or g.number_of_nodes() > LIMITE_NODI or g.number_of_edges() > LIMITE_ARCHI:
        return None

    posizioni = disponi(g)

    # Comunità come nelle metriche: Louvain sulla componente principale, con lo stesso seme
    gigante = g.subgraph(max(nx.connected_components(g), key=len))
    comunita = sorted(nx.community.louvain_communities(gigante, seed=SEME), key=len, reverse=True)
    colore = {nodo: i for i, gruppo in enumerate(comunita[:N_COLORI]) for nodo in gruppo}

    nodi = list(g.nodes())
    indice = {nodo: i for i, nodo in enumerate(nodi)}
    disegno = {
        "nodi": [[round(posizioni[n][0], 4), round(posizioni[n][1], 4), colore.get(n, -1), g.degree(n)]
                 for n in nodi],
        "archi": [[indice[a], indice[b]] for a, b in g.edges()],
    }
    # Nomi e gruppi dei nodi, se lo script di importazione li ha scritti sul grafo (attributi "nome" e "gruppo").
    # Il gruppo è un'etichetta che viene dai dati (es. lo schieramento di un libro), non dal calcolo delle comunità.
    if any("nome" in g.nodes[n] for n in nodi):
        disegno["nomi"] = [str(g.nodes[n].get("nome", n)) for n in nodi]
    if any(g.nodes[n].get("tipo") for n in nodi):
        disegno["tipi"] = [g.nodes[n].get("tipo", "") for n in nodi]
    if any(g.nodes[n].get("gruppo") for n in nodi):
        disegno["gruppi"] = [g.nodes[n].get("gruppo") for n in nodi]
    return disegno
