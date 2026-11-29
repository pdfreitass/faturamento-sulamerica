# Plano proposto (28/11/2026, para o Pedro aprovar)

Objetivo: o programa fatura sozinho as guias SP/SADT no portal da SulAmérica, como a responsável faz à mão
(ver [FLUXO_ATUAL.md](FLUXO_ATUAL.md)), e diz o que ficou por faturar e porquê.

Stack: a mesma da automação de confirmação, para reaproveitar o que já se sabe. Python + uv, Playwright (Chromium com perfil
persistente), SQLite local e pytest.

## Fase 1: mapear o portal sem submeter nada
- O robô abre o portal num perfil próprio (`perfil_sulamerica/`) e uma pessoa faz o login.
- O robô percorre Faturamento › Validar Procedimento Autorizado › pesquisa por matrícula › Seleção de Guia (SADT) ›
  formulário, e regista os seletores de cada campo e botão. **Nunca clica em Confirmar.**
- Ver o que o portal já traz preenchido (nº da guia, senha, datas, solicitante), para saber o que não precisa de vir do papel.
- Ver como se comporta quando a sessão expira (cerca de 30 min).
- Resultado: `docs/MAPA_DO_PORTAL.md`, sem dados de pacientes.

## Fase 2: entrada dos dados de cada guia
- Uma guia a faturar tem: a matrícula, os últimos dígitos da senha (para escolher a autorização), o tipo de terapia,
  as datas das sessões e, se o portal não os trouxer, o solicitante e os números da VPP.
- Uma tabela de configuração por terapia (código, valor, indicação clínica, tipo de atendimento e de consulta), preenchida com a responsável.
- **As datas são digitadas pela equipa** a partir da guia em papel (decisão do Pedro, 28/11/2026), num formulário simples por guia.
- **Página "Guias por faturar"** (decisão do Pedro, 29/11/2026), no estilo do painel das confirmações, a correr no PC da clínica:
  - "Nova guia" (campos confirmados no teste de 29/11): da VPP, a carteira, a senha, o "Nº da Guia no Prestador" e a validade;
    da guia comprovante presencial, as datas das sessões clicadas num calendário. A data da autorização e os códigos
    autorizados o robô lê sozinho no portal (lista de autorizações e procedimentos pré-preenchidos);
  - lista com o estado de cada guia: por faturar, à espera de conferência, faturada, ou com problema e o motivo;
  - botão "Faturar", que manda o robô tratar as guias uma a uma.
- O resto (códigos, valores, solicitante, campos fixos) vem de `config/faturamento.json` e do portal.
- Os dados ficam no SQLite local (fora do git).

## Fase 3: preencher em modo conferência
- O robô preenche a guia toda (cabeçalho, solicitante, campos fixos, apaga os 2 procedimentos pré-preenchidos, lança
  cada sessão) e **para antes do Confirmar**.
- Verifica o total contra o esperado (n.º de sessões × valor) e tira uma captura (em `capturas/`, fora do git).
- Uma pessoa confere no ecrã e clica em Confirmar. Testes com páginas falsas do portal (HTML local) para não depender do site real.

## Fase 4: faturar sozinho (só com autorização do Pedro)
- O robô clica em Confirmar, regista o resultado e passa à guia seguinte.
- Relatório no fim: guias faturadas, guias por faturar e o motivo de cada uma (total diferente, autorização não
  encontrada, data antes da autorização, sessão expirada...).
- Mais tarde, se fizer sentido: entrar no painel da automação de confirmação como mais uma automação.

## O que é preciso do Pedro ou da responsável antes da Fase 2
1. ~~Decidir como entram as datas das sessões~~: a equipa digita (28/11/2026).
2. ~~A tabela de códigos e valores~~: recebida em 29/11 (`config/faturamento.json`). Falta saber que terapia é cada código 5000xxxx.
3. As dúvidas de `PROBLEMAS.md`.
