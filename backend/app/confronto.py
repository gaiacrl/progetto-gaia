# La logica del confronto tra due reti: quale valore è più alto e quali
# differenze vale la pena dire a parole. Separata dalla rotta per poterla
# leggere e testare da sola.
#
# Prima le metriche che NON dipendono dalla dimensione (si possono confrontare
# tra una rete di 30 nodi e una di 1.500), poi quelle di dimensione.
import math

from app.modelli import ReteDB
from app.schemi import MetricaConfrontata

# (nome della colonna, come la mostra il sito)
METRICHE = [
    ("clustering_rispetto_al_caso", "Clustering rispetto al caso (×)"),
    ("distanza_media", "Distanza media (passi)"),
    ("modularita", "Modularità"),
    ("assortativita", "Assortatività"),
    ("densita", "Densità"),
    ("quota_componente_gigante", "Quota nella componente principale"),
    ("grado_medio", "Grado medio"),
    ("n_nodi", "Nodi"),
    ("n_archi", "Collegamenti"),
]


def _it(x: float, cifre: int) -> str:
    """Numero con la virgola decimale, all'italiana: 4.6 -> '4,6'."""
    return f"{x:.{cifre}f}".replace(".", ",")


def _valore(rete: ReteDB, nome: str) -> float | None:
    if nome == "clustering_rispetto_al_caso":
        return rapporto_clustering(rete)
    v = getattr(rete, nome)
    return None if v is None else float(v)


def rapporto_clustering(rete: ReteDB) -> float | None:
    """Quante volte il clustering supera quello atteso per caso (1 = come il caso).

    Non lo salviamo nel database: si ricava dalle due colonne che ci sono già.
    """
    if rete.clustering is None or not rete.clustering_casuale:
        return None
    return round(float(rete.clustering) / float(rete.clustering_casuale), 2)


def chi_e_piu_alta(a: float | None, b: float | None) -> str | None:
    """'a', 'b', 'uguale', oppure None se a una delle due manca il valore."""
    if a is None or b is None:
        return None
    if math.isclose(a, b, abs_tol=1e-9):
        return "uguale"
    return "a" if a > b else "b"


def metriche_confrontate(rete_a: ReteDB, rete_b: ReteDB) -> list[MetricaConfrontata]:
    righe = []
    for nome, etichetta in METRICHE:
        a, b = _valore(rete_a, nome), _valore(rete_b, nome)
        righe.append(MetricaConfrontata(
            nome=nome, etichetta=etichetta, a=a, b=b, piu_alta=chi_e_piu_alta(a, b),
        ))
    return righe


def frasi_confronto(rete_a: ReteDB, rete_b: ReteDB) -> list[str]:
    """Le differenze più interessanti, in parole semplici, dalla più importante.

    Solo dove ci sono entrambi i valori: niente frasi inventate.
    """
    A, B = f"«{rete_a.titolo}»", f"«{rete_b.titolo}»"
    frasi = []

    # 1. Gruppi chiusi, rispetto al caso: confrontabile anche tra reti di dimensioni diverse
    ra, rb = rapporto_clustering(rete_a), rapporto_clustering(rete_b)
    if ra is not None and rb is not None and min(ra, rb) == 0 and max(ra, rb) > 0:
        # Clustering 0 = nessun triangolo: succede nelle reti bipartite (es. malattie-geni),
        # che per costruzione non possono averne. Confrontare i numeri sarebbe fuorviante.
        zero = A if ra == 0 else B
        frasi.append(
            f"{zero} non ha nessun triangolo (clustering 0): per com'è costruita i suoi nodi "
            f"non possono formare gruppi chiusi, quindi sul clustering le due reti non si confrontano."
        )
    elif ra is not None and rb is not None and abs(ra - rb) >= 0.5:
        piu, meno = (A, B) if ra > rb else (B, A)
        frasi.append(
            f"{piu} forma molti più gruppi chiusi di quanto farebbe il caso "
            f"({_it(max(ra, rb), 1)} volte l'atteso, contro {_it(min(ra, rb), 1)} di {meno}): "
            f"lì chi ha un contatto in comune tende a collegarsi a sua volta."
        )

    # 2. Mondo piccolo: quanti passi separano due nodi
    da, db = _valore(rete_a, "distanza_media"), _valore(rete_b, "distanza_media")
    if da is not None and db is not None and abs(da - db) >= 0.5:
        vicina, lontana = (A, B) if da < db else (B, A)
        frasi.append(
            f"In {vicina} due nodi sono separati in media da {_it(min(da, db), 1)} passi, "
            f"in {lontana} da {_it(max(da, db), 1)}: la prima è un \"mondo\" più piccolo."
        )

    # 3. Quanto sono nette le comunità
    qa, qb = _valore(rete_a, "modularita"), _valore(rete_b, "modularita")
    if qa is not None and qb is not None and abs(qa - qb) >= 0.15:
        divisa, mescolata = (A, B) if qa > qb else (B, A)
        frasi.append(
            f"{divisa} è divisa in comunità molto più nette di {mescolata} "
            f"(modularità {_it(max(qa, qb), 2)} contro {_it(min(qa, qb), 2)})."
        )

    # 4. Chi si lega a chi: comportamento opposto
    sa, sb = _valore(rete_a, "assortativita"), _valore(rete_b, "assortativita")
    if sa is not None and sb is not None and ((sa > 0.1 and sb < -0.1) or (sa < -0.1 and sb > 0.1)):
        simili, opposti = (A, B) if sa > sb else (B, A)
        frasi.append(
            f"Si comportano in modo opposto: in {simili} i nodi molto collegati si legano tra loro, "
            f"in {opposti} si legano a nodi poco collegati."
        )

    # 5. Tutta collegata o spezzata
    pa, pb = _valore(rete_a, "quota_componente_gigante"), _valore(rete_b, "quota_componente_gigante")
    if pa is not None and pb is not None and abs(pa - pb) >= 0.2:
        spezzata, unita = (A, B) if pa < pb else (B, A)
        frasi.append(
            f"{spezzata} è spezzata in tanti pezzi (il principale ha solo il "
            f"{_it(min(pa, pb) * 100, 0)}% dei nodi), mentre {unita} è quasi tutta collegata."
        )

    # 6. La dimensione, come contesto, per ultima
    na, nb = _valore(rete_a, "n_nodi"), _valore(rete_b, "n_nodi")
    if na and nb:
        frasi.append(f"Per dimensione: {A} ha {int(na)} nodi, {B} ne ha {int(nb)}.")

    if len(frasi) > 1:
        frasi.append("Attenzione: le due reti sono costruite in modo diverso, quindi queste "
                     "differenze descrivono le reti, non dicono quale fenomeno sia 'più' qualcosa.")
    return frasi
