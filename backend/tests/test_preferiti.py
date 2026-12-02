def _id_di(client, nome):
    return next(r["id"] for r in client.get("/reti").json() if r["nome"] == nome)


def test_senza_login_401(client):
    assert client.get("/preferiti").status_code == 401
    rete_id = _id_di(client, "diseasome")
    assert client.post(f"/reti/{rete_id}/preferito").status_code == 401


def test_all_inizio_nessun_preferito(client, entra):
    assert client.get("/preferiti", headers=entra()).json() == []


def test_aggiungi_e_vedi_preferito(client, entra):
    io = entra()
    rete_id = _id_di(client, "diseasome")
    assert client.post(f"/reti/{rete_id}/preferito", headers=io).status_code == 201

    preferiti = client.get("/preferiti", headers=io).json()
    assert [p["rete"]["nome"] for p in preferiti] == ["diseasome"]


def test_non_si_salva_due_volte(client, entra):
    io = entra()
    rete_id = _id_di(client, "diseasome")
    client.post(f"/reti/{rete_id}/preferito", headers=io)
    assert client.post(f"/reti/{rete_id}/preferito", headers=io).status_code == 409


def test_preferito_di_rete_inesistente(client, entra):
    assert client.post("/reti/9999/preferito", headers=entra()).status_code == 404


def test_togli_preferito(client, entra):
    io = entra()
    rete_id = _id_di(client, "netscience")
    client.post(f"/reti/{rete_id}/preferito", headers=io)

    assert client.delete(f"/reti/{rete_id}/preferito", headers=io).status_code == 204
    assert client.get("/preferiti", headers=io).json() == []
    # toglierlo una seconda volta non ha senso
    assert client.delete(f"/reti/{rete_id}/preferito", headers=io).status_code == 404


def test_ognuno_vede_solo_i_suoi(client, entra):
    anna = entra("anna@esempio.it")
    bruno = entra("bruno@esempio.it")
    rete_id = _id_di(client, "diseasome")
    client.post(f"/reti/{rete_id}/preferito", headers=anna)

    # Bruno non vede il preferito di Anna...
    assert client.get("/preferiti", headers=bruno).json() == []
    # ...e non può cancellarlo: per lui quella rete non è nei preferiti
    assert client.delete(f"/reti/{rete_id}/preferito", headers=bruno).status_code == 404
    assert len(client.get("/preferiti", headers=anna).json()) == 1
