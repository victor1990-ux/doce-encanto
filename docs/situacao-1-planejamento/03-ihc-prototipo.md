# Situação 1 · IHC: telas, mensagens e protótipo

Na PIT I o protótipo era de baixa fidelidade, feito no Figma. Nesta revisão ele virou o **protótipo funcional**: as telas abaixo são capturas do próprio sistema, em um celular de 390 px de largura.

## 1. Mapa conceitual do sistema

```mermaid
mindmap
  root((Doce Encanto))
    Cliente
      Vitrine
        Categorias
        Produtos
      Carrinho
        Quantidade
        Pedido mínimo
      Finalização
        Dados de entrega
        Pagamento na entrega
        Consentimento LGPD
      Acompanhamento
        Código do pedido
        Linha do tempo do status
    Lojista
      Login
      Pedidos
        Filtro por status
        Mudança de status
      Produtos
        Cadastro
        Edição
        Ocultar
      Avaliações dos testes
    Testador
      Formulário de avaliação
        Bug
        Sugestão
        Elogio
        Captura de tela
```

## 2. Mapa de navegação

```mermaid
flowchart LR
    Home["/ Vitrine"] --> Car[Carrinho - painel lateral]
    Car --> Chk[Dados de entrega]
    Chk --> Ok[Pedido confirmado]
    Ok --> Acomp[Acompanhar pedido]
    Home --> Acomp
    Home --> Teste["/teste Formulário de avaliação"]
    Home --> Admin["/admin Login do lojista"]
    Admin --> Ped[Pedidos]
    Admin --> Prod[Produtos]
    Admin --> Fb[Avaliações dos testes]
```

## 3. Telas

| Tela | Captura |
|---|---|
| Vitrine (celular) | ![](../telas/01-vitrine.png) |
| Filtro por categoria | ![](../telas/02-filtro-categoria.png) |
| Carrinho abaixo do pedido mínimo | ![](../telas/03-carrinho-abaixo-minimo.png) |
| Carrinho | ![](../telas/04-carrinho.png) |
| Erro de validação | ![](../telas/05-erro-validacao.png) |
| Dados de entrega | ![](../telas/06-checkout.png) |
| Pedido confirmado | ![](../telas/07-pedido-confirmado.png) |
| Acompanhar pedido | ![](../telas/08-acompanhar-pedido.png) |
| Pedido não encontrado | ![](../telas/09-pedido-nao-encontrado.png) |
| Login com senha errada | ![](../telas/10-login-erro.png) |
| Painel – pedidos | ![](../telas/11-painel-pedidos.png) |
| Painel – status atualizado | ![](../telas/12-status-atualizado.png) |
| Painel – cadastro de produto | ![](../telas/13-cadastro-produto.png) |
| Formulário de teste | ![](../telas/14-formulario-teste.png) |
| Painel – avaliações recebidas | ![](../telas/15-painel-avaliacoes.png) |
| Vitrine (computador) | ![](../telas/16-vitrine-desktop.png) |

## 4. Catálogo de mensagens de erro

Todas as mensagens seguem a mesma regra: dizer **o que está errado** e **como resolver**, em português simples, sem código técnico.

| Situação | Mensagem exibida |
|---|---|
| Nome sem sobrenome | Informe seu nome completo (nome e sobrenome). |
| Telefone inválido | Informe um telefone válido com DDD, por exemplo (11) 91234-5678. |
| Endereço curto | Informe o endereço de entrega com rua, número e bairro. |
| Sem forma de pagamento | Escolha uma forma de pagamento. |
| Sem aceite LGPD | Para finalizar, autorize o uso dos seus dados para a entrega. |
| Abaixo do mínimo | O pedido mínimo é de R$ 20,00. (o botão também mostra "Faltam R$ X para o mínimo") |
| Produto indisponível | O produto '…' está indisponível no momento. |
| Código inexistente | Pedido não encontrado. Confira o código informado. |
| Sem internet | Sem conexão com o servidor. Verifique sua internet e tente novamente. |
| Senha do painel errada | Senha do painel incorreta. |
| Status fora de ordem | Não é possível mudar o pedido de 'recebido' para 'entregue'. |
| Preço inválido (painel) | Informe um preço válido, por exemplo 12,90. |
| Imagem grande demais | A imagem deve ter no máximo 1,5 MB. |
| Erro inesperado | Ocorreu um erro inesperado. Tente novamente em instantes. |

## 5. Heurísticas de Nielsen aplicadas

| Heurística | Onde aparece no sistema |
|---|---|
| Visibilidade do status do sistema | Contador no carrinho, botão "✓ Adicionado", "Enviando…" ao confirmar, linha do tempo do pedido |
| Correspondência com o mundo real | Preços em R$, termos da confeitaria, status em linguagem do cliente ("Saiu para entrega") |
| Controle e liberdade do usuário | Botão "Voltar" no checkout, "−" para remover, fechar o carrinho com Esc ou tocando fora |
| Consistência e padrões | Mesmas cores, botões e mensagens em todas as telas |
| Prevenção de erros | Botão de finalizar desabilitado abaixo do mínimo, máscara de telefone, confirmação antes de cancelar pedido |
| Reconhecimento em vez de memorização | Último código de pedido preenchido automaticamente na busca |
| Flexibilidade e eficiência | Filtro por categoria e filtro por status no painel |
| Design minimalista | Só os campos necessários para entregar o pedido |
| Ajudar a reconhecer e corrigir erros | Catálogo de mensagens acima |
| Ajuda e documentação | Manual de uso no README e dicas nos campos (placeholders) |

## 6. Acessibilidade

- Todos os campos têm `label` associado.
- Os botões de ícone (+, −, ×) têm `aria-label`.
- Mensagens de erro usam `role="alert"`, para serem lidas por leitores de tela.
- Cores com contraste adequado e áreas de toque com pelo menos 30 px.
- Funciona com zoom do navegador e sem precisar de mouse (teclado e Esc).
