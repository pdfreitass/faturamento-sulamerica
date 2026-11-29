# Faturamento SulAmérica (Climeq): instruções para o Claude

## Ao começar qualquer sessão neste projeto
0. `git pull --ff-only` antes de mexer em qualquer coisa.
1. **Ler `docs/ESTADO_DO_PROJETO.md`**: o que é o projeto, as decisões do Pedro, o estado atual e os próximos passos.
2. **Ler `PROBLEMAS.md`** e dizer ao Pedro, numa linha, quantos itens estão em aberto e quais são os mais urgentes.

## Durante o trabalho
- Todo o problema encontrado vai para `PROBLEMAS.md`. Formato: `- <emoji> **Título curto.** Explicação.`
  (🐞 erro, ⚠️ atenção, ❓ dúvida, 🔧 por fazer, ✅ resolvido com data).
- O fluxo manual de referência está em `docs/FLUXO_ATUAL.md`.

## Ao entregar trabalho
- Atualizar `docs/ESTADO_DO_PROJETO.md` no mesmo commit.
- Depois de confirmar que não vão dados de pacientes nem segredos: commit e push.

## Regras que não mudam
- **Dados de pacientes nunca vão para o git**: nomes, carteirinhas/matrículas, números de guia, senhas, datas de sessões,
  vídeos, fotos e capturas do portal. Ficam em `dados/`, `capturas/` e `relatorios/` (ignorados).
  Os exemplos e os testes usam números fictícios.
- **Nada é faturado de verdade sem autorização expressa do Pedro.** O clique em **Confirmar** no portal é a submissão.
  Até o Pedro autorizar, o robô preenche a guia e para antes do Confirmar (modo conferência).
- **O login, o captcha e os códigos por SMS ou e-mail ficam com uma pessoa.** Não se contornam.
  A sessão do navegador fica em `perfil_sulamerica/` (ignorado).
- Credenciais só no `.env` (fora do git).
- Os dados internos da clínica (médico solicitante, códigos, valores) **vão** para este repositório privado, em `config/`.
- Quando o programa não fatura uma guia (por dúvida ou de propósito), fica registado com o motivo e entra no relatório.
- Testes: `uv run pytest`.
