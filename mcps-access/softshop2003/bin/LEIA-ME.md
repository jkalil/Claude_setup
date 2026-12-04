# Ferramentas do front SOFTSHOP (Access 2003)

Scripts Python (rodar com `python -I`, Python 3.12 do sistema, pywin32). Todos que gravam alteram o arquivo indicado: **só em cópia**.
As principais também existem como ferramentas do MCP `softshop2003` (`C:\Users\jkalil\mcp-servers\softshop2003\server.py`).

## Por tarefa

| Tarefa | Script | MCP |
|---|---|---|
| Exportar tela/módulo em texto pelo 2003 | `exportar2003.py <front> <pasta> 2:Tela 5:Módulo` | `exportar` |
| Gravar texto exportado PELO 2003 | `importar2003.py <cópia> 2:Tela:arq.txt` | — |
| Regravar telas pelo 2003 (tira o "veneno" do 2016) | `regravar2003.py <cópia> 2:Tela` | — |
| Criar controles / mudar propriedades / eventos / código / Tab | `desenho2003.py <cópia> <plano.json>` | `desenho` |
| Recriar customização do cliente em 3 vias (desenho + código) | `recriar2003.py <cópia> <plano.json> [--simular]` | (longo: CLI em 2º plano) |
| Marca das linhas de conflito no código (`'Trator: CONFERIR`) | variável `MARCA_CLIENTE=<Cliente>` no `recriar2003.py`/`modulos3.py` (padrão Trator) | — |
| Mesclar módulos em 3 vias por procedimento | `modulos3.py` | — |
| Copiar layout da tela do cliente para a nova | `copiar_layout.py` → passo do desenho2003 | — |
| Religar a outro banco (DSN 32 bits) | `religar2003.py <cópia> <Banco>` | `religar` |
| Compilar (conferir) | `compilar2003.py <front>` | `compilar` |
| Descompilar + compilar + salvar (entrega) | `compilar2003.py <cópia> --gravar` e depois `compactar2003.py <cópia>` | — |
| Compactar (na tela 5; nunca `MSACCESS.EXE /compact` direto) | `compactar2003.py <cópia>` | `compactar` |
| Padrão visual: perfil da oficial | `padrao_telas.py perfil <obj oficial> padrao.json` | — |
| Padrão visual: mapa + plano de ajuste | `padrao_telas.py mapa padrao.json <textos> saida.md --telas= --plano=` | `padrao_mapa` |
| VBA sem abrir o Access (refs quebradas, duplicados, CONFERIR) | `vba_lint.py <cache> saida.md --base=vba_lint_926.json` | `vba_lint` |
| Achar o objeto que impede compilar ("Não é possível compilar o projeto", sem linha) | `bissecao2003.py <front> 2:Tela 3:Relatório ...` (apaga grupos numa cópia e compila) | — |
| O que o cliente acrescentou num procedimento (para enxertar na nova) | `acrescimos.py <obj cliente> <obj oficial> tela:Nome:proc1,proc2` | `acrescimos` |
| Testar telas EM USO (login sem teclado, abre com dados, registra toda mensagem, print da tela) | `testar2003.py <front> <pasta> <plano.json>` (`consulta`, `tela`+`filtro`, `antes` (Eval), `depois`: campo/requery/proximo/avaliar) | — |
| Sobreposição e centralização EM USO (posição final, depois do código da tela) | `testar2003.py` ações `["sobreposicao"]`, `["sobreposicao", "<subformulário>"]` e `["centro"]`; compare com a 9.26 pura religada (só o par novo conta) | — |
| Centralizar as telas no monitor (todo cliente) | `centralizar\LEIA-ME.md` (módulo `Gmsti_Telas` + tela `Gmsti_Centralizador` + 1 linha no login) | — |
| Consulta que aponta para coluna/tabela que não existe | `consultas_quebradas.py <front> --base=<oficial>` (fora do Access; as que usam função VBA: `testar2003.py` com `{"consulta": ...}`) | — |
| Campo de tabela LOCAL do cliente que falta na nova | `tabelas_locais3.py <cliente> <oficial> <nova>` | — |
| Controle cortado por borda de quadro/linha, sobreposto | `conferir_bordas.py <tela.txt>` (regra `borda` do `padrao_telas.py`) | — |
| Posições pelo guia de layout (pilha rótulo+campo, linha distribuída, quadro que abraça) | `layout_plano.py <spec.json> <plano.json>` → `desenho2003.py` | — |
| Campo de tela sem campo na origem (`#Nome?`) | `campos_faltando.py <front> <tela.txt...>` (origem com função VBA: use `testar2003.py` + `avaliar`) | `campos_faltando` |
| Criar tela nova (CreateForm pelo 2003, props + código) | `nova_tela2003.py <cópia> <spec.json>` | `nova_tela` |
| Vincular tabela/view do SQL Server com a conexão de uma vinculada (salva senha) | `vincular2003.py <cópia> <nome> <dbo.objeto>` | `vincular` |
| Entregar (confere se está aberto ANTES de copiar, compacta, compila, abre pelo DAO) | `bash entregar.sh <trabalho.mdb> <entrega.mdb>` | `entregar` |
| Abrir Access na tela 5, encerrar sem corromper, recusar arquivo em uso | `tela5.py`: `inicio()`, `vigiar(pid)`, `encerrar(proc)`, `exigir_livre(mdb)` | — |
| Copiar tela/relatório dentro do front (para ajustar uma cópia sem mexer na da 9.26) | `copiar_tela2003.py <cópia> <origem> <novo>` | — |
| Rubberduck no VBE do 2003 (inspeções, uso pela tela) | `rubberduck2003.py <front> [--manter]` | — |
| Ver controles / espaço livre numa tela exportada | `controle_info.py`, `layout.py` | `controles`, `layout` |
| Mapa de customizações do cliente | `delta_cliente.py`, `mapa3.py`, `mapa_telas.py`, `assinaturas.py`, `enxertos.py` | — |

Perfil e mapas oficiais prontos: `G:\APP\Softcom Reuso\_padrao\` (`padrao_926.json`, `MAPA_PADRAO_926.md`, `VBA_LINT_926.md`, `vba_lint_926.json`).
Cache de textos de cada front (gerado pelo Importador ao comparar): `%LOCALAPPDATA%\ImportadorSoftshop\fronts\<hash>\` (`front.txt` diz qual front; `indice.txt` + `obj\`).
Autotestes: `python -I padrao_telas.py teste` e `python -I vba_lint.py teste`.

## Regras fixas de execução (economia de token)

- **Access sempre na tela 5** (`\.\DISPLAY5`), nunca no monitor principal do usuário: todo script que abre o Access usa
  `tela5.py` (`startupinfo=tela5.inicio()` + `tela5.vigiar(proc.pid)`); o Importador 1.7.4+ faz o mesmo (`Motor/Tela5.cs`,
  variável `IMPORTADOR_TELA`). Script novo que abre o Access: copie essas 2 linhas.
- `compilar2003.py` aperta OK nos diálogos e mostra `mensagens:` e `parou em: <módulo> linha N`. Sem "parou em" (erro
  genérico) = objeto que não carrega: vá direto ao `bissecao2003.py` com os objetos da última etapa, sem tentar outra coisa.
- **Prints logados só com o computador livre**: o login digita por SendKeys na janela ativa. Importador 1.7.5+ recusa digitar
  se o SOFTSHOP não estiver na frente (antes a senha podia cair no programa que o usuário estava usando). Pergunte antes de rodar.
- Tarefa longa (recriar, kit, bisseção): em 2º plano com log; espere a notificação, não fique conferindo.
- Compilar o Importador (Git Bash, na pasta `G:\APP\importador-softshop`):
  ```bash
  CSC="/c/Program Files (x86)/Microsoft Visual Studio/2019/BuildTools/MSBuild/Current/Bin/Roslyn/csc.exe"; FW=C:/Windows/Microsoft.NET/Framework/v4.0.30319
  REFS="-r:$FW/System.Data.dll -r:$FW/Microsoft.CSharp.dll -r:$FW/Microsoft.VisualBasic.dll -r:$FW/System.dll -r:$FW/System.Core.dll -r:$FW/System.Xml.dll -r:$FW/System.Drawing.dll -r:$FW/System.Security.dll -r:$FW/System.Windows.Forms.dll"
  RES="-resource:Listas/tabelas-cliente.txt,listas.tabelas-cliente.txt -resource:Listas/campos-sem-destino.txt,listas.campos-sem-destino.txt"
  "$CSC" -nologo -langversion:latest -platform:x86 -target:exe -out:"G:/APP/_softcom-fronts/_bin/TesteFronts.exe" $REFS $RES Teste/Program.cs Motor/*.cs
  "$CSC" -nologo -langversion:latest -platform:x86 -target:winexe -win32icon:App/icone.ico -out:App/bin/Release/net462/ImportadorSoftshop.exe $REFS $RES -resource:App/pasta.png,pasta.png App/*.cs Motor/*.cs G:/APP/_softcom-fronts/_bin/AssemblyInfo.cs
  ```
  Versão: `App/ImportadorSoftshop.csproj` e `_bin/AssemblyInfo.cs`. Commit local, **nunca push** (repo do Jadson).

## Linha de montagem de uma migração (cliente antigo → versão nova)

Princípio: a base é SEMPRE o objeto da versão nova; do cliente entra só o acréscimo (conflito = fica o da nova + enxerto à mão
com `desenho2003.py` `trocar`). **Compile depois de cada etapa** (`compilar2003.py`, numa cópia): quebra aparece na etapa certa.

1. Cópia nova da versão nova. Kit (`TesteFronts.exe kit-aplicar`) + pacote de texto (`fronts-aplicar`: módulos, consultas, macros).
2. `recriar2003.py` com o plano das telas (3 vias, uma sessão do Access por objeto), em 2º plano com log.
3. `desenho2003.py` com os ajustes (permissões, layout antigo, Tab), depois `padrao_telas.py mapa ... --plano` e `desenho2003.py` com esse plano.
4. `religar2003.py` → `compilar2003.py --gravar` → `compactar2003.py <cópia>` (nunca `MSACCESS.EXE /compact` direto: abre fora da tela 5).
5. Conferir: `compilar2003.py` (compilado: True), `vba_lint.py --base` (nada novo grave), prints logados com dados (`TesteFronts.exe prints-logado`).
6. Só então dizer "pronto" e entregar no Softcom Reuso.

## Armadilhas já pagas (não repetir)

- Tela gravada pelo Access 2016 não compila no 2003, e texto do 2016 não entra no 2003 (Checksum). Tudo de tela pelo 2003.
- Religar pelo Access de 64 bits falha calado (DSN é 32 bits). Use `religar2003.py` e **confira dados** (contagem numa tabela vinculada) antes de dizer que importou.
- Mesclar o texto inteiro dá conflito em tudo (69). Mescle por propriedade (desenho) e por procedimento (código).
- Uma sessão do Access para várias telas: uma trava derruba as seguintes. Uma sessão por objeto.
- CreateControl alarga a tela/grupo sozinho: regrave `Width` depois.
- Rodapé com `Sum()` em relatório ligado por ODBC dá `#Erro`: use `DSum`. JOIN na origem de relatório que o 2003 recusa: `DLookUp`.
- Botão equivalente se reconhece só pela legenda (Caption), não pelo ControlSource.
- Código Python com `\n` ou `\\` NÃO vai por heredoc do Bash (corrompe): use a ferramenta Write ou `chr(10)`.
- `iconv` sem `-c` quebra o pipe e mata o processo de cima: use `PYTHONIOENCODING=utf-8`.
- Não "tente de novo" sem evidência nova: duas falhas iguais → diagnosticar (bisseção, log, texto da janela).
- Padrão visual: nunca trocar sozinho fonte (muda largura do texto), cor com significado (vermelho/verde de status, legenda) nem largura da tela.

## Organização e limpeza

- Cópias de trabalho e testes ficam em `G:\APP\_softcom-fronts\<cliente>\novo\`; ao terminar, o que não serve vai para
  `G:\APP\_softcom-fronts\_lixeira_<data>\` (reversível; a Lixeira do Windows não comporta GBs) e o usuário decide apagar.
- Nunca mexer em `BaseTrator926.mdf/.ldf` (banco anexado ao SQL Server) nem no `.ldb` de um Access aberto pelo usuário.
- Sobras de automação: `%TEMP%\compilar2003_*`, `bissecao2003_*`, `exportar2003_*`, `ImportadorSoftshop_*`; `.ldb` sem Access aberto.
- Lista de nomes para script: gravar com `newline='\n'` (o Python no Windows grava CRLF e o `\r` vai junto no nome); ao ler no Bash, `tr -d '\r'`.

## Design de tela (medidas do guia de layout do Windows, em twips; 1 pixel = 15 twips)

Fonte: Microsoft "Layout - Win32 apps" (learn.microsoft.com/windows/win32/uxguide/vis-layout).
Margem 165 · rótulo→campo 75 · controles relacionados 105 · não relacionados 165 · entre botões 105 ·
quadro: 1º controle 240 abaixo do topo, último 165 acima do fundo, 135 da lateral · caixa de texto 345 de altura
(SOFTSHOP usa 255 em Tahoma 8: manter o da tela) · caixa de seleção 255 · nada encostado a menos de 75.
- Antes de mover: `conferir_bordas.py` e `padrao_telas.py mapa`; depois de mover: de novo + print pelo `testar2003.py`.
- Nunca esconder (Visible=False) controle que o código usa com SetFocus/.Text (a lista da Análise parou em 2 itens):
  deixe visível sem borda, fundo transparente e cor do fundo (`BorderStyle 0, BackStyle 0, ForeColor = cor do fundo`).
- Campo da 9.26 que fica embaixo de combo do cliente: TabStop=False (senão o Tab cai num campo invisível).
- Ordem do Tab: `desenho2003.py` `ordem_tab` + `tab_apos` para exceções; botões do topo fora do Tab (TabStop=False).
- Inserir código em procedimento com tratamento de erro: `desenho2003.py` `fim` já entra antes do último `Exit Sub`.

## Entrega: sempre `bash entregar.sh <trabalho.mdb> <entrega.mdb>`

Confere a trava (.ldb) ANTES de copiar (23/11: um `cp` por cima da entrega aberta pelo usuário corrompeu a sessão dele),
copia, compacta, confere compilação (cópia temporária) e integridade (DAO). Access com `/NOSTARTUP` na entrega pode ser o
usuário testando pelo atalho do SOFTSHOP: nunca encerrar; pedir para ele fechar.

## Scripts específicos de cliente ou protótipos (não reaproveitar sem ler)

`mangaio_correcoes.py`, `testar_regras_mangaio.py` (Mangaio); `trator_pacote.py`, `trator_plano_v1.py` (Trator v1);
`mudar_grupos.py`, `mudar_kit_v2.py`, `mudar_ui_v2.py`, `poc_login.py`, `ligar_logado.py` (protótipos do Importador).
