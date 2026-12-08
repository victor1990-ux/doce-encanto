from flask import Blueprint, render_template, jsonify
from . import banco
from ..models.produto import ProdutoDAO

bp = Blueprint("vitrine", __name__)


@bp.get("/")
def index():
    return render_template("index.html")


@bp.get("/api/produtos")
def listar_produtos():
    produtos = ProdutoDAO(banco()).listar_ativos()
    return jsonify([p.to_dict() for p in produtos])
