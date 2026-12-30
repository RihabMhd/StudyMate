def test_creer_et_lister(client, auth_headers):
    h = auth_headers()
    r = client.post("/matieres", json={"nom": "Maths"}, headers=h)
    assert r.status_code == 201
    assert r.json()["nom"] == "Maths"

    r = client.get("/matieres", headers=h)
    assert [m["nom"] for m in r.json()] == ["Maths"]


def test_sans_token(client):
    assert client.get("/matieres").status_code == 401


def test_nom_vide_refuse(client, auth_headers):
    h = auth_headers()
    assert client.post("/matieres", json={"nom": ""}, headers=h).status_code == 422


def test_modifier(client, auth_headers):
    h = auth_headers()
    mid = client.post("/matieres", json={"nom": "Maths"}, headers=h).json()["id"]
    r = client.patch(f"/matieres/{mid}", json={"nom": "Algèbre"}, headers=h)
    assert r.status_code == 200
    assert r.json()["nom"] == "Algèbre"


def test_supprimer(client, auth_headers):
    h = auth_headers()
    mid = client.post("/matieres", json={"nom": "Maths"}, headers=h).json()["id"]
    assert client.delete(f"/matieres/{mid}", headers=h).status_code == 204
    assert client.get(f"/matieres/{mid}", headers=h).status_code == 404


def test_isolation_entre_utilisateurs(client, auth_headers):
    h1 = auth_headers("a@example.com")
    h2 = auth_headers("b@example.com")
    mid = client.post("/matieres", json={"nom": "Secret"}, headers=h1).json()["id"]

    assert client.get("/matieres", headers=h2).json() == []
    assert client.get(f"/matieres/{mid}", headers=h2).status_code == 404
    assert client.patch(f"/matieres/{mid}", json={"nom": "X"}, headers=h2).status_code == 404
    assert client.delete(f"/matieres/{mid}", headers=h2).status_code == 404