def test_registrar_usuario(client):
    resp = client.post(
        "/api/v1/auth/registrar",
        json={"nome": "João Souza", "email": "joao@example.com", "senha": "senha12345"},
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["email"] == "joao@example.com"
    assert "senha" not in data
    assert "senha_hash" not in data


def test_nao_permite_email_duplicado(client):
    payload = {"nome": "João Souza", "email": "joao2@example.com", "senha": "senha12345"}
    client.post("/api/v1/auth/registrar", json=payload)
    resp = client.post("/api/v1/auth/registrar", json=payload)
    assert resp.status_code == 409


def test_login_com_credenciais_validas(client):
    client.post(
        "/api/v1/auth/registrar",
        json={"nome": "Ana Lima", "email": "ana@example.com", "senha": "senha12345"},
    )
    resp = client.post(
        "/api/v1/auth/login", json={"email": "ana@example.com", "senha": "senha12345"}
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "access_token" in data
    assert "refresh_token" in data


def test_login_com_senha_invalida_retorna_401(client):
    client.post(
        "/api/v1/auth/registrar",
        json={"nome": "Ana Lima", "email": "ana2@example.com", "senha": "senha12345"},
    )
    resp = client.post(
        "/api/v1/auth/login", json={"email": "ana2@example.com", "senha": "errada123"}
    )
    assert resp.status_code == 401


def test_refresh_token_gera_novo_access_token(client):
    client.post(
        "/api/v1/auth/registrar",
        json={"nome": "Carlos", "email": "carlos@example.com", "senha": "senha12345"},
    )
    login_resp = client.post(
        "/api/v1/auth/login", json={"email": "carlos@example.com", "senha": "senha12345"}
    )
    refresh_token = login_resp.json()["refresh_token"]

    resp = client.post("/api/v1/auth/refresh", json={"refresh_token": refresh_token})
    assert resp.status_code == 200
    assert "access_token" in resp.json()


def test_endpoint_protegido_sem_token_retorna_401_ou_403(client):
    resp = client.get("/api/v1/categorias")
    assert resp.status_code in (401, 403)
