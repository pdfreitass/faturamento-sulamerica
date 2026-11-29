"""Regras do faturamento de uma guia SP/SADT: que linhas lançar, com que valores, e quando não faturar.

Tudo aqui é puro (sem portal), para se poder testar. Regras confirmadas pela responsável (29/11/2026):
- cada data de sessão vai em todos os códigos autorizados da guia (fisio: 2 códigos com as mesmas datas);
- uma sessão anterior à data da autorização é lançada com a data da autorização (regra da SulAmérica);
- quantidade 1 por linha; o número de sessões não pode passar a quantidade autorizada de cada código.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from pathlib import Path

CONFIG_PADRAO = Path(__file__).resolve().parents[2] / "config" / "faturamento.json"


@dataclass(frozen=True)
class Configuracao:
    solicitante: dict
    campos_fixos: dict
    indicacao_clinica: dict
    procedimentos: dict

    @classmethod
    def carregar(cls, caminho: Path = CONFIG_PADRAO) -> "Configuracao":
        dados = json.loads(Path(caminho).read_text(encoding="utf-8"))
        return cls(dados["solicitante"], dados["campos_fixos"], dados["indicacao_clinica"], dados["procedimentos"])


@dataclass(frozen=True)
class Linha:
    data: date
    codigo: str
    valor: Decimal


@dataclass(frozen=True)
class Plano:
    linhas: tuple[Linha, ...]
    indicacao_clinica: str
    total: Decimal


class NaoFaturar(ValueError):
    """A guia não deve ser faturada pelo robô; a mensagem é o motivo que aparece na lista."""


def _valor(config: Configuracao, codigo: str) -> tuple[Decimal, str]:
    proc = config.procedimentos.get(codigo)
    if not proc:
        raise NaoFaturar(f"O código {codigo} não está na tabela de procedimentos (config/faturamento.json).")
    terapia = proc.get("terapia", "")
    indicacao = config.indicacao_clinica.get(terapia)
    if not indicacao:
        raise NaoFaturar(f"O código {codigo} não tem terapia ou indicação clínica definida na configuração.")
    return Decimal(str(proc["valor"])), indicacao


def planear(sessoes: tuple[date, ...], data_autorizacao: date, autorizados: dict[str, int],
            config: Configuracao) -> Plano:
    """Linhas a lançar no portal. `autorizados` vem dos procedimentos pré-preenchidos da guia (código -> quantidade)."""
    if not autorizados:
        raise NaoFaturar("A guia no portal não trouxe procedimentos autorizados.")
    if not sessoes:
        raise NaoFaturar("A guia não tem sessões.")
    datas = [max(d, data_autorizacao) for d in sorted(sessoes)]
    linhas: list[Linha] = []
    indicacoes = set()
    for codigo, quantidade in autorizados.items():
        if len(datas) > quantidade:
            raise NaoFaturar(f"{len(datas)} sessões, mas o código {codigo} só tem {quantidade} autorizada(s).")
        valor, indicacao = _valor(config, codigo)
        indicacoes.add(indicacao)
        linhas.extend(Linha(d, codigo, valor) for d in datas)
    if len(indicacoes) > 1:
        raise NaoFaturar("Os códigos da guia são de terapias com indicações clínicas diferentes.")
    total = sum((l.valor for l in linhas), Decimal("0"))
    return Plano(tuple(linhas), indicacoes.pop(), total)


def partes_carteira(carteira: str) -> list[str]:
    """O portal pede a carteira em 5 caixas: 3 + 5 + 4 + 4 + 4 dígitos."""
    tamanhos, partes, i = (3, 5, 4, 4, 4), [], 0
    for t in tamanhos:
        partes.append(carteira[i:i + t])
        i += t
    return partes


def digitos_valor(valor: Decimal) -> str:
    """33.35 -> "3335": o campo de valor do portal recebe só os dígitos."""
    return f"{valor:.2f}".replace(".", "")


def ler_valor_portal(texto: str) -> Decimal:
    """"R$ 1.054,98" -> Decimal("1054.98")."""
    limpo = texto.replace("R$", "").replace(".", "").replace(",", ".").strip()
    return Decimal(limpo)
