# Situação 1 · Escopo e requisitos (revisão KaiZen da PIT I)

## 1. Contexto

Na PIT I foi elaborada a especificação ágil de um aplicativo de vendas para uma loja de **cupcakes gourmet** (Situação-problema 1). O cliente teve uma experiência ruim com outra empresa, com requisitos mal levantados e um produto com defeitos. Por isso exigiu transparência e validação de cada etapa.

A PIT I entregou 32 histórias de usuário em quatro épicos: vitrine de produtos, fluxo de pedidos, pagamento e logística de entrega. Também entregou a priorização MoSCoW e o mapa de afinidade.

Nesta PIT II o objetivo é **transformar essa especificação em um sistema funcionando**. O nome do sistema passa a ser **Doce Encanto**.

## 2. Ciclo de melhoria contínua (KaiZen): o que mudou em relação à PIT I

| # | Ponto revisado | Situação na PIT I | Ajuste feito na PIT II | Motivo |
|---|---|---|---|---|
| 1 | Escopo | 32 histórias sem recorte de entrega | Definido o **MVP** com as histórias *Must have* | Entregar algo funcional e validável dentro do semestre |
| 2 | Plataforma | "Aplicativo mobile" nativo | **Aplicação web responsiva, mobile-first** | Funciona em qualquer celular sem instalar nada. É mais barata de manter e mais fácil de testar com os colegas |
| 3 | Pagamento | Pagamento online integrado | **Pagamento na entrega** (Pix, cartão na maquininha ou dinheiro) | Integrar um gateway exige contrato e CNPJ. Ficou para a versão 2 |
| 4 | Critérios de aceitação | Texto livre | Formato **Dado / Quando / Então** | Cada critério virou um caso de teste automatizado |
| 5 | Requisitos não funcionais | Genéricos ("ser rápido", "ser seguro") | Com **métrica verificável** (RNF01 a RNF08) | Um requisito não testável não pode ser aceito |
| 6 | Dados pessoais | Não tratados | Consentimento **LGPD** no checkout e dados mínimos expostos | Exigência legal (Lei 13.709/2018) |
| 7 | Integração com a Anvisa | Citada como dependência bloqueante | Reclassificada como *Won't have (agora)* | A loja já possui alvará. Não é requisito de software do MVP |
| 8 | Modelagem de dados | Inexistente | Projeto conceitual, lógico (3FN) e físico + dicionário de dados | Exigido para a construção |
| 9 | Validação com usuários | Só com o cliente | Cliente + **5 testadores** com formulário próprio dentro do sistema (`/teste`) | Validação por pares (Situação 3) |

## 3. Escopo do MVP

### Dentro do escopo
- Vitrine de produtos com filtro por categoria
- Carrinho de compras com quantidade e total em tempo real
- Finalização do pedido com dados de entrega e forma de pagamento
- Código de pedido e tela de acompanhamento do status
- Painel do lojista protegido por senha: pedidos, mudança de status e cadastro/edição de produtos
- Formulário de avaliação para testadores, com envio de captura de tela

### Fora do escopo (próximas versões)
- Pagamento online (gateway), login de cliente com histórico, cupons de desconto, cálculo de frete por CEP, notificação por WhatsApp, avaliações públicas dos produtos

## 4. Atores

| Ator | Descrição |
|---|---|
| **Cliente** | Pessoa que compra cupcakes pelo celular ou computador. Não precisa criar conta |
| **Lojista** | Proprietário(a) da loja. Gerencia pedidos e cardápio |
| **Testador** | Colega de curso ou profissional que avalia o sistema e registra problemas |

## 5. Histórias de usuário do MVP (priorizadas – MoSCoW)

| ID | História | MoSCoW | Épico |
|---|---|---|---|
| HU01 | Como **cliente**, quero ver os cupcakes disponíveis com foto/ícone, descrição e preço, para escolher o que comprar | Must | Vitrine |
| HU02 | Como **cliente**, quero filtrar por categoria, para achar rápido o tipo de cupcake que quero | Should | Vitrine |
| HU03 | Como **cliente**, quero adicionar, aumentar e diminuir itens no carrinho, para montar meu pedido | Must | Pedido |
| HU04 | Como **cliente**, quero informar meus dados de entrega e forma de pagamento, para receber o pedido em casa | Must | Pedido |
| HU05 | Como **cliente**, quero receber um código ao finalizar, para acompanhar meu pedido | Must | Pedido |
| HU06 | Como **cliente**, quero consultar o status do pedido pelo código, para saber quando vai chegar | Must | Logística |
| HU07 | Como **lojista**, quero acessar um painel com senha, para que só eu gerencie a loja | Must | Gestão |
| HU08 | Como **lojista**, quero ver os pedidos e filtrar por status, para organizar a produção | Must | Gestão |
| HU09 | Como **lojista**, quero avançar o status do pedido (em preparo → saiu para entrega → entregue) ou cancelar, para manter o cliente informado | Must | Logística |
| HU10 | Como **lojista**, quero cadastrar, editar e ocultar produtos, para manter o cardápio atualizado | Must | Gestão |
| HU11 | Como **testador**, quero registrar erros e sugestões com captura de tela, para ajudar a corrigir o sistema | Must | Qualidade |

## 6. Critérios de aceitação (Dado / Quando / Então)

**HU03 – Carrinho**
- *Dado* que o carrinho está vazio, *quando* o cliente toca em "Adicionar", *então* o contador do carrinho passa a mostrar 1.
- *Dado* um item com quantidade 1, *quando* o cliente toca em "−", *então* o item sai do carrinho.
- *Dado* um total abaixo de R$ 20,00, *quando* o cliente abre o carrinho, *então* o botão de finalizar fica desabilitado e informa quanto falta.

**HU04 – Finalização**
- *Dado* um nome sem sobrenome, *quando* o cliente confirma, *então* aparece "Informe seu nome completo (nome e sobrenome)".
- *Dado* um telefone com menos de 10 dígitos, *quando* o cliente confirma, *então* aparece uma mensagem pedindo DDD.
- *Dado* que o consentimento LGPD não foi marcado, *quando* o cliente confirma, *então* o pedido não é enviado.
- *Dado* que alguém altere o preço pelo navegador, *quando* o pedido é gravado, *então* o sistema usa o preço do banco de dados.

**HU05/HU06 – Código e acompanhamento**
- *Dado* um pedido válido, *quando* é confirmado, *então* o sistema gera um código no formato `DE-XXXXXX`.
- *Dado* um código inexistente, *quando* o cliente busca, *então* aparece "Pedido não encontrado. Confira o código informado."
- *Dado* um pedido, *quando* consultado pelo cliente, *então* telefone e endereço **não** são exibidos.

**HU09 – Status**
- *Dado* um pedido "Recebido", *quando* o lojista tenta marcar "Entregue" direto, *então* o sistema recusa (não pode pular etapas).
- *Dado* um pedido "Entregue", *então* ele não pode mais ser cancelado.

**HU10 – Produtos**
- *Dado* um produto oculto, *então* ele não aparece na vitrine e não pode ser comprado.
- *Dado* um preço "12,90", *quando* salvo, *então* é gravado como 1290 centavos.

## 7. Requisitos funcionais

| ID | Requisito | HU |
|---|---|---|
| RF01 | Listar produtos ativos agrupados por categoria | HU01, HU02 |
| RF02 | Manter carrinho no navegador, mesmo se a página for recarregada | HU03 |
| RF03 | Validar dados do cliente no navegador **e** no servidor | HU04 |
| RF04 | Exigir pedido mínimo de R$ 20,00 e no máximo 50 unidades por sabor | HU03, HU04 |
| RF05 | Gerar código único de pedido | HU05 |
| RF06 | Consultar pedido por código sem expor dados pessoais | HU06 |
| RF07 | Autenticar o lojista por senha | HU07 |
| RF08 | Listar e filtrar pedidos por status | HU08 |
| RF09 | Controlar transições de status (máquina de estados) | HU09 |
| RF10 | Cadastrar, editar e ocultar produtos | HU10 |
| RF11 | Receber avaliações de testadores com imagem de até 1,5 MB | HU11 |

## 8. Requisitos não funcionais (com métrica)

| ID | Requisito | Como verificar |
|---|---|---|
| RNF01 | Usabilidade: layout legível de 360 px (celular) até 1920 px (desktop) | Teste visual em 390 px e 1280 px (ver `docs/telas`) |
| RNF02 | Desempenho: a vitrine responde em menos de 2 s em 4G | Ferramentas do navegador (aba Rede) |
| RNF03 | Segurança: preços sempre calculados no servidor | Teste automatizado `test_preco_vem_do_banco_e_nao_do_navegador` |
| RNF04 | Segurança: todo texto exibido é escapado (proteção contra XSS) | Revisão de código (`esc()` no front-end) |
| RNF05 | Privacidade (LGPD): consentimento obrigatório e dado mínimo exposto | Testes `test_pedido_sem_aceite_lgpd` e `test_criar_e_consultar_pedido` |
| RNF06 | Confiabilidade: gravação do pedido em transação (tudo ou nada) | Código em `PedidoDAO.criar` (commit/rollback) |
| RNF07 | Manutenibilidade: arquitetura MVC e cobertura por testes automatizados | 55 testes com pytest |
| RNF08 | Mensagens de erro claras, em português, dizendo como corrigir | Catálogo de mensagens (ver IHC) |

## 9. Priorização MoSCoW (backlog completo)

| Must have (MVP) | Should have | Could have | Won't have (agora) |
|---|---|---|---|
| HU01, HU03 a HU11 | HU02 (filtro), máscara de telefone | Cupons, frete por CEP | Pagamento online, app nativo, integração Anvisa, login de cliente |
