# Situação 1 · Modelagem UML (revisada)

Os diagramas estão em Mermaid, e o GitHub mostra o desenho direto nesta página.

**Melhorias em relação à PIT I:**
- O diagrama de classes ganhou a camada de persistência (DAOs).
- Foram incluídos os diagramas de sequência, de atividades e de estados do pedido.
- O ator *Testador* passou a fazer parte do diagrama de casos de uso.

## 1. Diagrama de casos de uso

```mermaid
flowchart LR
    Cliente([👤 Cliente])
    Lojista([👩‍🍳 Lojista])
    Testador([🧪 Testador])

    subgraph Sistema Doce Encanto
        UC1(Consultar vitrine)
        UC2(Filtrar por categoria)
        UC3(Gerenciar carrinho)
        UC4(Finalizar pedido)
        UC5(Acompanhar pedido)
        UC6(Autenticar no painel)
        UC7(Gerenciar pedidos)
        UC8(Atualizar status do pedido)
        UC9(Gerenciar produtos)
        UC10(Registrar avaliação de teste)
        UC11(Consultar avaliações)
        UC12(Validar dados de entrega)
    end

    Cliente --- UC1
    Cliente --- UC3
    Cliente --- UC4
    Cliente --- UC5
    UC1 -. extend .-> UC2
    UC4 -. include .-> UC12
    Lojista --- UC6
    Lojista --- UC7
    Lojista --- UC9
    Lojista --- UC11
    UC7 -. include .-> UC6
    UC7 -. extend .-> UC8
    UC9 -. include .-> UC6
    UC11 -. include .-> UC6
    Testador --- UC10
    Testador --- UC1
```

### Especificação do caso de uso principal – UC4 Finalizar pedido

| Item | Descrição |
|---|---|
| Ator | Cliente |
| Pré-condição | Carrinho com total ≥ R$ 20,00 |
| Fluxo principal | 1. Cliente toca em "Finalizar pedido". 2. Sistema exibe o formulário de entrega. 3. Cliente informa nome, telefone, endereço, pagamento e aceite LGPD. 4. Sistema valida os dados no navegador. 5. Sistema envia o pedido ao servidor, que valida de novo, recalcula o total com os preços do banco e grava em transação. 6. Sistema exibe o código do pedido. |
| Fluxo alternativo A1 | Dados inválidos no passo 4 ou 5: o sistema mostra a mensagem do erro e mantém o que foi digitado |
| Fluxo alternativo A2 | Produto ficou indisponível: o sistema informa qual produto e não grava o pedido |
| Fluxo de exceção E1 | Sem conexão: aparece "Sem conexão com o servidor. Verifique sua internet e tente novamente." |
| Pós-condição | Pedido gravado com status "recebido" e carrinho esvaziado |

## 2. Diagrama de classes (domínio + persistência, padrão MVC)

```mermaid
classDiagram
    direction LR
    class Produto {
        +int id
        +str nome
        +str descricao
        +str categoria
        +int preco_centavos
        +str emoji
        +bool ativo
        +validar() Produto
        +preco_de_texto(valor)$ int
    }
    class Cliente {
        +int id
        +str nome
        +str telefone
    }
    class Pedido {
        +int id
        +str codigo
        +str endereco
        +str forma_pagamento
        +str observacao
        +int total_centavos
        +str status
        +validar_dados_cliente()
        +calcular_total() int
        +mudar_status(novo)
        +gerar_codigo()$ str
    }
    class ItemPedido {
        +int produto_id
        +int quantidade
        +int preco_unit_centavos
        +subtotal() int
    }
    class Feedback {
        +int id
        +str testador
        +str tipo
        +str tela
        +str descricao
        +str imagem
        +validar() Feedback
    }
    class ProdutoDAO {
        +listar_ativos() list
        +listar_todos() list
        +buscar(id) Produto
        +inserir(p) Produto
        +atualizar(p) Produto
    }
    class PedidoDAO {
        +criar(pedido) Pedido
        +buscar(id) Pedido
        +buscar_por_codigo(codigo) Pedido
        +listar(status) list
        +atualizar_status(id, novo) Pedido
    }
    class FeedbackDAO {
        +inserir(f) Feedback
        +listar() list
    }
    class Banco {
        +consultar(sql, params) list
        +executar(sql, params)
        +commit()
        +rollback()
    }

    Cliente "1" --> "0..*" Pedido : faz
    Pedido "1" *-- "1..*" ItemPedido : contém
    ItemPedido "0..*" --> "1" Produto : refere-se a
    PedidoDAO ..> Pedido
    PedidoDAO --> ProdutoDAO : consulta preços
    ProdutoDAO ..> Produto
    FeedbackDAO ..> Feedback
    ProdutoDAO --> Banco
    PedidoDAO --> Banco
    FeedbackDAO --> Banco
```

## 3. Diagrama de sequência – Finalizar pedido

```mermaid
sequenceDiagram
    actor C as Cliente
    participant V as View (app.js)
    participant Ctl as PedidoController
    participant M as Pedido (Model)
    participant DAO as PedidoDAO
    participant DB as PostgreSQL

    C->>V: Preenche dados e toca em "Confirmar pedido"
    V->>V: Valida campos (nome, telefone, endereço, pagamento, LGPD)
    alt dados inválidos
        V-->>C: Mostra mensagem de erro
    else dados válidos
        V->>Ctl: POST /api/pedidos (JSON)
        Ctl->>M: cria Pedido + itens
        Ctl->>DAO: criar(pedido)
        DAO->>M: validar_dados_cliente()
        DAO->>DB: SELECT preço de cada produto
        DAO->>M: calcular_total() (mínimo R$ 20)
        DAO->>DB: BEGIN, INSERT cliente/pedido/itens, COMMIT
        alt erro de regra de negócio
            DAO-->>Ctl: ErroValidacao
            Ctl-->>V: 400 {erro}
            V-->>C: Mostra mensagem
        else sucesso
            DAO-->>Ctl: pedido com código
            Ctl-->>V: 201 {codigo, total}
            V-->>C: "Pedido recebido! Código DE-XXXXXX"
        end
    end
```

## 4. Diagrama de atividades – Jornada de compra

```mermaid
flowchart TD
    A((Início)) --> B[Abrir a loja]
    B --> C[Ver vitrine]
    C --> D{Filtrar categoria?}
    D -- sim --> E[Escolher categoria] --> F
    D -- não --> F[Adicionar cupcake ao carrinho]
    F --> G{Quer mais itens?}
    G -- sim --> C
    G -- não --> H[Abrir carrinho]
    H --> I{Total ≥ R$ 20?}
    I -- não --> C
    I -- sim --> J[Preencher dados de entrega]
    J --> K{Dados válidos?}
    K -- não --> L[Ver mensagem de erro] --> J
    K -- sim --> M[Pedido gravado]
    M --> N[Receber código do pedido]
    N --> O[Acompanhar status]
    O --> P((Fim))
```

## 5. Diagrama de estados – Pedido

```mermaid
stateDiagram-v2
    [*] --> recebido : cliente confirma
    recebido --> em_preparo : lojista inicia
    recebido --> cancelado : lojista cancela
    em_preparo --> saiu_para_entrega : lojista despacha
    em_preparo --> cancelado : lojista cancela
    saiu_para_entrega --> entregue : entrega concluída
    entregue --> [*]
    cancelado --> [*]
```

A máquina de estados está implementada em `app/models/pedido.py` (dicionário `TRANSICOES`). Ela é verificada pelos testes `test_fluxo_de_status_valido`, `test_nao_pode_pular_etapa_de_status` e `test_pedido_entregue_nao_pode_ser_cancelado`.
