# Test dei calcoli: reti piccolissime di cui conosciamo già la risposta.
import networkx as nx

from scripts.metriche import calcola_metriche, genera_spiegazione


def test_triangolo():
    # 3 nodi tutti collegati: ogni vicino è collegato all'altro, clustering = 1
    m = calcola_metriche(nx.complete_graph(3))
    assert m["n_nodi"] == 3
    assert m["n_archi"] == 3
    assert m["grado_medio"] == 2
    assert m["n_componenti"] == 1
    assert m["clustering"] == 1


def test_assortativita_non_calcolabile():
    # In un cerchio tutti i nodi hanno lo stesso grado: l'assortatività non è definita.
    # Deve diventare None (NULL nel database), non un numero inventato.
    m = calcola_metriche(nx.cycle_graph(10))
    assert m["assortativita"] is None
    assert "non è calcolabile" in genera_spiegazione(m)


def test_rete_senza_collegamenti():
    g = nx.Graph()
    g.add_nodes_from([1, 2, 3])
    m = calcola_metriche(g)
    assert m["n_nodi"] == 3
    assert m["n_archi"] == 0
    assert m["clustering"] is None   # niente errori, solo valori vuoti


def test_due_pezzi_separati():
    g = nx.Graph([(1, 2), (2, 3), (10, 11)])
    m = calcola_metriche(g)
    assert m["n_componenti"] == 2
    assert m["quota_componente_gigante"] == 0.6   # 3 nodi su 5


def test_spiegazione_bipartita():
    m = calcola_metriche(nx.complete_bipartite_graph(3, 4))
    assert "bipartita" in genera_spiegazione(m, bipartita=True)


def test_clustering_atteso_per_caso():
    # Rete regolare (tutti grado 2, 10 nodi): <k>=2, <k²>=4 -> (4-2)² / (10·8) = 0,05
    from scripts.metriche import clustering_atteso
    assert abs(clustering_atteso(nx.cycle_graph(10)) - 0.05) < 1e-9


def test_assortativita_letta_secondo_il_tipo_di_rete():
    # Una stella: il centro è collegato solo a nodi con un collegamento -> assortatività -1
    m = calcola_metriche(nx.star_graph(5))
    assert m["assortativita"] == -1
    assert "insolito per una rete sociale" in genera_spiegazione(m, dominio="sociali")
    assert "tipico delle reti biologiche" in genera_spiegazione(m, dominio="biologia")
    assert "Newman" in genera_spiegazione(m, dominio="biologia")   # la fonte è citata
