def test_elenco_domini(client):
    nomi = [d["nome"] for d in client.get("/domini").json()]
    assert nomi == ["biologia", "collaborazioni", "ecologia", "infrastrutture", "neuroscienze", "sociali"]


def test_catalogo_completo(client):
    risposta = client.get("/reti")
    assert risposta.status_code == 200
    assert len(risposta.json()) == 4


def test_filtro_per_dominio(client):
    biologia = next(d for d in client.get("/domini").json() if d["nome"] == "biologia")
    reti = client.get("/reti", params={"dominio_id": biologia["id"]}).json()
    assert {r["nome"] for r in reti} == {"diseasome", "collins_yeast"}


def test_filtro_per_tag(client):
    reti = client.get("/reti", params={"tag": "proteine"}).json()
    assert [r["nome"] for r in reti] == ["collins_yeast"]


def test_filtro_senza_risultati(client):
    # Un filtro che non trova niente restituisce una lista vuota, non un errore
    risposta = client.get("/reti", params={"tag": "inesistente"})
    assert risposta.status_code == 200
    assert risposta.json() == []


def test_dettaglio_rete(client):
    prima = client.get("/reti").json()[0]
    risposta = client.get(f"/reti/{prima['id']}")
    assert risposta.status_code == 200
    assert "descrizione" in risposta.json()


def test_rete_inesistente(client):
    assert client.get("/reti/9999").status_code == 404
