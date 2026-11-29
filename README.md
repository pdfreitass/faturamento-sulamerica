# Faturamento SulAmérica (Climeq)

Programa que fatura as guias SP/SADT da Climeq no portal do prestador da SulAmérica Saúde, preenchendo o formulário
com Playwright, porque não há API da SulAmérica.

- Fluxo manual de referência: [docs/FLUXO_ATUAL.md](docs/FLUXO_ATUAL.md)
- Mockup que a responsável aprovou: [docs/mockup-faturamento-guia.html](docs/mockup-faturamento-guia.html)
- Plano proposto: [docs/PLANO.md](docs/PLANO.md)
- Estado e decisões: [docs/ESTADO_DO_PROJETO.md](docs/ESTADO_DO_PROJETO.md)
- **Instalar e usar na clínica: [docs/INSTALAR_NA_CLINICA.md](docs/INSTALAR_NA_CLINICA.md)**

## Guias por faturar (Fase 2)

Duplo clique em `guias_por_faturar.bat` (ou `uv run python -m faturamento.painel`), que abre http://127.0.0.1:8020.

- **Nova guia:** da VPP, a carteira, a senha, o nº da guia no prestador e a validade; da guia comprovante presencial,
  as datas das sessões, clicadas no calendário.
- A lista mostra a carteira e a senha mascaradas e o estado de cada guia. As guias ficam em `dados/faturamento.db`
  (só neste PC, fora do git).
- **Faturar (Fase 3, modo conferência):** abre o Chrome do robô (perfil `perfil_sulamerica/`). Uma pessoa faz o login.
  Para cada guia por faturar, o robô:
  - pesquisa a carteira e abre a autorização cuja nº é a senha;
  - lê a data da autorização e os códigos e quantidades autorizados;
  - preenche a guia e confere o total;
  - **para antes do Confirmar**, deixando a guia aberta numa aba.

  Depois de conferir e confirmar no portal, carrega-se em "Já confirmei no portal" na lista. Se algo não bater
  (sessões a mais, código sem valor, total diferente, alerta do portal), a guia fica em "Problema" com o motivo.

## Fase 1: mapear o portal (só leitura)

Duplo clique em `mapear_portal.bat` (ou `uv run python -m faturamento.gravar_telas`).

1. Abre um Chrome próprio (perfil em `perfil_sulamerica/`). Faça o login: o captcha e os códigos são consigo.
2. Navegue até cada tela. No terminal, escreva um nome curto (por exemplo, "lista de autorizações") e carregue Enter.
3. O gravador guarda os rótulos, os seletores, as opções e os cabeçalhos das tabelas em `capturas/` (fora do git).
   Não guarda valores e apaga números com 6 ou mais dígitos.
4. O "Confirmar" do fim da guia está bloqueado neste Chrome. O "Confirmar" da janela Seleção de Guia funciona.

Testes: `uv run pytest`.

Projeto separado da automação de confirmação por WhatsApp (`Automacao_climeq`).
