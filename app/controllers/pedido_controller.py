from flask import Blueprint, jsonify
from . import banco, corpo_json
from ..models import ErroValidacao
from ..models.produto import ProdutoDAO
from ..models.pedido import Pedido, PedidoDAO, ItemPedido

bp = Blueprint("pedido", __name__, url_prefix="/api/pedidos")


def _dao():
    b = banco()
    return PedidoDAO(b, ProdutoDAO(b))


@bp.post("")
def criar_pedido():
    d = corpo_json()
    if not d.get("aceite_lgpd"):
        raise ErroValidacao("Para finalizar, autorize o uso dos seus dados para a entrega.")
    itens = d.get("itens")
    if not isinstance(itens, list):
        raise ErroValidacao("Seu carrinho está vazio.")
    pedido = Pedido(
        cliente_nome=str(d.get("nome", "")),
        cliente_telefone=str(d.get("telefone", "")),
        endereco=str(d.get("endereco", "")),
        forma_pagamento=str(d.get("forma_pagamento", "")),
        observacao=str(d.get("observacao", "")),
        itens=[ItemPedido(i.get("produto_id"), i.get("quantidade")) for i in itens if isinstance(i, dict)],
    )
    pedido = _dao().criar(pedido)
    return jsonify(codigo=pedido.codigo, total_centavos=pedido.total_centavos, status=pedido.status), 201


@bp.get("/<codigo>")
def consultar_pedido(codigo):
    p = _dao().buscar_por_codigo(codigo)
    # expõe só o necessário ao cliente (sem telefone/endereço completos)
    return jsonify(
        codigo=p.codigo, cliente=p.cliente_nome.split(" ")[0], status=p.status,
        total_centavos=p.total_centavos, forma_pagamento=p.forma_pagamento, criado_em=p.criado_em,
        itens=[{"nome_produto": i.nome_produto, "quantidade": i.quantidade, "preco_unit_centavos": i.preco_unit_centavos} for i in p.itens],
    )
