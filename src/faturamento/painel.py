"""Página "Guias por faturar": a equipa regista cada guia (VPP + datas das sessões) e acompanha o estado.

    uv run python -m faturamento.painel      ->  http://127.0.0.1:8020
"""

from __future__ import annotations

from datetime import date
from pathlib import Path

import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from faturamento.banco import Estado, GuiaDuplicada, NaoPodeApagar, RepositorioGuias
from faturamento.guias import ErroValidacao, mascarar, validar_nova_guia
from faturamento.robo import Execucao

PASTA = Path(__file__).resolve().parent
RAIZ = PASTA.parents[1]
BASE_DE_DADOS = RAIZ / "dados" / "faturamento.db"
PORTA = 8020
CAMPOS = ("carteira", "senha", "guia_prestador", "validade", "sessoes")

ROTULOS_ESTADO = {
    Estado.POR_FATURAR: ("neutro", "circle-dashed", "Por faturar"),
    Estado.EM_CONFERENCIA: ("atencao", "clock", "Esperando conferência"),
    Estado.FATURADA: ("ok", "circle-check", "Faturada"),
    Estado.PROBLEMA: ("erro", "circle-x", "Problema"),
}
AVISOS = {
    "criada": ("ok", "Guia registada."),
    "apagada": ("ok", "Guia apagada."),
    "nao_apaga": ("erro", "Esta guia já foi tratada pelo robô e não se pode apagar."),
    "robo": ("ok", "O robô começou. Faça o login no Chrome do robô, se ele pedir."),
    "robo_ocupado": ("erro", "O robô já está a trabalhar."),
    "nada": ("erro", "Não há guias por faturar."),
    "faturada": ("ok", "Guia marcada como faturada."),
    "voltou": ("ok", "A guia voltou a \"por faturar\"."),
}


def criar_app(repo: RepositorioGuias, hoje=date.today, execucao: Execucao | None = None) -> FastAPI:
    execucao = execucao or Execucao(repo)
    app = FastAPI(title="Faturamento SulAmérica", docs_url=None, redoc_url=None)
    app.mount("/static", StaticFiles(directory=PASTA / "static"), name="static")
    modelos = Jinja2Templates(directory=str(PASTA / "templates"))
    modelos.env.globals.update(mascarar=mascarar, rotulos_estado=ROTULOS_ESTADO)

    def pagina(request: Request, valores=None, erros=None, aviso=None, status=200) -> HTMLResponse:
        guias = repo.listar()
        contagem = repo.contagem()
        return modelos.TemplateResponse(
            request, "guias.html",
            {"guias": guias, "por_faturar": contagem.get(Estado.POR_FATURAR, 0), "valores": valores or {}, "erros": erros or {},
             "aviso": aviso, "hoje": hoje(), "robo": execucao.estado},
            status_code=status,
        )

    @app.get("/", response_class=HTMLResponse)
    def inicio(request: Request, aviso: str = ""):
        return pagina(request, aviso=AVISOS.get(aviso))

    @app.post("/guias", response_class=HTMLResponse)
    async def registar(request: Request):
        form = await request.form()
        valores = {c: str(form.get(c, "")).strip() for c in CAMPOS}
        try:
            repo.criar(validar_nova_guia(valores, hoje()))
        except ErroValidacao as erro:
            return pagina(request, valores, erro.erros, status=422)
        except GuiaDuplicada:
            erros = {"senha": "Esta senha já está registada numa guia da lista."}
            return pagina(request, valores, erros, status=422)
        return RedirectResponse("/?aviso=criada", status_code=303)

    @app.post("/guias/{ident}/apagar")
    def apagar(ident: int):
        try:
            repo.apagar(ident)
        except NaoPodeApagar:
            return RedirectResponse("/?aviso=nao_apaga", status_code=303)
        return RedirectResponse("/?aviso=apagada", status_code=303)

    @app.post("/faturar")
    def faturar():
        if not repo.contagem().get(Estado.POR_FATURAR):
            return RedirectResponse("/?aviso=nada", status_code=303)
        return RedirectResponse("/?aviso=" + ("robo" if execucao.iniciar() else "robo_ocupado"), status_code=303)

    @app.get("/estado")
    def estado():
        e = execucao.estado
        return JSONResponse({"a_correr": e.a_correr, "fase": e.fase, "feitas": e.feitas, "total": e.total})

    @app.post("/robo/fechar")
    def fechar_robo():
        execucao.fechar_navegador()
        return RedirectResponse("/", status_code=303)

    @app.post("/guias/{ident}/faturada")
    def marcar_faturada(ident: int):
        _mudar_se(repo, ident, {Estado.EM_CONFERENCIA}, Estado.FATURADA, "Confirmada no portal.")
        return RedirectResponse("/?aviso=faturada", status_code=303)

    @app.post("/guias/{ident}/voltar")
    def voltar(ident: int):
        _mudar_se(repo, ident, {Estado.EM_CONFERENCIA, Estado.PROBLEMA}, Estado.POR_FATURAR, "")
        return RedirectResponse("/?aviso=voltou", status_code=303)

    return app


def _mudar_se(repo: RepositorioGuias, ident: int, de: set[Estado], para: Estado, motivo: str) -> None:
    guia = repo.obter(ident)
    if guia and guia.estado in de:
        repo.mudar_estado(ident, para, motivo)


def _abrir_quando_pronto(url: str) -> None:
    """Abre o navegador só depois de o servidor aceitar ligações (evita o "conexão recusada")."""
    import socket
    import time
    import webbrowser

    for _ in range(120):
        try:
            with socket.create_connection(("127.0.0.1", PORTA), timeout=0.5):
                break
        except OSError:
            time.sleep(0.5)
    webbrowser.open(url)


def main() -> None:
    import sys
    import threading

    app = criar_app(RepositorioGuias(BASE_DE_DADOS))
    url = f"http://127.0.0.1:{PORTA}"
    print(f"Guias por faturar: {url}")
    print("Deixe esta janela aberta enquanto usa a pagina.")
    if "--abrir" in sys.argv:
        threading.Thread(target=_abrir_quando_pronto, args=(url,), daemon=True).start()
    uvicorn.run(app, host="127.0.0.1", port=PORTA, log_level="warning")


if __name__ == "__main__":
    main()
