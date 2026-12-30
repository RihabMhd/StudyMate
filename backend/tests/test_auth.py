EMAIL = "etudiant@example.com"
PASSWORD = "motdepasse123"


def register(client, email=EMAIL, password=PASSWORD, consentement=True):
    return client.post(
        "/auth/register",
        json={"email": email, "mot_de_passe": password, "consentement": consentement},
    )


def login(client, email=EMAIL, password=PASSWORD):
    return client.post("/auth/login", data={"username": email, "password": password})


def test_register_ok(client):
    r = register(client)
    assert r.status_code == 201
    body = r.json()
    assert body["email"] == EMAIL
    assert body["role"] == "etudiant"
    assert "mot_de_passe" not in body
    assert "mot_de_passe_hash" not in body


def test_register_sans_consentement(client):
    assert register(client, consentement=False).status_code == 400


def test_register_email_deja_utilise(client):
    register(client)
    assert register(client).status_code == 409


def test_register_mot_de_passe_trop_court(client):
    assert register(client, password="court").status_code == 422


def test_login_ok(client):
    register(client)
    r = login(client)
    assert r.status_code == 200
    assert r.json()["access_token"]


def test_login_mauvais_mot_de_passe(client):
    register(client)
    assert login(client, password="mauvaismdp").status_code == 401


def test_me_avec_token(client):
    register(client)
    token = login(client).json()["access_token"]
    r = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    assert r.json()["email"] == EMAIL


def test_me_sans_token(client):
    assert client.get("/auth/me").status_code == 401