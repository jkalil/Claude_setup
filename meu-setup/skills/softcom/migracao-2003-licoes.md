# Migração pelo Access 2003 — lições detalhadas

Complemento de [migracao-2003.md](migracao-2003.md) (leia o núcleo primeiro).

## Testar em uso e ajustar tela (o que resolveu o loop de 23/11)

- **Teste em uso sem teclado:** `_bin/testar2003.py` entra no SOFTSHOP por COM (sem SendKeys; roda com o usuário no PC),
  abre cada tela/relatório com dados, responde e registra toda mensagem (imagem do diálogo) e tira print da janela da tela.
  Ação `avaliar` lê valores ao vivo (RecordSource, RecordCount, campo). Print sai do momento: confirme dado com `avaliar`.
  Sempre rode também na 9.26 pura religada ao mesmo banco: erro que a 9.26 também dá não é da migração.
- Não abra relatório avulso no teste (etiquetas/pedido sem a tela que chama dão erro na cara do usuário).
- Erros que só o uso mostra (compilação não pega): consulta com coluna que mudou de lugar (`consultas_quebradas.py`),
  campo de tabela LOCAL do cliente (`tabelas_locais3.py`), quadro sem origem (a 9.26 preenche RecordSource sob demanda).
- Ajuste de tela: medir com `conferir_bordas.py` + `padrao_telas.py mapa`, posicionar com `layout_plano.py` (medidas do
  guia de layout do Windows, em `_bin/LEIA-ME.md`), aplicar com `desenho2003.py`, conferir com print do `testar2003.py`.
- Referências de design: Microsoft "Layout - Win32 apps" (medidas), isladogs "Automatic Form Resizing" (redimensionar
  telas), Extra Mile Data `ControlsInTabOrder` / TechOnTheNet (Tab por código). Não há add-in de alinhamento no GitHub.

## Tela lenta (medir antes de mexer)

- `testar2003.py` com `tempo_requery` (tempo de cada subformulário) e `campo` (troca o item como um clique faz).
- Causa típica: consulta Access que soma/agrupa a tabela inteira ligada (SQL Server) e só filtra depois — o Jet traz
  tudo pela rede. Correção: filtrar ANTES de agrupar (WHERE com o valor da tela), mesmas colunas; guarde a SQL antiga
  como `<consulta>_antiga` e compare com `avaliar` DCount/DSum das duas em vários itens.
- Trator (23/11/2026): Similares da Análise da Cotação 3,1 s → 0,01 s por clique (`trator/novo/acelerar_similares.py`).

## Banco: manutenção e índices (pedido do usuário: "deixar o sistema mais rápido")

- Script pronto: `trator/novo/sql_manutencao.sql` — backup (no C:, o G: está cheio), REBUILD (>30%) / REORGANIZE (5–30%)
  dos índices com >100 páginas, UPDATE STATISTICS FULLSCAN em todas as tabelas, e relatório dos índices que o SQL Server
  indica como faltando (DMV, uso desde o último início do serviço). Só no banco de TESTE sem pedido explícito.
- Criar só índice de impacto alto e uso repetido (Trator: `CodigoSimilar` 98%, `IDCotacao` 97%); nome `IX_<Cliente>_…`,
  script idempotente em `Softcom Reuso/<Cliente>/banco/` para rodar no banco do cliente. Não mexer nas tabelas sem índice
  clusterizado (são da Softcom).
- Rodar o `testar2003.py` antes (gera o uso que alimenta a DMV) e depois (tempo de abertura de cada tela: `abriu em`).

## Correções de 23/11 que viraram regra das ferramentas

- `desenho2003.py` `fim`: entra antes do último `Exit Sub` (tratamento de erro). `codigo.criar` + `eventos` para ligar
  evento novo (ex.: troca de aba). Abas que não faziam nada: o subform vive fora da página; mostrar/esconder no `_Change`.
- Telas internas (subformulários) mais largas que o conteúdo mostram restos de texto e barras: encolher controles e depois a
  largura da tela (2 passadas: o Access não reduz a tela com controle passando da borda).
- Títulos de coluna: mesmo Left/Width do campo; número alinhado à direita (TextAlign 3).
- Tela multimodo da Softcom (`PainelCadastros_*`): campos de modos diferentes ocupam o mesmo lugar e o código mostra/esconde
  (e às vezes alarga, ex.: Observação até o fim do Código NF-e). Alinhar só os do modo pedido, em grade de colunas.

## Origem de dados (lições da Sugestão de Compras, 23/11)

- `#Nome?` em grade recriada: a recriação manteve o RecordSource da 9.26 (os dois mudaram) e os controles do cliente usam
  campos que só a origem do cliente tinha. Corrigir somando à SQL da 9.26 só os campos que já estão nas tabelas dela.
- NUNCA juntar subconsulta/derivada a tabelas vinculadas na origem de tela: o Jet não manda ao SQL Server e monta tudo
  local (Sugestão foi de 2 s para 38 s e derrubou o Access). Valor de outra tabela por linha: campo calculado com DLookUp
  na grade (o Access só calcula as linhas visíveis).
- Vínculo novo por COM (`vincular2003.py`): precisa do atributo de salvar senha (dbAttachSavePWD), senão o SQL Server pede
  login a cada uso; prefira tabela já vinculada.
- Conferir dado migrado: coluna do cliente que virou "por loja" na 9.26 pode ter chegado zerada (Trator: Estoque Mínimo
  de 8.712 mercadorias no banco antigo, zero no 9.26).

## Front corrompido ("tenho que compactar e reparar") — causa e regra

- Causa (23/11/2026): `compilar2003.py --gravar` esperava 3 s depois do Quit e matava o Access ainda gravando o .mdb de
  378 MB; os outros scripts esperavam 15–30 s. Agora todos usam `tela5.encerrar(proc)` (espera até 300 s; se precisar
  matar, avisa "ATENÇÃO ... pode ter corrompido"). Regra: nunca matar Access que grava; última etapa da entrega =
  `compactar2003.py`, depois conferir que abre (DAO OpenDatabase) e compila.

## Telas centralizadas no monitor (pedido do usuário: "em todas as telas", 23/11/2026)

- O AutoCenter do Access centraliza na janela do Access, não no monitor; no SOFTSHOP as pop-ups abriam deslocadas.
- Solução única (não editar 500 telas): módulo `Trator_Telas` (`trator/novo/Trator_Telas.bas.txt`: MonitorFromWindow +
  GetMonitorInfo + SetWindowPos, área útil do monitor onde a tela está) + tela oculta `Trator_Centralizador`
  (`_bin/nova_tela2003.py` + `spec_centralizador.json`, Timer 250 ms) aberta no login (`entradaatendente`, ao lado de
  `EntradaGestorPrecoAgendamento`). Centraliza UMA vez cada pop-up com AutoCenter=Sim, visível, não maximizada; autocompletar
  e calendários (AutoCenter=Não) ficam onde o código põe. Teste: `testar2003.py` ação `centro` (dx/dy em pixels).
- Levar para outro cliente: os 3 itens acima (módulo, tela, 1 linha no login).

## Cadastro de Mercadorias (23/11/2026)

- Aba Preço Estoque: grade de 14 linhas (rótulo 406 / campo 2214 / valor 3073) a cada 255 twips; quadro de estoque por loja
  usa a CÓPIA `Trator_MercadoriasLojasResumo` (sem código: o `Form_Current` da tela da 9.26 reposiciona colunas e a fazia
  rolar/cortar). Tela da 9.26 usada em outra aba: não alterar; copiar com `copiar_tela2003.py` e ajustar a cópia.
- Aba Similares: o código da 9.26 monta o RecordSource no `CtlGuia282_Change`; somei Fabricante/EstoqueTotal/Matriz/Filial
  na própria linha (`trator/novo/similares_cadastro.py`), filtrando pelo CodigoSimilar antes de somar.
- Origem posta pelo código: procure `.Form.RecordSource =` no módulo da tela-mãe antes de concluir que a origem está vazia.
- Print com campo vazio pode ser só pintura: confirme com `avaliar` antes de mexer.

## Prints logados e segurança

- O login digita por SendKeys na janela ativa. Só rode com o **computador livre** e avise antes. O Importador 1.7.5+ recusa
  digitar se o SOFTSHOP não estiver na frente; antes disso a senha podia cair no programa que o usuário usava (23/11/2026).
- Duas falhas de login seguidas = o usuário está usando o PC: pare e peça a janela livre, não insista.

## Rápido e completo: build que falha cedo

- **Compilar depois de cada etapa** (kit → pacote de módulos → recriação → ajustes) numa cópia: a etapa que quebra aparece
  na hora, sem bisseção. Kit sozinho pode não compilar quando tela do kit chama função que só chega no pacote: compile kit+pacote.
- Erro genérico ("Não é possível compilar o projeto") com a etapa já conhecida:
  `bissecao2003.py <ruim.mdb> <tipo:nome...> --trocar=<pasta exportada da etapa boa> --varios` (troca pela versão boa em vez
  de apagar; apagar engana porque o código usa tela como classe `Form_X`). `--varios` acha mais de um culpado.
- `compilar2003.py` aperta OK nos diálogos e lista `mensagens:`: o erro real pode vir antes do genérico (ex.: "erro ao carregar
  um controle ActiveX" = código mexido em tela com ListView). Projeto grande passa de 90 s para compilar (limite agora 6 min).
- Armadilhas dos scripts (já corrigidas, não repetir): lista de nomes vinda de arquivo gravado pelo Python no Windows tem
  `\r` (CRLF); há tela e relatório com o mesmo nome (`GestaoCompras_Cotacao`: sempre `tipo:nome`); `DoCmd.DeleteObject` de
  objeto inexistente abre diálogo que trava; `CurrentProject.AllForms` volta vazio pelo COM do 2003 (use
  `CurrentDb.Containers("Forms")`); saída com acento quebra `print` (use `sys.stdout.reconfigure(errors='replace')`).

## Padrão visual das telas (pedido do usuário: padronizar o que eu mexer)

- Perfil da 9.26 oficial em `G:\APP\Softcom Reuso\_padrao\padrao_926.json` (2.469 telas/relatórios), mapa geral em
  `MAPA_PADRAO_926.md`. O padrão: Tahoma; cabeçalho amarelo `#FFCC00` (52479) ou cinza `#C0C0C0`; campo branco ou cinza
  `#C0C0C0`; borda `#404040`/`#808080`; botão grande 755 twips de altura.
- `padrao_telas.py mapa ... --plano=` gera só ajustes seguros: alinhar linha/coluna (8–60 twips), altura/fonte/espaço igual
  dos botões da mesma linha, tom quase igual da paleta (distância RGB ≤ 30). Vira aviso (decisão humana): troca de fonte,
  tamanho incomum (título 16–25 pt é intencional), cor com significado (status vermelho/verde, legenda, botão amarelo),
  sobreposição e controle além da largura. **Nunca** reduz a largura da tela (tela mais larga continua mais larga) nem mexe
  em relatório (layout de impressão, fonte de código de barras).
- Padronize as telas que mexeu; nas telas oficiais intocadas, só mapeie (mexer nelas suja a próxima comparação em 3 vias).

## VBA: boas práticas aplicadas ao SOFTSHOP

- Código novo/enxertado: `Option Explicit` no módulo; marque a origem (`'Trator: ...`), procedimento pequeno, `On Error GoTo`
  com rótulo de saída em quem grava dados; `On Error Resume Next` só em bloco curto e com `On Error GoTo 0` depois.
- `Me!controle` e `Forms!Tela!controle` só se resolvem na hora: a compilação NÃO pega controle que sumiu na versão nova.
  O `vba_lint.py` pega (regra `ref`/`objeto`); rode com `--base=vba_lint_926.json` para ver só o que a migração trouxe.
- Permissão nova da 9.26: catálogo `Permissoes_Cadastro`/`Permissoes_PerfisAcessos`, leitura por `Util_getPermissao("Chave")`.
- Referências de estudo: Allen Browne (allenbrowne.com: recuperação com /decompile, prevenção de corrupção), Codekabinett
  (/decompile), inspeções do Rubberduck (base do `vba_lint.py`).

## Forte da Limpeza (24/11/2026): o que a 2ª migração ensinou

- **Relatório redesenhado pelos dois** (Bolete): a recriação por propriedade embaralha o layout. Controles só da 9.26
  ficam onde estavam e os do cliente descem. Faça assim: importe o relatório da 9.26 (`exportar2003` + `importar2003`)
  e encaixe o acréscimo por código: abra linhas (desce o que está abaixo, de baixo para cima) e crie os controles copiando
  a formatação do vizinho. Exemplo: `fortedalimpeza\bolete_forte2003.py`.
- **Nome repetido:** o recriar casa os controles pelo nome. Se a 9.26 já usa o nome de um controle novo do cliente (`Rótulo66`),
  o do cliente NÃO é criado. Confira os acréscimos depois (`fortedalimpeza\acrescimos_presentes.py`).
- **Imagem embutida** (logo): o recriar não leva `PictureData` (o `Picture` aponta para arquivo do PC do cliente).
  Copie os bytes entre duas sessões do 2003 (`fortedalimpeza\copiar_imagem2003.py`).
- **Campo do cliente em cima de campo novo da 9.26** (Preço Caixa sobre "Preço D"): o print sem repintura esconde.
  Use `testar2003` com `["metodo", "Repaint"]` e `--escala=1`. Para mover, procure espaço livre que dependa de
  configuração desligada **no cliente** (Empresa) e anote o limite.
- **Cadastro "de fábrica" (`PreCadastrado`) não migra.** O cliente pode depender dele, por exemplo `Impressoes_Modelos` do
  módulo INVENTARIO, que a 9.26 tirou. Compare as linhas usadas pelas telas do cliente e insira como cadastro do cliente
  (`PreCadastrado = 0`), num script que pode rodar de novo sem duplicar (`Softcom Reuso\FortedaLimpeza\banco\forte_926.sql`).
- **Assinatura mudou na 9.26** (`Promocao_GetValorProduto` ganhou `quantidadeInformada`): o parâmetro do cliente vai
  para o FIM e a chamada dele usa argumento nomeado (`TemCaixa:=True`).
- **Função do cliente que nada chama** (`Quantidade_Caixa_AfterUpdate`): não leve. Procure quem chama antes de enxertar.
- **Velocidade da F8:** consulta por linha da lista (DLookup) custa cerca de 9,5 ms por linha no banco local. Lista lida
  uma vez numa string + `InStr` custa cerca de 0,02 ms. Medir com `avaliar "Timer()"` antes e depois de uma
  expressão com 20 chamadas.
- **Rotina testada:**
  - kit com o `kit.tsv` editado (tira o lixo do cliente);
  - `transferir` do Importador com `IMPORTADOR_WINDOWS=1` e `--criar=Tabela.coluna,…`;
  - `MARCA_CLIENTE=<Cliente>` no recriar.
- **Caminho relativo** no `exportar2003.py` trava o Access num diálogo ("não pode abrir o arquivo"): passe sempre caminho absoluto.

## Ferramentas avaliadas e não instaladas (pedem ok do usuário)

| Ferramenta | O quê | Situação |
|---|---|---|
| [devinmlowe/vba-lint-mcp](https://github.com/devinmlowe/vba-lint-mcp) (GPL-3, Node ≥ 20, ANTLR) | MCP com 65 inspeções do Rubberduck sobre arquivos `.bas/.cls/.frm`, sem Office | Clonado só para leitura em `G:\APP\_downloads\vba-lint-mcp_f81b2d2` (commit `f81b2d2`); não executado. Pouco conhecido: rodar só com ok |
| [SSlinky/VBA-LanguageServer](https://github.com/SSlinky/VBA-LanguageServer) | Diagnóstico de VBA no VS Code | Uso humano |
| Rubberduck 2.5.91 (arquivado em 03/2026) | Add-in do VBE com 118 inspeções | **Instalado 23/11/2026** (por usuário, hash da release conferido, instalador sem assinatura). Carrega no VBE do Access 2003 (`_bin/rubberduck2003.py <front> --manter` abre na tela 5). Só pela tela: sem linha de comando |
