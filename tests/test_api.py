VENTE = {"date": "2026-11-20", "region": "Tunis", "product": "PC portable", "amount": 2200, "units": 1}


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_accueil(client):
    r = client.get("/")
    assert r.status_code == 200
    assert "ventes enregistrées" in r.text


def test_creer_et_lister(client):
    r = client.post("/sales", json=VENTE)
    assert r.status_code == 201
    assert r.json()["region"] == "Tunis"
    assert len(client.get("/sales").json()) == 1


def test_import_en_masse(client):
    r = client.post("/sales/bulk", json=[VENTE, {**VENTE, "region": "Sfax"}])
    assert r.status_code == 201
    assert len(r.json()) == 2


def test_modifier(client):
    sale_id = client.post("/sales", json=VENTE).json()["id"]
    r = client.put(f"/sales/{sale_id}", json={**VENTE, "units": 3})
    assert r.status_code == 200
    assert r.json()["units"] == 3


def test_modifier_vente_inconnue(client):
    assert client.put("/sales/inconnu", json=VENTE).status_code == 404


def test_supprimer(client):
    sale_id = client.post("/sales", json=VENTE).json()["id"]
    assert client.delete(f"/sales/{sale_id}").status_code == 204
    assert client.get("/sales").json() == []


def test_supprimer_tout_exige_confirmation(client):
    client.post("/sales", json=VENTE)
    assert client.delete("/sales").status_code == 400
    assert len(client.get("/sales").json()) == 1
    assert client.delete("/sales?confirm=true").status_code == 204
    assert client.get("/sales").json() == []
