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
    _metti_metriche("netscience", n_nodi=1589, clustering=0.8, n_comunita=400)
    _metti_metriche("diseasome", n_nodi=1419, clustering=0.0, n_comunita=50)
    a, b = _id_di(client, "netscience"), _id_di(client, "diseasome")

    risposta = client.get("/reti/confronta", params={"a": a, "b": b})
    assert risposta.status_code == 200
    dati = risposta.json()

    clustering = next(m for m in dati["metriche"] if m["nome"] == "clustering")
    assert clustering["piu_alta"] == "a"
    assert any("gruppi più chiusi" in f for f in dati["frasi"])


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
