import base64
import re
from dataclasses import dataclass, asdict
from . import ErroValidacao

TIPOS = ["bug", "sugestao", "elogio"]
TELAS = ["Vitrine", "Carrinho", "Finalização do pedido", "Acompanhar pedido", "Painel do lojista", "Outra"]
MAX_IMAGEM_BYTES = 1_500_000


@dataclass
class Feedback:
    testador: str
    tipo: str
    tela: str
    descricao: str
    imagem: str | None = None  # data URL (base64) da captura de tela
    id: int | None = None
    criado_em: str = ""

    def validar(self):
        self.testador = re.sub(r"\s+", " ", (self.testador or "").strip())[:80]
        self.descricao = (self.descricao or "").strip()[:1000]
        if len(self.testador) < 3:
            raise ErroValidacao("Informe seu nome.")
        if self.tipo not in TIPOS:
            raise ErroValidacao("Escolha o tipo: bug, sugestão ou elogio.")
        if self.tela not in TELAS:
            raise ErroValidacao("Escolha a tela avaliada.")
        if len(self.descricao) < 10:
            raise ErroValidacao("Descreva o que aconteceu (mínimo 10 caracteres).")
        if self.imagem:
            m = re.match(r"^data:image/(png|jpeg|webp);base64,(.+)$", self.imagem)
            if not m:
                raise ErroValidacao("A captura de tela deve ser uma imagem PNG, JPG ou WEBP.")
            try:
                tamanho = len(base64.b64decode(m.group(2), validate=True))
            except Exception:
                raise ErroValidacao("Não foi possível ler a imagem enviada.")
            if tamanho > MAX_IMAGEM_BYTES:
                raise ErroValidacao("A imagem deve ter no máximo 1,5 MB.")
        return self

    def to_dict(self):
        return asdict(self)


class FeedbackDAO:
    def __init__(self, banco):
        self.banco = banco

    def inserir(self, f: Feedback) -> Feedback:
        f.validar()
        _, r = self.banco.executar(
            "INSERT INTO feedback (testador, tipo, tela, descricao, imagem) VALUES (?, ?, ?, ?, ?) RETURNING id",
            (f.testador, f.tipo, f.tela, f.descricao, f.imagem))
        self.banco.commit()
        f.id = r["id"]
        return f

    def listar(self):
        return [Feedback(**l) for l in self.banco.consultar(
            "SELECT id, testador, tipo, tela, descricao, imagem, criado_em FROM feedback ORDER BY id DESC")]
