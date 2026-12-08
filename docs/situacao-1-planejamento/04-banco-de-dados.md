# Situação 1 · Projeto de banco de dados

**SGBD escolhido: PostgreSQL 16.** É gratuito, de código aberto e um dos bancos mais usados no mercado, com suporte nativo nas principais hospedagens (Render, Neon, AWS, Azure).

Para rodar localmente e nos testes automatizados, o mesmo modelo também roda em SQLite. Assim qualquer pessoa clona o repositório e executa os testes sem instalar um servidor de banco.

## 1. Projeto conceitual (Modelo Entidade-Relacionamento)

```mermaid
erDiagram
    CLIENTE ||--o{ PEDIDO : "faz"
    PEDIDO ||--|{ ITEM_PEDIDO : "contém"
    PRODUTO ||--o{ ITEM_PEDIDO : "aparece em"

    CLIENTE {
        int id PK
        string nome
        string telefone UK
    }
    PEDIDO {
        int id PK
        string codigo UK
        int cliente_id FK
        string endereco_entrega
        string forma_pagamento
        string status
        int total_centavos
    }
    ITEM_PEDIDO {
        int id PK
        int pedido_id FK
        int produto_id FK
        int quantidade
        int preco_unit_centavos
    }
    PRODUTO {
        int id PK
        string nome
        string categoria
        int preco_centavos
        bool ativo
    }
    FEEDBACK {
        int id PK
        string testador
        string tipo
        string tela
        string descricao
        text imagem
    }
```

**Regras de negócio do modelo**
- Um cliente pode fazer vários pedidos. Ele é identificado pelo telefone, sem precisar de senha.
- Um pedido tem pelo menos um item. Cada item se refere a um único produto.
- O preço do produto é **copiado** para o item no momento da compra (`preco_unit_centavos`). Assim, se o lojista mudar o preço depois, o valor dos pedidos antigos continua correto.
- Produto nunca é apagado, só ocultado (`ativo = false`). Isso preserva o histórico dos pedidos.
- A entidade FEEDBACK é independente. Ela guarda as avaliações dos testadores (Situação 3).

## 2. Projeto lógico normalizado

**Esquema relacional**

```
PRODUTO     (id, nome, descricao, categoria, preco_centavos, emoji, ativo, criado_em)
CLIENTE     (id, nome, telefone, criado_em)
PEDIDO      (id, codigo, cliente_id → CLIENTE.id, endereco_entrega, forma_pagamento,
             observacao, total_centavos, status, criado_em)
ITEM_PEDIDO (id, pedido_id → PEDIDO.id, produto_id → PRODUTO.id, quantidade, preco_unit_centavos)
FEEDBACK    (id, testador, tipo, tela, descricao, imagem, criado_em)
```

**Normalização**

| Forma normal | Como foi atendida |
|---|---|
| **1FN** – valores atômicos, sem grupos repetidos | Os itens do pedido, que na PIT I ficavam como lista dentro do pedido, foram para a tabela ITEM_PEDIDO. Cada coluna guarda um único valor |
| **2FN** – sem dependência parcial da chave | Todas as tabelas têm chave primária simples (`id`). Não existe chave composta, então não há dependência parcial |
| **3FN** – sem dependência transitiva | Os dados do cliente (nome, telefone) saíram do pedido e foram para CLIENTE. No pedido fica só `cliente_id`. O nome do produto não é repetido no item: é obtido por junção com PRODUTO |

**Desnormalizações conscientes**
- `pedido.total_centavos` pode ser calculado a partir dos itens. Mesmo assim é gravado para a listagem do painel ser rápida e para servir de registro do valor cobrado.
- `item_pedido.preco_unit_centavos` registra o preço histórico (ver regras acima).

## 3. Projeto físico

O script completo de criação está em [`app/schema/postgres.sql`](../../app/schema/postgres.sql). Ele é executado automaticamente quando a aplicação inicia (`CREATE TABLE IF NOT EXISTS`).

Restrições implementadas no banco, como segunda barreira além das validações do código:
- `CHECK (preco_centavos > 0)`, `CHECK (quantidade BETWEEN 1 AND 50)`, `CHECK (total_centavos > 0)`
- `CHECK (forma_pagamento IN ('pix','cartao','dinheiro'))`
- `CHECK (status IN ('recebido','em_preparo','saiu_para_entrega','entregue','cancelado'))`
- `UNIQUE (pedido.codigo)` e `UNIQUE (cliente.telefone)`
- Chaves estrangeiras com `ON DELETE CASCADE` de ITEM_PEDIDO para PEDIDO
- Índices: `idx_pedido_status` (filtro do painel) e `idx_item_pedido_ped` (busca dos itens de um pedido)

Valores em dinheiro são guardados em **centavos (inteiro)**, para não haver erro de arredondamento de ponto flutuante.

## 4. Dicionário de dados

### Tabela `produto`
| Coluna | Tipo | Nulo | Padrão | Restrição | Descrição |
|---|---|---|---|---|---|
| id | SERIAL | Não | automático | PK | Identificador do produto |
| nome | VARCHAR(80) | Não | – | mín. 2 caracteres | Nome exibido na vitrine |
| descricao | VARCHAR(300) | Não | '' | – | Descrição do sabor |
| categoria | VARCHAR(40) | Não | 'Clássicos' | Clássicos, Especiais, Brasileiros ou Kits | Agrupamento na vitrine |
| preco_centavos | INTEGER | Não | – | > 0 | Preço atual em centavos (1290 = R$ 12,90) |
| emoji | VARCHAR(8) | Não | '🧁' | – | Ícone exibido no card |
| ativo | BOOLEAN | Não | TRUE | – | FALSE oculta o produto da vitrine |
| criado_em | TIMESTAMP | Não | CURRENT_TIMESTAMP | – | Data de cadastro |

### Tabela `cliente`
| Coluna | Tipo | Nulo | Padrão | Restrição | Descrição |
|---|---|---|---|---|---|
| id | SERIAL | Não | automático | PK | Identificador do cliente |
| nome | VARCHAR(80) | Não | – | nome e sobrenome | Nome completo |
| telefone | VARCHAR(11) | Não | – | UNIQUE, 10 ou 11 dígitos | Telefone com DDD, só números |
| criado_em | TIMESTAMP | Não | CURRENT_TIMESTAMP | – | Primeiro pedido |

### Tabela `pedido`
| Coluna | Tipo | Nulo | Padrão | Restrição | Descrição |
|---|---|---|---|---|---|
| id | SERIAL | Não | automático | PK | Identificador interno |
| codigo | CHAR(9) | Não | – | UNIQUE, formato DE-XXXXXX | Código informado ao cliente |
| cliente_id | INTEGER | Não | – | FK → cliente.id | Quem fez o pedido |
| endereco_entrega | VARCHAR(200) | Não | – | mín. 8 caracteres | Endereço da entrega |
| forma_pagamento | VARCHAR(10) | Não | – | pix, cartao, dinheiro | Pagamento na entrega |
| observacao | VARCHAR(300) | Não | '' | – | Observação do cliente |
| total_centavos | INTEGER | Não | – | > 0, mín. 2000 (regra de negócio) | Valor total cobrado |
| status | VARCHAR(20) | Não | 'recebido' | ver diagrama de estados | Situação do pedido |
| criado_em | TIMESTAMP | Não | CURRENT_TIMESTAMP | – | Data/hora do pedido |

### Tabela `item_pedido`
| Coluna | Tipo | Nulo | Padrão | Restrição | Descrição |
|---|---|---|---|---|---|
| id | SERIAL | Não | automático | PK | Identificador do item |
| pedido_id | INTEGER | Não | – | FK → pedido.id (CASCADE) | Pedido a que pertence |
| produto_id | INTEGER | Não | – | FK → produto.id | Produto comprado |
| quantidade | INTEGER | Não | – | entre 1 e 50 | Unidades do sabor |
| preco_unit_centavos | INTEGER | Não | – | > 0 | Preço no momento da compra |

### Tabela `feedback`
| Coluna | Tipo | Nulo | Padrão | Restrição | Descrição |
|---|---|---|---|---|---|
| id | SERIAL | Não | automático | PK | Identificador da avaliação |
| testador | VARCHAR(80) | Não | – | mín. 3 caracteres | Nome de quem testou |
| tipo | VARCHAR(10) | Não | – | bug, sugestao, elogio | Tipo de avaliação |
| tela | VARCHAR(40) | Não | – | lista fixa de telas | Tela avaliada |
| descricao | VARCHAR(1000) | Não | – | mín. 10 caracteres | O que foi feito e o que aconteceu |
| imagem | TEXT | Sim | NULL | PNG/JPG/WEBP até 1,5 MB (base64) | Captura de tela do problema |
| criado_em | TIMESTAMP | Não | CURRENT_TIMESTAMP | – | Data/hora do envio |
