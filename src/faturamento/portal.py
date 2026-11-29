"""Robô do portal SulAmérica: abre a autorização de uma guia e preenche-a. NUNCA clica no Confirmar final.

Seletores levantados ao vivo em 29/11/2026 (docs/MAPA_DO_PORTAL.md).
"""

from __future__ import annotations

import unicodedata
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal

from playwright.sync_api import Page

from faturamento.regras import Configuracao, Linha, NaoFaturar, digitos_valor, ler_valor_portal, partes_carteira

URL_BASE = "https://saude.sulamericaseguros.com.br"
CAMINHO_VALIDAR = "/prestador/servicos-medicos/contas-medicas/faturamento-tiss-3/faturamento/validar-procedimento-autorizado/"
SELETOR_CONFIRMAR_FINAL = "#confirmar-inclusao-sadt"  # a submissão real: o robô nunca lhe toca
TEMPO_LOGIN_MS = 10 * 60 * 1000
PAUSA_MS = 400


@dataclass(frozen=True)
class Autorizacao:
    data: date
    autorizados: dict[str, int]  # código -> quantidade, lidos dos procedimentos pré-preenchidos


def _normal(texto: str) -> str:
    sem_acentos = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return " ".join(sem_acentos.lower().split())


class Portal:
    def __init__(self, page: Page, url_base: str = URL_BASE):
        self.page = page
        self.url_base = url_base.rstrip("/")

    # --- sessão -------------------------------------------------------------------------------------------
    def esperar_login(self, tempo_ms: int = TEMPO_LOGIN_MS) -> None:
        """Abre o faturamento; se o portal pedir login, espera que uma pessoa o faça (nunca escreve a senha)."""
        self.page.goto(self.url_base + CAMINHO_VALIDAR)
        if "/login" in self.page.url:
            self.page.wait_for_url(lambda url: "/login" not in url, timeout=tempo_ms)
            self.page.goto(self.url_base + CAMINHO_VALIDAR)
        if "/login" in self.page.url or "accessError" in self.page.url:
            raise NaoFaturar("Este login não tem acesso a Contas Médicas. Entre com o utilizador do faturamento.")

    # --- autorização --------------------------------------------------------------------------------------
    def abrir_autorizacao(self, carteira: str, senha: str) -> date:
        """Pesquisa a carteira, encontra a autorização cujo número é a senha da VPP e abre a guia SADT."""
        p = self.page
        p.goto(self.url_base + CAMINHO_VALIDAR)
        p.check("#tipo-pesquisa-codigo-beneficiario")
        for i, parte in enumerate(partes_carteira(carteira), start=1):
            campo = p.locator(f"#codigo-beneficiario-{i}")
            campo.fill("")
            campo.type(parte, delay=40)
        p.click("#btn-pesquisar-procedimentos")
        linha = p.locator("tr", has=p.get_by_text(senha, exact=True)).first
        try:
            linha.wait_for(timeout=15000)
        except Exception as erro:
            raise NaoFaturar("Autorização não encontrada no portal (senha errada, ou já faturada).") from erro
        data_txt = linha.locator("td").nth(1).inner_text().strip()
        linha.get_by_text(senha, exact=True).click()
        p.select_option("#selectTipoGuia", "sadt")
        p.click("#btn-confirmar-pesquisa")
        p.wait_for_selector("#incluirPer", timeout=20000)
        return datetime.strptime(data_txt, "%d/%m/%Y").date()

    def ler_autorizados(self) -> dict[str, int]:
        return self.page.evaluate(_JS_LER_PRE_PREENCHIDOS)

    # --- preenchimento ------------------------------------------------------------------------------------
    def _escrever(self, seletor: str, texto: str) -> None:
        campo = self.page.locator(seletor).first
        campo.click()
        campo.fill("")
        campo.type(texto, delay=40)
        campo.press("Tab")

    def _escolher(self, seletor: str, rotulo: str) -> None:
        """Escolhe a opção pelo texto, sem ligar a maiúsculas nem acentos ("Outras terapias" = "Outras Terapias")."""
        lista = self.page.locator(seletor).first
        opcoes = lista.locator("option").all_inner_texts()
        certas = [o for o in opcoes if _normal(o) == _normal(rotulo)]
        if not certas:
            raise NaoFaturar(f"A opção {rotulo!r} não existe no campo {seletor} do portal.")
        lista.select_option(label=certas[0])

    def preencher_cabecalho(self, guia_prestador: str, autorizacao: date, validade: date,
                            indicacao: str, config: Configuracao) -> None:
        s, f = config.solicitante, config.campos_fixos
        self._escrever("#numero-guia-operadora", guia_prestador)
        self._escrever("#data-autorizacao", autorizacao.strftime("%d%m%Y"))
        self._escrever("#data-validade-senha", validade.strftime("%d%m%Y"))
        self._escrever("#nome-profissional-solicitante", s["nome"])
        self._escolher("#conselho-profissional", s["conselho"])
        self._escolher("#uf-conselho-profissional", s["uf"])
        self._escrever("#numero-registro-conselho", s["numero_conselho"])
        self._escolher_cbo(s["cbo"])
        self._escolher("#carater-atendimento", f["carater_atendimento"])
        self._escrever("#data-solicitacao", autorizacao.strftime("%d%m%Y"))
        self._escolher("#flag-atendimento-rn", "Não")
        self.page.locator("#indicacao-clinica").fill(indicacao)
        self._escolher("#tipo-atendimento", f["tipo_atendimento"])
        self._escolher("#indicador-acidente", "Não Acidente")
        self._escolher("#tipo-consulta", f["tipo_consulta"])
        self._escolher("#regime-atendimento", f["regime_atendimento"])

    def _escolher_cbo(self, cbo: str) -> None:
        campo = self.page.locator("#cbo")
        campo.click()
        campo.fill("")
        campo.type(cbo, delay=60)
        sugestao = self.page.locator(".ui-menu-item, ul.ui-autocomplete li").filter(has_text=cbo).first
        sugestao.wait_for(timeout=10000)
        sugestao.click()

    def apagar_pre_preenchidos(self) -> None:
        botoes = self.page.locator(".bt-excluir-procedimento-realizado:visible")
        while botoes.count():
            botoes.first.click()
            self.page.wait_for_timeout(PAUSA_MS)

    def incluir(self, linha: Linha) -> None:
        p = self.page
        self._escrever("input[name='per.data']", linha.data.strftime("%d%m%Y"))
        self._escrever("input[name='per.hora-inicial']", "0800")
        cod = p.locator("input[name='per.codigo-procedimento']")
        cod.click()
        cod.fill("")
        cod.type(linha.codigo, delay=40)
        p.locator("a.btn-busca-procedimento:visible").first.click()
        p.wait_for_function("() => document.querySelector(\"input[name='per.descricao-procedimento']\").value !== ''",
                            timeout=15000)
        self._escrever("input[name='per.quantidade']", "1")
        self._escrever("input[name='per.valor-unitario']", digitos_valor(linha.valor))
        p.click("#incluirPer")
        p.wait_for_timeout(PAUSA_MS * 2)
        alerta = self._alerta()
        if alerta:
            raise NaoFaturar(f"O portal recusou a linha {linha.data:%d/%m} {linha.codigo}: {alerta}")

    def _alerta(self) -> str:
        janelas = self.page.locator(".ui-dialog:visible")
        if not janelas.count():
            return ""
        texto = " ".join(janelas.first.inner_text().split())[:200]
        fechar = janelas.first.locator("a, button").filter(has_text="Fechar").first
        if fechar.count():
            fechar.click()
        return texto

    def total(self) -> Decimal:
        texto = self.page.locator("body").inner_text()
        marca = "Valor Total da Guia:"
        trecho = texto[texto.index(marca) + len(marca):].split("\n")[0] if marca in texto else ""
        return ler_valor_portal(trecho) if trecho.strip() else Decimal("0")


_JS_LER_PRE_PREENCHIDOS = r"""
() => {
  const tabelas = Array.from(document.querySelectorAll("table"))
    .filter((t) => /Descrição do Procedimento/i.test(t.innerText) && !t.querySelector("table"));
  const res = {};
  for (const t of tabelas) {
    const cab = Array.from(t.querySelectorAll("th")).map((c) => c.innerText.trim());
    const iCod = cab.findIndex((c) => /Código do Procedimento/i.test(c));
    const iQtd = cab.findIndex((c) => /^Qtde/i.test(c));
    for (const tr of t.querySelectorAll("tr")) {
      if (!tr.querySelector(".bt-excluir-procedimento-realizado")) continue;
      const tds = tr.querySelectorAll("td");
      const cod = (tds[iCod] || {}).innerText?.trim();
      const qtd = parseInt((tds[iQtd] || {}).innerText || "0", 10);
      if (cod) res[cod] = (res[cod] || 0) + qtd;
    }
  }
  return res;
}
"""
