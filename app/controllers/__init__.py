"""Camada CONTROLLER: recebe as requisições, chama os models e devolve a view ou JSON."""
from flask import current_app, request
from ..models import ErroValidacao


def banco():
    return current_app.get_banco()


def corpo_json() -> dict:
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict):
        raise ErroValidacao("Requisição inválida: envie os dados em formato JSON.")
    return dados
