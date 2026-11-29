"""Fatura as guias "por faturar", em modo conferência: preenche cada guia e para antes do Confirmar.

Cada guia preenchida fica aberta numa aba do Chrome do robô, para uma pessoa conferir e confirmar.
"""

from __future__ import annotations

import threading
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

from playwright.sync_api import BrowserContext, sync_playwright

from faturamento.banco import Estado, GuiaGuardada, RepositorioGuias
from faturamento.portal import Portal
from faturamento.regras import Configuracao, NaoFaturar, planear

PERFIL = Path(__file__).resolve().parents[2] / "perfil_sulamerica"
TOLERANCIA_TOTAL = 0  # o total do portal tem de bater ao cêntimo


def faturar_uma(portal: Portal, guia: GuiaGuardada, config: Configuracao) -> tuple[Estado, str]:
    """Preenche uma guia no portal. Devolve o estado final e o motivo (vazio se correu bem)."""
    try:
        data_aut = portal.abrir_autorizacao(guia.carteira, guia.senha)
        plano = planear(guia.sessoes, data_aut, portal.ler_autorizados(), config)
        portal.preencher_cabecalho(guia.guia_prestador, data_aut, guia.validade, plano.indicacao_clinica, config)
        portal.apagar_pre_preenchidos()
        for linha in plano.linhas:
            portal.incluir(linha)
        total = portal.total()
        if total != plano.total:
            return Estado.PROBLEMA, f"Total no portal R$ {total} diferente do esperado R$ {plano.total}."
    except NaoFaturar as motivo:
        return Estado.PROBLEMA, str(motivo)
    except Exception as erro:  # o portal mudou, caiu ou demorou: a guia fica para ver à mão
        return Estado.PROBLEMA, f"Erro do robô: {type(erro).__name__}: {str(erro)[:160]}"
    return Estado.EM_CONFERENCIA, f"Preenchida: {len(plano.linhas)} linha(s), R$ {plano.total}. Confira e confirme no portal."


@dataclass
class EstadoExecucao:
    a_correr: bool = False
    fase: str = "Parado"
    feitas: int = 0
    total: int = 0
    registo: list[str] = field(default_factory=list)


class Execucao:
    """Corre o robô numa thread (o Playwright síncrono fica todo dentro dela)."""

    def __init__(self, repo: RepositorioGuias, config_fn: Callable[[], Configuracao] = Configuracao.carregar,
                 perfil: Path = PERFIL, url_base: str | None = None):
        self.repo, self.config_fn, self.perfil, self.url_base = repo, config_fn, perfil, url_base
        self.estado = EstadoExecucao()
        self._fechar = threading.Event()
        self._thread: threading.Thread | None = None

    def iniciar(self) -> bool:
        if self.estado.a_correr:
            return False
        self._fechar.clear()
        self.estado = EstadoExecucao(a_correr=True, fase="A abrir o Chrome do robô…")
        self._thread = threading.Thread(target=self._correr, name="robo-faturamento", daemon=True)
        self._thread.start()
        return True

    def fechar_navegador(self) -> None:
        self._fechar.set()

    def _anotar(self, texto: str) -> None:
        self.estado.fase = texto
        self.estado.registo.append(texto)

    def _correr(self) -> None:
        try:
            with sync_playwright() as p:
                contexto = p.chromium.launch_persistent_context(
                    str(self.perfil), channel="chrome", headless=False, no_viewport=True, args=["--start-maximized"])
                try:
                    self._processar(contexto)
                    self._anotar("Terminado. As guias preenchidas estão nas abas do Chrome do robô, à espera de conferência.")
                    while not self._fechar.is_set() and contexto.pages:
                        self._fechar.wait(1)
                finally:
                    contexto.close()
        except Exception as erro:
            self._anotar(f"O robô parou com um erro: {type(erro).__name__}: {str(erro)[:200]}")
        finally:
            self.estado.a_correr = False

    def _processar(self, contexto: BrowserContext) -> None:
        config = self.config_fn()
        guias = [g for g in self.repo.listar() if g.estado is Estado.POR_FATURAR]
        self.estado.total = len(guias)
        pagina = contexto.pages[0] if contexto.pages else contexto.new_page()
        portal = Portal(pagina, self.url_base) if self.url_base else Portal(pagina)
        self._anotar("À espera do login no portal (faça-o na janela do Chrome do robô)…")
        portal.esperar_login()
        for n, guia in enumerate(reversed(guias), start=1):
            self._anotar(f"A preencher a guia {n} de {len(guias)} (senha … {guia.senha[-4:]})…")
            estado, motivo = faturar_uma(portal, guia, config)
            self.repo.mudar_estado(guia.id, estado, motivo)
            self.estado.feitas = n
            self._anotar(f"Guia … {guia.senha[-4:]}: {motivo}")
            if estado is Estado.EM_CONFERENCIA:  # deixa esta aba aberta e passa a uma nova
                portal = Portal(contexto.new_page(), portal.url_base)
