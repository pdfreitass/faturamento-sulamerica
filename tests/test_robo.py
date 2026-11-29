"""O robô preenche uma guia no portal falso e nunca clica no Confirmar final."""

from datetime import date

import pytest
from playwright.sync_api import sync_playwright

from faturamento.banco import Estado, GuiaGuardada
from faturamento.portal import Portal
from faturamento.regras import Configuracao
from faturamento.robo import faturar_uma
from tests import portal_falso

CONFIG = Configuracao.carregar()


def guia(**alteracoes) -> GuiaGuardada:
    base = dict(id=1, carteira="99988888777766660001", senha="1234567890", guia_prestador="111222333",
                validade=date(2026, 9, 20), sessoes=(date(2026, 8, 18), date(2026, 8, 24)),
                estado=Estado.POR_FATURAR, motivo="", criada_em="")
    return GuiaGuardada(**{**base, **alteracoes})


@pytest.fixture(scope="module")
def navegador():
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome", headless=True)
        yield b
        b.close()


@pytest.fixture
def portal(navegador):
    ctx = navegador.new_context()
    page = ctx.new_page()
    portal_falso.instalar(page)
    yield Portal(page, portal_falso.BASE)
    ctx.close()


def test_preenche_a_guia_inteira_e_para_antes_do_confirmar(portal):
    estado, motivo = faturar_uma(portal, guia(), CONFIG)
    p = portal.page
    assert estado is Estado.EM_CONFERENCIA, motivo
    assert p.input_value("#numero-guia-operadora") == "111222333"
    assert p.input_value("#cbo") == "225125 - MEDICO CLINICO"
    assert p.locator("#tipo-atendimento").input_value() == "Outras Terapias"
    assert p.input_value("#indicacao-clinica") == "patologia neurologica"
    linhas = p.locator("#procs tr").all_inner_texts()
    assert len(linhas) == 4  # 2 sessões x 2 códigos; os pré-preenchidos foram apagados
    assert "21/08/2026" in linhas[0]  # a sessão de 18/08 é anterior à autorização (21/08)
    assert "R$ 109,96" in p.inner_text("#total")
    assert "109.96" in motivo
    assert p.evaluate("window.__confirmado") is None


def test_mais_sessoes_do_que_o_autorizado_fica_com_problema(portal):
    muitas = tuple(date(2026, 9, d) for d in range(1, 14))
    estado, motivo = faturar_uma(portal, guia(sessoes=muitas, validade=date(2026, 9, 30)), CONFIG)
    assert estado is Estado.PROBLEMA
    assert "13 sessões" in motivo
    assert portal.page.locator("#procs tr").count() == 2  # não lançou nada


def test_autorizacao_inexistente_fica_com_problema(portal):
    estado, motivo = faturar_uma(portal, guia(senha="9999999999"), CONFIG)
    assert estado is Estado.PROBLEMA
    assert "Autorização não encontrada" in motivo
