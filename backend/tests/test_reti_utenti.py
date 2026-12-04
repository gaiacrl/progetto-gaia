# Test della sezione "Reti degli utenti": pubblicare, leggere, definizioni, cancellare.
TRIANGOLO = "Anna,Bruno\nBruno,Carla\nCarla,Anna\nCarla,Dario"


def _pubblica(client, intestazioni, **altro):
    dati = {"testo": TRIANGOLO, "titolo": "Amici", **altro}
    return client.post("/reti-utenti", json=dati, headers=intestazioni)


def test_pubblicare_chiede_il_login(client):
    assert client.post("/reti-utenti", json={"testo": TRIANGOLO, "titolo": "Amici"}).status_code == 401


def test_pubblica_e_leggi(client, entra):
    risposta = _pubblica(client, entra(), pseudonimo="Gaia", definizioni={"Carla": "La più collegata", "Zorro": "x"})
    assert risposta.status_code == 201
    rete = risposta.json()
    assert rete["autore"] == "Gaia"
    assert rete["n_nodi"] == 4
    assert rete["definizioni"] == {"Carla": "La più collegata"}   # "Zorro" non è nella rete: tolto
    assert rete["analisi"]["hub"][0]["nome"] == "Carla"            # il nodo con più collegamenti

    elenco = client.get("/reti-utenti").json()
    assert [r["titolo"] for r in elenco] == ["Amici"]
    assert client.get(f"/reti-utenti/{rete['id']}").json()["analisi"]["metriche"]["n_archi"] == 4


def test_senza_pseudonimo_e_anonimo(client, entra):
    assert _pubblica(client, entra(), pseudonimo="  ").json()["autore"] == "Anonimo"


def test_definizioni_dopo(client, entra):
    io = entra()
    rete = _pubblica(client, io).json()
    risposta = client.put(f"/reti-utenti/{rete['id']}/definizioni",
                          json={"definizioni": {"Anna": "Amica di Bruno"}}, headers=io)
    assert risposta.json()["definizioni"] == {"Anna": "Amica di Bruno"}


def test_solo_chi_pubblica_puo_cancellare(client, entra):
    io = entra()
    altro = entra(email="altro@esempio.it")
    rete = _pubblica(client, io).json()
    assert client.delete(f"/reti-utenti/{rete['id']}", headers=altro).status_code == 403
    assert client.put(f"/reti-utenti/{rete['id']}/definizioni", json={"definizioni": {}},
                      headers=altro).status_code == 403
    assert client.delete(f"/reti-utenti/{rete['id']}", headers=io).status_code == 204
    assert client.get(f"/reti-utenti/{rete['id']}").status_code == 404


def test_titolo_obbligatorio(client, entra):
    assert _pubblica(client, entra(), titolo="").status_code == 422


def test_tipo_e_filtro(client, entra):
    io = entra()
    _pubblica(client, io, tipo="argomenti")
    _pubblica(client, io)                                   # senza tipo: "altro"
    assert [r["tipo"] for r in client.get("/reti-utenti", params={"tipo": "argomenti"}).json()] == ["argomenti"]
    assert len(client.get("/reti-utenti").json()) == 2
    assert _pubblica(client, io, tipo="inventato").status_code == 422
