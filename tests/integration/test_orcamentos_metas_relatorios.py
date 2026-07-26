def _criar_categoria(client, headers, tipo="DESPESA", nome="Alimentação"):
    resp = client.post(
        "/api/v1/categorias",
        json={"nome": nome, "tipo": tipo, "cor": "#EF4444", "icone": "utensils"},
        headers=headers,
    )
    return resp.json()["id"]


class TestOrcamentos:
    def test_criar_orcamento(self, client, usuario_autenticado):
        categoria_id = _criar_categoria(client, usuario_autenticado)
        resp = client.post(
            "/api/v1/orcamentos",
            json={"categoria_id": categoria_id, "valor_limite": "1000", "mes": 7, "ano": 2026},
            headers=usuario_autenticado,
        )
        assert resp.status_code == 201

    def test_nao_permite_orcamento_duplicado_no_mesmo_periodo(self, client, usuario_autenticado):
        categoria_id = _criar_categoria(client, usuario_autenticado)
        payload = {"categoria_id": categoria_id, "valor_limite": "1000", "mes": 8, "ano": 2026}
        client.post("/api/v1/orcamentos", json=payload, headers=usuario_autenticado)
        resp = client.post("/api/v1/orcamentos", json=payload, headers=usuario_autenticado)
        assert resp.status_code == 409

    def test_listar_orcamento_mostra_percentual_consumido(self, client, usuario_autenticado):
        categoria_id = _criar_categoria(client, usuario_autenticado)
        client.post(
            "/api/v1/orcamentos",
            json={"categoria_id": categoria_id, "valor_limite": "1000", "mes": 9, "ano": 2026},
            headers=usuario_autenticado,
        )
        client.post(
            "/api/v1/despesas",
            json={
                "categoria_id": categoria_id,
                "valor": "500",
                "data": "2026-09-10",
                "descricao": "Compra",
                "forma_pagamento": "PIX",
            },
            headers=usuario_autenticado,
        )
        resp = client.get("/api/v1/orcamentos?mes=9&ano=2026", headers=usuario_autenticado)
        assert resp.status_code == 200
        item = resp.json()[0]
        assert item["percentual_consumido"] == 50.0
        assert item["excedido"] is False

    def test_orcamento_excedido_quando_gasto_ultrapassa_limite(self, client, usuario_autenticado):
        categoria_id = _criar_categoria(client, usuario_autenticado)
        client.post(
            "/api/v1/orcamentos",
            json={"categoria_id": categoria_id, "valor_limite": "200", "mes": 10, "ano": 2026},
            headers=usuario_autenticado,
        )
        client.post(
            "/api/v1/despesas",
            json={
                "categoria_id": categoria_id,
                "valor": "300",
                "data": "2026-10-05",
                "descricao": "Compra grande",
                "forma_pagamento": "CREDITO",
            },
            headers=usuario_autenticado,
        )
        resp = client.get("/api/v1/orcamentos?mes=10&ano=2026", headers=usuario_autenticado)
        item = resp.json()[0]
        assert item["excedido"] is True


class TestMetas:
    def test_criar_meta(self, client, usuario_autenticado):
        resp = client.post(
            "/api/v1/metas",
            json={"nome": "Viagem", "valor_alvo": "5000", "prazo": "2026-12-31"},
            headers=usuario_autenticado,
        )
        assert resp.status_code == 201
        assert resp.json()["progresso_percentual"] == 0.0

    def test_atualizar_progresso_meta(self, client, usuario_autenticado):
        criada = client.post(
            "/api/v1/metas",
            json={"nome": "Viagem", "valor_alvo": "5000", "prazo": "2026-12-31"},
            headers=usuario_autenticado,
        ).json()
        resp = client.put(
            f"/api/v1/metas/{criada['id']}/progresso",
            json={"valor_atual": "2500"},
            headers=usuario_autenticado,
        )
        assert resp.status_code == 200
        assert resp.json()["progresso_percentual"] == 50.0
        assert resp.json()["concluida"] is False


class TestRelatorios:
    def test_dashboard_mensal(self, client, usuario_autenticado):
        categoria_id = _criar_categoria(client, usuario_autenticado)
        client.post(
            "/api/v1/despesas",
            json={
                "categoria_id": categoria_id,
                "valor": "100",
                "data": "2026-11-05",
                "descricao": "Teste",
                "forma_pagamento": "PIX",
            },
            headers=usuario_autenticado,
        )
        resp = client.get(
            "/api/v1/relatorios/dashboard?mes=11&ano=2026", headers=usuario_autenticado
        )
        assert resp.status_code == 200
        assert float(resp.json()["total_despesas"]) == 100.0

    def test_exportar_pdf(self, client, usuario_autenticado):
        resp = client.get(
            "/api/v1/relatorios/exportar?mes=11&ano=2026&formato=pdf", headers=usuario_autenticado
        )
        assert resp.status_code == 200
        assert resp.headers["content-type"] == "application/pdf"

    def test_exportar_excel(self, client, usuario_autenticado):
        resp = client.get(
            "/api/v1/relatorios/exportar?mes=11&ano=2026&formato=xlsx", headers=usuario_autenticado
        )
        assert resp.status_code == 200
        assert "spreadsheetml" in resp.headers["content-type"]
