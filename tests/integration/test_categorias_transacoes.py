def _criar_categoria(client, headers, tipo="DESPESA", nome="Alimentação"):
    resp = client.post(
        "/api/v1/categorias",
        json={"nome": nome, "tipo": tipo, "cor": "#EF4444", "icone": "utensils"},
        headers=headers,
    )
    assert resp.status_code == 201
    return resp.json()["id"]


class TestCategorias:
    def test_criar_e_listar_categoria(self, client, usuario_autenticado):
        _criar_categoria(client, usuario_autenticado)
        resp = client.get("/api/v1/categorias", headers=usuario_autenticado)
        assert resp.status_code == 200
        nomes = [c["nome"] for c in resp.json()]
        assert "Alimentação" in nomes

    def test_atualizar_categoria(self, client, usuario_autenticado):
        categoria_id = _criar_categoria(client, usuario_autenticado)
        resp = client.put(
            f"/api/v1/categorias/{categoria_id}",
            json={"nome": "Supermercado", "tipo": "DESPESA", "cor": "#EF4444", "icone": "cart"},
            headers=usuario_autenticado,
        )
        assert resp.status_code == 200
        assert resp.json()["nome"] == "Supermercado"

    def test_excluir_categoria(self, client, usuario_autenticado):
        categoria_id = _criar_categoria(client, usuario_autenticado)
        resp = client.delete(f"/api/v1/categorias/{categoria_id}", headers=usuario_autenticado)
        assert resp.status_code == 204


class TestReceitas:
    def test_criar_receita(self, client, usuario_autenticado):
        categoria_id = _criar_categoria(client, usuario_autenticado, tipo="RECEITA", nome="Salário")
        resp = client.post(
            "/api/v1/receitas",
            json={
                "categoria_id": categoria_id,
                "valor": "5000.00",
                "data": "2026-07-05",
                "descricao": "Salário mensal",
            },
            headers=usuario_autenticado,
        )
        assert resp.status_code == 201
        assert resp.json()["valor"] == "5000.00" or float(resp.json()["valor"]) == 5000.00

    def test_listar_receitas_por_periodo(self, client, usuario_autenticado):
        categoria_id = _criar_categoria(client, usuario_autenticado, tipo="RECEITA", nome="Salário")
        client.post(
            "/api/v1/receitas",
            json={
                "categoria_id": categoria_id,
                "valor": "3000",
                "data": "2026-07-10",
                "descricao": "",
            },
            headers=usuario_autenticado,
        )
        resp = client.get("/api/v1/receitas?mes=7&ano=2026", headers=usuario_autenticado)
        assert resp.status_code == 200
        assert len(resp.json()) == 1


class TestDespesas:
    def test_criar_despesa(self, client, usuario_autenticado):
        categoria_id = _criar_categoria(client, usuario_autenticado)
        resp = client.post(
            "/api/v1/despesas",
            json={
                "categoria_id": categoria_id,
                "valor": "150.50",
                "data": "2026-07-15",
                "descricao": "Mercado",
                "forma_pagamento": "PIX",
            },
            headers=usuario_autenticado,
        )
        assert resp.status_code == 201

    def test_excluir_despesa(self, client, usuario_autenticado):
        categoria_id = _criar_categoria(client, usuario_autenticado)
        criada = client.post(
            "/api/v1/despesas",
            json={
                "categoria_id": categoria_id,
                "valor": "100",
                "data": "2026-07-15",
                "descricao": "Teste",
                "forma_pagamento": "DINHEIRO",
            },
            headers=usuario_autenticado,
        ).json()
        resp = client.delete(f"/api/v1/despesas/{criada['id']}", headers=usuario_autenticado)
        assert resp.status_code == 204
