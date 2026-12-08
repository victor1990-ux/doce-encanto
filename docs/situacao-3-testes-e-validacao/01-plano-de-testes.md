# Situação 3 · Plano e registro de testes (verificação e validação)

| Tipo | Pergunta | Como foi feito |
|---|---|---|
| **Verificação** | O sistema foi construído **certo**? | 55 testes automatizados (pytest) + testes de sistema no navegador, roteiro abaixo |
| **Validação** | Foi construído o sistema **certo**? | 5 testadores usando o sistema publicado e registrando em `/teste` |

## 1. Testes de sistema (ponta a ponta, no navegador)

Executados em um navegador Chromium automatizado (Playwright), em tela de celular (390 × 844) e de computador (1280 × 800), com o sistema rodando sobre PostgreSQL. As capturas de cada passo estão em [`docs/telas`](../telas).

| ID | Caso de teste | Passos | Resultado esperado | Resultado obtido | Evidência |
|---|---|---|---|---|---|
| CT01 | Carregar vitrine | Abrir `/` | 9 produtos em cards, com preço | ✅ Conforme | 01-vitrine.png |
| CT02 | Filtrar categoria | Tocar em "Especiais" | Só produtos da categoria | ✅ Conforme | 02-filtro-categoria.png |
| CT03 | Pedido mínimo | Adicionar 1 Red Velvet e abrir o carrinho | Botão desabilitado: "Faltam R$ 7,10 para o mínimo" | ✅ Conforme | 03-carrinho-abaixo-minimo.png |
| CT04 | Alterar quantidade | Tocar em "+" | Quantidade 2, total R$ 25,80 | ✅ Conforme | 04-carrinho.png |
| CT05 | Validar nome | Nome "Maria" e confirmar | Mensagem pedindo nome completo | ✅ Conforme | 05-erro-validacao.png |
| CT06 | Máscara de telefone | Digitar 11912345678 | Exibe (11) 91234-5678 | ✅ Conforme | 06-checkout.png |
| CT07 | Finalizar pedido | Preencher tudo e confirmar | Código DE-XXXXXX e carrinho vazio | ✅ Conforme | 07-pedido-confirmado.png |
| CT08 | Acompanhar pedido | Buscar pelo código | Linha do tempo em "Recebido" | ✅ Conforme | 08-acompanhar-pedido.png |
| CT09 | Código inexistente | Buscar DE-000000 | "Pedido não encontrado…" | ✅ Conforme | 09-pedido-nao-encontrado.png |
| CT10 | Senha errada | Login com senha inválida | "Senha do painel incorreta." | ✅ Conforme | 10-login-erro.png |
| CT11 | Listar pedidos | Login correto | Pedido criado aparece no topo | ✅ Conforme | 11-painel-pedidos.png |
| CT12 | Mudar status | "Marcar: Em preparo" | Status atualizado e próximo passo oferecido | ✅ Conforme | 12-status-atualizado.png |
| CT13 | Cadastrar produto | Nutella, R$ 14,90 | "Produto cadastrado." e aparece na vitrine | ✅ Conforme | 13-cadastro-produto.png |
| CT14 | Enviar avaliação | Preencher `/teste` | "Avaliação enviada. Obrigado!" | ✅ Conforme | 14-formulario-teste.png |
| CT15 | Ver avaliações | Aba "Avaliações dos testes" | Avaliação enviada listada | ✅ Conforme | 15-painel-avaliacoes.png |
| CT16 | Layout desktop | Abrir em 1280 px | Grade com 4 colunas | ✅ Conforme | 16-vitrine-desktop.png |

## 2. Testes automatizados

Ver [`../situacao-2-desenvolvimento/03-testes-automatizados.md`](../situacao-2-desenvolvimento/03-testes-automatizados.md): 55 testes, todos passando em SQLite e em PostgreSQL.

## 3. Testes exploratórios com personas (simulados)

Antes da validação com os colegas, 5 personas simuladas exercitaram o sistema (21 verificações). Foram encontrados 4 defeitos, todos corrigidos e retestados. Ver [06-testes-exploratorios-com-personas.md](06-testes-exploratorios-com-personas.md).

## 4. Testes de aceitação com usuários (validação por pares)

- **Testadores:** 5 colegas de curso ou profissionais da área.
- **Onde:** sistema publicado no Render.
- **Como:** os testadores seguem o [roteiro](02-roteiro-para-testadores.md) e registram cada achado no formulário `/teste`. Ao final, cada um preenche o [laudo individual](03-modelo-laudo-do-testador.md).
- **Critério de aceite:** nenhum defeito de severidade **Alta** em aberto.
