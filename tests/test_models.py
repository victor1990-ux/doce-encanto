"""Testes unitários da camada Model (regras de negócio)."""
import pytest
from app.models import ErroValidacao
from app.models.produto import Produto
from app.models.pedido import Pedido, ItemPedido
from app.models.feedback import Feedback


def pedido(**kw):
    base = dict(cliente_nome="Maria Silva", cliente_telefone="11912345678", endereco="Rua A, 10 - Centro",
                forma_pagamento="pix", itens=[ItemPedido(1, 2, "Red Velvet", 1290)])
    base.update(kw)
    return Pedido(**base)


# ---------- Produto ----------
def test_produto_valido():
    p = Produto(nome="  Red Velvet ", preco_centavos=1290).validar()
    assert p.nome == "Red Velvet"


@pytest.mark.parametrize("preco", [0, -100, 500001])
def test_produto_preco_invalido(preco):
    with pytest.raises(ErroValidacao):
        Produto(nome="Teste", preco_centavos=preco).validar()


def test_produto_nome_curto():
    with pytest.raises(ErroValidacao, match="nome"):
        Produto(nome="A", preco_centavos=100).validar()


def test_produto_categoria_invalida():
    with pytest.raises(ErroValidacao, match="Categoria"):
        Produto(nome="Teste", preco_centavos=100, categoria="Salgados").validar()


@pytest.mark.parametrize("texto,centavos", [("12,90", 1290), ("R$ 7,5", 750), (15, 1500), ("0.99", 99), ("1.250,00", 125000), ("R$ 1.000,50", 100050)])
def test_conversao_de_preco(texto, centavos):
    assert Produto.preco_de_texto(texto) == centavos


def test_conversao_de_preco_invalido():
    with pytest.raises(ErroValidacao):
        Produto.preco_de_texto("doze reais")


# ---------- Pedido ----------
def test_pedido_normaliza_telefone_e_nome():
    p = pedido(cliente_telefone="(11) 91234-5678", cliente_nome="  Maria   Silva ")
    p.validar_dados_cliente()
    assert p.cliente_telefone == "11912345678"
    assert p.cliente_nome == "Maria Silva"


@pytest.mark.parametrize("campo,valor,trecho", [
    ("cliente_nome", "Maria", "nome completo"),
    ("cliente_telefone", "1234", "telefone"),
    ("endereco", "Rua", "endereço"),
    ("forma_pagamento", "boleto", "pagamento"),
    ("itens", [], "carrinho"),
])
def test_pedido_dados_invalidos(campo, valor, trecho):
    with pytest.raises(ErroValidacao, match=trecho):
        pedido(**{campo: valor}).validar_dados_cliente()


def test_total_do_pedido():
    p = pedido(itens=[ItemPedido(1, 2, "A", 1290), ItemPedido(2, 1, "B", 1590)])
    assert p.calcular_total() == 4170


def test_pedido_minimo():
    with pytest.raises(ErroValidacao, match="mínimo"):
        pedido(itens=[ItemPedido(1, 1, "A", 1290)]).calcular_total()


def test_fluxo_de_status_valido():
    p = pedido()
    for s in ["em_preparo", "saiu_para_entrega", "entregue"]:
        p.mudar_status(s)
    assert p.status == "entregue"


def test_nao_pode_pular_etapa_de_status():
    with pytest.raises(ErroValidacao, match="Não é possível"):
        pedido().mudar_status("entregue")


def test_pedido_entregue_nao_pode_ser_cancelado():
    p = pedido(status="entregue")
    with pytest.raises(ErroValidacao):
        p.mudar_status("cancelado")


def test_codigo_do_pedido():
    c = Pedido.gerar_codigo()
    assert c.startswith("DE-") and len(c) == 9


# ---------- Feedback ----------
def test_feedback_valido():
    Feedback(testador="João Souza", tipo="bug", tela="Carrinho", descricao="O botão de remover não funciona.").validar()


@pytest.mark.parametrize("campo,valor", [("testador", "Jo"), ("tipo", "outro"), ("tela", "Inexistente"), ("descricao", "ruim")])
def test_feedback_invalido(campo, valor):
    dados = dict(testador="João Souza", tipo="bug", tela="Carrinho", descricao="Descrição suficiente do problema.")
    dados[campo] = valor
    with pytest.raises(ErroValidacao):
        Feedback(**dados).validar()


def test_feedback_rejeita_arquivo_que_nao_e_imagem():
    with pytest.raises(ErroValidacao, match="imagem"):
        Feedback(testador="João Souza", tipo="bug", tela="Carrinho", descricao="Descrição suficiente.",
                 imagem="data:application/pdf;base64,AAAA").validar()
