# Problemas e dúvidas

## Em aberto
- ❓ **Autorização da responsável para seguir.** A última pergunta do mockup ("autoriza seguirmos?") não apareceu na resposta recebida.
- ❓ **Que terapia é cada código 5000xxxx.** 50000470 (59,66), 50000616 (59,66) e 50000080 (61,92): psicologia, fono, TO ou nutrição?
  Cada um usa um código só, ou também dois códigos com as mesmas datas, como a fisio?
- ❓ **Que tipo de guia usam as outras.** A responsável disse que as consultas médicas e as outras terapias usam outro tipo de guia,
  mas deu a indicação clínica da psico e da fono, que é um campo do SADT. Psico e fono são SADT como a fisio? E as consultas médicas,
  que guia são?
- ❓ **Tipo de consulta e indicação clínica de TO e nutrição.** Não vieram na lista.
- ❓ **"Por pacote e por mês".** Um pacote que atravessa dois meses é faturado em duas partes (cada mês com as suas sessões)?
- ❓ **Qual número da VPP vai nos dois campos de guia.** O nº da guia do prestador e o da operadora são o mesmo; no vídeo foi o
  "Nº da Guia no Prestador" da VPP. Confirmar ao mapear o portal.
- ❓ **Profissional executante.** A folha presencial tem o executante (o fisioterapeuta). O portal pede-o em algum campo?
- ❓ **Dados da VPP no portal.** Talvez o portal já traga o nº da guia, a senha e as datas preenchidos. Confirmar ao mapear o portal.

## Resolvidos
- ✅ **Solicitante** (29/11/2026). É sempre o mesmo médico. Os dados estão em `config/faturamento.json`.
- ✅ **Sessões antes da data da autorização** (29/11/2026). Ficam com a data da autorização: é regra da SulAmérica.
- ✅ **Hora da sessão** (29/11/2026). Pode ser qualquer uma.
- ✅ **Dois códigos da fisioterapia** (29/11/2026). 20103476 (33,35) e 20103514 (21,63), com as mesmas datas nos dois.
- ✅ **Indicação clínica** (29/11/2026). Fisio: patologia neurológica. Psico: TAG. Fono: dificuldade de fala.
- ✅ **Correções ao mockup** (29/11/2026). Na Seleção de Guia o botão é "Confirmar". O nº da guia do prestador e o da operadora
  são o mesmo número. Os dados do atendimento são uma etapa própria.
- ✅ **Como entram as datas das sessões** (28/11/2026). A equipa digita-as a partir da guia em papel (decisão do Pedro).
- ✅ **Token no faturamento** (28/11/2026). Fica sempre vazio (confirmado de novo em 29/11).
- ✅ **XML TISS** (28/11/2026). Nunca foi usado, e sem as presenças digitais não daria para gerar o lote. Fica de lado.
- ✅ **Botão final** (28/11/2026). É "Confirmar", direto, sem gravar nem enviar em lote.
