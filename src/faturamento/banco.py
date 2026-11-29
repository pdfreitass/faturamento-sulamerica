"""Guias por faturar no SQLite local (dados/faturamento.db, fora do git)."""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from datetime import date, datetime
from enum import Enum
from pathlib import Path

from faturamento.guias import NovaGuia


class Estado(str, Enum):
    POR_FATURAR = "por_faturar"
    EM_CONFERENCIA = "em_conferencia"
    FATURADA = "faturada"
    PROBLEMA = "problema"


ESTADOS_QUE_SE_APAGAM = {Estado.POR_FATURAR, Estado.PROBLEMA}


class GuiaDuplicada(ValueError):
    """Já existe uma guia com esta senha."""


class NaoPodeApagar(ValueError):
    """A guia já foi tratada pelo robô."""


@dataclass(frozen=True)
class GuiaGuardada:
    id: int
    carteira: str
    senha: str
    guia_prestador: str
    validade: date
    sessoes: tuple[date, ...]
    estado: Estado
    motivo: str
    criada_em: str


_ESQUEMA = """
CREATE TABLE IF NOT EXISTS guias (
    id             INTEGER PRIMARY KEY,
    carteira       TEXT NOT NULL,
    senha          TEXT NOT NULL UNIQUE,
    guia_prestador TEXT NOT NULL,
    validade       TEXT NOT NULL,
    sessoes        TEXT NOT NULL,
    estado         TEXT NOT NULL DEFAULT 'por_faturar',
    motivo         TEXT NOT NULL DEFAULT '',
    criada_em      TEXT NOT NULL,
    atualizada_em  TEXT NOT NULL
)
"""


def _agora() -> str:
    return datetime.now().isoformat(timespec="seconds")


def _para_guia(linha: sqlite3.Row) -> GuiaGuardada:
    return GuiaGuardada(
        id=linha["id"],
        carteira=linha["carteira"],
        senha=linha["senha"],
        guia_prestador=linha["guia_prestador"],
        validade=date.fromisoformat(linha["validade"]),
        sessoes=tuple(date.fromisoformat(d) for d in linha["sessoes"].split(",") if d),
        estado=Estado(linha["estado"]),
        motivo=linha["motivo"],
        criada_em=linha["criada_em"],
    )


class RepositorioGuias:
    def __init__(self, caminho: Path):
        self._caminho = Path(caminho)
        self._caminho.parent.mkdir(parents=True, exist_ok=True)
        with self._ligar() as con:
            con.execute(_ESQUEMA)

    def _ligar(self) -> sqlite3.Connection:
        con = sqlite3.connect(self._caminho)
        con.row_factory = sqlite3.Row
        return con

    def criar(self, guia: NovaGuia) -> int:
        agora = _agora()
        try:
            with self._ligar() as con:
                cur = con.execute(
                    "INSERT INTO guias (carteira, senha, guia_prestador, validade, sessoes, criada_em, atualizada_em)"
                    " VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (guia.carteira, guia.senha, guia.guia_prestador, guia.validade.isoformat(),
                     ",".join(d.isoformat() for d in guia.sessoes), agora, agora),
                )
                return int(cur.lastrowid)
        except sqlite3.IntegrityError as erro:
            raise GuiaDuplicada(guia.senha) from erro

    def listar(self) -> list[GuiaGuardada]:
        with self._ligar() as con:
            return [_para_guia(l) for l in con.execute("SELECT * FROM guias ORDER BY id DESC")]

    def obter(self, ident: int) -> GuiaGuardada | None:
        with self._ligar() as con:
            linha = con.execute("SELECT * FROM guias WHERE id = ?", (ident,)).fetchone()
        return _para_guia(linha) if linha else None

    def mudar_estado(self, ident: int, estado: Estado, motivo: str = "") -> None:
        with self._ligar() as con:
            con.execute(
                "UPDATE guias SET estado = ?, motivo = ?, atualizada_em = ? WHERE id = ?",
                (estado.value, motivo, _agora(), ident),
            )

    def apagar(self, ident: int) -> None:
        guia = self.obter(ident)
        if guia is None:
            return
        if guia.estado not in ESTADOS_QUE_SE_APAGAM:
            raise NaoPodeApagar(f"guia {ident} está {guia.estado.value}")
        with self._ligar() as con:
            con.execute("DELETE FROM guias WHERE id = ?", (ident,))

    def contagem(self) -> dict[Estado, int]:
        with self._ligar() as con:
            return {Estado(e): n for e, n in con.execute("SELECT estado, COUNT(*) FROM guias GROUP BY estado")}
