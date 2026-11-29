"""Validação dos dados de uma guia digitados a partir da VPP e da guia comprovante presencial (dados fictícios)."""

from datetime import date

import pytest

from faturamento.guias import ErroValidacao, mascarar, validar_nova_guia

HOJE = date(2026, 11, 29)
VALIDA = {
    "carteira": "999 88888 7777 6666 0001",
    "senha": "1234567890",
    "guia_prestador": "111222333",
    "validade": "20/09/2026",
    "sessoes": "2026-08-21,2026-08-28,2026-08-24",
}


def test_guia_valida_normaliza_os_campos():
    guia = validar_nova_guia(VALIDA, HOJE)
    assert guia.carteira == "99988888777766660001"
    assert guia.senha == "1234567890"
    assert guia.guia_prestador == "111222333"
    assert guia.validade == date(2026, 9, 20)
    assert guia.sessoes == (date(2026, 8, 21), date(2026, 8, 24), date(2026, 8, 28))


def test_validade_aceita_formato_do_calendario():
    guia = validar_nova_guia({**VALIDA, "validade": "2026-09-20"}, HOJE)
    assert guia.validade == date(2026, 9, 20)


@pytest.mark.parametrize(
    ("campo", "valor", "mensagem"),
    [
        ("carteira", "123", "20 dígitos"),
        ("carteira", "", "20 dígitos"),
        ("senha", "12345", "10 dígitos"),
        ("senha", "12345abcde", "10 dígitos"),
        ("guia_prestador", "12", "número da guia"),
        ("validade", "31/02/2026", "data"),
        ("validade", "", "data"),
        ("sessoes", "", "pelo menos uma"),
        ("sessoes", "2026-12-01", "futuro"),
        ("sessoes", "2026-09-25", "depois da validade"),
        ("sessoes", "isto-nao", "data"),
    ],
)
def test_erros_por_campo(campo, valor, mensagem):
    with pytest.raises(ErroValidacao) as erro:
        validar_nova_guia({**VALIDA, campo: valor}, HOJE)
    assert campo in erro.value.erros
    assert mensagem in erro.value.erros[campo]


def test_sessoes_repetidas_contam_uma_vez():
    guia = validar_nova_guia({**VALIDA, "sessoes": "2026-08-21,2026-08-21"}, HOJE)
    assert guia.sessoes == (date(2026, 8, 21),)


def test_varios_erros_de_uma_vez():
    with pytest.raises(ErroValidacao) as erro:
        validar_nova_guia({"carteira": "1", "senha": "2"}, HOJE)
    assert {"carteira", "senha", "guia_prestador", "validade", "sessoes"} <= set(erro.value.erros)


def test_mascarar_mostra_so_o_inicio_e_o_fim():
    assert mascarar("99988888777766660001", inicio=3, fim=4) == "999 … 0001"
    assert mascarar("1234567890", inicio=0, fim=4) == "… 7890"
