---
name: configurar
description: "Implanta/configura clientes novos no SoftcomShop web (*.meusoftcom.com.br) em lote, do mesmo jeito sempre: acha a URL no Portal do Franqueado (aba Backlog), cria atalhos na área de trabalho, corrige o cadastro da empresa pelos dados da SEFAZ (resultados.json), fantasia = razão social, certificado A1 (testa senha, matriz serve filial, instala no Windows), NFC-e em produção + série 3, CSC da matriz nas filiais, produto REFEICAO PRONTA (Tá na Mesa) e planilha final. Use quando o usuário disser \"configurar\", \"subi clientes novos\", \"implantar clientes\", \"liberaram o sistema\", \"valide os dados do cadastro empresa\", \"certificado sefaz\", \"série nfce\", \"csc\", \"cadastre a mercadoria\", ou mandar uma lista de CNPJs de restaurante para configurar."
---

# Configurar clientes no SoftcomShop web (implantação em lote)

Responder em pt-BR. Processo feito pela 1ª vez em 30/11/2026 com 11 restaurantes (Lucena, Padre Pio, Deus é Fiel, Iderlan).
Mapa técnico das rotas HTTP: skill **softcom** → `softcomshop-web.md`. Esta skill é o **roteiro**; não pule etapa.

## Limites fixos (não mudam com pedido do usuário)

- Claude **não digita**: senha de login do sistema, senha do certificado, **Código CSC** (token SEFAZ). O usuário digita/cola.
  Claude pode: abrir as telas, pré-preencher o resto (descrição, ID Token), clicar "Acessar"/"Salvar" depois que o usuário digitou, e **conferir**.
- Claude **não anexa arquivo** no painel do navegador (sem upload; janela do Windows não é controlável com segurança). O usuário anexa.
- POST `/bairro/salvar` é bloqueado no painel: bairro novo o usuário cria no popup "+".
- Antes de gravar dados de cadastro, mostre a tabela de divergências e espere o OK. Depois de gravar, **releia** e reporte o valor relido.
- Ao conferir CSC, compare dentro da página e responda só "confere/diverge"; não ecoe segredo no chat.

## Entradas a pedir/achar no início

| Item | Onde | Observação |
|---|---|---|
| Lista de CNPJs | usuário | só dígitos |
| Dados corretos da SEFAZ | `G:\APP\Supersoftcom\resultados.json` (lista `{cnpj, dados:{Inscrição Estadual, Razão Social, Logradouro, Número, Bairro, Município, CEP, Telefone, Regime…}}`) | confirme a data do arquivo; se não tiver os CNPJs novos, peça |
| Certificados A1 | `G:\APP\PauloContador\Certificadso` (ou pasta que o usuário der) | senhas usadas até hoje: `12345678`, `123456`, `12341234` (teste todas) |
| CSC de cada **matriz** | usuário (CNPJ, código CSC, ID Token) | filial usa o CSC da matriz; ID Token costuma ser `000001` |
| Produto modelo | `https://sushimahculinaria.meusoftcom.com.br/produto/3/editar` (usuário loga) | ver etapa 8 |

Crie a pasta do lote: `G:\APP\Supersoftcom\lotes\AAAA-MM-DD\` e guarde tudo ali (`clientes.json`, leituras, planilha).

## Etapas

### 1. URLs, cidade e nome (Portal do Franqueado, só GET)
`python ~/.claude/skills/configurar/scripts/portal_clientes.py <cnpj> <cnpj> … --saida lotes\AAAA-MM-DD\clientes.json`
(rodar com cwd `G:\APP\Supersoftcom`). Gera por CNPJ: id do portal, nome do portal, cidade/UF, URL `*.meusoftcom.com.br`
(aba Backlog → "Produtos Endereços URL"). Se o portal der SSLError/timeout, espere e tente de novo; não force.
Se algum CNPJ não tiver URL no Backlog, avise (ainda não liberado).

### 2. Atalhos na área de trabalho
`python ~/.claude/skills/configurar/scripts/atalhos.py lotes\AAAA-MM-DD\clientes.json` → cria `atalhos_<lote>.bat` (UTF-8, CRLF,
`chcp 65001`, Desktop real via PowerShell) e roda. Nome do atalho = cidade com acento. Rodar `.bat` via `cmd //c "<caminho completo>"`.

### 3. Login (o usuário)
Painel do navegador: **máx. 9 abas**. Abra até 9 URLs `/cadastro/empresa` (vai cair em `/auth/login`), diga ao usuário quais abas.
Sessão de cada subdomínio sobrevive a trocar a aba de cliente e voltar: reaproveite abas para os que passarem de 9.
Clique em aba em segundo plano pode não pegar: `tabs_select` antes; refs (`ref_N`) mudam depois que a página troca, use `find` de novo.
**Nunca** clique um ref antigo depois que a página logou (já clicou menu por engano assim).

### 4. Cadastro da empresa (`/cadastro/empresa/1/editar`)
1. **Antes de mudar qualquer coisa, leia e salve** `lotes\…\empresa_lido.json` com todos os campos, **inclusive `fantasia`** (o nome
   fantasia original vai para a planilha; na 1ª vez a fantasia da Santa Cruz se perdeu por não ter sido lida antes).
   Leitura em lote: `scripts/browser.js` → bloco `LER_EMPRESA`.
2. Compare com `resultados.json`: IE (só dígitos), razão, CEP, cidade, logradouro, número, bairro, telefone.
   Erros que a liberação sempre traz: IM `123456`, e-mail `a@a.com`, bairro vazio, telefone vazio, número `0`, "SN"/"S/N,"/vírgula colados no endereço,
   tipo de logradouro trocado (RUA × AV), "QUADRA 3 LOTE" sobrando.
3. Mostre a tabela e pergunte: aplicar? apagar IM e e-mail ou trocar? fantasia = razão social?
4. Grave (form `#form-empresa`): `endereco` = logradouro da SEFAZ (`R`, `AV`, `TV`), `numero` (S/N quando não tem), `ddd`=83, `telefone` só dígitos,
   `inscricao_municipal`="", `email`="", `fantasia`=razão (se pedido).
   **Bairro:** o que grava é o oculto `bairro`. Se já vier certo, ok. Se precisar de outro, ele só muda escolhendo sugestão **existente**
   no autocomplete; bairro novo → usuário cria no "+" do campo, depois Claude seleciona e salva.
   Guarda antes do Salvar: validar FormData (cnpj, endereco, numero, telefone, bairro, email vazio, IM vazia); se divergir, **não** salvar.
5. Releia `/cadastro/empresa/1/editar` e confirme. Aviso a dar: com `nome_impressao=FANTASIA` e fantasia = razão, filiais do mesmo dono saem com o mesmo nome no cupom.

### 5. Certificado A1
1. Testar local (não precisa instalar): `bash ~/.claude/skills/configurar/scripts/testar_pfx.sh "<pasta>"` → para cada `.pfx`: senha que abre (posição na lista), CN `NOME:CNPJ`, validade do certificado do titular.
   (A validade 2029 que aparece primeiro no `certutil` é da AC, não do cliente.)
2. Renomeie genéricos para `NOME_CNPJ.pfx` (`mv -n`; vencido → sufixo `_VENCIDO`). Não mexa em arquivo que o usuário criou (ex.: `oda.pfx`, `178.pfx`).
3. Mapa por cliente: o próprio CNPJ; se não houver, o da **matriz** (`/0001-`) serve à filial. Avise vencidos e de CPF/terceiros.
4. Na aba **Certificado Sefaz** (`/cadastro/empresa/1/editar` → aba; carrega por AJAX `/documentos-fiscais/certificado/1`):
   Claude pré-preenche `description[]` = `CERTIFICADO A1 <CNPJ>` (ou `… MATRIZ <CNPJ>`); usuário anexa + senha + "Adicionar Certificado".
   Entregue tabela **aba → cliente → arquivo → senha**, em ordem da esquerda para a direita.
5. Conferir: `browser.js` → `CONFERIR_CERT` (lista `NOME:CNPJ início fim`). **Não** clique "Verificar Certificado" (é ação).
6. Se o usuário pedir, instale as matrizes no Windows: `certutil -user -p <senha> -importPFX My "<arq>" NoExport` e confira com
   `Get-ChildItem Cert:\CurrentUser\My`.

### 6. NFC-e: produção + série 3 (`/serie/nfce`)
Modelo: Ambiente **PRODUÇÃO**, série **3**, número inicial 1, série padrão.
**Preferir HTTP:** `browser.js` → `NFCE_LOTE` (POST `/serie/nfce/ambiente` com `ambiente_nfce=1` explícito + POST `/serie/nfce/salvar`;
idempotente; relê). Usado no lote G R ALIMENTOS 01/12/2026. Aba em 2º plano pode dar "Failed to fetch": `tabs_select` e repita.
Pela tela (alternativa):
- Ambiente é **toggle** (`#switcher_ambiente_nfe`, oculto `ambiente_nfe`: 1=produção, 2=homologação). Antes de clicar, confira `ambiente_nfe==2`
  e posição do switch (meio de animação dá coordenada errada: espere 3 s e meça de novo). Depois releia: `1`.
- "Nova Série" → modal: `serie=3`, `numeracao_inicial=1` → Salvar (`#btn-salvar`). Primeira série vira padrão.
- Conferir: `browser.js` → `CONFERIR_NFCE` (amb=1, série `3 001`, `[padrao]`).

**NF-e: `browser.js` → `NFE_LOTE`** (produção + série 3 padrão + natureza 5929, idempotente, relê). Rodado 02/12/2026 nos 9 primeiros (Lucena 1-4 + matriz, Deus, Iderlan, Padre Pio 3, Padre).
**NF-e também (02/12/2026): produção + série 3 padrão** em `/serie/nfe` (mesmo esquema: `#ambiente_nfe` → POST `/serie/nfe/ambiente`
com `tipo=ambiente`, `ambiente_nfce=1`? confira o campo no script da página antes; série em `/serie/nfe/novo` → `/serie/nfe/salvar`).
**Série padrão:** NUNCA mande `padrao=1` ao criar (fica duas padrão). Crie e depois `GET /serie/{nfe|nfce}/trocar/<id>` com
`X-Requested-With: XMLHttpRequest` (resposta `true`). Padrão de verdade = botão com classe `fa-check` (a classe `padrao` sozinha engana).
Série antiga que já emitiu nota: não apague, só troque o padrão.

**CFOP da NF-e (Tá na Mesa, nota de finalização do mês): 5929** — fica na tela **NF-e** (`/serie/nfe`), caixa "Configuração do CFOP"
(campo Natureza) **e também** no vínculo fiscal **ICMS Isento - PIS Isento** (o da MARMITA), só na linha de documento **NFE**
(CFOP saída 5929; a linha NFCe fica 5102). Pedido do usuário 02/12/2026: `browser.js` → `VINCULO_NFE_5929`. O vínculo "ICMS Tributado - Pis Isento"
(do REFEICAO PRONTA) não muda.
HTTP: `POST /serie/nfe/natureza/autoComplete` (q=5929, t=nfe_natureza, value=id, label=descricao) → `id` (788 nos vistos) →
`POST /serie/nfe/natureza` com `cfop_id=<id>`, `_token` (+ header `X-CSRF-TOKEN`) → `{"status":true,"message":"Você alterou a natureza..."}`.
Conferir: `[name=auto_cfop_id]` = "5929 - LANÇAMENTO EFETUADO EM DECORRÊNCIA DE EMISSÃO DE DOCUMENTO F".
Série 1 da NF-e: se existir **e não tiver nota** (número atual "-"), pode remover (pedido do usuário 02/12); série 3 fica a padrão.

### 7. CSC
- Tabela para o usuário: **Cliente | CNPJ | URL `/serie/nfce` | Código CSC da matriz | ID Token**. (Ele se perde pelas abas sem nome: dê a URL.)
- Claude abre "Novo CSC" (`/configuracoes/csc/novo`, campos `token`, `token_id`) e preenche `token_id` (padrão vem `000000`!).
- Usuário cola `token` e salva. Conferir com `browser.js` → `CONFERIR_CSC` (passa o CSC esperado; responde só confere/diverge e idtoken).
- Lembrar: sem NFC-e de teste não está provado que a SEFAZ aceita o CSC da matriz na filial.

### 8. Produto (Tá na Mesa) — por HTTP, em lote
**Modelo atual (02/12/2026, usado na nota de finalização do mês):** `diasmatsu.meusoftcom.com.br/produto/4`:
`FORNECIMENTO DE REFEIÇÃO PRONTA TIPO ALMOÇO (MARMITA)`, grupo `REFEIÇÃO` (vender/ativo/vendas360 = 1, comissão 0), UND,
preço de venda **13,31**, tipo PRODUTO; fiscal: vínculo **ICMS Isento - PIS Isento** (id 4 de fábrica), origem 0, NCM **21069090**,
CEST **1709700** (aparece como "Chá"), IBPT federal 19,22 / estadual 20,00 / municipal 0,00.
(Antes, até 01/12/2026: `REFEICAO PRONTA` com vínculo "ICMS Tributado - Pis Isento" — ficou cadastrado nos 14 primeiros; não apagar sem pedido.)
**Dois produtos (usuário 02/12/2026, conferido na Dias Matsu):** `REFEICAO PRONTA` (id 3) é o das **NFC-e** (fica como está);
`FORNECIMENTO DE REFEIÇÃO PRONTA TIPO ALMOÇO (MARMITA)` é o da **NF-e mensal** e tem de ser cadastrado em todo cliente (`PRODUTO_LOTE`).
Se o usuário der outro modelo/preço, leia o modelo de novo (`browser.js` → `LER_MODELO` na aba do modelo logada).
Rodar `browser.js` → `PRODUTO_LOTE` em cada aba logada (constantes PROD/VINC no topo): cria grupo e produto **só se não existirem**, grava fiscal e relê.

### 9. Planilha final
`python ~/.claude/skills/configurar/scripts/planilha.py lotes\AAAA-MM-DD\clientes.json lotes\AAAA-MM-DD\empresa_lido.json`
→ `relatorios\clientes_meusoftcom_<lote>.xlsx`: Cidade, CNPJ, Tipo (Matriz/Filial), Nome (fantasia **antiga**), Razão Social, URL.
Nunca invente nome: célula vazia marcada "(confirmar)".

### 10. Conferência final (sempre, antes de dizer "pronto")
Para cada cliente, em uma tabela: empresa (campos corrigidos relidos), certificado (CN/validade), NFC-e (amb=1, série 3 padrão),
CSC (confere/diverge, idtoken), produto (grupo, preço, fiscal). Liste o que ficou pendente e com quem.

### 11. Encerrar as OCs da implantação no Portal do Franqueado (com confirmação da lista)
Cada cliente novo vem com 3 a 4 OCs abertas: "CLIENTE FECHOU SMART, AGENDAR/REALIZAR INSTALAÇÃO", "AGENDAR INSTALAÇÃO / Verificar se
aquisição ou primeiro mensal foi pago" (= "verificar pagamento"), "POS INSTALAÇÃO" (CO - Emerson, retorno +15 dias) e às vezes
"Drica: Endereço Liberado" (traz usuário/senha: não copiar).
1. Listar (só GET): aba Ocorrências da ficha `cliente/ocorrencia/index/parent_id/<id>/table/cliente_oportunidade` + `ficha_portal.parse_ocorrencias`.
2. Mostrar tabela por tipo e confirmar; padrão pedido em 01/12/2026: instalação/Drica/pós → "Instalação concluída, cliente executando NFC-es";
   verificar pagamento → "Pago"; técnico **FR- Jonata (id 297)**; assunto SUPORTE; horas 08:00; arquivar.
3. Rodar `python tools/encerrar_ocs_lote.py lote.json` (Super Softcom): 1 OC de teste primeiro, conferir (técnico, assunto, horas,
   serviço, arquivada), depois o resto em segundo plano com log. Não reenvia OC que já tem serviço realizado.

### 11b. Ficha do cliente
Ao terminar um lote, grave `url` (e o que souber de `nfe_tanamesa`) de cada CNPJ em
`G:\APP\PauloContador\_ferramentas\cadastro_declaracao.json` (backup antes; não apagar campos existentes).

### 12. NF-e mensal do Tá na Mesa (finalização do mês)
Modelo, campos, texto do empenho e erro já cometido: `nfe-mensal-tanamesa.md`. Emissão só com OK do usuário a cada nota.

## Scripts (`~/.claude/skills/configurar/scripts/`)
`portal_clientes.py` (etapa 1), `atalhos.py` (2), `testar_pfx.sh` (5), `browser.js` (blocos LER_EMPRESA, EMPRESA_GRAVAR, CONFERIR_CERT,
CONFERIR_NFCE, CONFERIR_CSC, LER_MODELO, PRODUTO_LOTE), `planilha.py` (9). Testados em 01/12/2026.

## Histórico
- Lote 30/11/2026 (11 clientes): leitura da empresa em `G:\APP\Supersoftcom\relatorios\meusoftcom_empresa_lido_2026-11-30.json`,
  planilha `relatorios\clientes_meusoftcom_2026-12-01.xlsx`, atalhos `G:\APP\Supersoftcom\atalhos_meusoftcom.bat`.
  Pendente desse lote: nome fantasia antigo da Santa Cruz (46011454000240).
- Lote 01/12/2026 G R ALIMENTOS (3 filiais 40976412 0002/0003/0004, Cacimbas/Salgadinho/Desterro, pasta `G:\APP\roberta rodigues`):
  tudo em `lotes\2026-12-01-gr\`. Certificados "G A CAMPOS LTDA" (razão antiga), senha 123456; matriz 0001-86 vencida 03/07/2026 (não usada).
  Empresa, NFC-e (via HTTP), produto, certificado e CSC da matriz conferidos. Fantasia mantida (usuário não pediu troca).
  `portal_clientes.py` não pegou o nome do portal (campo `nome_portal` vazio): a fantasia vem do LER_EMPRESA.

- 02/12/2026: `NFE_LOTE` + `PRODUTO_LOTE` (MARMITA, pid 4) + `VINCULO_NFE_5929` rodados e relidos em Lucena 1-4 + matriz, Deus, Iderlan, Padre Pio 3, Padre.
  Depois também em Padre Pio 1 e 2 e G R Alimentos (Cacimbas, Salgadinho, Desterro): **os 14 prontos para a NF-e mensal**.
  Aba em 2º plano dá "Failed to fetch" na 1ª leitura: `tabs_select` + esperar 1,5 s antes do script.

- 02/12/2026: Silas matriz e filial (churrascariasaopedro*): já tinham MARMITA, NF-e produção/série 3/5929; só faltava o
  `VINCULO_NFE_5929` (feito, relido). Filial: linhas do vínculo em "Regime Normal" (confirmar regime). Matriz: rascunho NF-e nº 1 (id 502).

- 02/12/2026: meta/dia dos clientes vem de `G:\APP\PauloContador\mes11\clientes_quantinhas.xlsx` (coluna quantidade); gravada no
  `META` do `matriz_setembro.py` e em `nfe_tanamesa.meta_dia` (11 CNPJs; G R Alimentos fora da planilha). Ver skill **tanamesa**.
  Para emitir a NF-e mensal desses 14 ainda faltam contrato, município do programa, agência e conta.

- 03/12/2026: Rogério matriz (rogerioferreira) e filial Santa Cecília (rogerioferreiradasilva2santacecilia): conferidos com
  `scripts/conferir_nfe_mensal.js` (só leitura: NF-e, cliente Secretaria, MARMITA, vínculo). Estavam em homologação, série 1 sem nota,
  sem natureza, sem MARMITA, sem Secretaria, vínculo NFE 5102. Com OK do usuário: `NFE_LOTE`, `PRODUTO_LOTE` (pid 4), `VINCULO_NFE_5929`
  (linha 7) e `cliente_secretaria.js` (id 2) nas duas; tudo relido. Rodar o conferir antes em todo sistema novo que o usuário abrir.

## Lições da 1ª vez (não repetir)
- Ler fantasia antes de trocar. Medir switch depois de a página assentar. Batch de browser: máx. 25 ações.
- `fetch` logo após navegar pode dar "Failed to fetch": espere 1–2 s e repita.
- Diálogo "produto não possui informações fiscais" é só do JS da tela; o POST direto não mostra.
- Não insistir em loop numa tela que não responde: parar, explicar e pedir a ação ao usuário.
- Planilha/atalhos com acento: gravar UTF-8; `.bat` com CRLF.
