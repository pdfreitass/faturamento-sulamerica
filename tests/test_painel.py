"""Página "Guias por faturar" (dados fictícios)."""

import pytest
from fastapi.testclient import TestClient

from faturamento.banco import Estado, RepositorioGuias
from faturamento.painel import criar_app

FORM = {
    "carteira": "999 88888 7777 6666 0001",
    "senha": "1234567890",
    "guia_prestador": "111222333",
    "validade": "20/09/2026",
    "sessoes": "2026-08-21,2026-08-24",
}


@pytest.fixture
def repo(tmp_path):
    return RepositorioGuias(tmp_path / "faturamento.db")


@pytest.fixture
def cliente(repo):
    return TestClient(criar_app(repo))


def test_pagina_vazia_convida_a_registar(cliente):
    r = cliente.get("/")
    assert r.status_code == 200
    assert "Guias por faturar" in r.text
    assert "Nova guia" in r.text


def test_registar_guia_e_ve_la_na_lista_mascarada(cliente, repo):
    r = cliente.post("/guias", data=FORM, follow_redirects=False)
    assert r.status_code == 303
    pagina = cliente.get(r.headers["location"]).text
    assert "999 … 0001" in pagina
    assert "99988888777766660001" not in pagina
    assert "2 sessões" in pagina
    assert repo.listar()[0].estado is Estado.POR_FATURAR


def test_erros_voltam_ao_formulario_com_os_valores(cliente, repo):
    r = cliente.post("/guias", data={**FORM, "senha": "123"})
    assert r.status_code == 422
    assert "10 dígitos" in r.text
    assert 'value="111222333"' in r.text
    assert repo.listar() == []


def test_guia_repetida_avisa(cliente):
    cliente.post("/guias", data=FORM)
    r = cliente.post("/guias", data=FORM)
    assert r.status_code == 422
    assert "já está registada" in r.text


def test_apagar_guia(cliente, repo):
    cliente.post("/guias", data=FORM)
    ident = repo.listar()[0].id
    r = cliente.post(f"/guias/{ident}/apagar", follow_redirects=False)
    assert r.status_code == 303
    assert repo.listar() == []
