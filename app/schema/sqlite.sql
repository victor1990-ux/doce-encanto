-- Mesma estrutura do postgres.sql, adaptada ao SQLite (uso local e testes automatizados)

CREATE TABLE IF NOT EXISTS produto (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    nome            VARCHAR(80)  NOT NULL,
    descricao       VARCHAR(300) NOT NULL DEFAULT '',
    categoria       VARCHAR(40)  NOT NULL DEFAULT 'Clássicos',
    preco_centavos  INTEGER      NOT NULL CHECK (preco_centavos > 0),
    emoji           VARCHAR(8)   NOT NULL DEFAULT '🧁',
    ativo           BOOLEAN      NOT NULL DEFAULT 1,
    criado_em       TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS cliente (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    nome        VARCHAR(80)  NOT NULL,
    telefone    VARCHAR(11)  NOT NULL UNIQUE,
    criado_em   TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS pedido (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    codigo            CHAR(9)      NOT NULL UNIQUE,
    cliente_id        INTEGER      NOT NULL REFERENCES cliente(id),
    endereco_entrega  VARCHAR(200) NOT NULL,
    forma_pagamento   VARCHAR(10)  NOT NULL CHECK (forma_pagamento IN ('pix','cartao','dinheiro')),
    observacao        VARCHAR(300) NOT NULL DEFAULT '',
    total_centavos    INTEGER      NOT NULL CHECK (total_centavos > 0),
    status            VARCHAR(20)  NOT NULL DEFAULT 'recebido'
                      CHECK (status IN ('recebido','em_preparo','saiu_para_entrega','entregue','cancelado')),
    criado_em         TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS item_pedido (
    id                   INTEGER PRIMARY KEY AUTOINCREMENT,
    pedido_id            INTEGER NOT NULL REFERENCES pedido(id) ON DELETE CASCADE,
    produto_id           INTEGER NOT NULL REFERENCES produto(id),
    quantidade           INTEGER NOT NULL CHECK (quantidade BETWEEN 1 AND 50),
    preco_unit_centavos  INTEGER NOT NULL CHECK (preco_unit_centavos > 0)
);

CREATE TABLE IF NOT EXISTS feedback (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    testador    VARCHAR(80)  NOT NULL,
    tipo        VARCHAR(10)  NOT NULL CHECK (tipo IN ('bug','sugestao','elogio')),
    tela        VARCHAR(40)  NOT NULL,
    descricao   VARCHAR(1000) NOT NULL,
    imagem      TEXT,
    criado_em   TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_pedido_status   ON pedido(status);
CREATE INDEX IF NOT EXISTS idx_item_pedido_ped ON item_pedido(pedido_id);
