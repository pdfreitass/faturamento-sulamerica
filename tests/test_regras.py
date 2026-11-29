"""Regras de uma guia: linhas a lançar, valores e motivos para não faturar."""

from datetime import date
from decimal import Decimal

import pytest

from faturamento.regras import (
    Configuracao, NaoFaturar, digitos_valor, ler_valor_portal, partes_carteira, planear,
)

CONFIG = Configuracao(
    solicitante={},
    campos_fixos={},
    indicacao_clinica={"fisioterapia": "patologia neurologica", "psicologia": "TAG"},
    procedimentos={
        "20103476": {"valor": 33.35, "terapia": "fisioterapia"},
        "20103514": {"valor": 21.63, "terapia": "fisioterapia"},
        "50000470": {"valor": 59.66, "terapia": "a confirmar"},
        "50000999": {"valor": 59.66, "terapia": "psicologia"},
    },
)
AUT = date(2026, 8, 21)


def test_cada_data_vai_nos_dois_codigos_da_fisio():
    plano = planear((date(2026, 8, 21), date(2026, 8, 24)), AUT, {"20103476": 12, "20103514": 12}, CONFIG)
    assert [(l.data.day, l.codigo) for l in plano.linhas] == [
        (21, "20103476"), (24, "20103476"), (21, "20103514"), (24, "20103514")]
    assert plano.total == Decimal("109.96")
    assert plano.indicacao_clinica == "patologia neurologica"


def test_sessao_antes_da_autorizacao_fica_com_a_data_da_autorizacao():
    plano = planear((date(2026, 8, 18), date(2026, 8, 25)), AUT, {"50000999": 10}, CONFIG)
    assert [l.data for l in plano.linhas] == [AUT, date(2026, 8, 25)]


def test_mais_sessoes_do_que_o_autorizado_nao_fatura():
    with pytest.raises(NaoFaturar, match="3 sessões, mas o código 20103476 só tem 2"):
        planear((date(2026, 8, 21), date(2026, 8, 22), date(2026, 8, 23)), AUT, {"20103476": 2}, CONFIG)


def test_codigo_sem_terapia_definida_nao_fatura():
    with pytest.raises(NaoFaturar, match="50000470"):
        planear((AUT,), AUT, {"50000470": 10}, CONFIG)


def test_codigo_fora_da_tabela_nao_fatura():
    with pytest.raises(NaoFaturar, match="99999999"):
        planear((AUT,), AUT, {"99999999": 10}, CONFIG)


def test_guia_sem_procedimentos_autorizados_nao_fatura():
    with pytest.raises(NaoFaturar, match="não trouxe procedimentos"):
        planear((AUT,), AUT, {}, CONFIG)


def test_configuracao_real_carrega():
    config = Configuracao.carregar()
    assert config.procedimentos["20103476"]["valor"] == 33.35
    assert config.solicitante["cbo"] == "225125"


def test_formatos():
    assert partes_carteira("99988888777766660001") == ["999", "88888", "7777", "6666", "0001"]
    assert digitos_valor(Decimal("33.35")) == "3335"
    assert digitos_valor(Decimal("21.6")) == "2160"
    assert ler_valor_portal("R$ 1.054,98") == Decimal("1054.98")
