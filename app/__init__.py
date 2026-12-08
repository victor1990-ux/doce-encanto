"""Doce Encanto – aplicação web de vendas de cupcakes gourmet.

Arquitetura MVC:
  app/models       -> Model (entidades, regras de negócio e DAOs)
  app/controllers  -> Controller (rotas HTTP, validação de entrada e respostas)
  app/views        -> View (templates HTML, CSS e JavaScript do front-end)
"""
import os
from flask import Flask, g, jsonify
from werkzeug.exceptions import HTTPException

from .database import Banco, url_padrao
from .models import ErroValidacao, NaoEncontrado


def create_app(config: dict | None = None) -> Flask:
    app = Flask(__name__, template_folder="views/templates", static_folder="views/static")
    app.config.update(
        DATABASE_URL=url_padrao(),
        ADMIN_SENHA=os.environ.get("ADMIN_SENHA", "doce123"),
        MAX_CONTENT_LENGTH=3 * 1024 * 1024,
        JSON_AS_ASCII=False,
    )
    if config:
        app.config.update(config)
    app.json.ensure_ascii = False

    # banco em memória (testes) precisa de uma única conexão compartilhada
    memoria = app.config["DATABASE_URL"] in ("sqlite://", "sqlite:///:memory:")
    if memoria:
        app.extensions["banco_unico"] = Banco("sqlite:///:memory:")
        app.extensions["banco_unico"].criar_estrutura()
    else:
        b = Banco(app.config["DATABASE_URL"])
        b.criar_estrutura()
        b.conn.close()

    def get_banco() -> Banco:
        if memoria:
            return app.extensions["banco_unico"]
        if "banco" not in g:
            g.banco = Banco(app.config["DATABASE_URL"])
        return g.banco

    app.get_banco = get_banco

    @app.teardown_appcontext
    def fechar(_exc):
        b = g.pop("banco", None)
        if b is not None:
            b.conn.close()

    # ----- tratamento centralizado de erros -----
    @app.errorhandler(ErroValidacao)
    def erro_validacao(e):
        return jsonify(erro=str(e)), 400

    @app.errorhandler(NaoEncontrado)
    def nao_encontrado(e):
        return jsonify(erro=str(e)), 404

    @app.errorhandler(413)
    def muito_grande(_e):
        return jsonify(erro="Arquivo muito grande. O limite é de 1,5 MB."), 413

    @app.errorhandler(HTTPException)
    def erro_http(e):
        return jsonify(erro=e.description), e.code

    @app.errorhandler(Exception)
    def erro_inesperado(e):
        app.logger.exception(e)
        return jsonify(erro="Ocorreu um erro inesperado. Tente novamente em instantes."), 500

    from .controllers.vitrine_controller import bp as vitrine_bp
    from .controllers.pedido_controller import bp as pedido_bp
    from .controllers.admin_controller import bp as admin_bp
    from .controllers.feedback_controller import bp as feedback_bp
    for bp in (vitrine_bp, pedido_bp, admin_bp, feedback_bp):
        app.register_blueprint(bp)

    @app.get("/saude")
    def saude():
        return {"ok": True}

    return app
