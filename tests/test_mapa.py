"""O gravador guarda a estrutura das telas sem valores nem números de pacientes, e bloqueia o Confirmar final."""

import pytest
from playwright.sync_api import sync_playwright

from faturamento.mapa import JS_BLOQUEAR_CONFIRMAR_FINAL, capturar, limpar_texto, para_markdown

# Página falsa ao estilo do portal (tabelas, rótulos antes dos campos). Dados fictícios.
FORMULARIO_GUIA = """
<html><head><title>Faturamento</title></head><body>
<h3>Dados do Beneficiário</h3>
<table><tr><td>Carteira do beneficiário: 999 88888 7777 6666 5555</td></tr></table>
<table>
  <tr><td>Número Guia Operadora *:</td><td><input id="nrGuiaOperadora" name="guiaOp" value="123456789"></td></tr>
  <tr><td><label for="token">Token</label></td><td><input id="token" name="token" value="FULANO DE TAL"></td></tr>
  <tr><td>Caráter do Atendimento *:</td><td>
    <select id="carater"><option>Selecione</option><option>Eletivo</option><option>Urgência</option></select></td></tr>
</table>
<table><thead><tr><th>Data</th><th>Código do Procedimento</th><th>Valor Unitário</th></tr></thead>
  <tbody><tr><td>01/01/2000</td><td>20103476</td><td>33,35</td></tr></tbody></table>
<input type="button" value="Incluir Procedimento">
<form id="f" onsubmit="window.__enviado = true; return false;">
  <input type="submit" id="btConfirmar" value="Confirmar">
</form>
</body></html>
"""

LISTA_AUTORIZACOES = """
<html><body><div id="modal">Seleção de Guia
<select id="tipoGuia"><option>SADT</option></select>
<button id="btModal" onclick="window.__modal = true">Confirmar</button></div></body></html>
"""


@pytest.fixture(scope="module")
def navegador():
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        yield browser
        browser.close()


def abrir(page, html):
    """Serve o HTML num URL falso: o set_content apagaria os ouvintes do gravador (document.open)."""
    page.route("http://portal.teste/**", lambda rota: rota.fulfill(body=html, content_type="text/html; charset=utf-8"))
    page.goto("http://portal.teste/tela.htm")


@pytest.fixture
def pagina(navegador):
    contexto = navegador.new_context()
    contexto.add_init_script(JS_BLOQUEAR_CONFIRMAR_FINAL)
    page = contexto.new_page()
    page.on("dialog", lambda d: d.dismiss())
    yield page
    contexto.close()


def test_captura_rotulos_e_opcoes_sem_valores(pagina):
    abrir(pagina, FORMULARIO_GUIA)
    frames = capturar(pagina)
    texto = str(frames)

    campos = {c["id"]: c for c in frames[0]["campos"] if c["id"]}
    assert campos["nrGuiaOperadora"]["rotulo"] == "Número Guia Operadora *:"
    assert campos["nrGuiaOperadora"]["obrigatorio"] is True
    assert campos["token"]["rotulo"] == "Token"
    assert campos["carater"]["opcoes"] == ["Selecione", "Eletivo", "Urgência"]
    assert "123456789" not in texto
    assert "FULANO" not in texto
    assert "8888" not in texto


def test_tabelas_guardam_so_o_cabecalho(pagina):
    abrir(pagina, FORMULARIO_GUIA)
    tabela = [t for t in capturar(pagina)[0]["tabelas"] if "Data" in t["cabecalho"]][0]
    assert tabela["cabecalho"] == ["Data", "Código do Procedimento", "Valor Unitário"]
    assert tabela["linhas"] == 1
    assert "20103476" not in str(tabela)


def test_confirmar_final_da_guia_fica_bloqueado(pagina):
    abrir(pagina, FORMULARIO_GUIA)
    pagina.click("#btConfirmar")
    assert pagina.evaluate("window.__enviado") is None
    assert pagina.evaluate("window.__confirmarBloqueado") == 1


def test_confirmar_da_selecao_de_guia_continua_a_funcionar(pagina):
    abrir(pagina, LISTA_AUTORIZACOES)
    pagina.click("#btModal")
    assert pagina.evaluate("window.__modal") is True


def test_limpar_texto_apaga_numeros_longos():
    assert limpar_texto("Senha 1234567890 ok") == "Senha … ok"
    assert limpar_texto("Carteira 999 88888 7777 6666") == "Carteira …"
    assert limpar_texto("Data 21/08/2026") == "Data 21/08/2026"


def test_markdown_tem_campos_e_url_sem_parametros(pagina):
    abrir(pagina, FORMULARIO_GUIA)
    md = para_markdown("Formulário da guia", "https://x.com/prestador/fat.htm?id=123456789", capturar(pagina))
    assert "URL: `x.com/prestador/fat.htm`" in md
    assert "`#nrGuiaOperadora`" in md
    assert "Eletivo" in md
    assert "123456789" not in md
