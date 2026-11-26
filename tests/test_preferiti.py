def _id_di(client, nome):
    return next(r["id"] for r in client.get("/reti").json() if r["nome"] == nome)


def test_all_inizio_nessun_preferito(client):
    assert client.get("/preferiti").json() == []


def test_aggiungi_e_vedi_preferito(client):
    rete_id = _id_di(client, "diseasome")
    risposta = client.post(f"/reti/{rete_id}/preferito")
    assert risposta.status_code == 201

    preferiti = client.get("/preferiti").json()
    assert [p["rete"]["nome"] for p in preferiti] == ["diseasome"]


def test_non_si_salva_due_volte(client):
    rete_id = _id_di(client, "diseasome")
    client.post(f"/reti/{rete_id}/preferito")
    assert client.post(f"/reti/{rete_id}/preferito").status_code == 409


def test_preferito_di_rete_inesistente(client):
    assert client.post("/reti/9999/preferito").status_code == 404


def test_togli_preferito(client):
    rete_id = _id_di(client, "netscience")
    client.post(f"/reti/{rete_id}/preferito")

    assert client.delete(f"/reti/{rete_id}/preferito").status_code == 204
    assert client.get("/preferiti").json() == []
    # toglierlo una seconda volta non ha senso
    assert client.delete(f"/reti/{rete_id}/preferito").status_code == 404
