# Faturamento SulAmérica: fluxo atual (do vídeo de 28/11/2026)

Fonte: vídeo de 4 min 15 s da responsável a faturar uma guia de **fisioterapia** (SP/SADT), mais a transcrição do áudio.
Sem dados de pacientes nem de profissionais neste ficheiro. O vídeo e as imagens ficam fora do git.

## Documentos em papel que alimentam o faturamento
- **VPP (Validação Prévia de Procedimentos) / Solicitação SP/SADT**, impressa do portal na autorização. Tem: matrícula (carteira),
  nº da guia na operadora, nº da guia do prestador, senha, data da autorização, validade da senha, médico solicitante.
- **Folha de frequência / comprovante presencial**: as datas de cada sessão, assinadas pelo paciente.
- O pedido médico, com o médico solicitante e o CRM.

## Os dois papéis em detalhe (fotos de 28/11/2026, sem dados copiados)
**VPP: Validação Prévia de Procedimentos / Solicitação de SP/SADT** (impressa do portal no dia da autorização)
- Dados da solicitação: código na operadora (Climeq), nº da guia (operadora), nº da guia principal, **senha**, status
  (Autorizado), nº da guia no prestador, CNES, data da solicitação, **data da autorização**, **data de validade**.
- Beneficiário: nome, nascimento, sexo, plano, produto, **carteira (matrícula)**.
- Atendimento: data, caráter (Eletivo).
- **Procedimentos:** código, descrição, **quantidade solicitada e autorizada** por código (ex.: 12 e 12, ou 20 e 20).
  A descrição do código parece ser a indicação clínica do portal (ex.: "patologia neurológica...").
- **Não traz o médico solicitante:** esse vem do pedido médico.

**Guia Comprovante Presencial** (folha da SulAmérica preenchida à mão)
- Cabeçalho: registro ANS, nº da guia do prestador, código na operadora, contratado, CNES, **profissional executante**
  (conselho, nº, UF, CBO).
- Até 25 linhas, **uma por sessão**: data do atendimento, nº da carteira, nome do beneficiário, nº da guia principal e
  **assinatura do paciente**.
- A equipa anota à mão no topo os códigos autorizados e a quantidade, e às vezes a validade.
- Cada data parece valer para **os dois códigos** (os dois estão anotados no topo da mesma folha).

## Passo a passo no portal (confirmado pela responsável em 29/11/2026)
1. Login em saude.sulamericaseguros.com.br (prestador). A sessão expira em cerca de 30 min.
2. **Serviços Médicos › Contas Médicas › Faturamento (TISS 3) › Validar Procedimento Autorizado**.
3. Escolher **Código do Segurado**, escrever a **matrícula** (está na VPP e na carteirinha) e clicar em **Pesquisar**.
4. Aparecem **todas as autorizações** do paciente na clínica (nº autorização, data, carteira, nome).
   Para saber qual é a certa: comparar os **últimos dígitos da senha** da VPP com o nº de autorização na lista.
5. Clicar nessa linha. Na janela **Seleção de Guia** escolher **tipo = SADT** e clicar em **Confirmar**.
6. Cabeçalho da guia (padrão ANS RN 305):
   - **Token:** fica **sempre vazio**.
   - **Nº da guia do prestador** e **nº da guia na operadora**: é **o mesmo número**, tirado da VPP.
     No vídeo foi o "Nº da Guia no Prestador" da VPP (confirmar ao mapear o portal).
   - **Data da autorização** e **data de validade da senha**: da VPP.
7. **Solicitante:** é **sempre o mesmo médico** (nome, CRM, UF RJ, nº do conselho, CBO). Os valores estão em
   `config/faturamento.json`.
8. **Dados da solicitação:** caráter **Eletivo**; data da solicitação **= data da autorização**; atendimento a RN **Não**;
   **indicação clínica** conforme a terapia (fisio: patologia neurológica; psico: TAG; fono: dificuldade de fala).
9. **Dados do atendimento:** tipo de atendimento **Outras terapias**; indicação de acidente **Não acidente**;
   tipo de consulta **Por encaminhamento**; regime de atendimento **Ambulatorial**.
10. **Procedimentos executados:**
    - Apagar os **2 procedimentos pré-preenchidos**.
    - Para **cada sessão** da guia comprovante presencial: data, uma **hora qualquer**, **código**, quantidade 1,
      **valor unitário** e depois **Incluir Procedimento**.
    - A fisioterapia tem **2 códigos** e **cada data vai nos dois**: primeiro todas as datas do 1.º código, depois as mesmas do 2.º.
    - **Regra da SulAmérica:** nenhuma data pode ser anterior à data da autorização. As sessões feitas antes ficam com a data da autorização.
11. Conferir o **valor total da guia** e clicar em **Confirmar**. A guia fica **faturada** (é a submissão real).

## Tabela de procedimentos (da responsável, 29/11/2026)
Ver `config/faturamento.json`.

| Código | Valor (R$) | Terapia |
|---|---|---|
| 20103476 | 33,35 | Fisioterapia (patologia neurológica) |
| 20103514 | 21,63 | Fisioterapia (patologia osteomioarticular da coluna) |
| 50000470 | 59,66 | a confirmar |
| 50000616 | 59,66 | a confirmar |
| 50000080 | 61,92 | a confirmar |

## Respostas da responsável
28/11/2026:
- O token fica sempre vazio. O botão final é Confirmar. A Amplimed não regista as presenças. Nunca usou XML.

29/11/2026 (mockup):
- O passo a passo estava certo, com três correções: na Seleção de Guia o botão é **Confirmar**; o nº da guia do prestador e o
  da operadora são o mesmo número; faltava uma etapa só para os **dados do atendimento**.
- A data da autorização nas sessões anteriores é **regra da SulAmérica**.
- A hora de cada sessão **pode ser qualquer uma**.
- Na fisioterapia, os 2 códigos levam **as mesmas datas**.
- Quando fatura: "Outro", ou seja, por pacote e por mês.
- **Consultas médicas e as outras terapias usam outro tipo de guia** (não o SADT deste fluxo).
