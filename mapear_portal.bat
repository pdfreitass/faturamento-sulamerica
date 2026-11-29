@echo off
rem Fase 1: abre o portal SulAmerica num Chrome proprio e grava a estrutura das telas (so leitura).
cd /d "%~dp0"
git pull --ff-only
uv sync -q
uv run python -m faturamento.gravar_telas
pause
