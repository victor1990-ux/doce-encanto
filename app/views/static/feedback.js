// Formulário de avaliação usado pelos colegas testadores
const $ = (s) => document.querySelector(s);
const esc = (t) => String(t ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
let imagem = null;

const msg = (texto, tipo = 'erro') => { $('#msg').innerHTML = texto ? `<div class="aviso ${tipo}" role="alert" style="margin-top:10px">${esc(texto)}</div>` : ''; };

$('#imagem').onchange = () => {
  const arq = $('#imagem').files[0];
  imagem = null; $('#previa').classList.add('oculto'); msg('');
  if (!arq) return;
  if (!['image/png', 'image/jpeg', 'image/webp'].includes(arq.type)) { $('#imagem').value = ''; return msg('Envie uma imagem PNG, JPG ou WEBP.'); }
  if (arq.size > 1_500_000) { $('#imagem').value = ''; return msg('A imagem deve ter no máximo 1,5 MB.'); }
  const leitor = new FileReader();
  leitor.onload = () => { imagem = leitor.result; $('#previa').src = imagem; $('#previa').classList.remove('oculto'); };
  leitor.readAsDataURL(arq);
};

$('#descricao').oninput = () => { $('#contador').textContent = `${$('#descricao').value.length} / 1000`; };

$('#formFeedback').onsubmit = async (e) => {
  e.preventDefault(); msg('');
  const dados = { testador: $('#testador').value, tipo: $('#tipo').value, tela: $('#tela').value, descricao: $('#descricao').value, imagem };
  if (dados.testador.trim().length < 3) return msg('Informe seu nome.');
  if (!dados.tipo) return msg('Escolha o tipo da avaliação.');
  if (!dados.tela) return msg('Escolha a tela avaliada.');
  if (dados.descricao.trim().length < 10) return msg('Descreva o que aconteceu (mínimo 10 caracteres).');
  const btn = $('#enviar'); btn.disabled = true; btn.textContent = 'Enviando…';
  try {
    const r = await fetch('/api/feedbacks', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(dados) });
    const d = await r.json().catch(() => ({}));
    if (!r.ok) throw new Error(d.erro || 'Não foi possível enviar.');
    const nome = dados.testador;
    $('#formFeedback').reset(); imagem = null; $('#previa').classList.add('oculto');
    $('#testador').value = nome; $('#contador').textContent = '0 / 1000';
    msg('Avaliação enviada. Obrigado! Pode registrar outra se quiser.', 'ok');
  } catch (err) { msg(err.message === 'Failed to fetch' ? 'Sem conexão com o servidor.' : err.message); }
  finally { btn.disabled = false; btn.textContent = 'Enviar avaliação'; }
};
