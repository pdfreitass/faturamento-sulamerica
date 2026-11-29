# Mapa do portal SulAmérica (faturamento SP/SADT)

Levantado ao vivo em 29/11/2026 com o login do faturamento, em modo teste: a guia foi preenchida e **não** foi confirmada.
Só tem a estrutura (seletores e regras). Nenhum dado de paciente.

## Acesso
- O login **"RECEPÇÃO" não tem** Contas Médicas: o portal devolve `/prestador/login/?accessError=2`. É preciso o login do faturamento.
- Menu: Serviços Médicos › Contas Médicas › Faturamento
  (`/prestador/servicos-medicos/contas-medicas/faturamento-tiss-3/faturamento/`).
- Submenu do Faturamento: Fechamento de lote, Guia de consulta, Guia de SP/SADT, Guia de Resumo de Internação,
  Guia de Honorário Médico, **Validar procedimento autorizado**, 2ª via de GRD/Guia.
- Também existe Transferência de Arquivo › **Lote XML** (`/prestador/transferencia-de-arquivo/enviar-arquivos/`).

## 1. Validar procedimento autorizado
URL: `.../faturamento/validar-procedimento-autorizado/`

| Campo | Seletor | Notas |
|---|---|---|
| Pesquisa por período | `#tipo-pesquisa-periodo` + `#data-inicial`, `#data-final` | rádio |
| Pesquisa por código do segurado | `#tipo-pesquisa-codigo-beneficiario` | rádio |
| Carteira, em 5 partes | `#codigo-beneficiario-1` … `-5` | 3 + 5 + 4 + 4 + 4 dígitos |
| Pesquisar | `#btn-pesquisar-procedimentos` | é um `<a>` |

Resultado: tabela "Nº Autorização | Data | Código do Beneficiário | Nome do Beneficiário", com todas as autorizações do paciente.
**O nº de autorização é igual à senha da VPP**, por isso a autorização certa encontra-se pela senha completa.

## 2. Janela "Seleção de Guia"
Abre ao clicar no nº de autorização.
- Tipo de guia: `#selectTipoGuia`, com os valores `sadt`, `honorario` e `internacao`.
- Confirmar: `#btn-confirmar-pesquisa`. Este Confirmar só abre a guia e não fatura.

## 3. Guia de SP/SADT – Incluir
URL: `.../faturamento/guia-de-sp-sadt/guia-de-sp-sadt-incluir.htm`

| Campo | Seletor | Valor que usamos | Notas |
|---|---|---|---|
| Token | `#cod-validacao` | vazio | |
| Justificativa | `#ausencia-cod-validacao` | não mexer | |
| Número Guia Operadora | `#numero-guia-operadora` | "Nº da Guia no Prestador" da VPP | não existe outro campo "guia do prestador" |
| Senha | `#numero-senha` | — | **já vem preenchida** |
| Data da autorização | `#data-autorizacao` | da VPP | escrever só os dígitos |
| Data de validade da senha | `#data-validade-senha` | da VPP | escrever só os dígitos |
| Código na operadora / contratado | `#numero-profissional-operadora`, `#nome-contratado-solicitante` | — | já vêm preenchidos |
| Profissional solicitante | `#nome-profissional-solicitante` | `config` | |
| Conselho / UF | `#conselho-profissional` / `#uf-conselho-profissional` | CRM / RJ | selects |
| Nº no conselho | `#numero-registro-conselho` | `config` | |
| CBO | `#cbo` | `config` | **autocomplete**: escrever e clicar a sugestão `.ui-menu-item` ("225125 - MEDICO CLINICO") |
| Caráter do atendimento | `#carater-atendimento` | Eletivo | |
| Data da solicitação | `#data-solicitacao` | = data da autorização | |
| Atendimento a RN | `#flag-atendimento-rn` | Não | |
| Indicação clínica | `#indicacao-clinica` | por terapia | textarea |
| Tipo de atendimento | `#tipo-atendimento` | Outras Terapias | |
| Indicação de acidente | `#indicador-acidente` | Não Acidente | |
| Tipo de consulta | `#tipo-consulta` | Por Encaminhamento | |
| Motivo de encerramento | `select[name='guia-sadt.motivo-encerramento.codigo']` | não mexer | |
| Regime de atendimento | `#regime-atendimento` | Ambulatorial | |

### Procedimentos executados
- A guia **já traz os procedimentos autorizados**, com a quantidade autorizada (ex.: 012) e valor 0. Apagam-se com
  `.bt-excluir-procedimento-realizado` (não pediu confirmação).
- Para cada linha:
  1. Data: `input[name='per.data']`. Escrever só os dígitos (`21082026`) e Tab.
  2. Hora inicial: `input[name='per.hora-inicial']`, qualquer uma (ex.: `0800`).
  3. Código: `input[name='per.codigo-procedimento']` e depois o botão **Ok** `a.btn-busca-procedimento`, que preenche a descrição.
     Sem o Ok, o portal acusa "Descrição: preenchimento obrigatório".
  4. Quantidade: `input[name='per.quantidade']` = 1 (regra `valid-igual-um`).
  5. Valor unitário: `input[name='per.valor-unitario']`, escrito em dígitos (`3335` → 33,35).
  6. **Incluir Procedimento:** `#incluirPer`.
- A tabela mostra Data, Tabela, Código, Descrição, Qtde, Via, Tec, Red/Acresc, Valor unitário, Valor total,
  Membro de equipe e Crítica. O total aparece em "Valor Total da Guia: R$ …".
- Os erros aparecem numa janela `.ui-dialog` ("Alerta: … preenchimento obrigatório!").

### Fim
- **`#confirmar-inclusao-sadt` ("Confirmar") é a submissão real.** Em modo teste fica bloqueado.
- Também há "Outras Despesas" (`#outras-desp-sadt`) e Observações (`#observacao`).

## Resultado do teste de 29/11/2026
Guia de fisioterapia com 1 sessão nos 2 códigos: 20103476 (R$ 33,35) + 20103514 (R$ 21,63) = **R$ 54,98**.
Sem alertas do portal. Parado antes do Confirmar.
