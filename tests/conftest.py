import os
import pytest
from app import create_app

SENHA = "senha-de-teste"


@pytest.fixture
def app():
    # TEST_DATABASE_URL permite rodar os mesmos testes contra um PostgreSQL real
    url = os.environ.get("TEST_DATABASE_URL", "sqlite://")
    app = create_app({"DATABASE_URL": url, "ADMIN_SENHA": SENHA, "TESTING": True})
    if url.startswith("postgres"):
        with app.app_context():
            b = app.get_banco()
            b.executar("TRUNCATE item_pedido, pedido, cliente, feedback, produto RESTART IDENTITY CASCADE")
            b.commit()
            b._popular()
    yield app


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def admin():
    return {"X-Admin-Senha": SENHA}


@pytest.fixture
def pedido_valido():
    return {
        "nome": "Maria Silva", "telefone": "(11) 91234-5678", "endereco": "Rua das Flores, 100 - Itaquera",
        "forma_pagamento": "pix", "observacao": "", "aceite_lgpd": True,
        "itens": [{"produto_id": 1, "quantidade": 2}],
    }
