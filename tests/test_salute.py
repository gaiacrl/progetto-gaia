def test_salute(client):
    risposta = client.get("/salute")
    assert risposta.status_code == 200
    assert risposta.json() == {"stato": "ok"}
