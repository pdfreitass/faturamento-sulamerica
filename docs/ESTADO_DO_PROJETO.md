# Estado do projeto

## O que é
Automação do faturamento das guias SulAmérica da Climeq no portal do prestador, com Playwright (não há API).
Projeto novo, separado da automação de confirmação por WhatsApp.

## Decisões do Pedro
- 28/11/2026: projeto em `C:\Users\pedro\faturamento-sulamerica`, com um repositório privado próprio no GitHub.
- 28/11/2026: nada é faturado de verdade sem autorização expressa do Pedro. O robô para antes do "Confirmar".
- 28/11/2026: sem lote XML TISS. A responsável nunca o usou e a Amplimed não regista as presenças das terapias.
  O robô preenche o formulário do portal.
- O login, o captcha e os códigos ficam com uma pessoa. Dados de pacientes nunca vão para o git.

## Estado atual (28/11/2026)
- Fluxo manual reconstruído a partir do vídeo da responsável: [FLUXO_ATUAL.md](FLUXO_ATUAL.md).
- A responsável respondeu: token vazio, fatura por pacote e por mês, botão Confirmar, sem presenças na Amplimed, sem XML.
- Plano proposto em [PLANO.md](PLANO.md), à espera da aprovação do Pedro.
- Ainda não há código.

## Próximos passos
1. Pedro aprova o plano e decide como entram as datas das sessões.
2. Fase 1: mapear o portal em modo leitura, sem submeter nada.
