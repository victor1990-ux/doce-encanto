# Situação 2 · Testes automatizados (pytest)

O projeto tem **55 testes automatizados**:

- **Testes unitários** (`tests/test_models.py`): verificam as regras de negócio dos Models sem precisar de banco.
- **Testes de integração** (`tests/test_api.py`): chamam as rotas HTTP de verdade (Controller → Model → banco) e conferem as respostas.

## Como executar

```bash
pip install -r requirements.txt
pytest                      # usa SQLite em memória
```

Para rodar os mesmos testes contra um PostgreSQL real:

```bash
TEST_DATABASE_URL="postgresql://usuario:senha@host/banco" pytest
```

## Resultado da última execução

Os 55 testes passaram em SQLite e em PostgreSQL 16.

```
55 passed in 0.28s
```

## Lista de testes

| Arquivo | Teste | Resultado |
|---|---|---|
| test_api.py | `test_pagina_inicial` | ✅ passou |
| test_api.py | `test_lista_produtos` | ✅ passou |
| test_api.py | `test_saude` | ✅ passou |
| test_api.py | `test_criar_e_consultar_pedido` | ✅ passou |
| test_api.py | `test_preco_vem_do_banco_e_nao_do_navegador` | ✅ passou |
| test_api.py | `test_itens_repetidos_sao_agrupados` | ✅ passou |
| test_api.py | `test_pedido_sem_aceite_lgpd` | ✅ passou |
| test_api.py | `test_pedido_abaixo_do_minimo` | ✅ passou |
| test_api.py | `test_pedido_com_produto_inexistente` | ✅ passou |
| test_api.py | `test_pedido_com_quantidade_exagerada` | ✅ passou |
| test_api.py | `test_pedido_sem_json` | ✅ passou |
| test_api.py | `test_consultar_pedido_inexistente` | ✅ passou |
| test_api.py | `test_mesmo_cliente_nao_duplica_cadastro` | ✅ passou |
| test_api.py | `test_painel_exige_senha` | ✅ passou |
| test_api.py | `test_fluxo_completo_de_status` | ✅ passou |
| test_api.py | `test_filtro_de_status` | ✅ passou |
| test_api.py | `test_cadastrar_editar_e_ocultar_produto` | ✅ passou |
| test_api.py | `test_produto_oculto_nao_pode_ser_comprado` | ✅ passou |
| test_api.py | `test_cadastro_de_produto_invalido` | ✅ passou |
| test_api.py | `test_editar_produto_inexistente` | ✅ passou |
| test_api.py | `test_enviar_feedback_com_imagem` | ✅ passou |
| test_api.py | `test_feedback_invalido` | ✅ passou |
| test_api.py | `test_pagina_do_formulario_de_teste` | ✅ passou |
| test_api.py | `test_rota_inexistente_retorna_json` | ✅ passou |
| test_models.py | `test_produto_valido` | ✅ passou |
| test_models.py | `test_produto_preco_invalido[0]` | ✅ passou |
| test_models.py | `test_produto_preco_invalido[-100]` | ✅ passou |
| test_models.py | `test_produto_preco_invalido[500001]` | ✅ passou |
| test_models.py | `test_produto_nome_curto` | ✅ passou |
| test_models.py | `test_produto_categoria_invalida` | ✅ passou |
| test_models.py | `test_conversao_de_preco[12,90-1290]` | ✅ passou |
| test_models.py | `test_conversao_de_preco[R$` | ✅ passou |
7,5-750]
| test_models.py | `test_conversao_de_preco[15-1500]` | ✅ passou |
| test_models.py | `test_conversao_de_preco[0.99-99]` | ✅ passou |
| test_models.py | `test_conversao_de_preco[1.250,00-125000]` | ✅ passou |
| test_models.py | `test_conversao_de_preco[R$` | ✅ passou |
1.000,50-100050]
| test_models.py | `test_conversao_de_preco_invalido` | ✅ passou |
| test_models.py | `test_pedido_normaliza_telefone_e_nome` | ✅ passou |
| test_models.py | `test_pedido_dados_invalidos[cliente_nome-Maria-nome` | ✅ passou |
completo]
| test_models.py | `test_pedido_dados_invalidos[cliente_telefone-1234-telefone]` | ✅ passou |
| test_models.py | `test_pedido_dados_invalidos[endereco-Rua-endere\xe7o]` | ✅ passou |
| test_models.py | `test_pedido_dados_invalidos[forma_pagamento-boleto-pagamento]` | ✅ passou |
| test_models.py | `test_pedido_dados_invalidos[itens-valor4-carrinho]` | ✅ passou |
| test_models.py | `test_total_do_pedido` | ✅ passou |
| test_models.py | `test_pedido_minimo` | ✅ passou |
| test_models.py | `test_fluxo_de_status_valido` | ✅ passou |
| test_models.py | `test_nao_pode_pular_etapa_de_status` | ✅ passou |
| test_models.py | `test_pedido_entregue_nao_pode_ser_cancelado` | ✅ passou |
| test_models.py | `test_codigo_do_pedido` | ✅ passou |
| test_models.py | `test_feedback_valido` | ✅ passou |
| test_models.py | `test_feedback_invalido[testador-Jo]` | ✅ passou |
| test_models.py | `test_feedback_invalido[tipo-outro]` | ✅ passou |
| test_models.py | `test_feedback_invalido[tela-Inexistente]` | ✅ passou |
| test_models.py | `test_feedback_invalido[descricao-ruim]` | ✅ passou |
| test_models.py | `test_feedback_rejeita_arquivo_que_nao_e_imagem` | ✅ passou |

## Mapeamento critério de aceitação → teste

| Critério / requisito | Teste |
|---|---|
| Pedido mínimo de R$ 20 | `test_pedido_minimo`, `test_pedido_abaixo_do_minimo` |
| Preço vem do banco (RNF03) | `test_preco_vem_do_banco_e_nao_do_navegador` |
| LGPD (RNF05) | `test_pedido_sem_aceite_lgpd`, `test_criar_e_consultar_pedido` |
| Não pular etapas de status | `test_nao_pode_pular_etapa_de_status`, `test_fluxo_completo_de_status` |
| Produto oculto não pode ser comprado | `test_produto_oculto_nao_pode_ser_comprado` |
| Painel exige senha | `test_painel_exige_senha` |
| Formulário de teste aceita imagem | `test_enviar_feedback_com_imagem` |
| Erros tratados retornam JSON | `test_pedido_sem_json`, `test_rota_inexistente_retorna_json` |
