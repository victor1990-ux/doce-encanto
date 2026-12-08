// Front-end da vitrine: listagem, carrinho, finalização e acompanhamento do pedido
const $ = (s) => document.querySelector(s);
const brl = (c) => (c / 100).toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' });
const esc = (t) => String(t ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const NOMES_STATUS = { recebido: 'Recebido', em_preparo: 'Em preparo', saiu_para_entrega: 'Saiu para entrega', entregue: 'Entregue', cancelado: 'Cancelado' };
const ORDEM = ['recebido', 'em_preparo', 'saiu_para_entrega', 'entregue'];

let produtos = [];
let categoria = 'Todos';
let carrinho = carregarCarrinho();

function carregarCarrinho() {
  try { return JSON.parse(localStorage.getItem('carrinho') || '{}'); } catch { return {}; }
}
function salvarCarrinho() {
  try { localStorage.setItem('carrinho', JSON.stringify(carrinho)); } catch { /* navegação privada */ }
  atualizarBadge();
}

async function api(url, opcoes = {}) {
  let resp;
  try {
    resp = await fetch(url, { headers: { 'Content-Type': 'application/json' }, ...opcoes });
  } catch {
    throw new Error('Sem conexão com o servidor. Verifique sua internet e tente novamente.');
  }
  const dados = await resp.json().catch(() => ({}));
  if (!resp.ok) throw new Error(dados.erro || 'Algo deu errado. Tente novamente.');
  return dados;
}

// ---------- Vitrine ----------
async function carregarProdutos() {
  try {
    produtos = await api('/api/produtos');
    // remove do carrinho itens que saíram do cardápio
    for (const id of Object.keys(carrinho)) if (!produtos.find((p) => p.id == id)) delete carrinho[id];
    salvarCarrinho();
    montarFiltros();
    montarVitrine();
  } catch (e) {
    $('#vitrine').innerHTML = `<div class="aviso erro">Não foi possível carregar o cardápio. ${esc(e.message)} <button class="btn peq" onclick="carregarProdutos()">Tentar de novo</button></div>`;
  }
}

function montarFiltros() {
  const cats = ['Todos', ...new Set(produtos.map((p) => p.categoria))];
  $('#filtros').innerHTML = cats.map((c) => `<button class="chip ${c === categoria ? 'ativo' : ''}" role="tab" aria-selected="${c === categoria}" data-cat="${esc(c)}">${esc(c)}</button>`).join('');
  $('#filtros').querySelectorAll('.chip').forEach((b) => b.onclick = () => { categoria = b.dataset.cat; montarFiltros(); montarVitrine(); });
}

function montarVitrine() {
  const lista = produtos.filter((p) => categoria === 'Todos' || p.categoria === categoria);
  if (!lista.length) { $('#vitrine').innerHTML = '<p class="vazio">Nenhum produto nesta categoria.</p>'; return; }
  $('#vitrine').innerHTML = lista.map((p) => `
    <article class="card">
      <div class="emoji" aria-hidden="true">${esc(p.emoji)}</div>
      <span class="cat">${esc(p.categoria)}</span>
      <h3>${esc(p.nome)}</h3>
      <p>${esc(p.descricao)}</p>
      <div class="rodape"><span class="preco">${brl(p.preco_centavos)}</span>
        <button class="btn peq" data-add="${p.id}" aria-label="Adicionar ${esc(p.nome)} ao carrinho">Adicionar</button></div>
    </article>`).join('');
  $('#vitrine').querySelectorAll('[data-add]').forEach((b) => b.onclick = () => adicionar(b.dataset.add, b));
}

function adicionar(id, botao) {
  if ((carrinho[id] || 0) >= 50) { avisoLimite(); return; }
  carrinho[id] = (carrinho[id] || 0) + 1;
  salvarCarrinho();
  if (botao) { const t = botao.textContent; botao.textContent = '✓ Adicionado'; botao.disabled = true; setTimeout(() => { botao.textContent = t; botao.disabled = false; }, 900); }
}

function avisoLimite() {
  const alvo = $('#avisoCarrinho');
  if (alvo) { alvo.innerHTML = '<div class="aviso erro" role="alert" style="margin-top:8px">O limite é de 50 unidades por sabor. Para encomendas maiores, fale com a loja.</div>'; }
  else alert('O limite é de 50 unidades por sabor.');
}

// ---------- Carrinho ----------
const itensCarrinho = () => Object.entries(carrinho).map(([id, q]) => ({ p: produtos.find((x) => x.id == id), q })).filter((i) => i.p);
const totalCarrinho = () => itensCarrinho().reduce((s, i) => s + i.p.preco_centavos * i.q, 0);

function atualizarBadge() {
  $('#qtdCarrinho').textContent = Object.values(carrinho).reduce((a, b) => a + b, 0);
}

function montarCarrinho() {
  const itens = itensCarrinho();
  $('#itensCarrinho').innerHTML = itens.length ? itens.map(({ p, q }) => `
    <div class="item-car">
      <span style="font-size:1.6rem" aria-hidden="true">${esc(p.emoji)}</span>
      <div class="info"><strong>${esc(p.nome)}</strong><br><small>${brl(p.preco_centavos)} cada</small></div>
      <div class="qtd">
        <button data-menos="${p.id}" aria-label="Diminuir">−</button><span aria-live="polite">${q}</span><button data-mais="${p.id}" aria-label="Aumentar">+</button>
      </div>
    </div>`).join('') : '<p class="vazio">Seu carrinho está vazio. Que tal um Red Velvet? 🧁</p>';
  $('#itensCarrinho').querySelectorAll('[data-menos]').forEach((b) => b.onclick = () => { const id = b.dataset.menos; carrinho[id]--; if (carrinho[id] <= 0) delete carrinho[id]; salvarCarrinho(); montarCarrinho(); });
  $('#itensCarrinho').querySelectorAll('[data-mais]').forEach((b) => b.onclick = () => { adicionar(b.dataset.mais); montarCarrinho(); });
  const total = totalCarrinho();
  if (!itens.some(({ q }) => q >= 50)) $('#avisoCarrinho').innerHTML = '';
  $('#totalCarrinho').textContent = brl(total);
  $('#irCheckout').disabled = total < 2000;
  $('#irCheckout').textContent = total === 0 ? 'Finalizar pedido' : total < 2000 ? `Faltam ${brl(2000 - total)} para o mínimo` : 'Finalizar pedido';
}

function mostrarEtapa(etapa) {
  ['etapaCarrinho', 'etapaCheckout', 'etapaSucesso'].forEach((e) => $('#' + e).classList.toggle('oculto', e !== etapa));
  $('#tituloGaveta').textContent = { etapaCarrinho: 'Seu carrinho', etapaCheckout: 'Dados para entrega', etapaSucesso: 'Pedido confirmado' }[etapa];
  if (etapa === 'etapaCheckout') $('#nome').focus();
  if (etapa === 'etapaSucesso') $('#novoPedido').focus();
}

function abrirCarrinho() {
  montarCarrinho(); mostrarEtapa('etapaCarrinho');
  $('#painelCarrinho').classList.add('aberto'); $('#painelCarrinho').setAttribute('aria-hidden', 'false');
  $('#fecharCarrinho').focus();
}
function fecharCarrinho() {
  if (!$('#painelCarrinho').classList.contains('aberto')) return;
  $('#painelCarrinho').classList.remove('aberto'); $('#painelCarrinho').setAttribute('aria-hidden', 'true');
  $('#abrirCarrinho').focus();
}

// máscara de telefone (99) 99999-9999
function mascaraTelefone(v) {
  const d = v.replace(/\D/g, '').slice(0, 11);
  if (d.length <= 2) return d.length ? `(${d}` : '';
  if (d.length <= 6) return `(${d.slice(0, 2)}) ${d.slice(2)}`;
  if (d.length <= 10) return `(${d.slice(0, 2)}) ${d.slice(2, 6)}-${d.slice(6)}`;
  return `(${d.slice(0, 2)}) ${d.slice(2, 7)}-${d.slice(7)}`;
}

function erroCheckout(msg) {
  $('#erroCheckout').innerHTML = msg ? `<div class="aviso erro" role="alert" style="margin-top:10px">${esc(msg)}</div>` : '';
}

async function confirmarPedido(ev) {
  ev.preventDefault();
  erroCheckout('');
  const dados = {
    nome: $('#nome').value, telefone: $('#telefone').value, endereco: $('#endereco').value,
    forma_pagamento: $('#pagamento').value, observacao: $('#observacao').value, aceite_lgpd: $('#lgpd').checked,
    itens: Object.entries(carrinho).map(([produto_id, quantidade]) => ({ produto_id: Number(produto_id), quantidade })),
  };
  // validação no navegador (o servidor valida de novo)
  if (dados.nome.trim().split(/\s+/).length < 2) return erroCheckout('Informe seu nome completo (nome e sobrenome).');
  const tel = dados.telefone.replace(/\D/g, '');
  if (tel.length < 10) return erroCheckout('Informe um telefone válido com DDD.');
  if (dados.endereco.trim().length < 8) return erroCheckout('Informe o endereço com rua, número e bairro.');
  if (!dados.forma_pagamento) return erroCheckout('Escolha uma forma de pagamento.');
  if (!dados.aceite_lgpd) return erroCheckout('Para finalizar, autorize o uso dos seus dados para a entrega.');

  const btn = $('#confirmar');
  btn.disabled = true; btn.textContent = 'Enviando…';
  try {
    const r = await api('/api/pedidos', { method: 'POST', body: JSON.stringify(dados) });
    carrinho = {}; salvarCarrinho();
    try { localStorage.setItem('ultimoPedido', r.codigo); } catch {}
    $('#codigoGerado').textContent = r.codigo;
    $('#etapaCheckout').reset();
    mostrarEtapa('etapaSucesso');
  } catch (e) {
    erroCheckout(e.message);
  } finally {
    btn.disabled = false; btn.textContent = 'Confirmar pedido';
  }
}

// ---------- Acompanhar pedido ----------
async function buscarPedido(codigo) {
  const alvo = $('#resultadoPedido');
  alvo.innerHTML = '<p class="vazio">Buscando…</p>';
  try {
    const p = await api('/api/pedidos/' + encodeURIComponent(codigo.trim()));
    const idx = ORDEM.indexOf(p.status);
    const etapas = p.status === 'cancelado'
      ? '<span class="etapa cancelado">Pedido cancelado</span>'
      : ORDEM.map((s, i) => `<span class="etapa ${i <= idx ? 'feita' : ''}">${NOMES_STATUS[s]}</span>`).join('');
    alvo.innerHTML = `
      <p style="margin:12px 0 4px">Olá, <strong>${esc(p.cliente)}</strong>! Pedido <strong>${esc(p.codigo)}</strong></p>
      <div class="etapas">${etapas}</div>
      <ul>${p.itens.map((i) => `<li>${i.quantidade}× ${esc(i.nome_produto)} – ${brl(i.preco_unit_centavos * i.quantidade)}</li>`).join('')}</ul>
      <p class="total"><span>Total</span><span>${brl(p.total_centavos)}</span></p>`;
  } catch (e) {
    alvo.innerHTML = `<div class="aviso erro" role="alert">${esc(e.message)}</div>`;
  }
}

// ---------- Eventos ----------
$('#abrirCarrinho').onclick = abrirCarrinho;
$('#fecharCarrinho').onclick = fecharCarrinho;
$('#painelCarrinho').onclick = (e) => { if (e.target.id === 'painelCarrinho') fecharCarrinho(); };
document.addEventListener('keydown', (e) => { if (e.key === 'Escape') fecharCarrinho(); });
$('#irCheckout').onclick = () => { erroCheckout(''); $('#totalCheckout').textContent = brl(totalCarrinho()); mostrarEtapa('etapaCheckout'); };
$('#voltarCarrinho').onclick = () => { montarCarrinho(); mostrarEtapa('etapaCarrinho'); };
$('#etapaCheckout').onsubmit = confirmarPedido;
$('#telefone').oninput = (e) => { e.target.value = mascaraTelefone(e.target.value); };
$('#novoPedido').onclick = () => { fecharCarrinho(); };
$('#formAcompanhar').onsubmit = (e) => { e.preventDefault(); buscarPedido($('#codigoBusca').value); };

try { const u = localStorage.getItem('ultimoPedido'); if (u) $('#codigoBusca').value = u; } catch {}
atualizarBadge();
carregarProdutos();
