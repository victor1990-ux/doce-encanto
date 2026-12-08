import hmac
from functools import wraps
from flask import Blueprint, current_app, jsonify, render_template, request
from . import banco, corpo_json
from ..models import ErroValidacao
from ..models.produto import Produto, ProdutoDAO
from ..models.pedido import PedidoDAO, STATUS
from ..models.feedback import FeedbackDAO

bp = Blueprint("admin", __name__)


def exige_senha(f):
    @wraps(f)
    def interno(*a, **kw):
        enviada = request.headers.get("X-Admin-Senha", "")
        if not hmac.compare_digest(enviada.encode(), current_app.config["ADMIN_SENHA"].encode()):
            return jsonify(erro="Senha do painel incorreta."), 401
        return f(*a, **kw)
    return interno


@bp.get("/admin")
def painel():
    return render_template("admin.html")


@bp.post("/api/admin/login")
@exige_senha
def login():
    return jsonify(ok=True)


@bp.get("/api/admin/pedidos")
@exige_senha
def listar_pedidos():
    status = request.args.get("status") or None
    if status and status not in STATUS:
        raise ErroValidacao("Filtro de status inválido.")
    b = banco()
    pedidos = PedidoDAO(b, ProdutoDAO(b)).listar(status)
    return jsonify([{
        "id": p.id, "codigo": p.codigo, "cliente_nome": p.cliente_nome, "cliente_telefone": p.cliente_telefone,
        "endereco": p.endereco, "forma_pagamento": p.forma_pagamento, "observacao": p.observacao,
        "total_centavos": p.total_centavos, "status": p.status, "criado_em": p.criado_em,
        "itens": [{"nome_produto": i.nome_produto, "quantidade": i.quantidade} for i in p.itens],
    } for p in pedidos])


@bp.patch("/api/admin/pedidos/<int:pedido_id>/status")
@exige_senha
def mudar_status(pedido_id):
    novo = str(corpo_json().get("status", ""))
    b = banco()
    p = PedidoDAO(b, ProdutoDAO(b)).atualizar_status(pedido_id, novo)
    return jsonify(ok=True, status=p.status)


@bp.get("/api/admin/produtos")
@exige_senha
def listar_produtos():
    return jsonify([p.to_dict() for p in ProdutoDAO(banco()).listar_todos()])


def _produto_do_corpo(d, produto_id=None):
    return Produto(
        id=produto_id, nome=str(d.get("nome", "")), descricao=str(d.get("descricao", "")),
        categoria=str(d.get("categoria", "Clássicos")), emoji=str(d.get("emoji", "🧁")),
        preco_centavos=Produto.preco_de_texto(d.get("preco", "")), ativo=d.get("ativo", True) is not False,
    )


@bp.post("/api/admin/produtos")
@exige_senha
def criar_produto():
    p = ProdutoDAO(banco()).inserir(_produto_do_corpo(corpo_json()))
    return jsonify(p.to_dict()), 201


@bp.put("/api/admin/produtos/<int:produto_id>")
@exige_senha
def editar_produto(produto_id):
    p = ProdutoDAO(banco()).atualizar(_produto_do_corpo(corpo_json(), produto_id))
    return jsonify(p.to_dict())


@bp.get("/api/admin/feedbacks")
@exige_senha
def listar_feedbacks():
    return jsonify([f.to_dict() for f in FeedbackDAO(banco()).listar()])
