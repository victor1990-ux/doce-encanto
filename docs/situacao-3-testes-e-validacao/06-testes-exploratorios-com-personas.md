# Situação 3 · Testes exploratórios com personas (simulados)

> **Importante:** estes testes foram **simulados** pelo desenvolvedor, antes de entregar o sistema aos colegas. Cada persona representa um perfil de usuário diferente, e os passos foram executados de forma automatizada no navegador (Playwright), sobre PostgreSQL.
> Eles **não substituem** os testes de aceitação com os 5 colegas, registrados no documento da atividade e na seção 2 do [laudo de qualidade](04-laudo-de-qualidade.md). O objetivo foi achar e corrigir defeitos antes da validação real.

## Personas

| ID | Persona | Perfil | Foco do teste |
|---|---|---|---|
| P1 | **Dona Cida**, 62 anos | Pouca familiaridade com celular, tela pequena (360 px), telefone fixo | Clareza das mensagens, pedido mínimo, legibilidade |
| P2 | **Lucas**, 24 anos | Apressado, compra no celular entre um compromisso e outro | Toque duplo, recarregar a página, quantidades grandes |
| P3 | **Bruna**, 29 anos | Desenvolvedora curiosa, testa os limites do sistema | Segurança: XSS, adulteração de preço, SQL injection |
| P4 | **Seu Jorge**, 50 anos | Dono da loja, digita preços "do jeito brasileiro" | Painel: cadastro de produto, cancelamento, filtros |
| P5 | **Rafael**, 35 anos | Usa só o teclado e às vezes leitor de tela | Acessibilidade: foco, tecla Esc, limites dos campos |

## Resultado da primeira rodada

| Persona | Verificação | Resultado |
|---|---|---|
| P1 | Botão de finalizar bloqueado abaixo do mínimo, mostrando "Faltam R$ 7,10" | ✅ |
| P1 | Máscara para telefone fixo (11) 2555-1234 | ✅ |
| P1 | Mensagem clara quando não marca a autorização LGPD | ✅ |
| P1 | Pedido concluído com espaços extras no nome | ✅ |
| P1 | Fonte da descrição dos produtos com 14 px ou mais | ✅ |
| P2 | Carrinho continua após recarregar a página | ✅ |
| P2 | Toque duplo em "Confirmar" não duplica o pedido | ✅ |
| P2 | Ao passar de 50 unidades, a quantidade travava **sem nenhum aviso** | ❌ **PS01** |
| P3 | Preço adulterado pelo navegador é ignorado | ✅ |
| P3 | Quantidade negativa recusada | ✅ |
| P3 | SQL injection no produto e no código do pedido recusados | ✅ |
| P3 | Scripts digitados no nome/endereço não executam no painel (XSS) | ✅ |
| P4 | Preço "1.250,00" (com ponto de milhar) era **recusado** como inválido | ❌ **PS02** |
| P4 | Preço "4.5" aceito | ✅ |
| P4 | Cancelamento com confirmação e filtro por cancelados | ✅ |
| P5 | Ao abrir o carrinho pelo teclado, o foco **continuava atrás** do painel | ❌ **PS03** |
| P5 | Esc fecha o carrinho | ✅ |
| P5 | Campos de texto **não informavam o limite** de caracteres | ❌ **PS04** |

**Resumo:** 21 verificações, 17 aprovadas e 4 defeitos encontrados.

## Correções

| ID | Defeito | Severidade | Correção | Arquivos |
|---|---|---|---|---|
| PS01 | Limite de 50 unidades sem aviso | Baixa | Aviso "O limite é de 50 unidades por sabor. Para encomendas maiores, fale com a loja." | `app.js`, `index.html` |
| PS02 | Preço com ponto de milhar recusado | Média | Conversão entende o formato brasileiro (ponto = milhar, vírgula = decimal). Limite de preço ampliado para R$ 5.000 por causa de encomendas grandes. Novos testes unitários | `produto.py`, `test_models.py` |
| PS03 | Foco do teclado fora do carrinho | Média | Ao abrir, o foco vai para o botão fechar. Em cada etapa vai para o primeiro campo. Ao fechar, volta ao botão do carrinho | `app.js` |
| PS04 | Campos sem limite visível | Baixa | `maxlength` em todos os campos de texto e contador "0 / 1000" no formulário de avaliação | `index.html`, `feedback.html`, `admin.html`, `feedback.js` |

## Segunda rodada (reteste)

As 21 verificações foram executadas de novo depois das correções: **21 de 21 aprovadas**. Os 55 testes automatizados também passaram em SQLite e em PostgreSQL.
