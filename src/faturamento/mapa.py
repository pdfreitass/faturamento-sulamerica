"""Captura a estrutura das telas do portal (campos, botões, tabelas), nunca os valores.

Usado na Fase 1 para mapear o portal sem guardar dados de pacientes: lê os rótulos, os
identificadores e as opções fixas dos campos, e apaga dos textos qualquer número com 6 ou mais
dígitos (carteiras, guias, senhas).
"""

from __future__ import annotations

import re
from urllib.parse import urlsplit

from playwright.sync_api import Page

MAX_OPCOES = 30
MAX_TEXTO = 80
_NUMERO_LONGO = re.compile(r"\d(?:[ .]?\d){5,}")  # 6+ dígitos, mesmo agrupados; datas ficam

# Corre dentro da página. Devolve a estrutura do documento, sem os valores dos campos.
_JS_EXTRAIR = r"""
() => {
  const limpo = (t) => (t || "").replace(/\s+/g, " ").trim();
  const visivel = (el) => !!(el.offsetWidth || el.offsetHeight || el.getClientRects().length);
  const textoAnterior = (el) => {
    let no = el;
    for (let nivel = 0; nivel < 3 && no; nivel++) {
      let irmao = no.previousSibling;
      while (irmao) {
        const t = limpo(irmao.textContent);
        if (t) return t.slice(-80);
        irmao = irmao.previousSibling;
      }
      no = no.parentElement;
    }
    return "";
  };
  const rotulo = (el) => {
    if (el.id) {
      const l = document.querySelector(`label[for="${CSS.escape(el.id)}"]`);
      if (l && limpo(l.textContent)) return limpo(l.textContent);
    }
    const envolvente = el.closest("label");
    if (envolvente && limpo(envolvente.textContent)) return limpo(envolvente.textContent);
    return limpo(el.getAttribute("aria-label")) || limpo(el.getAttribute("title"))
      || limpo(el.getAttribute("placeholder")) || textoAnterior(el);
  };
  const botoes = new Set(["button", "submit", "image", "reset"]);
  const campos = [];
  for (const el of document.querySelectorAll("input, select, textarea, button, a[onclick], a[href^='javascript']")) {
    const tag = el.tagName.toLowerCase();
    const tipo = tag === "input" ? (el.type || "text") : tag;
    if (tipo === "hidden") continue;
    const ehBotao = tag === "button" || tag === "a" || botoes.has(tipo);
    const item = {
      tag, tipo, id: el.id || "", nome: el.getAttribute("name") || "",
      rotulo: ehBotao ? "" : rotulo(el),
      texto: ehBotao ? limpo(el.innerText || el.value || el.getAttribute("alt") || el.title) : "",
      obrigatorio: el.required || /\*/.test(rotulo(el)),
      desativado: !!el.disabled || !!el.readOnly,
      visivel: visivel(el),
    };
    if (tag === "select") item.opcoes = Array.from(el.options).map((o) => limpo(o.text));
    campos.push(item);
  }
  const titulos = Array.from(document.querySelectorAll("h1, h2, h3, h4, legend, caption"))
    .map((e) => limpo(e.textContent)).filter(Boolean);
  const tabelas = Array.from(document.querySelectorAll("table")).map((t) => {
    const linha = t.querySelector("thead tr") || t.querySelector("tr");
    const cab = linha ? Array.from(linha.querySelectorAll("th")).map((c) => limpo(c.textContent)) : [];
    return { cabecalho: cab, linhas: t.querySelectorAll("tbody tr").length };
  }).filter((t) => t.cabecalho.length);
  return { titulo: limpo(document.title), titulos, campos, tabelas };
}
"""

# Instalado em todas as páginas do gravador: impede o "Confirmar" final da guia (o que fatura).
JS_BLOQUEAR_CONFIRMAR_FINAL = r"""
(() => {
  // O formulário da guia é o que tem o botão "Incluir Procedimento" (pode ser <input>, sem innerText).
  const ehFormularioDaGuia = () => Array.from(document.querySelectorAll("button, input, a"))
    .some((el) => /Incluir Procedimento/i.test(el.innerText || el.value || ""));
  document.addEventListener("click", (ev) => {
    const alvo = ev.target.closest("button, input[type=button], input[type=submit], input[type=image], a");
    if (!alvo) return;
    const texto = (alvo.innerText || alvo.value || alvo.title || alvo.getAttribute("alt") || "").trim();
    if (/confirmar|enviar|faturar/i.test(texto) && ehFormularioDaGuia()) {
      ev.preventDefault();
      ev.stopImmediatePropagation();
      window.__confirmarBloqueado = (window.__confirmarBloqueado || 0) + 1;
      alert("Bloqueado pelo gravador: na Fase 1 nada é faturado. Feche esta guia sem confirmar.");
    }
  }, true);
})();
"""


def limpar_texto(texto: str) -> str:
    """Corta textos longos e apaga números com 6 ou mais dígitos (carteiras, guias, senhas)."""
    return _NUMERO_LONGO.sub("…", texto or "")[:MAX_TEXTO]


def caminho_sem_parametros(url: str) -> str:
    partes = urlsplit(url)
    return f"{partes.netloc}{partes.path}"


def _limpar_captura(bruta: dict) -> dict:
    campos = []
    for campo in bruta["campos"]:
        novo = {**campo, "rotulo": limpar_texto(campo["rotulo"]), "texto": limpar_texto(campo["texto"])}
        if "opcoes" in campo:
            opcoes = [limpar_texto(o) for o in campo["opcoes"]]
            novo["opcoes"] = opcoes[:MAX_OPCOES]
            novo["total_opcoes"] = len(opcoes)
        campos.append(novo)
    return {
        "titulo": limpar_texto(bruta["titulo"]),
        "titulos": [limpar_texto(t) for t in bruta["titulos"]],
        "campos": campos,
        "tabelas": [
            {"cabecalho": [limpar_texto(c) for c in t["cabecalho"]], "linhas": t["linhas"]}
            for t in bruta["tabelas"]
        ],
    }


def capturar(page: Page) -> list[dict]:
    """Estrutura de cada frame da página com campos (o portal usa frames em algumas telas)."""
    resultado = []
    for frame in page.frames:
        try:
            bruta = frame.evaluate(_JS_EXTRAIR)
        except Exception as erro:  # frame de outro domínio ou a recarregar
            resultado.append({"frame": caminho_sem_parametros(frame.url), "erro": str(erro)[:200]})
            continue
        if bruta["campos"] or bruta["tabelas"]:
            resultado.append({"frame": caminho_sem_parametros(frame.url), **_limpar_captura(bruta)})
    return resultado


def _linha_campo(campo: dict) -> str:
    nome = campo["texto"] or campo["rotulo"] or "(sem rótulo)"
    seletor = f"#{campo['id']}" if campo["id"] else (f"[name={campo['nome']}]" if campo["nome"] else "-")
    marcas = []
    if campo.get("obrigatorio"):
        marcas.append("obrigatório")
    if campo.get("desativado"):
        marcas.append("só leitura")
    if not campo.get("visivel"):
        marcas.append("escondido")
    extra = f" ({', '.join(marcas)})" if marcas else ""
    linha = f"| {nome} | {campo['tipo']} | `{seletor}` |{extra} |"
    if campo.get("opcoes"):
        mais = f" … (+{campo['total_opcoes'] - MAX_OPCOES})" if campo["total_opcoes"] > MAX_OPCOES else ""
        linha += f"\n|  ↳ opções | {'; '.join(campo['opcoes'])}{mais} | | |"
    return linha


def para_markdown(nome_tela: str, url: str, frames: list[dict]) -> str:
    partes = [f"## {nome_tela}", f"URL: `{caminho_sem_parametros(url)}`", ""]
    for frame in frames:
        partes.append(f"### Frame `{frame['frame']}`")
        if "erro" in frame:
            partes += [f"Não foi possível ler: {frame['erro']}", ""]
            continue
        if frame["titulos"]:
            partes.append("Secções: " + " · ".join(frame["titulos"]))
        if frame["campos"]:
            partes += ["", "| Campo / botão | Tipo | Seletor | Notas |", "|---|---|---|---|"]
            partes += [_linha_campo(c) for c in frame["campos"]]
        for tabela in frame["tabelas"]:
            partes.append(f"\nTabela ({tabela['linhas']} linhas): " + " · ".join(tabela["cabecalho"]))
        partes.append("")
    return "\n".join(partes)
