# Migração e telas do front pelo Access 2003 (lições do Trator Peças, 22–23/11/2026)

Use ao migrar um cliente de versão antiga para a nova mantendo customizações, ao criar/mexer em tela dentro do front, ou
ao padronizar o visual das telas. Ferramentas e linha de montagem: **`G:\APP\_softcom-fronts\_bin\LEIA-ME.md`** (leia primeiro).

## Regras de ouro

0. **Ao retomar um cliente, leia primeiro `G:\APP\_softcom-fronts\<cliente>\ESTADO.md`** (onde está cada arquivo, o que foi
   feito, o que falta) e atualize-o ao terminar. Economiza reler logs e scripts. Prints: `testar2003.py` já sai a 60%;
   prefira `avaliar` (valor lido na tela) a abrir imagem.

1. **Tudo de tela pelo Access 2003** (`C:\Program Files (x86)\Microsoft Office\OFFICE11\MSACCESS.EXE`, 32 bits).
   O 2016 grava tela que o 2003 não compila, e o 2003 recusa texto do 2016. MCPs `msaccess`/`ms-access-360`/`msaccess-vcs`
   usam o 2016: servem só para LER. Para gravar: MCP **`softshop2003`** ou os scripts `_bin/*2003.py`.
2. **3 vias sempre:** cliente × oficial da MESMA versão do cliente × versão nova. Só o que o cliente mudou vai; o que a Softcom
   mudou fica. Desenho por propriedade, código por procedimento (`recriar2003.py`, `modulos3.py`). Texto inteiro = conflito em tudo.
3. **Uma sessão do Access por objeto**, tarefas longas em 2º plano com log; acompanhar com `grep -c` no log, não com sleep.
4. **Provar antes de dizer:** compilado: True (`compilar2003.py`), dados aparecendo (contagem numa vinculada depois do
   `religar2003.py`), print logado com dados (`TesteFronts.exe prints-logado`), `vba_lint.py --base` sem nada grave novo.
   O usuário já pegou "importei os dados" sem dado nenhum: não repetir.
5. **Duas falhas iguais = parar e diagnosticar** (log, texto da janela do Access, bisseção). Nada de laço de tentativas.
6. **Access sempre na tela 5** (pedido do usuário): `_bin/tela5.py` nos scripts, `Motor/Tela5.cs` no Importador 1.7.4+.
   Nunca abrir Access/SOFTSHOP no monitor principal.
7. Economizar token: leia o `LEIA-ME.md` do `_bin` em vez de reler scripts; comando pronto > investigar; erro genérico de
   compilação → `bissecao2003.py` direto.
8. Na entrega: SÓ `bash _bin/entregar.sh <trabalho.mdb> <entrega.mdb>` (ou MCP `entregar`). Nunca `--gravar`, nunca
   `cp` direto por cima da entrega (o usuário testa por ela), nunca encerrar Access que esteja com a entrega aberta.
9. Testar EM USO antes de dizer pronto: `testar2003.py` (login por COM, roda com o usuário no PC), com print e `avaliar`;
   comparar com a 9.26 pura religada ao mesmo banco. Compilar não basta (#Nome?, parâmetro, lentidão só aparecem em uso).
10. **Design e desempenho SEMPRE, em toda entrega** (pedido do usuário em 25/11/2026, depois de receber tela com campos
    sobrepostos e telas descentralizadas). Nenhuma entrega sai sem o checklist abaixo, e o resultado vai no resumo.

## Checklist obrigatório de design e desempenho (toda migração e toda tela mexida)

1. **Centralizar no monitor**, sempre e em todo cliente: `_bin\centralizar\LEIA-ME.md` (módulo `Gmsti_Telas` +
   tela `Gmsti_Centralizador` + 1 linha no login). Conferir com `testar2003` `["centro"]`: |dx|, |dy| ≤ 2 px.
2. **Sobreposição em uso**, em toda tela e subformulário mexido: `testar2003` `["sobreposicao"]` e
   `["sobreposicao", "<subformulário>"]`. É a posição FINAL, depois do código da tela: a 9.26 move colunas ao abrir.
   Rode também na 9.26 pura religada: o par novo que aparecer é defeito da migração e se corrige antes de entregar.
   Sobreposição que a própria 9.26 tem em tela que eu mexi: corrigir também (padronizar o que mexo).
3. **Print com repintura** (`["metodo","Repaint"]`, `--escala=1`) de cada tela mexida, com dados, e OLHAR o print.
   Print sem repintura mente (campo vazio ou escondido).
4. **Tela com colunas dinâmicas** (subformulário da venda: `Habilitar*` e `SetLarguraCodigoDaMercadoria` deslocam colunas
   conforme a configuração): NUNCA aplicar posição do desenho do cliente nas colunas da 9.26. Deixe a 9.26 no lugar dela e
   abra o espaço pelo título que a rotina usa (ex.: `lblMercadoria` mais estreito). Depois encaixe as colunas do cliente
   por código, logo DEPOIS das rotinas da 9.26 (ex.: `Forte_PosicionarCaixa` no `Vendas_Load`).
5. **Desempenho:**
   - abertura de cada tela mexida (`abriu em`) igual ou melhor que a 9.26 pura no mesmo banco;
   - procurar consulta dentro de laço no código enxertado (DLookup/OpenRecordset por linha de lista) e trocar por
     leitura única;
   - banco: `Softcom Reuso\<Cliente>\banco\manutencao.sql` (índices, estatísticas, índices faltando pela DMV) e
     índice só com impacto alto.
6. **Registrar** no resumo e no HTML do cliente: números de centro, sobreposições novas (zero), tempos antes e depois.

## MCP indisponível: não insistir (evita loop)

Se um MCP não estiver conectado ou a ferramenta não existir, NÃO tente de novo: use o substituto e siga.
| Falta | Use |
|---|---|
| `softshop2003` | os scripts de `G:\APP\_softcom-fronts\_bin` direto (`python -I <script>`; catálogo no `LEIA-ME.md`) |
| `msaccess` / `access-mcp` (só leitura) | `exportar2003.py` + leitura do texto; consultas: DAO (`DAO.DBEngine.120`) numa cópia |
| `ms-access-360` / `msaccess-vcs` | não são necessários: gravação é pelo 2003 (`softshop2003`/scripts), diálogo travado = `tela5.responder_dialogos` |
| SQL (sem MCP) | `sqlcmd -S "localhost\SQLEXPRESS,5433" -E -d <Banco>` |

## Mapa rápido: sintoma → ferramenta

| Sintoma | Ferramenta |
|---|---|
| "Não é possível compilar o projeto" | compilar a cada etapa; `bissecao2003.py --trocar=<etapa boa> --varios` |
| "Inserir valor do parâmetro" | `consultas_quebradas.py --base`; dentro do Access: `testar2003.py` `{"consulta": ...}` |
| `#Nome?` | `campos_faltando.py`; origem da 9.26 + só os campos do cliente que já estão nas tabelas dela |
| Erro ao gravar/gerar (campo inexistente) | `tabelas_locais3.py` (tabela local do front) |
| Tela lenta | `testar2003.py` `tempo_requery`/`abriu em`; filtrar antes de agrupar; índice (DMV) |
| Controles sobrepostos, cortados, desalinhados | `conferir_bordas.py`, `padrao_telas.py mapa`, `layout_plano.py` → `desenho2003.py` |
| Tela larga com área branca | contêiner alargado pelo Access: devolver Width de grupo/aba e mover os filhos, depois a tela |
| Tab pulando campo | `desenho2003.py` `ordem_tab` + `TabStop=False` no campo escondido sob combo |
| Front "precisa compactar e reparar" | `tela5.encerrar` (nunca matar Access gravando); `entregar.sh` |
| Tela abre fora do centro | `_bin\centralizar` (`Gmsti_Telas` + `Gmsti_Centralizador`; aplicar em TODO cliente) |
| Campos sobrepostos em uso | `testar2003` `["sobreposicao"(, "<sub>")]` × 9.26 pura; colunas dinâmicas: checklist item 4 |

## Princípio: recriar NO novo, nunca substituir o novo pelo antigo (pedido do usuário, 23/11/2026)

- A base é sempre o objeto da versão nova. Do cliente entra só o **acréscimo**: controle novo, linha nova, propriedade que o
  cliente mudou e a Softcom não. Procedimento que os dois mudaram: **fica o da nova**, o do cliente vai comentado ao lado
  (`'Trator: CONFERIR — versão do cliente`) e eu enxerto à mão só as linhas que fazem a funcionalidade dele.
  `recriar2003.py` e `modulos3.py` já fazem assim (o recriar trocava pelo do cliente até 23/11: apagou estoque por setor,
  Confecção e ordem das lojas da `PesquisaPreco` e quebrou a compilação).
- Enxerto à mão = `desenho2003.py` com `trocar` (âncora numa linha da nova que só existe uma vez; várias instruções na
  mesma linha com `:`) ou `codigo` (`inicio`/`fim`/`criar`). Conferir antes: `grep -c "<âncora>"` no texto exportado = 1.
- Exemplo pronto (F8 do Trator, `trator/novo/plano_f8.json`): a 9.26 ficou inteira e entraram só "Última Entrada" e
  "Alteração Preço" (`lblEntrada`/`lblAlteracao` criados pelo recriar com `"codigo": false`, mais 2 linhas por `trocar`).
- Antes de enxertar, confira o que a nova mudou embaixo do código do cliente (isso quebra a compilação ou dá erro na hora):
  - assinatura de função (ex.: `Promocao_getMercadoriaTemPromocao_SQL` passou a exigir `LojaPromocao`);
  - nome de controle (subform `frmSubFormulario` virou `GestaoCompras_DetalhamentoCotacaoMercadorias`);
  - coluna que sumiu da view (a `PesquisaPreco` da 9.26 não tem `DataAlteracaoPreco`: usar
    `DLookup(..., "memoria_mercadoriasLojas", "Loja=GetLoja_EmpresaLogada() AND ...")`, como a 9.26 faz com a prateleira).

## Passo a passo de um conflito (o que funcionou no Trator)

1. `recriar2003.py` marca o procedimento com `'Trator: CONFERIR` e mantém o da nova.
2. `acrescimos.py` (MCP `acrescimos`) mostra só o que o cliente acrescentou/tirou contra o oficial da versão dele.
3. Compare com o procedimento da nova: muitas vezes a Softcom já incorporou (Trator: Entrada de mercadorias, NotaFiscal_Itens).
4. Enxerto: plano do `desenho2003.py` com `trocar` (âncora única) ou `codigo` `inicio`/`fim`; marque com `'Trator`.
5. `compilar2003.py` depois do lote. Exemplo completo: `trator/novo/plano_enxertos.json`.
- `recriar2003.py` (23/11): página de aba do cliente vira título da página que sobra na nova (`CreateControl` não cria página);
  rótulo que o grupo de opções recusa é criado solto na seção.

## Estilo de grade aprovado pelo usuário (Análise da Cotação, 23/11/2026) — aplicar em toda grade que eu mexer

- Linhas: faixa alternada cinza/branco já separa; NADA de traço por linha (a `Linha58` cobria meia linha e "não fazia sentido").
- Colunas: espaço uniforme de 90 twips; título com o MESMO Left/Width da coluna; todos os títulos na mesma altura
  (Top 360, Height 240; título de 2 linhas só quando precisa); títulos sem dois-pontos.
- Alinhamento: texto e códigos (código, código de barras, referência) à esquerda; quantidade, preço e estoque à direita
  (título também à direita); caixa de seleção centralizada sob o título.
- Fonte: Tahoma 9 — título negrito, corpo normal (nada de corpo 11 negrito). Coluna de nome (Mercadoria) a mais larga.
- Tela inteira: largura = conteúdo (nada de área branca à direita); número do registro e opções (Classificação) dentro
  da faixa do passo (1/2/3), à direita; quadros lado a lado com 120 de espaço e ocupando a largura toda.
- Referência visual do usuário: grade web limpa (cabeçalho simples, linhas iguais, colunas alinhadas, números à direita).

## Entrega (fluxo seguro, 23/11/2026)

1. Conferir que nenhum Access da automação está com a entrega aberta (`.ldb` ao lado); os scripts que gravam agora
   recusam arquivo preso (`tela5.exigir_livre`). Nunca matar Access em massa: pode ser o SOFTSHOP do usuário.
2. `bash _bin/entregar.sh <trabalho.mdb> <entrega.mdb>`: recusa se a entrega estiver aberta (o usuário testa por ela;
   um `cp` por cima da sessão dele a corrompeu em 23/11), copia, compacta, compila (cópia temporária) e abre pelo DAO.
   Access com /NOSTARTUP na entrega pode ser o usuário: NUNCA encerrar; pedir para fechar.
3. NÃO usar `compilar2003.py --gravar` (descompila e compila no próprio arquivo): foi onde a entrega quebrou; o SOFTSHOP
   compila sozinho ao abrir.

## Lições detalhadas (abrir só quando o sintoma pedir)

Arquivo [migracao-2003-licoes.md](migracao-2003-licoes.md), seções:
- Testar em uso e ajustar tela (o que resolveu o loop de 23/11)
- Tela lenta (medir antes de mexer)
- Banco: manutenção e índices (pedido do usuário: "deixar o sistema mais rápido")
- Correções de 23/11 que viraram regra das ferramentas
- Origem de dados (lições da Sugestão de Compras, 23/11)
- Front corrompido ("tenho que compactar e reparar") — causa e regra
- Telas centralizadas no monitor (pedido do usuário: "em todas as telas", 23/11/2026)
- Cadastro de Mercadorias (23/11/2026)
- Prints logados e segurança
- Rápido e completo: build que falha cedo
- Padrão visual das telas (pedido do usuário: padronizar o que eu mexer)
- VBA: boas práticas aplicadas ao SOFTSHOP
- Forte da Limpeza (24/11/2026): o que a 2ª migração ensinou
- Ferramentas avaliadas e não instaladas (pedem ok do usuário)
