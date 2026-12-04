# NF-e mensal do Tá na Mesa (nota de finalização do mês)

Aprendido em 02/12/2026 lendo a NF-e nº 6 série 4 da Dias Matsu (Casserengue), id 12631, autorizada, e as anteriores (nº 3–5).
Rotas mapeadas (seção "Rotas Laravel" abaixo); **emissão ainda não feita por Claude**. Emitir NF-e é ato fiscal irreversível (só cancela em 24h):
cada emissão precisa do OK do usuário com os valores na tela.

## Onde fica no SoftcomShop
- Listagem: `/nfe` (Vendas e NF-e › NF-e › Nota Fiscal). Nova: `/nfe2/novo`. Editar/ver: `/nfe2/<id>/editar`.
- Dados completos (só leitura) em JSON: `GET /nfe2/formulario/<id>?finalidade=1&operacao_tipo=avulsa` com `X-Requested-With`
  → `data.data` (todos os campos + `xml` autorizado), `summary` (totais), `read_only`. **Não clicar nas etapas** do assistente de nota
  autorizada (pode salvar).
- Assistente: 1. Finalidade · 2. Cadastro · 3. Produtos · 4. Transporte · 5. Pagamento/Finalizar. Tipo `operacao_tipo=avulsa`.
- CFOP 5929 vem da "Configuração do CFOP" em `/serie/nfe` (ver SKILL.md etapa 6) e aparece em Natureza.

## Modelo (o que vai em toda nota)
| Campo | Valor |
|---|---|
| Finalidade | NF-e Normal (`finNFe=1`), modelo 55, produção (`tpAmb=1`) |
| Natureza / CFOP | **5929** - LANÇAMENTO EFETUADO EM DECORRÊNCIA DE EMISSÃO DE DOCUMENTO F (no item também 5929) |
| Série | a padrão da NF-e do cliente (Dias Matsu usa 4; nos configurados por nós: 3) |
| Indicador presencial | Operação Presencial (`indPres=1`); consumidor final (`indFinal=1`); operação interna (`idDest=1`) |
| Destinatário | **SECRETARIA DE ESTADO DO DESENVOLVIMENTO HUMANO**, CNPJ 08.778.276/0001-07, IE 161728510 (Contribuinte ICMS), Av. Presidente Epitácio Pessoa, 2501, EDF JULIO A PINTO, Estados, João Pessoa-PB, CEP 58030-002 |
| Item | o produto MARMITA (`FORNECIMENTO DE REFEIÇÃO PRONTA TIPO ALMOÇO (MARMITA)`), UND, NCM 21069090, CEST 1709700, CSOSN 103, PIS/COFINS 07. **Não** o `REFEICAO PRONTA` (esse é o das NFC-e) |
| Quantidade | total de refeições do mês (soma de `qCom` dos cupons do pacote Tá na Mesa) |
| Valor unitário | **13,31** → total = qtd × 13,31 |
| Estoque | `movimentar_estoque = 0` (os cupons já baixaram) |
| Transporte | sem frete (`modFrete=9`); volume quantidade = qtd, número 1, pesos 0 |
| Pagamento | `tPag=16` (depósito bancário), valor = total |

## Informações complementares (o "empenho" — muda todo mês)
**Estrutura padrão definida pelo usuário em 02/12/2026** (vale para todos os clientes; a base é sempre a mesma).
Mudam por cliente/mês só: mês, contrato, município, agência/conta, quantidade (meta de cada cliente), NFC-e inicial e final, período.
Gravar numa linha só (as quebras abaixo são só para leitura; o sistema guarda os `|` como estão):
```
Faturamento referente ao Programa Tá na Mesa - Mês: <MÊS>/<AAAA> | Número do contrato: <nº>/<ano>|Municipio: <Município>
 | Agência : <agência> Conta corrente: <conta> | Parcela paga pelos beneficiários <qtd> x R$ 1,00
 | Valor líquido pago pelo estado <qtd × 12,31> | Valor total pago pelo Beneficiário R$ <qtd × 1,00>
 | O valor constante nesta nota fiscal corresponde ao somatório das NFC-e n° <primeira> a <última>,
emitidas no período de <dd/mm/aaaa da 1ª> a <dd/mm/aaaa da última>;
```
Exemplo real (Silas filial, nov/2026): contrato 092/2026, São José do Brejo do Cruz, ag. 5894-7, c/c 11892-3, 1.900 refeições,
Estado 23.389,00, beneficiários R$ 1.900,00, NFC-e 4786 a 6686, 03/11/2026 a 30/11/2026.

### Como montar e conferir (Claude monta; corrige se algo não bater)
- **Padrão (usuário, 03/12/2026):** contrato, agência ou conta que não estiverem no JSON → escrever `XXX` no texto
  (`XXX/AAAA`, `Agência : XXXX Conta corrente: XXXX`), montar a nota assim e **não perguntar**. O usuário completa depois.
  Município do programa ausente → usar o município do CNPJ emitente.
- Fontes: contrato, município, agência, conta → `cadastro_declaracao.json` › `nfe_tanamesa` do CNPJ. Quantidade (meta do cliente), primeira/última
  NFC-e e datas → saída da skill **tanamesa** do mês (`primeiro_ultimo_AAAA-MM.xlsx`, aba Conferência) ou o que o usuário mandar.
- Contas (formato BR, milhar com ponto, 2 casas): Estado = qtd × 12,31; beneficiários = qtd × 1,00; total da nota = qtd × 13,31
  (= item MARMITA qtd × 13,31 = pagamento tPag 16 = volumes qVol). Ex.: 1.900 → 23.389,00 / 1.900,00 / 25.289,00; 4.750 → 58.472,50 / 4.750,00 / 63.222,50.
- Conferir antes de gravar e **avisar o usuário** (não mudar sozinho números que ele mandou):
  - qtd = `meta_dia` (JSON) × dias úteis do mês (seg–sex menos `FERIADOS` do `matriz_setembro.py`). Nov/2026 = 19 dias → 100/dia = 1.900, 250/dia = 4.750.
  - `<última> − <primeira> + 1 − lacunas` (coluna "Lacunas na numeração" do `primeiro_ultimo`) = "Qtd notas"; se Qtd notas > qtd, o excesso
    passou da meta (vai p/ `xml adicional`). Nov/2026: 4786–6686 = 1.901 − 1 lacuna = 1.900 ✓; 10910–15663 = 4.754 − 3 lacunas = 4.751
    (1 acima da meta 4.750). Diferença sem explicação → avisar.
  - Valores do texto batem com qtd × 12,31 e qtd × 1,00; mês e período coerentes; contrato/conta iguais ao JSON do cliente.
  - Município do texto = município do CNPJ emitente (matriz × filial têm contas diferentes: Silas matriz c/c 6539-0, filial 11892-3).
- Variações de grafia que o usuário já mandou (aceitas): "Numero"/"Número", "Município"/"Municipio", "Beneficiários"/"beneficiários",
  "Beneficiário"/"Beneficiários". Normalizar espaços; manter o resto como o usuário escreveu.
- Formato antigo (Dias Matsu, até 11/2026, separador "/", "Referente aos Cupons Fiscais do Nº … ao …") não usar mais.
- Conta: 13,31 = 12,31 do Estado (`SUBSIDIO_PADRAO` da skill **tanamesa**) + 1,00 do beneficiário.
- O sistema acrescenta sozinho no início o "Valor aprox. tributos ... Fonte: IBPT".

## Onde guardar os dados de cada cliente
`G:\APP\PauloContador\_ferramentas\cadastro_declaracao.json` (chave = CNPJ). Além dos campos da declaração (razao, municipio,
endereco, responsavel, cpf), cada cliente tem `url` (sistema SoftcomShop) e `nfe_tanamesa` {contrato, municipio_programa, agencia,
conta_corrente, serie_nfe, fonte}. **Toda vez que o usuário mandar um cliente/texto de empenho, atualizar na hora, sem esperar pedido** (pedido do usuário 02/12/2026): só dados fixos (contrato, município, agência, conta, série, url, `meta_dia`); não o que muda no mês. Divergiu do JSON → gravar o novo e avisar; backup antes
(`cadastro_declaracao.json.bak_<data>`). `declaracao.py` usa `.get`, então campos extras não quebram nada.

## Erro já cometido (Dias Matsu, out/2026)
NF-e nº 3 e 4 saíram com **CFOP 5101 / "VENDA DE PRODUÇÃO DO ESTABELECIMENTO"** e foram canceladas ("Erro na emissão da NF-e");
a nº 5 foi refeita com 5929. Conferir CFOP 5929 no item **antes** de transmitir.

## Rotas Laravel do assistente `/nfe2` (mapeadas 02/12/2026 lendo o JS da nota 12631, sem gravar nada)
Todas com header `X-CSRF-TOKEN: window.csrfToken`, `Content-Type: application/json`; as de gravação também `Original-response: true`.
`window.nfeId` = id da nota; `window.nfePurposes` = {normal:1, complementar:2, ajuste:3, devolucao:4}; `window.nfeType` = `avulsa`.

| O quê | Método e rota | Corpo / retorno |
|---|---|---|
| **Clonar** nota (atalho do mês) | link `GET /nfe2/<id>/clonar` (botão Clonar) | cria nota nova em elaboração e abre o editar. **Grava**: só com OK |
| Nova em branco | `GET /nfe2/novo` | abre o assistente |
| Ler tudo (só leitura) | `GET /nfe2/formulario/<id>?finalidade=1&operacao_tipo=avulsa` | `data.data`, `summary`, `read_only` |
| Salvar dados da nota | `POST /nfe2/salvar/<id>` (sem `<id>` = cria) | JSON de `getFormData()` (abaixo). 422 = erros de validação |
| Itens (HTML) | `GET /nfe2/<id>/itens` | `{view}`; linhas `tr[data-id=<item_id>]` |
| Fiscal do item (form) | `GET /nfe2/<id>/itens/formulario/<item_id>` | `{form}`: `cst_csosn`, `ncm`, `cfop`, `pis_cst`, `cofins_cst`, `ipi_cst`… |
| Salvar fiscal do item | `POST /nfe2/<id>/itens/<item_id>/detalhes-fiscais/salvar` | campos do form acima |
| Trocar CFOP de todos os itens | `POST /nfe2/<id>/itens/atualizar-cfop` (form, não JSON) | `id`, `cfop`, `natureza` |
| Excluir item | `POST /nfe2/<id>/itens/excluir/<item_id>` | |
| Pagamentos (HTML) | `GET /nfe2/<id>/pagamentos` · form: `GET /nfe2/<id>/pagamentos/formulario` | |
| Salvar pagamento | `POST /nfe2/<id>/pagamentos/salvar` | `id`, `nota_fiscal_eletronica_id`, `pagamento_tipo` (16), `pagamento_valor`, `pagamento_descricao` |
| Conferir totais antes de emitir | `GET /nfe2/<id>/totais-para-emissao` | `data.total_nota_valor` = `data.total_pagamentos_valor`? |
| **Emitir (transmitir à SEFAZ)** | `POST /nfe2/<id>/emitir` | sem corpo. 422 = rejeição/erros (`errors[].column`). **Irreversível: só com OK do usuário** |
| Excluir rascunho | `POST /nfe2/<id>/excluir` | 204 |
| DANFE / XML | `GET /nfe2/<id>/visualizar-danfe` · `GET /nfe2/<id>/baixar-xml` | |
| Cancelar (24 h) | `GET /nfe2/<id>/cancelar/formulario` → `POST /nfe2/<id>/cancelar` | |

Fluxo do botão Emitir na tela: `submitNfe()` (salvar) → `totais-para-emissao` → `emitir`.

### Corpo do `POST /nfe2/salvar/<id>` (`getFormData()`)
Campos planos de `form#nfe-form-padrao` + `form#nfe-info-adicionais`, mais objetos:
- padrão: `finalidade` (1), `natureza`, `codigo_natureza` (5929), `data_hora_emissao`, `data_hora_saida`, `serie`, `indicador_presencial` (1),
  `tipo_emissao` (1), `modelo` (55), `empresa_id`, `ambiente` (1), `emitente_uf`, `id`, `movimentar_estoque` (0; vira 1 se vier `switcher_movimentar_estoque`)
- info: `informacoes_adicionais_complementares` (**o texto do empenho**), `informacoes_adicionais_fisco`, `complementares`, `fisco`, `uf_saida_pais`, `localizacao`
- `destinatario`: {`destinatario_nome`, `destinatario_cpf_cnpj`, `destinatario_ie`, `destinatario_indicador_ie`, `destinatario_cep`, `destinatario_endereco`,
  `destinatario_numero`, `destinatario_complemento`, `destinatario_bairro`, `destinatario_email`, `destinatario_telefone`, `indicador_finalidade`,
  ocultos `destinatario_id`, `destinatario_tipo`, `destinatario_codigo_cidade`, `destinatario_nome_cidade`, `destinatario_uf`, `destinatario_codigo_pais`, `destinatario_nome_pais`}
- `transportador`: {`transportador_modalidade_frete` (9), `volumes_quantidade`, `volumes_numero`, `volumes_peso_bruto`, `volumes_peso_liquido`, `volume_manual`, …}
- `local`: form `#nfe-form-local-entrega-retirada` · `totais`: {`total`, `total_desconto_*`, `total_frete_valor`, `total_seguro_valor`, `total_valor_outras_despesas`}
- `finalidade` = `"1"`, `operacao_tipo` = `"AVULSA"`

### Caminho rápido do mês (proposto)
1. `clonar` a NF-e do mês anterior do mesmo cliente (traz destinatário, item MARMITA com CFOP 5929/CSOSN 103, transporte, pagamento 16, texto).
2. No editar da clonada trocar: quantidade do item, `volumes_quantidade`, `pagamento_valor`, texto do empenho (mês, valores, cupons).
3. Conferir no `formulario/<id>`: CFOP 5929 no item, total = qtd × 13,31, pagamento = total, texto. Mostrar ao usuário.
4. Só com OK: `emitir`.
Cliente sem NF-e anterior: clonar a 12631 da Dias Matsu não serve (outro subdomínio/empresa); fazer pelo `novo`.

### Item e numeração (visto no rascunho id 502 do Silas matriz, 02/12/2026, só leitura)
- Itens: `GET /nfe2/<id>/itens` devolve tabela-form `action=/nfe2/<id>/itens/salvar` com inputs por item, sufixo `_<item_id>`:
  `id_`, `produto_id_`, `produto_empresa_grade_id_`, `produto_nome_`, `unidade_tributavel_`, `quantidade_comercial_` ("4.750,00"),
  `valor_unitario_comercial_` ("13,31"). Linha nova = mesmos nomes com sufixo vazio. Formato do POST: ver passo 3 abaixo.
- **Rascunho já reserva o número**: a nota em elaboração (`recibo_situacao=AGUARDANDO`, sem chave) já tem `numero_nfe=1` e a série mostra
  número atual 001. Não criar rascunho à toa (excluir deixaria buraco a inutilizar).

### Montar a nota só por rotas (feito 02/12/2026, Silas: notas 502 e 209, sem emitir)
**Usar sempre rotas, não a interface** (pedido do usuário). Tudo via `fetch` da aba logada (`window.csrfToken` existe em `/nfe2/novo` e `/nfe2/<id>/editar`).
1. Defaults do emitente: `GET /nfe2/formulario?finalidade=1&operacao_tipo=avulsa` → `form_pattern` (HTML) traz `empresa_id`, `emitente_uf`,
   `serie` (só a padrão), `data_hora_emissao`. A natureza **não** vem preenchida.
2. Criar rascunho: `POST /nfe2/salvar` (JSON, headers do submit) com o corpo do `getFormData()` montado à mão:
   `codigo_natureza 5929`, `natureza "LANÇAMENTO EFETUADO EM DECORRÊNCIA DE EMISSÃO DE DOCUMENTO F"`, `serie`, `ambiente 1`, `modelo 55`,
   `indicador_presencial 1`, `tipo_emissao 1`, `movimentar_estoque 0`, `finalidade 1`, `operacao_tipo AVULSA`, `informacoes_adicionais_complementares`,
   `destinatario{...}` (dados da Secretaria + `destinatario_id` do cliente, `destinatario_tipo FISCAL`, `destinatario_codigo_cidade 2507507`,
   `destinatario_codigo_pais 1058`, `destinatario_indicador_ie 1`, `indicador_finalidade 1`), `transportador{transportador_modalidade_frete 9,
   volume_manual 1, volumes_quantidade <qtd>, volumes_numero 1, pesos 0,000}`, `totais{...0,00}`. Resposta 200 → `data.data.id` e `numero_nfe`.
3. Item: `POST /nfe2/<id>/itens/salvar` (form-urlencoded, `X-CSRF-TOKEN`) com `parentId=<nfe id>`, `id_=""`, `produto_id_`,
   `produto_empresa_grade_id_` (= produto id), `nome_`/`auto_nome_`/`produto_nome_`, `unidade_tributavel_ UND`, `quantidade_comercial_ "1.900,00"`,
   `valor_unitario_comercial_ "13,31"`. Resposta traz `id` do item e `summary`. Criado assim, o item **já vem com CFOP 5929** (natureza da nota),
   CSOSN 103, NCM 21069090, PIS/COFINS 07: conferir em `GET /nfe2/<id>/itens/formulario/<item>`. (Pela interface veio 5102.)
4. Pagamento: `GET /nfe2/<id>/pagamentos/formulario` → `FormData` do form, `pagamento_tipo 16`, `pagamento_valor "25.289,00"`,
   `pagamento_tipo_integracao 2` → `POST /nfe2/<id>/pagamentos/salvar`. 422 "Valor ultrapassa o total" = pagamento já existe (ver `/pagamentos`).
5. Volumes: com `volume_manual 0` o sistema recalcula e grava 1; para qVol = qtd mandar `volume_manual 1`.
6. Conferir: `GET /nfe2/<id>/totais-para-emissao` (nota = pagamentos), `formulario/<id>` (`summary.volumes.quantidade`, texto, natureza) e o
   `#nfe-form-transportador` do editar. **Parar aqui**; `emitir` só com OK do usuário.
- 03/12/2026 Rogério (Cabaceiras 0003-53 id 8000, Santa Cecília 0002-72 id 8003; nº 1 série 3; 3.800 × 13,31 = 50.578,00): rascunhos montados
  só com a declaração do mês (qtd) e o `primeiro_ultimo` (NFC-e). Sem contrato/agência/conta no JSON → texto com `XXX`; o usuário mandou
  deixar assim (ele completa). Não perguntar de novo; só trocar se ele mandar os dados (alterar nota existente, abaixo). Confirmar o CNPJ da aba antes: `GET /home` contém o CNPJ só dígitos.
- Alterar nota existente: abrir `/nfe2/<id>/editar`, reproduzir o `getFormData()` (seção "Corpo do POST"), trocar o campo e `POST /nfe2/salvar/<id>`.

### Cliente Secretaria em cada sistema
`scripts/cliente_secretaria.js` (rodar na aba logada): checa `GET /cadastro/cliente?cpf_cnpj=08778276000107`; só se não existir faz
`POST /cadastro/cliente/salvar` (FormData de `/cadastro/cliente/novo`) e relê o cadastro. 02/12/2026: já existia em Dias Matsu e Silas 1/2;
criado (id 2) nos 5 Lucena, Restaurante Deus, Iderlan, 4 Padre Pio e 3 G R (todos os 17). Bairro "ESTADOS" texto livre gravou sem popup.
