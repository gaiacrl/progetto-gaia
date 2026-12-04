# Test della rotta che analizza una rete caricata da chi usa il sito.
from app.rotte.analizza import MAX_ARCHI


def test_triangolo(client):
    risposta = client.post("/analizza", json={"testo": "a,b\nb,c\nc,a"})
    assert risposta.status_code == 200
    dati = risposta.json()
    assert dati["metriche"]["n_nodi"] == 3
    assert dati["metriche"]["n_archi"] == 3
    assert dati["metriche"]["clustering"] == 1
    assert "3 nodi" in dati["spiegazione"]
    assert len(dati["disegno"]["nodi"]) == 3


def test_separatori_e_intestazione(client):
    # Intestazione, punto e virgola, tab, spazi, una riga vuota e un commento: tutti letti
    testo = "da;a\nAnna;Bruno\nBruno\tCarla\n\n# commento\nCarla Dario"
    dati = client.post("/analizza", json={"testo": testo, "intestazione": True}).json()
    assert dati["metriche"]["n_nodi"] == 4
    assert dati["metriche"]["n_archi"] == 3


def test_righe_doppie_e_anelli(client):
    dati = client.post("/analizza", json={"testo": "a,b\nb,a\na,a\nb,c"}).json()
    assert dati["metriche"]["n_archi"] == 2
    assert len(dati["avvisi"]) == 2       # un avviso per i doppioni, uno per l'anello


def test_testo_vuoto(client):
    assert client.post("/analizza", json={"testo": "\n# solo un commento\n"}).status_code == 400


def test_riga_sbagliata(client):
    risposta = client.post("/analizza", json={"testo": "a,b\nsolo-un-nodo"})
    assert risposta.status_code == 400
    assert "Riga 2" in risposta.json()["detail"]


def test_rete_troppo_grande(client):
    testo = "\n".join(f"{i},{i + 1}" for i in range(MAX_ARCHI + 1))
    assert client.post("/analizza", json={"testo": testo}).status_code == 413


def test_nomi_con_spazi(client):
    # Con la virgola, i nomi possono contenere spazi
    dati = client.post("/analizza", json={"testo": "sintesi proteica,DNA\nDNA,ciclo cellulare"}).json()
    assert dati["metriche"]["n_nodi"] == 3


def test_punto_e_virgola_prima_della_virgola(client):
    # Con il punto e virgola, i nomi possono contenere virgole (come nell'indice di un libro)
    dati = client.post("/analizza", json={"testo": "ABC, sistema di secrezione;DNA\nDNA;1, 3-difosfoglicerato"}).json()
    assert dati["metriche"]["n_nodi"] == 3


def test_hub_e_nomi(client):
    dati = client.post("/analizza", json={"testo": "a,b\nb,c\nb,d"}).json()
    assert dati["hub"][0]["nome"] == "b"
    assert dati["hub"][0]["grado"] == 3
    assert sorted(dati["nomi"]) == ["a", "b", "c", "d"]
