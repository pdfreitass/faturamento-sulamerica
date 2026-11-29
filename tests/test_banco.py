"""Guias por faturar guardadas no SQLite local (dados fictícios)."""

from datetime import date

import pytest

from faturamento.banco import Estado, GuiaDuplicada, NaoPodeApagar, RepositorioGuias
from faturamento.guias import NovaGuia

GUIA = NovaGuia(
    carteira="99988888777766660001",
    senha="1234567890",
    guia_prestador="111222333",
    validade=date(2026, 9, 20),
    sessoes=(date(2026, 8, 21), date(2026, 8, 24)),
)


@pytest.fixture
def repo(tmp_path):
    return RepositorioGuias(tmp_path / "faturamento.db")


def test_guardar_e_listar(repo):
    ident = repo.criar(GUIA)
    [guardada] = repo.listar()
    assert guardada.id == ident
    assert guardada.carteira == GUIA.carteira
    assert guardada.sessoes == GUIA.sessoes
    assert guardada.estado is Estado.POR_FATURAR
    assert guardada.motivo == ""


def test_mesma_senha_nao_entra_duas_vezes(repo):
    repo.criar(GUIA)
    with pytest.raises(GuiaDuplicada):
        repo.criar(GUIA)


def test_mudar_estado_com_motivo(repo):
    ident = repo.criar(GUIA)
    repo.mudar_estado(ident, Estado.PROBLEMA, "14 sessões, autorizadas 12")
    guia = repo.obter(ident)
    assert guia.estado is Estado.PROBLEMA
    assert guia.motivo == "14 sessões, autorizadas 12"


def test_apagar_guia_por_faturar(repo):
    ident = repo.criar(GUIA)
    repo.apagar(ident)
    assert repo.listar() == []


def test_guia_faturada_nao_se_apaga(repo):
    ident = repo.criar(GUIA)
    repo.mudar_estado(ident, Estado.FATURADA)
    with pytest.raises(NaoPodeApagar):
        repo.apagar(ident)
    assert len(repo.listar()) == 1


def test_contagem_por_estado(repo):
    repo.criar(GUIA)
    outra = repo.criar(NovaGuia(**{**GUIA.__dict__, "senha": "0000000001"}))
    repo.mudar_estado(outra, Estado.FATURADA)
    assert repo.contagem() == {Estado.POR_FATURAR: 1, Estado.FATURADA: 1}
