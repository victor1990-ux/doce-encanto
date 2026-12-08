# Situação 2 · Arquitetura e tecnologias

## Tecnologias

| Camada | Tecnologia | Por quê |
|---|---|---|
| Front-end | HTML5, CSS3 e JavaScript puro | Leve, sem etapa de build, roda em qualquer navegador |
| Back-end | **Python 3.12 + Flask 3** | Linguagem indicada no desafio. Flask é simples e permite organizar em MVC com *Blueprints* |
| Banco de dados | **PostgreSQL 16** (produção) e SQLite (testes) | SGBD popular e gratuito |
| Driver | psycopg 3 | Driver oficial e atual do PostgreSQL para Python |
| Testes | **pytest** | Padrão de mercado para testes em Python |
| Servidor | gunicorn | Servidor WSGI de produção |
| Hospedagem | Render (aplicação) + Neon (PostgreSQL) | Planos gratuitos e publicação direto do GitHub |
| Versionamento | Git + GitHub | Exigido no desafio |

## Padrão MVC

```mermaid
flowchart LR
    U[Navegador] -- HTTP --> C
    subgraph Controller [app/controllers]
        C[Blueprints Flask<br/>vitrine, pedido, admin, feedback]
    end
    subgraph Model [app/models]
        M[Entidades e regras<br/>Produto, Pedido, ItemPedido, Feedback]
        D[DAOs<br/>ProdutoDAO, PedidoDAO, FeedbackDAO]
    end
    subgraph View [app/views]
        V[Templates HTML<br/>+ CSS + JavaScript]
    end
    C --> M
    C --> D
    D --> B[(PostgreSQL)]
    C -- render_template / JSON --> V
    V --> U
```

| Camada | Pasta | Responsabilidade |
|---|---|---|
| **Model** | `app/models/` | Entidades (dataclasses), regras de negócio (validações, pedido mínimo, máquina de estados) e DAOs (acesso ao banco) |
| **View** | `app/views/templates/` e `app/views/static/` | Telas HTML, estilos e scripts do navegador |
| **Controller** | `app/controllers/` | Rotas HTTP. Recebem a requisição, chamam o Model e devolvem HTML ou JSON |

Outros pontos de organização:
- `app/database.py` – conexão com o banco, a mesma interface para PostgreSQL e SQLite
- `app/__init__.py` – *application factory*, que cria o app, registra os controllers e trata os erros
- `app/schema/` – scripts SQL do projeto físico

## Estrutura de pastas

```
doce-encanto/
├── app/
│   ├── __init__.py              # cria a aplicação e trata erros
│   ├── database.py              # conexão PostgreSQL / SQLite
│   ├── schema/                  # projeto físico (postgres.sql, sqlite.sql)
│   ├── models/                  # MODEL
│   │   ├── produto.py
│   │   ├── pedido.py
│   │   └── feedback.py
│   ├── controllers/             # CONTROLLER
│   │   ├── vitrine_controller.py
│   │   ├── pedido_controller.py
│   │   ├── admin_controller.py
│   │   └── feedback_controller.py
│   └── views/                   # VIEW
│       ├── templates/ (index.html, admin.html, feedback.html)
│       └── static/    (style.css, app.js, admin.js, feedback.js)
├── tests/                       # testes automatizados (pytest)
├── docs/                        # documentação por situação-problema
├── run.py                       # ponto de entrada
├── requirements.txt
└── render.yaml                  # configuração de publicação
```

## API REST

| Método | Rota | Acesso | Descrição |
|---|---|---|---|
| GET | `/` | público | Vitrine |
| GET | `/api/produtos` | público | Produtos ativos |
| POST | `/api/pedidos` | público | Cria pedido |
| GET | `/api/pedidos/<codigo>` | público | Consulta pedido (sem dados pessoais) |
| GET | `/teste` | público | Formulário de avaliação |
| POST | `/api/feedbacks` | público | Envia avaliação |
| GET | `/admin` | público | Tela do painel |
| POST | `/api/admin/login` | senha | Valida a senha |
| GET | `/api/admin/pedidos?status=` | senha | Lista pedidos |
| PATCH | `/api/admin/pedidos/<id>/status` | senha | Muda status |
| GET / POST | `/api/admin/produtos` | senha | Lista / cadastra produto |
| PUT | `/api/admin/produtos/<id>` | senha | Edita ou oculta produto |
| GET | `/api/admin/feedbacks` | senha | Lista avaliações |
| GET | `/saude` | público | Verificação de funcionamento (usada pela hospedagem) |

## Tratamento de erros

- **Regras de negócio** geram `ErroValidacao`, que vira resposta **400** com a mensagem para o usuário.
- **Registros inexistentes** geram `NaoEncontrado`, que vira **404**.
- **Arquivo grande demais** vira **413**.
- **Qualquer erro inesperado** é registrado no log e vira **500** com uma mensagem amigável, sem expor detalhes técnicos.
- No navegador, toda chamada passa pela função `api()`. Ela trata a falta de internet e mostra a mensagem do servidor.
- A gravação do pedido acontece em **transação**: se algo falhar, nada é gravado (rollback).

## Segurança

- O preço é sempre lido do banco. O que vem do navegador é ignorado.
- Todo texto exibido passa pela função `esc()`, que protege contra XSS.
- As consultas SQL usam parâmetros, o que protege contra SQL injection.
- A senha do painel fica em variável de ambiente e é comparada em tempo constante (`hmac.compare_digest`).
- O limite de tamanho das requisições é de 3 MB.
