# Problemas e dúvidas

## Em aberto
- 🔧 **Primeira corrida real do botão Faturar.** O robô só foi testado no portal falso. Correr na clínica com 1 guia e conferir.
- ⚠️ **Códigos 5000xxxx sem terapia.** Enquanto a Bruna não disser a que terapia corresponde cada um, as guias com esses
  códigos ficam em "Problema" (de propósito).
- ❓ **Fechamento de lote.** O portal tem "Fechamento de lote" e "2ª via de GRD". Depois de confirmar as guias é preciso fechar
  um lote? A Bruna faz isso, e quando?
- ❓ **Que terapia é cada código 5000xxxx.** 50000470 (59,66), 50000616 (59,66) e 50000080 (61,92): psicologia, fono, TO ou nutrição?
  Cada um usa um código só, ou também dois códigos com as mesmas datas, como a fisio?
- ❓ **Que guia usam as consultas médicas.** Não são SADT (por agora ficam fora da automação).
- ❓ **Indicação clínica da nutrição.** Não veio na lista.
- ⚠️ **O login "RECEPÇÃO" não fatura.** Não tem acesso a Contas Médicas (o portal devolve `accessError=2`). O robô precisa do
  login do faturamento.
- ❓ **"Por pacote e por mês".** Um pacote que atravessa dois meses é faturado em duas partes (cada mês com as suas sessões)?
- ❓ **Profissional executante.** A folha presencial tem o executante (o fisioterapeuta). O portal pede-o em algum campo?

## Resolvidos
- ✅ **"Conexão recusada" ao abrir a página** (30/11/2026). O `.bat` abria o navegador antes de o servidor arrancar.
  Agora o próprio programa (`--abrir`) espera que a página responda e só depois abre o navegador.
- ✅ **Mapa do portal** (29/11/2026). Ver `docs/MAPA_DO_PORTAL.md`. Só há um campo de guia ("Número Guia Operadora"), onde vai o
  "Nº da Guia no Prestador" da VPP. A senha já vem preenchida. O nº de autorização na lista é igual à senha. As datas da
  autorização e da validade não vêm: copiam-se da VPP.
- ✅ **Teste ao vivo sem confirmar** (29/11/2026). Guia de fisio preenchida por inteiro (R$ 54,98), sem alertas do portal.
- ✅ **Autorização para seguir** (29/11/2026). O Pedro confirmou que a responsável autorizou.
- ✅ **Psico, fono e TO usam o SADT** (29/11/2026). Tal como a fisio. A indicação clínica da TO é patologia neurológica.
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
