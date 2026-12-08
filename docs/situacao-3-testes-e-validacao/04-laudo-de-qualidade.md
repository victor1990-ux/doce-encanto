# Laudo de Qualidade – Doce Encanto

| Item | Descrição |
|---|---|
| Sistema | Doce Encanto – venda de cupcakes gourmet, versão 1.2 (MVP) |
| Ambiente | Render (aplicação) + PostgreSQL. Celulares Android/iOS e computador |
| Escopo | Vitrine, carrinho, finalização, acompanhamento, painel do lojista e formulário de teste |
| Severidade | **Alta**: impede concluir uma compra ou gerenciar a loja. **Média**: atrapalha, mas existe alternativa. **Baixa**: visual ou texto |

## 1. Defeitos encontrados na verificação interna (antes da entrega aos testadores)

| ID | Problema encontrado | Severidade | Correção realizada | Status |
|---|---|---|---|---|
| D01 | Em celulares de 390 px, o botão "Adicionar" dos cards ficava cortado na borda da tela | Média | Rodapé do card com quebra de linha e botão em largura total no celular (`style.css`) | ✅ Corrigido |
| D02 | No painel, a tabela de pedidos ficava espremida no celular e os botões de status saíam da tela | Média | Lista de pedidos refeita em cartões responsivos, com botões "Marcar: …" (`admin.js`, `admin.html`) | ✅ Corrigido |
| D03 | O telefone do cliente aparecia sem formatação no painel (11912345678) | Baixa | Função `fone()` formata como (11) 91234-5678 | ✅ Corrigido |
| D04 | O navegador registrava erro 404 ao buscar o ícone da aba (favicon) | Baixa | Incluído `favicon.svg` em todas as páginas | ✅ Corrigido |

**Evidências**

| | Antes | Depois |
|---|---|---|
| D01 | ![](evidencias/D01-antes.png) | ![](evidencias/D01-depois.png) |
| D02 | ![](evidencias/D02-antes.png) | ![](evidencias/D02-depois.png) |

### 1.1 Testes exploratórios com personas (simulados)

Detalhes em [06-testes-exploratorios-com-personas.md](06-testes-exploratorios-com-personas.md). Estes testes foram simulados pelo desenvolvedor e não contam como testes dos colegas.

| ID | Problema encontrado | Severidade | Correção realizada | Status |
|---|---|---|---|---|
| PS01 | Limite de 50 unidades por sabor travava sem aviso | Baixa | Mensagem explicando o limite | ✅ Corrigido |
| PS02 | Preço "1.250,00" recusado no painel | Média | Conversão do formato brasileiro e limite de R$ 5.000 | ✅ Corrigido |
| PS03 | Foco do teclado ficava atrás do carrinho aberto | Média | Foco movido para dentro do carrinho e devolvido ao fechar | ✅ Corrigido |
| PS04 | Campos de texto sem limite de caracteres visível | Baixa | `maxlength` e contador de caracteres | ✅ Corrigido |

## 2. Defeitos e sugestões dos testadores

*Preencher com o que chegar pelo formulário `/teste` e pelos laudos individuais. Registre tudo, inclusive o que não for corrigido, explicando o motivo.*

| ID | Testador | Problema / sugestão | Severidade | Decisão e correção | Status |
|---|---|---|---|---|---|
| T01 | | | | | |
| T02 | | | | | |
| T03 | | | | | |
| T04 | | | | | |
| T05 | | | | | |

## 3. Conclusão

*Preencher ao final:* quantos defeitos foram encontrados, quantos foram corrigidos, quais ficaram para a próxima versão (e por quê), e se o sistema está apto para uso.
