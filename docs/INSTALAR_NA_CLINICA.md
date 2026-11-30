# Instalar no PC da clínica

O PC da clínica já corre a automação das confirmações, por isso já deve ter **Git**, **uv** e **Google Chrome**.
Para confirmar, numa janela do PowerShell:

```powershell
git --version
```

```powershell
uv --version
```

## 1. Trazer o projeto (só da primeira vez)

```powershell
cd C:\Users\$env:USERNAME
```

```powershell
git clone https://github.com/pdfreitass/faturamento-sulamerica.git
```

```powershell
cd faturamento-sulamerica
```

```powershell
uv sync
```

Não é preciso `.env` nem senhas no projeto: o login do portal é sempre feito à mão, no Chrome do robô.

## 2. Primeira corrida (só uma vez, com uma guia de fisioterapia)
1. Registar **uma única** guia de fisioterapia (os códigos 20103476 e 20103514 já estão configurados).
2. Carregar em **Faturar**, fazer o login no Chrome do robô e esperar que a guia fique "Esperando conferência".
3. Na aba da guia, conferir campo a campo com a VPP e a guia presencial: o nº da guia, as datas da autorização e da
   validade, o solicitante, o CBO, Outras Terapias, as linhas (uma por sessão em cada código) e o valor total.
4. Só se estiver tudo certo, clicar em **Confirmar** no portal, e depois em "Já confirmei no portal" na lista.
5. Se algo estiver errado, **não confirmar**: fechar a aba, anotar o que está mal e avisar o Pedro.

## 3. Usar no dia a dia

1. Duplo clique em **`guias_por_faturar.bat`**. Ele faz o `git pull`, abre a página http://127.0.0.1:8020 e deixa uma
   janela preta aberta, que tem de ficar aberta enquanto se usa a página.
2. **Nova guia**, para cada guia em papel:
   - da **VPP**: a carteira do beneficiário (20 dígitos), a **senha** (10 dígitos, é o nº da autorização),
     o **Nº da Guia no Prestador** e a **Data de Validade da VPP**;
   - da **guia comprovante presencial**: clicar nos **dias das sessões** no calendário (as setas mudam de mês);
   - **Guardar guia**.
3. Com as guias todas na lista, carregar em **Faturar**:
   - abre-se o **Chrome do robô**. Na primeira vez, ou quando a sessão expirar, **faça o login com o utilizador do
     faturamento** (o "RECEPÇÃO" não tem acesso a Contas Médicas). O robô espera até 10 minutos pelo login;
   - o robô preenche cada guia, **para antes do Confirmar** e deixa-a aberta numa aba;
   - a página vai mostrando o que ele está a fazer.
4. Para cada aba, **conferir** a guia no portal e clicar em **Confirmar** (é aqui que se fatura de verdade).
   Depois, na lista, carregar em **"Já confirmei no portal"**.
5. As guias em **Problema** mostram o motivo. Corrigir (ou apagar e registar de novo) e usar **"Voltar a por faturar"**.
6. No fim, **"Fechar o Chrome do robô"**.

## 4. O que fica só neste PC (nunca vai para o git)
- `dados/faturamento.db`: as guias registadas.
- `perfil_sulamerica/`: a sessão do Chrome do robô.

## Se algo correr mal
- **A página não abre:** ver a janela preta do `guias_por_faturar.bat`. Se ela fechou, abrir outra vez.
- **"Este login não tem acesso a Contas Médicas":** sair do portal no Chrome do robô e entrar com o utilizador do faturamento.
- **Uma guia ficou em Problema com "Erro do robô":** o portal pode ter mudado ou demorado. Fazer essa guia à mão e
  avisar o Pedro (fica registado em `PROBLEMAS.md`).
- **Testes** (para quem mexe no código): `uv run pytest`.
