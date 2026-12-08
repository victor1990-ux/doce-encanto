from dataclasses import dataclass, asdict
from . import ErroValidacao, NaoEncontrado

CATEGORIAS = ["Clássicos", "Especiais", "Brasileiros", "Kits"]


@dataclass
class Produto:
    nome: str
    preco_centavos: int
    descricao: str = ""
    categoria: str = "Clássicos"
    emoji: str = "🧁"
    ativo: bool = True
    id: int | None = None

    def validar(self):
        self.nome = (self.nome or "").strip()[:80]
        self.descricao = (self.descricao or "").strip()[:300]
        self.emoji = (self.emoji or "🧁").strip()[:8] or "🧁"
        if len(self.nome) < 2:
            raise ErroValidacao("Informe o nome do produto (mínimo 2 caracteres).")
        if self.categoria not in CATEGORIAS:
            raise ErroValidacao("Categoria inválida.")
        if not isinstance(self.preco_centavos, int) or not (0 < self.preco_centavos <= 500000):
            raise ErroValidacao("Informe um preço entre R$ 0,01 e R$ 5.000,00.")
        return self

    def to_dict(self):
        return asdict(self)

    @staticmethod
    def preco_de_texto(valor) -> int:
        """Converte '12,90', '1.250,00', 'R$ 7,5' ou 12.9 em centavos."""
        texto = str(valor).replace("R$", "").replace(" ", "").strip()
        if "," in texto:  # formato brasileiro: ponto = milhar, vírgula = decimal
            texto = texto.replace(".", "").replace(",", ".")
        try:
            return round(float(texto) * 100)
        except ValueError:
            raise ErroValidacao("Informe um preço válido, por exemplo 12,90.")


class ProdutoDAO:
    CAMPOS = "id, nome, descricao, categoria, preco_centavos, emoji, ativo"

    def __init__(self, banco):
        self.banco = banco

    @staticmethod
    def _montar(linha):
        linha["ativo"] = bool(linha["ativo"])
        return Produto(**linha)

    def listar_ativos(self):
        linhas = self.banco.consultar(f"SELECT {self.CAMPOS} FROM produto WHERE ativo = ? ORDER BY categoria, nome", (True,))
        return [self._montar(l) for l in linhas]

    def listar_todos(self):
        linhas = self.banco.consultar(f"SELECT {self.CAMPOS} FROM produto ORDER BY ativo DESC, categoria, nome")
        return [self._montar(l) for l in linhas]

    def buscar(self, produto_id: int) -> Produto:
        l = self.banco.consultar_um(f"SELECT {self.CAMPOS} FROM produto WHERE id = ?", (produto_id,))
        if not l:
            raise NaoEncontrado("Produto não encontrado.")
        return self._montar(l)

    def inserir(self, p: Produto) -> Produto:
        p.validar()
        _, r = self.banco.executar(
            "INSERT INTO produto (nome, descricao, categoria, preco_centavos, emoji, ativo) VALUES (?, ?, ?, ?, ?, ?) RETURNING id",
            (p.nome, p.descricao, p.categoria, p.preco_centavos, p.emoji, p.ativo))
        self.banco.commit()
        p.id = r["id"]
        return p

    def atualizar(self, p: Produto) -> Produto:
        p.validar()
        n, _ = self.banco.executar(
            "UPDATE produto SET nome=?, descricao=?, categoria=?, preco_centavos=?, emoji=?, ativo=? WHERE id=?",
            (p.nome, p.descricao, p.categoria, p.preco_centavos, p.emoji, p.ativo, p.id))
        if n == 0:
            raise NaoEncontrado("Produto não encontrado.")
        self.banco.commit()
        return p
