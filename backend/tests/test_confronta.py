from sqlalchemy import text

from app.database import engine


def _id_di(client, nome):
    return next(r["id"] for r in client.get("/reti").json() if r["nome"] == nome)


def _metti_metriche(nome, **valori):
    """Scrive metriche finte nel database dei test, come farebbe lo script di importazione."""
    assegnazioni = ", ".join(f"{k} = :{k}" for k in valori)
    with engine.begin() as conn:
        conn.execute(text(f"UPDATE reti SET {assegnazioni} WHERE nome = :nome"), {"nome": nome, **valori})


def test_confronto_tra_due_reti(client):
    # netscience: clustering 0,69 contro 0,01 atteso (69 volte il caso), 6 passi, comunità nette
    _metti_metriche("netscience", n_nodi=1589, clustering=0.69, clustering_casuale=0.01,
                    distanza_media=6.0, modularita=0.95)
    # diseasome: 2 volte il caso, 3 passi, comunità meno nette
    _metti_metriche("diseasome", n_nodi=1419, clustering=0.2, clustering_casuale=0.1,
                    distanza_media=3.0, modularita=0.5)
    a, b = _id_di(client, "netscience"), _id_di(client, "diseasome")

    risposta = client.get("/reti/confronta", params={"a": a, "b": b})
    assert risposta.status_code == 200
    dati = risposta.json()

    rapporto = next(m for m in dati["metriche"] if m["nome"] == "clustering_rispetto_al_caso")
    assert rapporto["a"] == 69 and rapporto["b"] == 2 and rapporto["piu_alta"] == "a"
    frasi = " ".join(dati["frasi"])
    assert "gruppi chiusi" in frasi      # il clustering, rispetto al caso
    assert "passi" in frasi              # la distanza media
    assert "modularità" in frasi         # le comunità


def test_metriche_mancanti_niente_frasi(client):
    # Le reti del seed non hanno ancora metriche: si confrontano lo stesso, senza inventare
    a, b = _id_di(client, "netscience"), _id_di(client, "diseasome")
    dati = client.get("/reti/confronta", params={"a": a, "b": b}).json()
    assert all(m["piu_alta"] is None for m in dati["metriche"])
    assert dati["frasi"] == []


def test_stessa_rete_400(client):
    a = _id_di(client, "netscience")
    risposta = client.get("/reti/confronta", params={"a": a, "b": a})
    assert risposta.status_code == 400


def test_rete_inesistente_404(client):
    a = _id_di(client, "netscience")
    assert client.get("/reti/confronta", params={"a": a, "b": 9999}).status_code == 404
