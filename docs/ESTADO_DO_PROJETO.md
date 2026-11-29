# Estado do projeto

## O que é
Automação do faturamento das guias SulAmérica da Climeq no portal do prestador, com Playwright (não há API).
Projeto novo, separado da automação de confirmação por WhatsApp.

## Decisões do Pedro
- 28/11/2026: projeto em `C:\Users\pedro\faturamento-sulamerica`, com um repositório privado próprio no GitHub.
- 28/11/2026: nada é faturado de verdade sem autorização expressa do Pedro. O robô para antes do "Confirmar".
- 28/11/2026: sem lote XML TISS. A responsável nunca o usou e a Amplimed não regista as presenças das terapias.
  O robô preenche o formulário do portal.
- 28/11/2026: as datas das sessões são digitadas pela equipa a partir da guia em papel (sem foto nem leitura automática).
- 29/11/2026: a responsável confirmou o mockup com pequenas correções; as regras fixas e os códigos ficam em `config/faturamento.json`.
- 29/11/2026: a entrada das guias é uma página "Guias por faturar" (carteira + senha + datas num calendário), com o estado de cada guia.
- O login, o captcha e os códigos ficam com uma pessoa. Dados de pacientes nunca vão para o git.

## Estado atual (28/11/2026)
- Fluxo manual reconstruído a partir do vídeo da responsável: [FLUXO_ATUAL.md](FLUXO_ATUAL.md).
- A responsável respondeu: token vazio, fatura por pacote e por mês, botão Confirmar, sem presenças na Amplimed, sem XML.
- 29/11/2026: o passo a passo do mockup foi confirmado (com 3 correções), e chegaram o solicitante fixo, os códigos, os valores e a indicação clínica.
- Plano proposto em [PLANO.md](PLANO.md), à espera da aprovação do Pedro.
- 29/11/2026: o Pedro aprovou o plano e a Bruna autorizou seguir. **Fase 1 em curso:** o gravador de telas (`mapear_portal.bat`) está pronto
  e testado com páginas falsas. Falta uma pessoa fazer o login e percorrer as telas.

- 29/11/2026: **Fase 2 feita:** página "Guias por faturar" (`guias_por_faturar.bat`), com o registo das guias, a validação,
  o calendário das sessões e a lista com o estado. 33 testes.

## Próximos passos
1. Fase 3: botão "Faturar". O robô pega em cada guia "por faturar", preenche-a no portal como no teste de 29/11, lê a data
   da autorização e os códigos autorizados, aplica as regras (quantidade autorizada, datas antes da autorização) e para
   antes do Confirmar (estado "esperando conferência").
2. Instalar no PC da clínica (git clone, uv sync, login do faturamento).
3. Esclarecer com a Bruna o "Fechamento de lote" e os códigos 5000xxxx.
