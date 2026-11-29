"""Portal SulAmérica falso, com os mesmos seletores do verdadeiro (docs/MAPA_DO_PORTAL.md). Dados fictícios.

Servido com page.route em http://portal.teste. Guarda em window.__confirmado se alguém clicar no Confirmar final.
"""

from faturamento.portal import CAMINHO_VALIDAR

BASE = "http://portal.teste"

VALIDAR = """<html><body>
<input type="radio" id="tipo-pesquisa-periodo" name="tipo-pesquisa">
<input type="radio" id="tipo-pesquisa-codigo-beneficiario" name="tipo-pesquisa">
<input id="codigo-beneficiario-1"><input id="codigo-beneficiario-2"><input id="codigo-beneficiario-3">
<input id="codigo-beneficiario-4"><input id="codigo-beneficiario-5">
<a id="btn-pesquisar-procedimentos" onclick="pesquisar()">Pesquisar</a>
<table><thead><tr><th>Nº Autorização</th><th>Data</th><th>Código do Beneficiário</th><th>Nome</th></tr></thead>
<tbody id="res"></tbody></table>
<div id="modal" style="display:none">Seleção de Guia
  <select id="selectTipoGuia"><option value=""></option><option value="sadt">SADT</option></select>
  <a id="btn-confirmar-pesquisa" onclick="location.href='/guia.htm'">Confirmar</a></div>
<script>
function pesquisar() {
  const cart = [1,2,3,4,5].map(i => document.getElementById('codigo-beneficiario-' + i).value).join('');
  if (cart !== '99988888777766660001') return;
  document.getElementById('res').innerHTML =
    '<tr><td><a href="#" onclick="abrir()">5000000001</a></td><td>10/08/2026</td><td>' + cart + '</td><td>X</td></tr>' +
    '<tr><td><a href="#" onclick="abrir()">1234567890</a></td><td>21/08/2026</td><td>' + cart + '</td><td>X</td></tr>';
}
function abrir() { document.getElementById('modal').style.display = 'block'; }
</script></body></html>"""

GUIA = """<html><body>
<input id="cod-validacao"><input id="numero-guia-operadora"><input id="numero-senha" value="1234567890">
<input id="data-autorizacao"><input id="data-validade-senha"><input id="nome-profissional-solicitante">
<select id="conselho-profissional"><option>Selecione</option><option>CRM</option><option>CREFITO</option></select>
<select id="uf-conselho-profissional"><option>Selecione</option><option>RJ</option><option>SP</option></select>
<input id="numero-registro-conselho">
<input id="cbo" oninput="sugerir()"><ul class="ui-autocomplete" id="sug"></ul>
<select id="carater-atendimento"><option>Selecione</option><option>Eletivo</option></select>
<input id="data-solicitacao">
<select id="flag-atendimento-rn"><option>Selecione</option><option>Sim</option><option>Não</option></select>
<textarea id="indicacao-clinica"></textarea>
<select id="tipo-atendimento"><option>Selecione</option><option>Consulta</option><option>Outras Terapias</option></select>
<select id="indicador-acidente"><option>Selecione</option><option>Outros</option><option>Não Acidente</option></select>
<select id="tipo-consulta"><option>Selecione</option><option>Por Encaminhamento</option></select>
<select id="regime-atendimento"><option>Selecione</option><option>Ambulatorial</option></select>
<input name="per.data"><input name="per.hora-inicial"><input name="per.codigo-procedimento">
<a class="btn-busca-procedimento" onclick="buscar()">Ok</a>
<input name="per.descricao-procedimento"><input name="per.quantidade"><input name="per.valor-unitario">
<a id="incluirPer" onclick="incluir()">Incluir Procedimento</a>
<table><thead><tr><th></th><th>Data</th><th>Tabela</th><th>Código do Procedimento</th><th>Descrição do Procedimento</th>
<th>Qtde</th><th>Valor Unitário</th><th>Valor total</th></tr></thead><tbody id="procs">
<tr><td><a class="bt-excluir-procedimento-realizado" onclick="this.closest('tr').remove()">x</a></td><td></td><td>P</td><td>20103514</td><td>COLUNA</td><td>012</td><td>0,00</td><td>0,00</td></tr>
<tr><td><a class="bt-excluir-procedimento-realizado" onclick="this.closest('tr').remove()">x</a></td><td></td><td>P</td><td>20103476</td><td>NEURO</td><td>012</td><td>0,00</td><td>0,00</td></tr>
</tbody></table>
<p id="total">Valor Total da Guia:R$ 0,00</p>
<div class="ui-dialog" id="alerta" style="display:none"><span id="alerta-txt"></span><a onclick="this.parentElement.style.display='none'">x Fechar</a></div>
<a id="confirmar-inclusao-sadt" onclick="window.__confirmado = true">Confirmar</a>
<script>
const q = (n) => document.querySelector("[name='" + n + "']");
let soma = 0;
function sugerir() {
  const v = document.getElementById('cbo').value;
  document.getElementById('sug').innerHTML = v.length >= 6 ? '<li class="ui-menu-item" onclick="escolher()">' + v + ' - MEDICO CLINICO</li>' : '';
}
function escolher() { const c = document.getElementById('cbo'); c.value = c.value + ' - MEDICO CLINICO'; document.getElementById('sug').innerHTML = ''; }
function buscar() { const d = {'20103476': 'NEURO', '20103514': 'COLUNA'}[q('per.codigo-procedimento').value]; q('per.descricao-procedimento').value = d || ''; }
function incluir() {
  const falta = [];
  if (!/^\\d{2}\\/\\d{2}\\/\\d{4}$/.test(q('per.data').value)) falta.push('Data');
  if (!q('per.descricao-procedimento').value) falta.push('Descrição');
  if (falta.length) { document.getElementById('alerta-txt').textContent = 'Alerta: ' + falta.join(', ') + ': preenchimento obrigatório!'; document.getElementById('alerta').style.display = 'block'; return; }
  const valor = parseInt(q('per.valor-unitario').value, 10) / 100;
  soma += valor;
  const tr = document.createElement('tr');
  tr.innerHTML = '<td></td><td>' + q('per.data').value + '</td><td>P</td><td>' + q('per.codigo-procedimento').value + '</td><td>' + q('per.descricao-procedimento').value + '</td><td>001</td><td>' + valor.toFixed(2).replace('.', ',') + '</td><td></td>';
  document.getElementById('procs').append(tr);
  document.getElementById('total').textContent = 'Valor Total da Guia:R$ ' + soma.toFixed(2).replace('.', ',');
  ['per.data', 'per.hora-inicial', 'per.codigo-procedimento', 'per.descricao-procedimento', 'per.quantidade', 'per.valor-unitario'].forEach((n) => q(n).value = '');
}
// máscara de data como a do portal: só dígitos -> dd/mm/aaaa
for (const n of ['per.data']) q(n).addEventListener('input', (e) => { const d = e.target.value.replace(/\\D/g, ''); if (d.length === 8) e.target.value = d.slice(0,2) + '/' + d.slice(2,4) + '/' + d.slice(4); });
</script></body></html>"""


def instalar(page):
    def responder(rota):
        url = rota.request.url
        corpo = GUIA if url.endswith("/guia.htm") else VALIDAR if CAMINHO_VALIDAR in url else "<html><body>ok</body></html>"
        rota.fulfill(body=corpo, content_type="text/html; charset=utf-8")
    page.route(BASE + "/**", responder)
