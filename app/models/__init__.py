"""Camada MODEL: regras de negócio e acesso aos dados."""


class ErroValidacao(Exception):
    """Erro de regra de negócio, com mensagem pronta para exibir ao usuário."""


class NaoEncontrado(Exception):
    """Registro inexistente."""
