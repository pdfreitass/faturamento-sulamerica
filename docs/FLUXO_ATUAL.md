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

## Passo a passo no portal
1. Login em saude.sulamericaseguros.com.br (prestador). A sessão expira em cerca de 30 min.
2. **Serviços Médicos › Contas Médicas › Faturamento (TISS 3) › Validar Procedimento Autorizado**.
3. Escolher **Código do Segurado**, escrever a **matrícula** (está na VPP e na carteirinha) e clicar em **Pesquisar**.
4. Aparecem **todas as autorizações** do paciente na clínica (nº autorização, data, carteira, nome).
   Para saber qual é a certa: comparar os **últimos dígitos da senha** da VPP com o nº de autorização na lista.
5. Clicar nessa linha. Na janela **Seleção de Guia** escolher **tipo = SADT** e **Continuar**.
6. Formulário da guia (padrão ANS RN 305):
   - **Token:** "ainda não vem", fica vazio (ver dúvida 1). Ao lado há um campo Justificativa.
   - **Nº da guia na operadora** e **nº da guia do prestador**: copiados da VPP.
   - **Data da autorização** e **data de validade da senha**: copiadas da VPP.
   - **Solicitante:** nome do médico que pediu, conselho CRM, UF RJ, nº do CRM, CBO.
   - **Caráter do atendimento:** Eletivo. **Data da solicitação:** sempre igual à data da autorização. **Atendimento a RN:** Não.
   - **Indicação clínica:** depende do procedimento. Na fisioterapia é "patologia neurológica". A responsável vai passar a lista por procedimento.
   - **Tipo de atendimento:** Outras terapias. **Indicação de acidente:** Não acidente. **Tipo de consulta:** Por encaminhamento (a confirmar).
     **Regime de atendimento:** Ambulatorial.
7. **Procedimentos executados:**
   - A guia já traz **2 procedimentos pré-preenchidos**, que se apagam antes de começar.
   - Para **cada sessão** da folha de frequência: data, hora, **código do procedimento**, quantidade 1, **valor unitário** e depois **Incluir Procedimento**.
   - A fisioterapia tem **2 códigos autorizados**. Primeiro entram todas as datas do 1.º código, depois todas do 2.º (no exemplo, 20 + 20).
     Valor de exemplo: R$ 33,35 por sessão.
   - **Regra:** nenhuma data pode ser anterior à data da autorização. Se a primeira sessão foi antes, fica com a data da autorização.
8. No fim, conferir o **valor total da guia** e **Confirmar**. Com isso a guia fica **faturada**, ou seja, é submetida.

## Respostas da responsável (28/11/2026, 20:37)
- Token: **fica sempre vazio** no faturamento.
- Quando se fatura: **por pacote e por mês** (falta saber como se combinam: um pacote que atravessa dois meses é faturado em duas partes?).
- Botão final: **Confirmar** diretamente, sem gravar primeiro nem enviar em lote.
- A Amplimed **não** regista as presenças das terapias: as datas só existem na folha de frequência em papel.
- **Nunca** usou "Transferência de Arquivo" nem XML.

## Dúvidas para a responsável ou o Pedro
1. **Token:** "o token não vem ainda". Fica sempre vazio no faturamento? Passa a ser obrigatório com a regra de 11/11? É preciso escolher uma justificativa?
2. **Datas anteriores à autorização:** juntar as sessões anteriores na data da autorização é regra da SulAmérica, ou é a forma que a clínica usa para o portal aceitar? Isto importa para o programa fazer igual.
3. **Hora de cada sessão:** a hora real ou uma hora qualquer (no vídeo, "8h, 9h")?
4. **Dois códigos da fisioterapia:** quais são, e como se reparte cada data entre os dois (as mesmas datas nos dois códigos?).
5. **Indicação clínica e tipo de consulta** por procedimento: lista prometida pela responsável.
6. **Valores:** tabela de valor por código (vem da tabela contratada?).
7. **Quando se fatura:** no fim do pacote (15 ou 20 sessões) ou ao fim do mês com o que estiver feito?
8. **Origem digital dos dados:** a Amplimed regista as presenças de cada sessão e a matrícula, a senha e o nº da guia? Se não, o programa precisa que alguém os introduza.
9. **Lote XML TISS:** o menu tem "Transferência de Arquivo". O portal aceita o lote? A Amplimed exporta XML TISS 3? Se as duas respostas forem sim, evita-se o formulário guia a guia.
10. **Outros tipos de guia:** consultas médicas, psicologia, fono e nutrição seguem o mesmo ecrã (SADT) ou outro tipo (guia de consulta)?

## Implicações para a automação
- Com Playwright é viável: o formulário é fixo e só mudam a VPP, as datas e os códigos.
- O que bloqueia é **de onde vêm os dados**: hoje estão no papel. É preciso uma fonte digital (Amplimed ou uma folha preenchida pela recepção).
- O botão **Confirmar** é a submissão real: o programa para antes dele até haver autorização expressa do Pedro.
- O login e o eventual captcha ficam com uma pessoa.
