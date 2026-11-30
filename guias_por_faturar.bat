@echo off
rem Abre a pagina "Guias por faturar" em http://127.0.0.1:8020 (so neste PC).
cd /d "%~dp0"
git pull --ff-only
uv sync -q
uv run python -m faturamento.painel --abrir
pause
