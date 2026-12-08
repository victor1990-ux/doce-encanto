"""Conexão com o banco de dados.

Produção: PostgreSQL (variável de ambiente DATABASE_URL).
Desenvolvimento e testes automatizados: SQLite (arquivo local ou memória).
Os models escrevem SQL com o marcador "?" e esta camada adapta para cada SGBD.
"""
import os
import sqlite3
from pathlib import Path

try:
    import psycopg
    from psycopg.rows import dict_row
except ImportError:  # psycopg só é obrigatório quando DATABASE_URL aponta para PostgreSQL
    psycopg = None

SCHEMAS = Path(__file__).parent / "schema"


class Banco:
    def __init__(self, url: str):
        self.url = url
        self.postgres = url.startswith(("postgres://", "postgresql://"))
        if self.postgres:
            if psycopg is None:
                raise RuntimeError("Instale o psycopg para usar PostgreSQL: pip install psycopg[binary]")
            self.conn = psycopg.connect(url, row_factory=dict_row, autocommit=False)
        else:
            caminho = url.replace("sqlite:///", "") or ":memory:"
            if caminho != ":memory:":
                Path(caminho).parent.mkdir(parents=True, exist_ok=True)
            self.conn = sqlite3.connect(caminho, check_same_thread=False)
            self.conn.row_factory = lambda c, r: {d[0]: r[i] for i, d in enumerate(c.description)}
            self.conn.execute("PRAGMA foreign_keys = ON")

    def _sql(self, sql: str) -> str:
        return sql.replace("?", "%s") if self.postgres else sql

    def consultar(self, sql, params=()):
        cur = self.conn.cursor()
        cur.execute(self._sql(sql), params)
        linhas = cur.fetchall()
        cur.close()
        return [self._normalizar(l) for l in linhas]

    def consultar_um(self, sql, params=()):
        r = self.consultar(sql, params)
        return r[0] if r else None

    def executar(self, sql, params=()):
        """Executa INSERT/UPDATE/DELETE. Retorna (linhas_afetadas, linha_retornada)."""
        cur = self.conn.cursor()
        cur.execute(self._sql(sql), params)
        retorno = None
        if cur.description:
            row = cur.fetchone()
            retorno = self._normalizar(row) if row else None
        afetadas = cur.rowcount
        cur.close()
        return afetadas, retorno

    def commit(self):
        self.conn.commit()

    def rollback(self):
        self.conn.rollback()

    @staticmethod
    def _normalizar(linha):
        return {k: (v.isoformat(sep=" ", timespec="seconds") if hasattr(v, "isoformat") else v) for k, v in linha.items()}

    def criar_estrutura(self):
        arquivo = SCHEMAS / ("postgres.sql" if self.postgres else "sqlite.sql")
        script = arquivo.read_text(encoding="utf-8")
        if self.postgres:
            # trava para que vários processos do gunicorn não criem/populem ao mesmo tempo
            with self.conn.cursor() as cur:
                cur.execute("SELECT pg_advisory_xact_lock(20260001)")
                cur.execute(script)
        else:
            self.conn.executescript(script)
        if self.consultar_um("SELECT COUNT(*) AS n FROM produto")["n"] == 0:
            self._popular()  # faz o commit e libera a trava
        else:
            self.commit()

    def _popular(self):
        produtos = [
            ("Red Velvet", "Massa aveludada de cacau com cobertura de cream cheese.", "Clássicos", 1290, "❤️"),
            ("Chocolate Belga", "Massa de chocolate 54% com ganache e raspas de chocolate.", "Clássicos", 1190, "🍫"),
            ("Baunilha com Frutas Vermelhas", "Massa de baunilha com geleia artesanal de frutas vermelhas.", "Clássicos", 1190, "🍓"),
            ("Limão Siciliano", "Massa cítrica com curd de limão e merengue maçaricado.", "Especiais", 1390, "🍋"),
            ("Doce de Leite com Flor de Sal", "Recheio de doce de leite e toque de flor de sal.", "Especiais", 1390, "🧂"),
            ("Pistache", "Massa amanteigada com creme de pistache e pistaches torrados.", "Especiais", 1590, "💚"),
            ("Cenoura com Brigadeiro", "O clássico brasileiro em versão cupcake.", "Brasileiros", 1090, "🥕"),
            ("Prestígio", "Massa de chocolate com recheio cremoso de coco.", "Brasileiros", 1190, "🥥"),
            ("Caixa Degustação (6 un.)", "Seis sabores sortidos escolhidos pela confeiteira.", "Kits", 6490, "🎁"),
        ]
        for p in produtos:
            self.executar("INSERT INTO produto (nome, descricao, categoria, preco_centavos, emoji) VALUES (?, ?, ?, ?, ?)", p)
        self.commit()


def url_padrao() -> str:
    url = os.environ.get("DATABASE_URL")
    if url:
        return url
    return "sqlite:///" + str(Path(__file__).resolve().parent.parent / "instance" / "doce_encanto.db")
