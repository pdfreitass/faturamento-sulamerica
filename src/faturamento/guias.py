"""Uma guia a faturar: os dados que a equipa digita a partir da VPP e da guia comprovante presencial.

O resto (data da autorização, códigos e quantidades autorizadas) o robô lê no portal.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date, datetime
from typing import Mapping

DIGITOS_CARTEIRA = 20
DIGITOS_SENHA = 10
DIGITOS_GUIA_MIN, DIGITOS_GUIA_MAX = 6, 12
MAX_SESSOES = 60


@dataclass(frozen=True)
class NovaGuia:
    carteira: str
    senha: str
    guia_prestador: str
    validade: date
    sessoes: tuple[date, ...]


class ErroValidacao(ValueError):
    def __init__(self, erros: dict[str, str]):
        super().__init__("; ".join(f"{campo}: {msg}" for campo, msg in erros.items()))
        self.erros = erros


def _so_digitos(texto: str) -> str:
    return re.sub(r"[\s.\-/]", "", texto or "")


def _ler_data(texto: str) -> date | None:
    texto = (texto or "").strip()
    for formato in ("%d/%m/%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(texto, formato).date()
        except ValueError:
            continue
    return None


def _numero(texto: str, minimo: int, maximo: int) -> str | None:
    valor = _so_digitos(texto)
    return valor if valor.isdigit() and minimo <= len(valor) <= maximo else None


def _ler_sessoes(texto: str, validade: date | None, hoje: date) -> tuple[tuple[date, ...], str]:
    partes = [p for p in (texto or "").replace(";", ",").split(",") if p.strip()]
    if not partes:
        return (), "Marque pelo menos uma data de sessão no calendário."
    datas = []
    for parte in partes:
        dia = _ler_data(parte)
        if dia is None:
            return (), f"A data {parte.strip()!r} não é válida."
        datas.append(dia)
    sessoes = tuple(sorted(set(datas)))
    if len(sessoes) > MAX_SESSOES:
        return (), f"São {len(sessoes)} sessões; o máximo numa guia é {MAX_SESSOES}."
    futuras = [d for d in sessoes if d > hoje]
    if futuras:
        return (), f"A sessão de {futuras[0]:%d/%m/%Y} está no futuro."
    if validade and sessoes[-1] > validade:
        return (), f"A sessão de {sessoes[-1]:%d/%m/%Y} é depois da validade da senha ({validade:%d/%m/%Y})."
    return sessoes, ""


def validar_nova_guia(dados: Mapping[str, str], hoje: date) -> NovaGuia:
    """Valida e normaliza o formulário "Nova guia". Junta todos os erros de uma vez."""
    erros: dict[str, str] = {}
    carteira = _numero(dados.get("carteira", ""), DIGITOS_CARTEIRA, DIGITOS_CARTEIRA)
    if not carteira:
        erros["carteira"] = f"A carteira tem {DIGITOS_CARTEIRA} dígitos (está na VPP e na carteirinha)."
    senha = _numero(dados.get("senha", ""), DIGITOS_SENHA, DIGITOS_SENHA)
    if not senha:
        erros["senha"] = f"A senha da VPP tem {DIGITOS_SENHA} dígitos."
    guia = _numero(dados.get("guia_prestador", ""), DIGITOS_GUIA_MIN, DIGITOS_GUIA_MAX)
    if not guia:
        erros["guia_prestador"] = "Escreva o número da guia no prestador, como está na VPP."
    validade = _ler_data(dados.get("validade", ""))
    if not validade:
        erros["validade"] = "Escreva a data de validade da VPP (dd/mm/aaaa)."
    sessoes, erro_sessoes = _ler_sessoes(dados.get("sessoes", ""), validade, hoje)
    if erro_sessoes:
        erros["sessoes"] = erro_sessoes
    if erros:
        raise ErroValidacao(erros)
    return NovaGuia(carteira=carteira, senha=senha, guia_prestador=guia, validade=validade, sessoes=sessoes)


def mascarar(valor: str, inicio: int, fim: int) -> str:
    """Mostra só o princípio e o fim de um número (carteira, senha) na lista."""
    cabeca = f"{valor[:inicio]} " if inicio else ""
    return f"{cabeca}… {valor[-fim:]}"
