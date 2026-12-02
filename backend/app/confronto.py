# La logica del confronto tra due reti: quale valore è più alto e quali
# differenze vale la pena dire a parole. Separata dalla rotta per poterla
# leggere e testare da sola.
import math

from app.modelli import ReteDB
from app.schemi import MetricaConfrontata


def _it(x: float, cifre: int) -> str:
    """Numero con la virgola decimale, all'italiana: 4.6 -> '4,6'."""
    return f"{x:.{cifre}f}".replace(".", ",")

# (nome della colonna, come la mostra il sito)
METRICHE = [
    ("n_nodi", "Nodi"),
    ("n_archi", "Collegamenti"),
    ("grado_medio", "Grado medio"),
    ("n_componenti", "Componenti"),
    ("quota_componente_gigante", "Quota nella componente principale"),
    ("clustering", "Clustering"),
    ("assortativita", "Assortatività"),
    ("n_comunita", "Comunità"),
]


def _valore(rete: ReteDB, nome: str) -> float | None:
    v = getattr(rete, nome)
    return None if v is None else float(v)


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
    """Le differenze più evidenti, in parole semplici. Solo dove ci sono entrambi i valori."""
    A, B = f"«{rete_a.titolo}»", f"«{rete_b.titolo}»"
    frasi = []

    na, nb = _valore(rete_a, "n_nodi"), _valore(rete_b, "n_nodi")
    if na and nb and max(na, nb) / min(na, nb) >= 2:
        grande, piccola = (A, B) if na > nb else (B, A)
        frasi.append(f"{grande} è molto più grande di {piccola}: "
                     f"{int(max(na, nb))} nodi contro {int(min(na, nb))}.")

    ga, gb = _valore(rete_a, "grado_medio"), _valore(rete_b, "grado_medio")
    if ga and gb and max(ga, gb) / min(ga, gb) >= 1.5:
        fitta = A if ga > gb else B
        frasi.append(f"In {fitta} ogni nodo ha in media più collegamenti "
                     f"({_it(max(ga, gb), 1)} contro {_it(min(ga, gb), 1)}): è una rete più fitta.")

    ca, cb = _valore(rete_a, "clustering"), _valore(rete_b, "clustering")
    if ca is not None and cb is not None and abs(ca - cb) >= 0.1:
        chiusa = A if ca > cb else B
        frasi.append(f"{chiusa} forma gruppi più chiusi (clustering {_it(max(ca, cb), 2)} "
                     f"contro {_it(min(ca, cb), 2)}): i vicini di un nodo sono più spesso "
                     f"collegati anche tra loro.")

    ra, rb = _valore(rete_a, "assortativita"), _valore(rete_b, "assortativita")
    if ra is not None and rb is not None and ((ra > 0.1 and rb < -0.1) or (ra < -0.1 and rb > 0.1)):
        simili, opposti = (A, B) if ra > rb else (B, A)
        frasi.append(f"Si comportano in modo opposto: in {simili} i nodi molto collegati "
                     f"si legano tra loro, in {opposti} si legano a nodi poco collegati.")

    ka, kb = _valore(rete_a, "n_comunita"), _valore(rete_b, "n_comunita")
    if ka and kb and ka != kb:
        divisa = A if ka > kb else B
        frasi.append(f"{divisa} si divide in più comunità ({int(max(ka, kb))} contro {int(min(ka, kb))}).")

    if frasi:
        frasi.append("Attenzione: le due reti sono costruite in modo diverso, quindi queste "
                     "differenze descrivono le reti, non dicono quale fenomeno sia 'più' qualcosa.")
    return frasi
