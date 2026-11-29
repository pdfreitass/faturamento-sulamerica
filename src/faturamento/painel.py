"""Página "Guias por faturar": a equipa regista cada guia (VPP + datas das sessões) e acompanha o estado.

    uv run python -m faturamento.painel      ->  http://127.0.0.1:8020
"""

from __future__ import annotations

from datetime import date
from pathlib import Path

import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from faturamento.banco import Estado, GuiaDuplicada, NaoPodeApagar, RepositorioGuias
from faturamento.guias import ErroValidacao, mascarar, validar_nova_guia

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
}


def criar_app(repo: RepositorioGuias, hoje=date.today) -> FastAPI:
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
             "aviso": aviso, "hoje": hoje()},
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

    return app


def main() -> None:
    app = criar_app(RepositorioGuias(BASE_DE_DADOS))
    print(f"Guias por faturar: http://127.0.0.1:{PORTA}")
    uvicorn.run(app, host="127.0.0.1", port=PORTA, log_level="warning")


if __name__ == "__main__":
    main()
