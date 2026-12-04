# Test del disegno delle reti: lo script che calcola le posizioni e la rotta che le restituisce.
import json

import networkx as nx
from sqlalchemy import text

from app.database import engine
from scripts.disegno import LIMITE_NODI, calcola_disegno


def test_disegno_karate():
    d = calcola_disegno(nx.karate_club_graph())
    assert len(d["nodi"]) == 34
    assert len(d["archi"]) == 78
    for x, y, comunita, grado in d["nodi"]:
        assert 0 <= x <= 1 and 0 <= y <= 1      # posizioni dentro il quadrato
        assert -1 <= comunita <= 7
        assert grado >= 1
    assert d["nodi"][0][2] != -1                # il karate è un pezzo solo: tutti i nodi colorati


def test_disegno_sempre_uguale():
    # Stesso seme: rilanciando lo script il disegno non cambia
    assert calcola_disegno(nx.karate_club_graph()) == calcola_disegno(nx.karate_club_graph())


def test_pezzo_staccato_grigio():
    # Due pezzi: i nodi del pezzo piccolo non sono nella componente principale, quindi grigi (-1)
    g = nx.Graph([(1, 2), (2, 3), (3, 1), (3, 4), (10, 11)])
    d = calcola_disegno(g)
    indice = list(g.nodes())
    assert d["nodi"][indice.index(10)][2] == -1
    assert d["nodi"][indice.index(1)][2] != -1


def test_rete_troppo_grande():
    assert calcola_disegno(nx.path_graph(LIMITE_NODI + 1)) is None


def test_rete_senza_collegamenti():
    g = nx.Graph()
    g.add_nodes_from([1, 2, 3])
    assert calcola_disegno(g) is None


def test_rotta_disegno_assente(client):
    # Le reti di prova del seed non sono importate: niente disegno
    prima = client.get("/reti").json()[0]
    assert client.get(f"/reti/{prima['id']}/disegno").status_code == 404


def test_rotta_disegno(client):
    disegno = {"nodi": [[0, 0, 0, 1], [1, 1, 0, 1]], "archi": [[0, 1]]}
    with engine.begin() as connessione:
        connessione.execute(text("UPDATE reti SET disegno = CAST(:d AS JSONB) WHERE nome = 'diseasome'"),
                            {"d": json.dumps(disegno)})
    rete = next(r for r in client.get("/reti").json() if r["nome"] == "diseasome")
    risposta = client.get(f"/reti/{rete['id']}/disegno")
    assert risposta.status_code == 200
    assert risposta.json() == disegno
    # la scheda della rete non si porta dietro il disegno: resta leggera
    assert "disegno" not in client.get(f"/reti/{rete['id']}").json()


def test_rotta_disegno_rete_inesistente(client):
    assert client.get("/reti/9999/disegno").status_code == 404


def test_nomi_e_gruppi_nel_disegno():
    from scripts.nodi import nomi_e_gruppi

    g = nx.Graph([(0, 1), (1, 2), (2, 0)])
    colonne = {0: {"label": "Libro A", "value": "l"}, 1: {"label": "Libro B", "value": "c"},
               2: {"label": "Libro C", "value": ""}}
    config = {"nome": {"colonna": "label"},
              "gruppo": {"colonna": "value", "titolo": "Schieramento",
                         "valori": {"l": "progressista", "c": "conservatore"}}}
    assert nomi_e_gruppi(g, colonne, config) == "Schieramento"
    d = calcola_disegno(g)
    assert d["nomi"] == ["Libro A", "Libro B", "Libro C"]
    assert d["gruppi"] == ["progressista", "conservatore", None]   # "" = nessun gruppo


def test_nomi_da_numero():
    from scripts.nodi import nomi_e_gruppi

    g = nx.Graph([(0, 1)])
    config = {"nome": {"colonna": "name", "etichetta": "membro {}", "speciali": {"1": "membro 1, l'istruttore"}}}
    nomi_e_gruppi(g, {0: {"name": "1"}, 1: {"name": "2"}}, config)
    assert calcola_disegno(g)["nomi"] == ["membro 1, l'istruttore", "membro 2"]


def test_disegno_senza_nomi():
    d = calcola_disegno(nx.path_graph(3))
    assert "nomi" not in d and "gruppi" not in d


def test_due_tipi_di_nodo_e_hub():
    from scripts.metriche import trova_hub
    from scripts.nodi import nomi_e_gruppi

    g = nx.Graph([(0, 1), (0, 2)])
    colonne = {0: {"name": "BRCA1", "is_disorder": "0"}, 1: {"name": "Tumore A", "is_disorder": "1"},
               2: {"name": "Tumore B", "is_disorder": "1"}}
    config = {"nome": {"colonna": "name"}, "tipo": {"colonna": "is_disorder", "valori": {"1": "malattia", "0": "gene"}}}
    nomi_e_gruppi(g, colonne, config)
    assert calcola_disegno(g)["tipi"] == ["gene", "malattia", "malattia"]
    primo = trova_hub(g)[0]
    assert primo["nome"] == "BRCA1" and primo["grado"] == 2 and primo["tipo"] == "gene" and primo["cerca"]
