import re
import secrets
from dataclasses import dataclass, field
from . import ErroValidacao, NaoEncontrado

STATUS = ["recebido", "em_preparo", "saiu_para_entrega", "entregue", "cancelado"]
# transições permitidas (máquina de estados do pedido)
TRANSICOES = {
    "recebido": ["em_preparo", "cancelado"],
    "em_preparo": ["saiu_para_entrega", "cancelado"],
    "saiu_para_entrega": ["entregue"],
    "entregue": [],
    "cancelado": [],
}
PAGAMENTOS = ["pix", "cartao", "dinheiro"]
PEDIDO_MINIMO_CENTAVOS = 2000
MAX_QTD_ITEM = 50


@dataclass
class ItemPedido:
    produto_id: int
    quantidade: int
    nome_produto: str = ""
    preco_unit_centavos: int = 0

    @property
    def subtotal(self):
        return self.quantidade * self.preco_unit_centavos


@dataclass
class Pedido:
    cliente_nome: str
    cliente_telefone: str
    endereco: str
    forma_pagamento: str
    itens: list = field(default_factory=list)
    observacao: str = ""
    status: str = "recebido"
    codigo: str = ""
    total_centavos: int = 0
    id: int | None = None
    criado_em: str = ""

    def validar_dados_cliente(self):
        self.cliente_nome = re.sub(r"\s+", " ", (self.cliente_nome or "").strip())[:80]
        self.cliente_telefone = re.sub(r"\D", "", self.cliente_telefone or "")
        self.endereco = (self.endereco or "").strip()[:200]
        self.observacao = (self.observacao or "").strip()[:300]
        if len(self.cliente_nome) < 3 or " " not in self.cliente_nome:
            raise ErroValidacao("Informe seu nome completo (nome e sobrenome).")
        if len(self.cliente_telefone) not in (10, 11):
            raise ErroValidacao("Informe um telefone válido com DDD, por exemplo (11) 91234-5678.")
        if len(self.endereco) < 8:
            raise ErroValidacao("Informe o endereço de entrega com rua, número e bairro.")
        if self.forma_pagamento not in PAGAMENTOS:
            raise ErroValidacao("Escolha uma forma de pagamento.")
        if not self.itens:
            raise ErroValidacao("Seu carrinho está vazio.")

    def calcular_total(self):
        self.total_centavos = sum(i.subtotal for i in self.itens)
        if self.total_centavos < PEDIDO_MINIMO_CENTAVOS:
            raise ErroValidacao("O pedido mínimo é de R$ 20,00.")
        return self.total_centavos

    def mudar_status(self, novo: str):
        if novo not in STATUS:
            raise ErroValidacao("Status inválido.")
        if novo not in TRANSICOES[self.status]:
            raise ErroValidacao(f"Não é possível mudar o pedido de '{self.status}' para '{novo}'.")
        self.status = novo

    @staticmethod
    def gerar_codigo():
        return "DE-" + secrets.token_hex(3).upper()


class PedidoDAO:
    def __init__(self, banco, produto_dao):
        self.banco = banco
        self.produtos = produto_dao

    def criar(self, pedido: Pedido) -> Pedido:
        pedido.validar_dados_cliente()
        agrupados = {}
        for it in pedido.itens:
            try:
                pid, qtd = int(it.produto_id), int(it.quantidade)
            except (TypeError, ValueError):
                raise ErroValidacao("Item inválido no carrinho.")
            agrupados[pid] = agrupados.get(pid, 0) + qtd
        itens = []
        for pid, qtd in agrupados.items():
            if not 1 <= qtd <= MAX_QTD_ITEM:
                raise ErroValidacao(f"A quantidade de cada sabor deve ficar entre 1 e {MAX_QTD_ITEM}.")
            try:
                prod = self.produtos.buscar(pid)
            except NaoEncontrado:
                raise ErroValidacao("Um dos produtos não está mais disponível.")
            if not prod.ativo:
                raise ErroValidacao(f"O produto '{prod.nome}' está indisponível no momento.")
            # o preço é sempre o do banco, nunca o enviado pelo navegador
            itens.append(ItemPedido(pid, qtd, prod.nome, prod.preco_centavos))
        pedido.itens = itens
        pedido.calcular_total()
        pedido.codigo = Pedido.gerar_codigo()
        try:
            cli = self.banco.consultar_um("SELECT id FROM cliente WHERE telefone = ?", (pedido.cliente_telefone,))
            if cli:
                cliente_id = cli["id"]
                self.banco.executar("UPDATE cliente SET nome = ? WHERE id = ?", (pedido.cliente_nome, cliente_id))
            else:
                _, r = self.banco.executar("INSERT INTO cliente (nome, telefone) VALUES (?, ?) RETURNING id",
                                           (pedido.cliente_nome, pedido.cliente_telefone))
                cliente_id = r["id"]
            _, r = self.banco.executar(
                "INSERT INTO pedido (codigo, cliente_id, endereco_entrega, forma_pagamento, observacao, total_centavos) "
                "VALUES (?, ?, ?, ?, ?, ?) RETURNING id",
                (pedido.codigo, cliente_id, pedido.endereco, pedido.forma_pagamento, pedido.observacao, pedido.total_centavos))
            pedido.id = r["id"]
            for i in itens:
                self.banco.executar(
                    "INSERT INTO item_pedido (pedido_id, produto_id, quantidade, preco_unit_centavos) VALUES (?, ?, ?, ?)",
                    (pedido.id, i.produto_id, i.quantidade, i.preco_unit_centavos))
            self.banco.commit()
        except Exception:
            self.banco.rollback()
            raise
        return pedido

    def _itens(self, pedido_id):
        linhas = self.banco.consultar(
            "SELECT i.produto_id, i.quantidade, p.nome AS nome_produto, i.preco_unit_centavos "
            "FROM item_pedido i JOIN produto p ON p.id = i.produto_id WHERE i.pedido_id = ? ORDER BY i.id", (pedido_id,))
        return [ItemPedido(**l) for l in linhas]

    SELECT = ("SELECT p.id, p.codigo, c.nome AS cliente_nome, c.telefone AS cliente_telefone, "
              "p.endereco_entrega AS endereco, p.forma_pagamento, p.observacao, p.total_centavos, p.status, p.criado_em "
              "FROM pedido p JOIN cliente c ON c.id = p.cliente_id ")

    def _montar(self, l):
        ped = Pedido(**{k: l[k] for k in l})
        ped.itens = self._itens(ped.id)
        return ped

    def buscar_por_codigo(self, codigo: str) -> Pedido:
        codigo = (codigo or "").strip().upper()
        l = self.banco.consultar_um(self.SELECT + "WHERE p.codigo = ?", (codigo,))
        if not l:
            raise NaoEncontrado("Pedido não encontrado. Confira o código informado.")
        return self._montar(l)

    def buscar(self, pedido_id: int) -> Pedido:
        l = self.banco.consultar_um(self.SELECT + "WHERE p.id = ?", (pedido_id,))
        if not l:
            raise NaoEncontrado("Pedido não encontrado.")
        return self._montar(l)

    def listar(self, status: str | None = None):
        if status:
            linhas = self.banco.consultar(self.SELECT + "WHERE p.status = ? ORDER BY p.id DESC", (status,))
        else:
            linhas = self.banco.consultar(self.SELECT + "ORDER BY p.id DESC LIMIT 200")
        return [self._montar(l) for l in linhas]

    def atualizar_status(self, pedido_id: int, novo: str) -> Pedido:
        ped = self.buscar(pedido_id)
        ped.mudar_status(novo)
        self.banco.executar("UPDATE pedido SET status = ? WHERE id = ?", (novo, pedido_id))
        self.banco.commit()
        return ped
