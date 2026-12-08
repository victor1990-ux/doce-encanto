# 🧁 Doce Encanto

Aplicação web de vendas de **cupcakes gourmet**: vitrine, carrinho, pedido com código de acompanhamento, painel do lojista e formulário de avaliação para testadores.

Projeto Integrador Transdisciplinar em Engenharia de Software II, Cruzeiro do Sul Virtual.
**Aluno:** Victor Bernardes Santiago

| | |
|---|---|
| 🌐 **Sistema em funcionamento** | https://doce-encanto-yvcx.onrender.com |
| 🎥 **Vídeo narrado (Situação 2)** | `COLE AQUI O LINK` |
| 🎥 **Vídeo das correções (Situação 3)** | `COLE AQUI O LINK` |

![Vitrine](docs/telas/16-vitrine-desktop.png)

## Tecnologias

- **Back-end:** Python 3.12 + Flask, padrão **MVC**
- **Front-end:** HTML, CSS e JavaScript
- **Banco de dados:** PostgreSQL (produção) e SQLite (testes)
- **Testes:** pytest, com 55 testes unitários e de integração
- **Hospedagem:** Render + Neon

## Documentação por situação-problema

| Situação | Documento |
|---|---|
| **1 – Planejamento (KaiZen)** | [Escopo e requisitos](docs/situacao-1-planejamento/01-escopo-e-requisitos.md) · [UML](docs/situacao-1-planejamento/02-modelagem-uml.md) · [IHC e telas](docs/situacao-1-planejamento/03-ihc-prototipo.md) · [Banco de dados e dicionário](docs/situacao-1-planejamento/04-banco-de-dados.md) · [Revisão por pares](docs/situacao-1-planejamento/05-revisao-por-pares.md) |
| **2 – Desenvolvimento** | [Arquitetura MVC](docs/situacao-2-desenvolvimento/01-arquitetura-mvc.md) · [Manual de uso](docs/situacao-2-desenvolvimento/02-manual-de-uso.md) · [Testes automatizados](docs/situacao-2-desenvolvimento/03-testes-automatizados.md) · [Publicação](docs/situacao-2-desenvolvimento/04-publicacao.md) · [Roteiro do vídeo](docs/situacao-2-desenvolvimento/05-roteiro-video-narrado.md) |
| **3 – Testes e validação** | [Plano de testes](docs/situacao-3-testes-e-validacao/01-plano-de-testes.md) · [Roteiro para testadores](docs/situacao-3-testes-e-validacao/02-roteiro-para-testadores.md) · [Modelo de laudo](docs/situacao-3-testes-e-validacao/03-modelo-laudo-do-testador.md) · [Laudo de qualidade](docs/situacao-3-testes-e-validacao/04-laudo-de-qualidade.md) · [Testes com personas](docs/situacao-3-testes-e-validacao/06-testes-exploratorios-com-personas.md) · [Roteiro do vídeo final](docs/situacao-3-testes-e-validacao/05-roteiro-video-final.md) |

## Como rodar

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run.py          # http://localhost:5000  (painel: /admin, senha padrão doce123)
pytest                 # executa os testes
```

| Variável | Uso |
|---|---|
| `DATABASE_URL` | Conexão PostgreSQL. Sem ela, usa SQLite local |
| `ADMIN_SENHA` | Senha do painel do lojista |

## Estrutura

```
app/models/        → Model (entidades, regras de negócio, DAOs)
app/controllers/   → Controller (rotas HTTP)
app/views/         → View (HTML, CSS, JavaScript)
app/schema/        → scripts SQL do banco
tests/             → testes automatizados
docs/              → documentação por situação-problema
```

Histórico de versões em [CHANGELOG.md](CHANGELOG.md).
