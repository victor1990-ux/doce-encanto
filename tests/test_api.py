"""Testes de integração: Controllers + Models + banco de dados."""
import base64


# ---------- Vitrine ----------
def test_pagina_inicial(client):
    r = client.get("/")
    assert r.status_code == 200
    assert "Doce Encanto" in r.get_data(as_text=True)


def test_lista_produtos(client):
    r = client.get("/api/produtos")
    assert r.status_code == 200
    assert len(r.get_json()) == 9


def test_saude(client):
    assert client.get("/saude").get_json() == {"ok": True}


# ---------- Pedidos ----------
def test_criar_e_consultar_pedido(client, pedido_valido):
    r = client.post("/api/pedidos", json=pedido_valido)
    assert r.status_code == 201
    dados = r.get_json()
    assert dados["total_centavos"] == 2580  # 2 x Red Velvet ou primeiro produto (R$ 12,90)
    c = client.get(f"/api/pedidos/{dados['codigo'].lower()}")  # busca ignora maiúsculas/minúsculas
    assert c.status_code == 200
    corpo = c.get_json()
    assert corpo["status"] == "recebido"
    assert corpo["cliente"] == "Maria"
    assert "cliente_telefone" not in corpo  # dado pessoal não é exposto


def test_preco_vem_do_banco_e_nao_do_navegador(client, pedido_valido):
    pedido_valido["itens"] = [{"produto_id": 1, "quantidade": 2, "preco_unit_centavos": 1}]
    r = client.post("/api/pedidos", json=pedido_valido)
    assert r.get_json()["total_centavos"] == 2580


def test_itens_repetidos_sao_agrupados(client, pedido_valido):
    pedido_valido["itens"] = [{"produto_id": 1, "quantidade": 1}, {"produto_id": 1, "quantidade": 1}]
    codigo = client.post("/api/pedidos", json=pedido_valido).get_json()["codigo"]
    itens = client.get(f"/api/pedidos/{codigo}").get_json()["itens"]
    assert len(itens) == 1 and itens[0]["quantidade"] == 2


def test_pedido_sem_aceite_lgpd(client, pedido_valido):
    pedido_valido["aceite_lgpd"] = False
    r = client.post("/api/pedidos", json=pedido_valido)
    assert r.status_code == 400
    assert "autorize" in r.get_json()["erro"]


def test_pedido_abaixo_do_minimo(client, pedido_valido):
    pedido_valido["itens"] = [{"produto_id": 1, "quantidade": 1}]
    r = client.post("/api/pedidos", json=pedido_valido)
    assert r.status_code == 400 and "mínimo" in r.get_json()["erro"]


def test_pedido_com_produto_inexistente(client, pedido_valido):
    pedido_valido["itens"] = [{"produto_id": 999, "quantidade": 2}]
    r = client.post("/api/pedidos", json=pedido_valido)
    assert r.status_code == 400 and "disponível" in r.get_json()["erro"]


def test_pedido_com_quantidade_exagerada(client, pedido_valido):
    pedido_valido["itens"] = [{"produto_id": 1, "quantidade": 500}]
    assert client.post("/api/pedidos", json=pedido_valido).status_code == 400


def test_pedido_sem_json(client):
    r = client.post("/api/pedidos", data="texto", content_type="text/plain")
    assert r.status_code == 400 and "JSON" in r.get_json()["erro"]


def test_consultar_pedido_inexistente(client):
    r = client.get("/api/pedidos/DE-000000")
    assert r.status_code == 404 and "não encontrado" in r.get_json()["erro"]


def test_mesmo_cliente_nao_duplica_cadastro(client, app, pedido_valido):
    client.post("/api/pedidos", json=pedido_valido)
    client.post("/api/pedidos", json=pedido_valido)
    with app.app_context():
        n = app.get_banco().consultar_um("SELECT COUNT(*) AS n FROM cliente")["n"]
    assert n == 1


# ---------- Painel do lojista ----------
def test_painel_exige_senha(client):
    assert client.get("/api/admin/pedidos").status_code == 401
    assert client.get("/api/admin/pedidos", headers={"X-Admin-Senha": "errada"}).status_code == 401


def test_fluxo_completo_de_status(client, admin, pedido_valido):
    client.post("/api/pedidos", json=pedido_valido)
    pid = client.get("/api/admin/pedidos", headers=admin).get_json()[0]["id"]
    for s in ["em_preparo", "saiu_para_entrega", "entregue"]:
        r = client.patch(f"/api/admin/pedidos/{pid}/status", json={"status": s}, headers=admin)
        assert r.status_code == 200 and r.get_json()["status"] == s
    r = client.patch(f"/api/admin/pedidos/{pid}/status", json={"status": "cancelado"}, headers=admin)
    assert r.status_code == 400


def test_filtro_de_status(client, admin, pedido_valido):
    client.post("/api/pedidos", json=pedido_valido)
    assert len(client.get("/api/admin/pedidos?status=recebido", headers=admin).get_json()) == 1
    assert len(client.get("/api/admin/pedidos?status=entregue", headers=admin).get_json()) == 0
    assert client.get("/api/admin/pedidos?status=xyz", headers=admin).status_code == 400


def test_cadastrar_editar_e_ocultar_produto(client, admin):
    r = client.post("/api/admin/produtos", json={"nome": "Nutella", "preco": "14,90", "categoria": "Especiais"}, headers=admin)
    assert r.status_code == 201
    novo = r.get_json()
    assert novo["preco_centavos"] == 1490
    assert any(p["nome"] == "Nutella" for p in client.get("/api/produtos").get_json())
    r = client.put(f"/api/admin/produtos/{novo['id']}", json={"nome": "Nutella", "preco": "15", "categoria": "Especiais", "ativo": False}, headers=admin)
    assert r.status_code == 200
    assert not any(p["nome"] == "Nutella" for p in client.get("/api/produtos").get_json())


def test_produto_oculto_nao_pode_ser_comprado(client, admin, pedido_valido):
    client.put("/api/admin/produtos/1", json={"nome": "Red Velvet", "preco": "12,90", "categoria": "Clássicos", "ativo": False}, headers=admin)
    r = client.post("/api/pedidos", json=pedido_valido)
    assert r.status_code == 400 and "indisponível" in r.get_json()["erro"]


def test_cadastro_de_produto_invalido(client, admin):
    r = client.post("/api/admin/produtos", json={"nome": "X", "preco": "10"}, headers=admin)
    assert r.status_code == 400


def test_editar_produto_inexistente(client, admin):
    r = client.put("/api/admin/produtos/999", json={"nome": "Teste", "preco": "10", "categoria": "Kits"}, headers=admin)
    assert r.status_code == 404


# ---------- Formulário de teste (feedback) ----------
PNG_1PX = "data:image/png;base64," + base64.b64encode(
    bytes.fromhex("89504e470d0a1a0a0000000d4948445200000001000000010806000000"
                  "1f15c4890000000d49444154789c6360000002000154a24f5d0000000049454e44ae426082")).decode()


def test_enviar_feedback_com_imagem(client, admin):
    r = client.post("/api/feedbacks", json={"testador": "Ana Lima", "tipo": "bug", "tela": "Carrinho",
                                            "descricao": "O total não atualizou ao remover item.", "imagem": PNG_1PX})
    assert r.status_code == 201
    lista = client.get("/api/admin/feedbacks", headers=admin).get_json()
    assert lista[0]["testador"] == "Ana Lima" and lista[0]["imagem"].startswith("data:image/png")


def test_feedback_invalido(client):
    r = client.post("/api/feedbacks", json={"testador": "Ana", "tipo": "bug", "tela": "Carrinho", "descricao": "curto"})
    assert r.status_code == 400


def test_pagina_do_formulario_de_teste(client):
    html = client.get("/teste").get_data(as_text=True)
    assert "Painel do lojista" in html and "Captura de tela" in html


def test_rota_inexistente_retorna_json(client):
    r = client.get("/api/nao-existe")
    assert r.status_code == 404 and "erro" in r.get_json()
