# I calcoli sulle reti con networkx e le spiegazioni in parole semplici.
# Qui non c'è né internet né database: entra un grafo, escono numeri e frasi.
import math
import warnings

import networkx as nx

SEME = 42  # rende ripetibili i passaggi casuali (le comunità)

FONTE = "M. Newman, Networks: An Introduction (Oxford University Press, 2010)"
DOMINI_SOCIALI = {"sociali", "collaborazioni"}   # reti di persone (o animali) e relazioni


def clustering_atteso(g: nx.Graph) -> float:
    """Clustering che avrebbe una rete casuale con GLI STESSI GRADI dei nodi.

    Newman, Networks, eq. (8.24):  C = (<k²> - <k>)² / (n · <k>³)
    È un termine di paragone migliore di una rete casuale qualsiasi: se la rete ha hub
    (pochi nodi con moltissimi collegamenti), il caso da solo crea già molti triangoli.
    Può superare 1 nelle reti con hub enormi: lo limitiamo a 1.
    """
    gradi = [d for _, d in g.degree()]
    n = len(gradi)
    k = sum(gradi) / n
    k2 = sum(d * d for d in gradi) / n
    if k == 0:
        return 0.0
    return min(1.0, (k2 - k) ** 2 / (n * k ** 3))


def _it(x: float, cifre: int) -> str:
    """Numero con la virgola decimale, all'italiana: 4.6 -> '4,6'."""
    return f"{x:.{cifre}f}".replace(".", ",")


def _arrotonda(x: float | None, cifre: int = 3) -> float | None:
    """Arrotonda; i valori non calcolabili (NaN, infinito) diventano None, cioè NULL nel database."""
    if x is None or math.isnan(x) or math.isinf(x):
        return None
    return round(x, cifre)


def calcola_metriche(g: nx.Graph) -> dict:
    """Le metriche di una rete non diretta. Le chiavi sono i nomi delle colonne di `reti`."""
    n, m = g.number_of_nodes(), g.number_of_edges()
    metriche = {
        "n_nodi": n,
        "n_archi": m,
        "grado_medio": _arrotonda(2 * m / n) if n else None,
        "n_componenti": None,
        "quota_componente_gigante": None,
        "clustering": None,
        "clustering_casuale": None,
        "assortativita": None,
        "n_comunita": None,
    }
    # Caso limite: senza almeno 2 nodi e 1 collegamento le altre metriche non hanno senso
    if n < 2 or m == 0:
        return metriche

    componenti = list(nx.connected_components(g))
    metriche["n_componenti"] = len(componenti)
    metriche["quota_componente_gigante"] = _arrotonda(max(len(c) for c in componenti) / n)

    # Clustering come nel Newman (eq. 7.41): quota di "terne" di nodi che si chiudono in triangolo.
    # È la definizione dei valori della sua Tabella 8.1, quindi i numeri sono confrontabili col libro.
    metriche["clustering"] = _arrotonda(nx.transitivity(g))
    metriche["clustering_casuale"] = _arrotonda(clustering_atteso(g))

    # Se tutti i nodi hanno lo stesso grado, l'assortatività non è definita (NaN)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            metriche["assortativita"] = _arrotonda(nx.degree_assortativity_coefficient(g))
        except (ValueError, ZeroDivisionError):
            metriche["assortativita"] = None

    comunita = nx.community.louvain_communities(g, seed=SEME)
    metriche["n_comunita"] = len(comunita)
    return metriche


def genera_spiegazione(m: dict, bipartita: bool = False, dominio: str | None = None) -> str:
    """Frasi in parole semplici, costruite con regole a partire dai numeri (nessuna opinione).

    I termini di paragone vengono dal Newman: clustering atteso per caso (§8.6) e
    segno tipico dell'assortatività nei diversi tipi di rete (§8.7).
    """
    frasi = []
    n, archi, grado = m["n_nodi"], m["n_archi"], m["grado_medio"]
    frasi.append(f"Ha {n} nodi e {archi} collegamenti: in media ogni nodo è collegato "
                 f"a circa {_it(grado, 1)} altri." if grado is not None
                 else f"Ha {n} nodi e {archi} collegamenti.")

    if m["n_componenti"] == 1:
        frasi.append("È tutta collegata: da qualsiasi nodo si può raggiungere qualsiasi altro.")
    elif m["n_componenti"]:
        frasi.append(f"Si divide in {m['n_componenti']} pezzi separati; il più grande contiene "
                     f"il {_it(m['quota_componente_gigante'] * 100, 0)}% dei nodi.")

    # --- Clustering, confrontato con il caso (Newman §8.6) ---
    c, cc = m["clustering"], m["clustering_casuale"]
    paragone = f"clustering {_it(c, 2) if c is not None else ''}, contro {_it(cc, 2) if cc is not None else ''} " \
               f"atteso in una rete casuale con gli stessi gradi"
    if bipartita:
        frasi.append("È una rete bipartita (i collegamenti uniscono solo nodi di due tipi diversi), "
                     "quindi non può formare triangoli: il clustering è zero per costruzione.")
    elif c is not None and cc is not None:
        rapporto = c / cc if cc > 0 else math.inf
        if rapporto >= 3:
            frasi.append(f"I nodi formano gruppi molto più chiusi di quanto succederebbe per caso "
                         f"({paragone}). Spesso è il segno di gruppi reali: chi ha un contatto "
                         f"in comune tende a collegarsi a sua volta.")
        elif rapporto >= 1.5:
            frasi.append(f"I nodi formano gruppi un po' più chiusi del caso ({paragone}).")
        elif rapporto <= 1 / 3:
            frasi.append(f"I triangoli sono molto meno di quanto ci si aspetterebbe per caso "
                         f"({paragone}): qualcosa in questa rete tende a evitare i gruppi chiusi.")
        else:
            frasi.append(f"Il clustering è simile a quello atteso per caso ({paragone}): "
                         f"niente gruppi particolarmente chiusi.")

    # --- Assortatività, confrontata con il tipo di rete (Newman §8.7) ---
    r = m["assortativita"]
    sociale = dominio in DOMINI_SOCIALI
    if r is None and m["n_componenti"]:
        frasi.append("L'assortatività non è calcolabile per questa rete.")
    elif r is not None:
        if r > 0.1:
            testo = f"Assortatività {_it(r, 2)}: i nodi con tanti collegamenti tendono a legarsi tra loro."
            if sociale:
                testo += " È quello che succede spesso nelle reti sociali, che sono divise in gruppi."
            elif dominio:
                testo += " È insolito: le reti non sociali di solito hanno assortatività negativa."
        elif r < -0.1:
            testo = (f"Assortatività {_it(r, 2)}: i nodi con tanti collegamenti tendono a legarsi "
                     f"a nodi con pochi collegamenti.")
            if sociale:
                testo += " È un po' insolito per una rete sociale, che di solito ha assortatività positiva."
            elif dominio:
                testo += " È tipico delle reti biologiche e tecnologiche."
        else:
            testo = f"Assortatività {_it(r, 2)}: non c'è una tendenza chiara su chi si lega a chi."
        frasi.append(testo)

    if m["n_comunita"]:
        frasi.append(f"Si divide in {m['n_comunita']} comunità: gruppi di nodi più collegati "
                     f"al loro interno che con il resto della rete.")

    if dominio:
        frasi.append(f"Termini di paragone: {FONTE}, §8.6 (clustering) e §8.7 (assortatività).")
    return "\n\n".join(frasi)
