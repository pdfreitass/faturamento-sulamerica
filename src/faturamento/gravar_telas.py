"""Fase 1: gravador de telas do portal SulAmérica, só de leitura.

Abre o Chrome num perfil próprio. Uma pessoa faz o login e navega; em cada tela, carrega
Enter no terminal e o gravador guarda a estrutura dessa tela (campos, botões, tabelas) em
capturas/, sem valores nem dados de pacientes. O "Confirmar" final da guia fica bloqueado.

    uv run python -m faturamento.gravar_telas
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from playwright.sync_api import sync_playwright

from faturamento.mapa import JS_BLOQUEAR_CONFIRMAR_FINAL, capturar, para_markdown

RAIZ = Path(__file__).resolve().parents[2]
PERFIL = RAIZ / "perfil_sulamerica"
CAPTURAS = RAIZ / "capturas"
PORTAL = "https://saude.sulamericaseguros.com.br/prestador/"  # se não abrir o login, navegar à mão

INSTRUCOES = """
Gravador de telas do portal SulAmérica (Fase 1, só leitura)
- Faça o login no Chrome que abriu (o captcha e os códigos são consigo).
- Em cada tela que quer mapear, volte aqui, escreva um nome curto e carregue Enter.
- Telas a mapear: menu Faturamento, pesquisa por código do segurado, lista de autorizações,
  janela Seleção de Guia, formulário da guia (role a página até ao fim antes de gravar),
  e a área de procedimentos.
- O "Confirmar" do fim da guia está bloqueado. Saia da guia sem faturar.
- Linha vazia termina.
"""


def _gravar(nome: str, url: str, frames: list[dict], sessao: str) -> Path:
    CAPTURAS.mkdir(exist_ok=True)
    base = CAPTURAS / f"mapa_{sessao}"
    with (base.with_suffix(".md")).open("a", encoding="utf-8") as md:
        md.write(para_markdown(nome, url, frames) + "\n")
    dados = json.loads(base.with_suffix(".json").read_text(encoding="utf-8")) if base.with_suffix(".json").exists() else []
    dados.append({"tela": nome, "url": url.split("?")[0], "frames": frames})
    base.with_suffix(".json").write_text(json.dumps(dados, ensure_ascii=False, indent=1), encoding="utf-8")
    return base.with_suffix(".md")


def main() -> None:
    print(INSTRUCOES)
    sessao = datetime.now().strftime("%Y%m%d_%H%M")
    with sync_playwright() as p:
        contexto = p.chromium.launch_persistent_context(
            str(PERFIL), channel="chrome", headless=False, no_viewport=True, args=["--start-maximized"]
        )
        contexto.add_init_script(JS_BLOQUEAR_CONFIRMAR_FINAL)
        pagina = contexto.pages[0] if contexto.pages else contexto.new_page()
        pagina.goto(PORTAL)
        while True:
            nome = input("Nome desta tela (Enter vazio para sair): ").strip()
            if not nome:
                break
            pagina = contexto.pages[-1]  # a última aba aberta é a que está à frente
            frames = capturar(pagina)
            destino = _gravar(nome, pagina.url, frames, sessao)
            campos = sum(len(f.get("campos", [])) for f in frames)
            print(f"  gravado: {campos} campos em {len(frames)} frame(s) -> {destino}")
        contexto.close()


if __name__ == "__main__":
    main()
