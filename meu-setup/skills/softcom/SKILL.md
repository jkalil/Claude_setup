---
name: softcom
description: "Conhecimento do ecossistema Softcom/SOFTSHOP do usuário (franqueado Softcom \"FR- Jonata\", franquia PB - LITORAL SUL, empresa GMSti). Use ao mexer em banco SOFTSHOP (SQL Server + front Access .mdb), SPED Fiscal/EFD a partir do SOFTSHOP, migração de base SOFTSHOP antiga→nova, Nuvem Fiscal da Softcom, Portal do Franqueado, HelpTools/FAQs Softcom, Super Softcom (CRM), GMSti ERP (gestao) ou treinamento fiscal de clientes. Também para ler, explicar ou recriar telas, relatórios, consultas e VBA do front Access do SOFTSHOP via MCP de Access. Também para o padrão visual Softcom (design do Hub Softcom: cores, fontes, componentes) ao criar ou reformar telas. Gatilhos: "migrar cliente", "levar as customizações", "recriar no 9.26", "analisar mudanças do front", "testar as telas", "melhorar o design da tela", "entregar a versão", \"softcom\", \"design softcom\", \"padrão do hub\",  \"softshop\", \"base softcom\", \"bassa softcom\", \"veja no front\", \"como o softshop faz\", \"recrie essa tela\", \"sped do cliente\", \"importador\", \"portal do franqueado\", \"helptools\", \"base do cliente\", \".bak do cliente\", \"gmsti\", \"conecta nesse odbc\", \"PROVIDER=SQLNCLI11\", \"sa bloqueado\", \"encerrar OC\", \"trocar técnico da OC\", \"cadastrar prospectado\", \"meusoftcom\", \"softcomshop\", \"cadastro empresa\", \"certificado sefaz\", \"série nfce\", \"cadastre a mercadoria\", \"url do cliente\", \"backlog\"."
---

# Softcom / SOFTSHOP

O usuário é **franqueado Softcom** (franquia PB - LITORAL SUL) e dono da **GMSti** (domínios `*.gmsti.com`).
Vende, implanta e dá suporte ao **SOFTSHOP**, o ERP comercial da Softcom. Em volta dele construiu ferramentas próprias.
Responder sempre em pt-BR.

## Mapa dos projetos (pasta `G:\APP`)

| Pasta | Repo GitHub (cabralsoares) | O que é | Stack |
|---|---|---|---|
| `gerador-sped` | `gerador-sped` (privado) | Gera SPED Fiscal EFD ICMS/IPI (leiaute 020/2026) de clientes SOFTSHOP, incluindo compras não lançadas (SEFAZ/Nuvem/pasta de XML). Validador PVA como serviço. Painel `sped.gmsti.com` | WinForms .NET 4.6.2 AnyCPU, `.exe` único; teste .NET 8 na VPS |
| `importador-softshop` | `importador-softshop` (privado) | Copia base SOFTSHOP antiga → nova (SQL Server → SQL Server). Origem só leitura. Ajustes de estoque | WinForms .NET 4.6.2 **x86** |
| `gestao` | `gestao` (privado) | GMSti ERP: sistema comercial próprio para substituir o legado, instalado e offline | Next + PGlite + Electron, Prisma, Tailwind |
| `Supersoftcom` | — | CRM local do franqueado: lê o Portal do Franqueado e cruza com CNPJ da Receita (Empresas do Brasil), SEFAZ-PB e OSINT | Python, `start.bat` → `http://127.0.0.1:8765` |
| `TreinamentosSoftcom` | — | Página de treinamento fiscal (CFOP, CST, NCM, ICMS/ST, PIS/Cofins, SPED) + `Apostila OK.pdf` | HTML/JS estático |
| `SpedGerador`, `SPEDMILA`, `SPED CONTROLLER` | — | Protótipos SPED anteriores. O atual é `gerador-sped` | — |
| `estudante` | — | Jarvis/Estudante: importa FAQs + vídeos do HelpTools Softcom toda semana (`backend/softcom_import.py`, tela Fontes → Softcom, rotas `/api/softcom/*`) | Python/Flask |

Cada projeto tem README/LEIA-ME detalhado e atualizado. **Leia o README do projeto antes de mexer.** Esta skill é o mapa, não a fonte.

## O SOFTSHOP por dentro

- **Front:** Access (`.mdb`, Access 2003, 32 bits) com tabelas vinculadas por ODBC. **Banco:** SQL Server.
  O legado tem ~1.100 telas, 500 relatórios, 2.795 consultas, 597 tabelas, 211 módulos VBA. É multissegmento:
  comércio, vidraçaria, posto, farmácia (SNGPC), restaurante, ótica e assistência.
  O mapa completo está em `gestao/ESPECIFICACAO-SISTEMA-ANTIGO.md` e `gestao/TELAS-SISTEMA-ANTIGO.md`.
- **Achar o banco do cliente:** o front guarda `ODBC;DSN=Softcom_Softshop9.26.0.0;UID=sa;PWD=...;DATABASE=Base...` em cada tabela vinculada.
  O servidor vem do DSN no ODBC do Windows. Código pronto: `gerador-sped/Motor/DescobrirSoftshop.cs` (lê os bytes do .mdb, sem Access) e `importador-softshop/Motor/LeitorFront.cs`.
- **Nomes de banco:** `Base<Cliente>New` (ex.: `BaseCaaporaAutopecasNew`, `BaseJlimaNew`). Base oficial vazia: `BaseSoftshop9.26.0.0`.
- **Versões vistas:** 9.13, 9.19, 9.26. A Softcom renumera ordens/IDs entre versões (ex.: `Impressoes_Modelos`, `Menu_Treeview`).
- **Tabelas com nome em português e espaço/acento:** use colchetes.
  `[Cadastro de mercadorias]`, `[Cadastro de mercadoriasLojas]`, `[Cadastro de Clientes]`, `[Cadastro de Vendas]`, `[Vendas Efetuadas]`,
  `[Cadastro das Entradas]`, `[Inventário]`, `[sub inventário]`, `[BALANÇO]`.
  Colunas: `[Código da Mercadoria]`, `[Código da Venda]`, `[Código da Compra]`, `[Data da Venda]`, `[Data da Entrada]`, `[Cód Barra]`, `[Valor Nota]`, `[Situação]`.
- **Outras tabelas úteis:** `Empresa`, `Integrar_Lojas` (lojas; tem senha e certificado, leia **só** as colunas de cadastro),
  `VinculoFiscal`, `VinculoFiscal_Tributacao`, `VinculoFiscal_MercadoriaDetalhes`, `NFe_CST`, `NFe_PIS`, `SPED_Tipo_Item`,
  `XML_ImportProdForne` (item do fornecedor ↔ cadastro, com fator da caixa), `Seguranca_TabelasZerar` (lista das tabelas com dado do cliente).
- **Views de SPED da própria Softcom:** `SPED_NFC`, `SPED_NF_EmissaoPropria`, `SPED_NF_EmissaoTerceiros` (+ `_Total`), `SPED_NF_Referenciadas`, `SPED_Cartao`, `SPED_Inventario`.
  Uma linha por item. CST e tipo de item vêm como ID. As definições estão em `gerador-sped/docs/views-softcom/`.
- **Conexão do VBA com o banco:** procedimento roda por ADO via `SQL_getTypeConexao()` (módulo `Util_Aplicacao`), que lê a tabela LOCAL `Seguranca` (`SqlServidor`, `SqlPorta`, `SqlBase`, `SqlLogin`/`SqlSenha`), não as tabelas vinculadas. Ao religar um front a outro banco, troque as duas coisas.
- **Gatilhos de estoque:** `TR_Estoque_AtualizaAjustesItem` e `TR_Ajuste_SetorPadrao` leem **uma linha só** de `inserted`.
  Por isso, insira item de ajuste **um INSERT por vez**. Quem movimenta é `USP_MovimentarEstoque`.
- **Cadastro de fábrica:** linha com `PreCadastrado` ligado é da Softcom e fica travada nas telas. Não copie entre versões.
- **Marca de importação:** `ImportarFiltro` + `NumeroOrigem` evitam importar a mesma coisa duas vezes.
- **Listas embutidas:** `importador-softshop/Listas/tabelas-cliente.txt` (333 tabelas do cliente, do front 9.26) e
  `campos-sem-destino.txt` (colunas ignoradas pelo Importador oficial SoftCom 4.21).

## Ver ou recriar algo do front ("base softcom, veja isso no front", "recrie")

**Primeiro [front-mapa.md](front-mapa.md):** front já exportado em texto (cache), objetos mapeados (ex.: `Util_VincularTabelas`) e diagnósticos resolvidos. Procure lá com grep; só abra o Access se não achar ou se o usuário avisar que o objeto mudou.
Depois **leia [front-access.md](front-access.md)**. Resumo:
- Fronts dos clientes ficam em `C:\Softcom\Atualizações\<cliente>\SOFTSHOP*.mdb`.
- Copie o front para `G:\APP\_softcom-fronts\<cliente>\` e passe `db_path=<cópia>` em toda chamada. Nunca use o padrão do MCP, que aponta para um front de cliente.
- MCP `access-mcp` (nosso): `describe_form`, `get_query_sql`, `get_module_code`, `run_query` (só SELECT).
  O upgrade recomendado é o `msaccess` (fork jcolozzi): SHIFT/AutoExec, trava, VBE por linha, exportação em texto e grafo de dependências.
- Sequência: tela → evento/VBA → consulta → tabela.colunas no SQL Server.
- Para recriar, o destino padrão é o GMSti ERP (`G:\APP\gestao`). Alternativas: SQL no SQL Server, ou objeto novo na cópia do front.

**Migrar cliente para versão nova / mexer em tela dentro do front / padronizar telas:** siga [migracao-2003.md](migracao-2003.md)
(linha de montagem pelo Access 2003, MCP `softshop2003`, padrão visual da 9.26, conferência de VBA e as armadilhas já pagas).
Começa pelo **mapa "sintoma → ferramenta"** e pelas regras de ouro de lá: Access sempre na tela 5, testar em uso
(`testar2003.py`), estilo de grade aprovado, entregar só por `entregar.sh` (nunca por cima de arquivo aberto).
**Obrigatório em toda entrega:** o "Checklist obrigatório de design e desempenho" de lá.
- Telas centralizadas no monitor (`_bin\centralizar`).
- Zero sobreposição nova em uso: `testar2003` `["sobreposicao"]` comparado com a 9.26 pura.
- Print repintado conferido.
- Tempo de abertura igual ou melhor que a 9.26 pura.
- Sem consulta por linha no código enxertado.
- Manutenção do banco.
- Toda tela mexida: melhorar o visual pela skill `softshop-design` e provar em uso pela skill `softshop-testar`.

## Banco lento / otimizar SQL Server do cliente

Skills instaladas em 22/11/2026, do pacote `vanterx/mssql-performance-skills` (MIT, commit `850dbb8`):
- `mssql-performance-review` é o orquestrador: comece por ele se o sintoma for vago ("o SOFTSHOP está lento").
- Específicas: `tsql-review`, `sqlplan-review`, `sqlplan-compare`, `sqlindex-advisor`, `sqlwait-review`, `sqlblocking-review`,
  `sqldeadlock-review`, `sqlstats-review`, `sqlquerystore-review`, `sqldbconfig-review`, `sqlmemory-review`, `sqldiskio-review`,
  `sqlerrorlog-review`, `sqlprocstats-review`.
- Ficaram fora (Always On, cluster, SPN, SSRS, migração, criptografia): estão em `G:\APP\_downloads\sqlserver\mssql-performance-skills`.
- Também baixados em `G:\APP\_downloads\sqlserver`: First Responder Kit (sp_Blitz*), PerformanceStudio (analisador de plano com MCP),
  culprit-sql-studio (MCP), SQL-Expert e sqlserver-plan-review (skills).
- Os scripts e MCPs de lá só rodam com ok do usuário. sp_Blitz cria procedures no `master`: nunca no servidor de cliente sem pedido;
  teste no `.\SQLEXPRESS` local.

## Serviços Softcom

- **Nuvem Fiscal SOFTSHOP:** `nuvemfiscal-func.azurewebsites.net`, HTTP Basic com Client ID:Secret do cliente
  (mesmos pedidos do `NuvemFiscalAPI.dll`). Ela guarda o certificado e baixa as notas de compra. Cliente pronto: `gerador-sped/Motor/NuvemSoftcom.cs`.
  **Só leitura:** nunca manifestar, nunca marcar como importada, nunca mexer no certificado.
  Use a nuvem **ou** a SEFAZ direta, nunca as duas: dois consultando o mesmo CNPJ dá erro **656**.
- **Portal do Franqueado:** `portaldofranqueado.softcomsistemas.com.br` (PHP/Zend). Mapa em `Supersoftcom/docs/MAPA_PORTAL.md`.
  **Só GET.** Rotas que alteram dados e que nunca devem ser chamadas sozinhas: `ajax/checkin`, `ajax/checkout`, `ajax/archive`,
  `*/delete/*`, `core/arquivo/*`, `comercial/comercial-ativo/save`, `usuario/*` (POST), `notificacao/marcar-lida`, `autenticacao/ajax/mudar-franquia/`.
  Ocorrências: **AG** (cliente), **CO** (comercial), **PA** (contador). Gravações pedidas pelo usuário: `portal-franqueado.md`.
- **HelpTools (Portal do Conhecimento):** `helptools.softcomsistemas.com.br`. Tem ~4.000 FAQs em ~629 grupos e 416 vídeos.
  ~294 FAQs vazias no próprio portal são normais. **Nunca chame `core/stream-ajax/new-views`**: ele conta visualização.
- **Softcom Services:** mapa em `Supersoftcom/docs/MAPA_SOFTCOM_SERVICES.md`.
- **SoftcomShop web:** Laravel, um subdomínio por cliente (`<cliente>.meusoftcom.com.br`), login por cliente.
  URL do cliente: aba Backlog da ficha no portal. Rotas e receita de gravação em lote: `softcomshop-web.md`.
- **Painel GMSti:** `paineladm.gmsti.com` recebe o sinal anônimo de uso do Importador (`/sinal/importador`).

## Regras fiscais que o validador (PVA) cobra

Estão em `gerador-sped/README.md`. Resumo:
- Emissão própria (NF-e/NFC-e) = C100 + C190. Compras = C100 + C170 + C190. C190 tem que fechar com o C100.
- NFC-e: sem COD_PART nem ST/IPI/PIS/COFINS no C100. Cancelada: só campos-chave. NF-e 5929/6929: COD_SIT 08.
- Simples Nacional: saída com CSOSN (3 dígitos), entrada com CST (origem + 2), ICMS zerado.
  As ~202 advertências "optantes pelo Simples Nacional devem desconsiderar" são esperadas.
- Entrada não informa imposto sem crédito: ST retido e IPI (não indústria) ficam só no valor da operação.
- Arquivo em ISO-8859-1 com CRLF. Bloco H obrigatório no arquivo de fevereiro (ainda falta no gerador).
- Ciência da Operação = evento 210210. Só com clique do usuário.

## Regras de trabalho (não negociáveis)

1. **Banco do cliente é só leitura** (`SELECT ... WITH (NOLOCK)`), salvo o destino do Importador.
   Teste com `.bak` real restaurado num SQL Server de teste (contêiner preso em `127.0.0.1`, limite de memória, recuperação SIMPLE).
   Rode `df -h /` entre cargas: o log cresce GB.
2. **Sem segredos em código, log, fixture ou commit:** senha `sa`, certificado A1 `.pfx`, Client Secret da Nuvem, login do portal.
   No gerador, senhas de config vão com prefixo `dpapi:`. Texto puro só em `cfg.json` de teste.
3. **.NET Framework 4.6.2 não tem `ValueTuple`:** nada de tupla `(a, b)` no código dos `.exe`.
4. **Compilação na VPS:** `/opt/dotnet/dotnet build -c Release` em `App/` e `Teste/`. A tela roda no Wine (wine-mono 8.1) com Xvfb.
   DAO/Access só existe no Windows real. No Windows sem SDK: `csc.exe` do Build Tools contra `Framework\v4.0.30319`.
5. **Entrega:** zip versionado em `dist/` (`GeradorSped-<versão>.zip`, `ImportadorSoftshop-<versão>.zip`) com `LEIA-ME.txt` para o técnico.
   Ao lançar versão, atualize o README do projeto com o que mudou e o que foi testado de verdade (e o que **não** foi).
6. **Evidência:** dizer "funciona" só com o resultado medido (ex.: "PVA 6.0.3: 0 erros de estrutura e 0 de conteúdo").
7. **Portal/HelpTools:** raspagem pelo backend, só leitura, sem ações que mudam estado ou contam visualização.

## Clientes de referência (bases reais de teste)

- **Caaporã Autopeças:** SOFTSHOP 9.19, Simples, perfil B. Ago/2026 validado sem erros no PVA.
- **JLima:** SOFTSHOP 9.13. É a origem de teste do Importador (`123.bak`).

## Como usar esta skill

1. Identifique o projeto pela tabela acima e leia o README dele em `G:\APP\<pasta>`.
2. Para SQL no SOFTSHOP, procure primeiro a consulta pronta em `gerador-sped/Motor/Banco.cs` ou `importador-softshop/Motor/*.cs`. Não reinvente.
3. Para dúvida de uso do SOFTSHOP (tela, erro, configuração), busque nas FAQs do HelpTools já importadas no Estudante
   (`knowledge_base/rag_docs/softcom_faq_*.md`) ou na Base Softcom do Super Softcom (FTS5) antes de responder de memória.
4. Para pedido sobre tela, relatório ou lógica do SOFTSHOP, siga `front-access.md`.
5. Para dúvida fiscal (CFOP/CST/NCM/ST/SPED), use `TreinamentosSoftcom` e o Guia Prático EFD citado no gerador.
6. Para criar ou reformar tela (Super Softcom, GMSti, SPED ou outra ferramenta da franquia), siga `design-hub.md`:
   o padrão visual do Hub Softcom (ink + mostarda, menu petróleo, Inter + JetBrains Mono).
7. Quando o usuário colar uma string `PROVIDER=…;DATA SOURCE=…` ou pedir para conectar na base do cliente, siga `conexao-odbc.md`.
   Ele cobre o teste só leitura, os IPs do Radmin, o `sa` bloqueado e o checklist antes de gravar.
8. Para encerrar, arquivar ou trocar o técnico de uma OC, ou cadastrar prospectado no portal, siga `portal-franqueado.md`.
9. Para configurar clientes no **SoftcomShop web** (`*.meusoftcom.com.br`): cadastro da empresa, certificado, NFC-e/série,
   grupo e produto, um ou vários clientes de uma vez, siga `softcomshop-web.md` (mapa HTTP do Laravel + receita em lote).
