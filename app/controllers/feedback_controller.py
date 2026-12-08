from flask import Blueprint, jsonify, render_template
from . import banco, corpo_json
from ..models.feedback import Feedback, FeedbackDAO, TELAS

bp = Blueprint("feedback", __name__)


@bp.get("/teste")
def formulario():
    return render_template("feedback.html", telas=TELAS)


@bp.post("/api/feedbacks")
def enviar():
    d = corpo_json()
    f = Feedback(
        testador=str(d.get("testador", "")), tipo=str(d.get("tipo", "")), tela=str(d.get("tela", "")),
        descricao=str(d.get("descricao", "")), imagem=d.get("imagem") or None,
    )
    FeedbackDAO(banco()).inserir(f)
    return jsonify(ok=True, id=f.id), 201
