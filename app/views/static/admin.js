// Painel do lojista: pedidos, produtos e avaliações dos testes
const $ = (s) => document.querySelector(s);
const brl = (c) => (c / 100).toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' });
const esc = (t) => String(t ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const NOMES = { recebido: 'Recebido', em_preparo: 'Em preparo', saiu_para_entrega: 'Saiu para entrega', entregue: 'Entregue', cancelado: 'Cancelado' };
const PROXIMOS = { recebido: ['em_preparo', 'cancelado'], em_preparo: ['saiu_para_entrega', 'cancelado'], saiu_para_entrega: ['entregue'], entregue: [], cancelado: [] };
const fone = (t) => t.length === 11 ? `(${t.slice(0,2)}) ${t.slice(2,7)}-${t.slice(7)}` : `(${t.slice(0,2)}) ${t.slice(2,6)}-${t.slice(6)}`;
const PAG = { pix: 'Pix', cartao: 'Cartão', dinheiro: 'Dinheiro' };
let senha = sessionStorage.getItem('senhaAdmin') || '';
let produtos = [];

async function api(url, opcoes = {}) {
  let r;
  try {
    r = await fetch(url, { ...opcoes, headers: { 'Content-Type': 'application/json', 'X-Admin-Senha': senha } });
  } catch { throw new Error('Sem conexão com o servidor.'); }
  const d = await r.json().catch(() => ({}));
  if (r.status === 401) { sair(); throw new Error(d.erro || 'Sessão expirada.'); }
  if (!r.ok) throw new Error(d.erro || 'Erro ao processar a solicitação.');
  return d;
}
const aviso = (alvo, msg, tipo = 'erro') => { $(alvo).innerHTML = msg ? `<div class="aviso ${tipo}" role="alert" style="margin:8px 0">${esc(msg)}</div>` : ''; };

// ---------- Login ----------
$('#formLogin').onsubmit = async (e) => {
  e.preventDefault();
  senha = $('#senha').value;
  try {
    await api('/api/admin/login', { method: 'POST' });
    sessionStorage.setItem('senhaAdmin', senha);
    entrar();
  } catch (err) { aviso('#erroLogin', err.message); }
};
function entrar() {
  $('#telaLogin').classList.add('oculto'); $('#telaPainel').classList.remove('oculto'); $('#sair').classList.remove('oculto');
  carregarPedidos();
}
function sair() {
  senha = ''; sessionStorage.removeItem('senhaAdmin');
  $('#telaLogin').classList.remove('oculto'); $('#telaPainel').classList.add('oculto'); $('#sair').classList.add('oculto');
}
$('#sair').onclick = sair;

// ---------- Abas ----------
document.querySelectorAll('[data-aba]').forEach((b) => b.onclick = () => {
  document.querySelectorAll('[data-aba]').forEach((x) => x.classList.toggle('ativo', x === b));
  ['pedidos', 'produtos', 'feedbacks'].forEach((a) => $('#aba' + a[0].toUpperCase() + a.slice(1)).classList.toggle('oculto', a !== b.dataset.aba));
  ({ pedidos: carregarPedidos, produtos: carregarProdutos, feedbacks: carregarFeedbacks })[b.dataset.aba]();
});

// ---------- Pedidos ----------
async function carregarPedidos() {
  aviso('#msgPedidos', '');
  try {
    const st = $('#filtroStatus').value;
    const lista = await api('/api/admin/pedidos' + (st ? '?status=' + st : ''));
    $('#listaPedidos').innerHTML = lista.length ? lista.map((p) => `
      <article class="pedido-card">
        <div class="cab"><strong>${esc(p.codigo)}</strong><span class="tag">${NOMES[p.status]}</span></div>
        <small>${esc(p.criado_em)}</small>
        <p style="margin:8px 0 4px"><strong>${esc(p.cliente_nome)}</strong> · ${esc(fone(p.cliente_telefone))}<br><small>${esc(p.endereco)}</small>${p.observacao ? `<br><small>Obs.: ${esc(p.observacao)}</small>` : ''}</p>
        <p style="margin:4px 0">${p.itens.map((i) => `${i.quantidade}× ${esc(i.nome_produto)}`).join(' · ')}</p>
        <p style="margin:4px 0"><strong>${brl(p.total_centavos)}</strong> <small>– ${PAG[p.forma_pagamento]} na entrega</small></p>
        ${PROXIMOS[p.status].length ? `<div class="acoes">${PROXIMOS[p.status].map((s) => `<button class="btn peq ${s === 'cancelado' ? 'sec' : ''}" data-id="${p.id}" data-st="${s}">${s === 'cancelado' ? 'Cancelar' : 'Marcar: ' + NOMES[s]}</button>`).join('')}</div>` : ''}
      </article>`).join('') : '<p class="vazio">Nenhum pedido encontrado.</p>';
    $('#listaPedidos').querySelectorAll('[data-st]').forEach((b) => b.onclick = () => mudarStatus(b.dataset.id, b.dataset.st));
  } catch (e) { aviso('#msgPedidos', e.message); }
}
async function mudarStatus(id, status) {
  if (status === 'cancelado' && !confirm('Cancelar este pedido? Esta ação não pode ser desfeita.')) return;
  try {
    await api(`/api/admin/pedidos/${id}/status`, { method: 'PATCH', body: JSON.stringify({ status }) });
    aviso('#msgPedidos', `Status atualizado para "${NOMES[status]}".`, 'ok');
    setTimeout(carregarPedidos, 600);
  } catch (e) { aviso('#msgPedidos', e.message); }
}
$('#filtroStatus').onchange = carregarPedidos;
$('#atualizar').onclick = carregarPedidos;

// ---------- Produtos ----------
async function carregarProdutos() {
  try {
    produtos = await api('/api/admin/produtos');
    $('#listaProdutos').innerHTML = produtos.map((p) => `
      <tr><td style="font-size:1.4rem">${esc(p.emoji)}</td><td><strong>${esc(p.nome)}</strong><br><small class="col-desc">${esc(p.descricao)}</small></td>
      <td>${esc(p.categoria)}</td><td>${brl(p.preco_centavos)}</td>
      <td><span class="tag">${p.ativo ? 'Disponível' : 'Oculto'}</span></td>
      <td><button class="btn sec peq" data-editar="${p.id}">Editar</button></td></tr>`).join('');
    $('#listaProdutos').querySelectorAll('[data-editar]').forEach((b) => b.onclick = () => editar(Number(b.dataset.editar)));
  } catch (e) { aviso('#msgProduto', e.message); }
}
function editar(id) {
  const p = produtos.find((x) => x.id === id);
  $('#prodId').value = p.id; $('#prodNome').value = p.nome; $('#prodEmoji').value = p.emoji;
  $('#prodDescricao').value = p.descricao; $('#prodCategoria').value = p.categoria;
  $('#prodPreco').value = (p.preco_centavos / 100).toFixed(2).replace('.', ','); $('#prodAtivo').checked = p.ativo;
  $('#tituloForm').textContent = 'Editar produto'; aviso('#msgProduto', '');
  $('#formProduto').scrollIntoView({ behavior: 'smooth' });
}
function limpar() { $('#formProduto').reset(); $('#prodId').value = ''; $('#prodEmoji').value = '🧁'; $('#tituloForm').textContent = 'Novo produto'; }
$('#cancelarEdicao').onclick = () => { limpar(); aviso('#msgProduto', ''); };
$('#formProduto').onsubmit = async (e) => {
  e.preventDefault();
  const id = $('#prodId').value;
  const corpo = { nome: $('#prodNome').value, emoji: $('#prodEmoji').value, descricao: $('#prodDescricao').value,
    categoria: $('#prodCategoria').value, preco: $('#prodPreco').value, ativo: $('#prodAtivo').checked };
  try {
    await api('/api/admin/produtos' + (id ? '/' + id : ''), { method: id ? 'PUT' : 'POST', body: JSON.stringify(corpo) });
    aviso('#msgProduto', id ? 'Produto atualizado.' : 'Produto cadastrado.', 'ok');
    limpar(); carregarProdutos();
  } catch (err) { aviso('#msgProduto', err.message); }
};

// ---------- Avaliações ----------
async function carregarFeedbacks() {
  try {
    const lista = await api('/api/admin/feedbacks');
    const TIPOS = { bug: '🐞 Bug', sugestao: '💡 Sugestão', elogio: '⭐ Elogio' };
    $('#listaFeedbacks').innerHTML = lista.length ? lista.map((f) => `
      <div class="secao" style="margin-top:12px">
        <strong>${TIPOS[f.tipo]}</strong> · ${esc(f.tela)} · <small>${esc(f.testador)} – ${esc(f.criado_em)}</small>
        <p style="white-space:pre-wrap">${esc(f.descricao)}</p>
        ${f.imagem ? `<a href="${esc(f.imagem)}" target="_blank" rel="noopener"><img src="${esc(f.imagem)}" alt="Captura de tela enviada" style="max-width:100%;max-height:260px;border-radius:8px;border:1px solid var(--borda)"></a>` : ''}
      </div>`).join('') : '<p class="vazio">Nenhuma avaliação recebida ainda.</p>';
  } catch (e) { $('#listaFeedbacks').innerHTML = `<div class="aviso erro">${esc(e.message)}</div>`; }
}

if (senha) entrar();
