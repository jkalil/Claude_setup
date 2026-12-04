# Mapa do front SOFTSHOP já exportado (não reabrir o Access à toa)

**Regra:** antes de abrir um front pelo MCP, procure no texto já exportado. Abrir pelo MCP gasta token e pode travar.
Só reexporte quando o usuário avisar que a tela, o módulo ou o front mudou.

## Onde está o texto

O cache do Importador fica em `%LOCALAPPDATA%\ImportadorSoftshop\fronts\<hash>_64\`.
- `front.txt`: 1ª linha é o caminho do `.mdb`.
- `indice.txt`: TSV com tipo, nome, arquivo e hash.
- `obj\`: um arquivo por objeto: `tela.<nome>.*.txt` (com o VBA da tela), `módulo.<nome>.*.txt`, `consulta.*.sql`, `relatório.*`,
  `tabelavinculada.*`, `tabelalocal.*`, `dados.*` (tabelas locais) e `propriedade.*`.
- Busque com `grep -n` no `obj\`. Leia só o trecho com `sed -n a,bp`. O VBA vem em cp1252: use `iconv -f cp1252 -t utf-8`.

| Hash | Front | Situação |
|---|---|---|
| `a2112f8989de2db8_64` | Caaporaauto `SOFTSHOP_31_20261112-1842.mdb` (5.630 obj) | **Completo, com VBA.** É a referência. |
| `b03e834cb3bc8113_64` | farmaarena `SOFTSHOP_20261112.mdb` (5.489) | Completo |
| `35c3bdd323bd8796_64` | diego `SOFTSHOP_20-11-2026.mdb` | **Sem telas, módulos nem VBA** (o Access travou). Só consultas, vínculos e tabelas locais. |
| `0fb48cb3eeb21870_64` / `47fed7913af426be_64` | trator `Destino.mdb` / `TratorOrigem.mdb` | Completo |

Exportar ou atualizar um front leva ~4 min. Rode em segundo plano e saia de `G:\APP\_softcom-fronts`:
`./_bin/TesteFronts.exe fronts "<front.mdb>" "G:\APP\_softcom-fronts\farmaarena\SOFTSHOP_20261112.mdb"`.
O B já está em cache. O efeito colateral é um pacote de comparação em `Documentos\Importador SOFTSHOP\Fronts\`.
Arquivo inalterado (mesmo hash) não reexporta.

## Fonte VCS (formato do msaccess-vcs, editável e reimportável)

- `G:\APP\_softcom-fronts\_vcs-teste\farma.mdb.src\` é a farmaarena completa: `forms\*.form` + `*.cls`, `modules`, `reports` e `queries`.
  Use-a para editar e reimportar com `msaccess-vcs merge` (ver front-access.md).
  ⚠ O `.env` dela tem `PWD=`.

## Objetos já mapeados

### Revincular tabelas: tela `Seguranca` → `Util_VincularTabelas` (módulo `Seguranca`)

- Definição em `módulo.Seguranca.6c7e09.txt`, linha ~749 (Caaporã).
  Os chamadores estão em `tela.Seguranca.ae1322.txt`, linhas ~7225, 7239, 8145 e 8193:
  `Util_VincularTabelas(Nz(Me.Caminho,""), Nz(Me.SenhaBase,"") [, NomeTabela])`.
- O que faz:
  1. `getConfigDB` monta a conexão.
  2. Pega a lista de tabelas do SQL Server (`OpenSchema adSchemaTables`) ou da base Access.
  3. Para cada `TableDef` com `Connect` que existe no banco: `DoCmd.DeleteObject acTable` →
     `CreateTableDef` → `.Connect = .VinculoConnection` → `Attributes = dbAttachSavePWD` → `Append`.
  4. Com `NomeTabela`, faz só aquela, via `DoCmd.TransferDatabase acLink`.
- **Qualquer erro aborta tudo** (`On Error GoTo ex` → `MsgBox "Erro no método Util_VincularTabelas: ..."`).
  Uma tabela travada impede de revincular todas as que vêm depois dela.

## Diagnósticos já resolvidos

### "Erro no método Util_VincularTabelas: You do not have the necessary permissions to use the 'X' object" (Jet 3033)

- **Causa (diego, 22/11/2026):** vínculos corrompidos **dentro do .mdb**.
  Têm `Attributes` com `dbSystemObject` (`0x80000000`, valor `-1610612736` em vez de `537001984`), e o Admin não tem
  permissão nem de ler a definição deles. Não é pasta, Windows nem SQL Server: o erro se reproduz numa cópia gravável.
- **Conferir:** `powershell -File scripts/vinculos-travados.ps1 "<cópia do front>"`. É só leitura.
  Front bom dá 0 travados. No diego deu 8: `Agenda` … `Assistencia_Itens`, exatamente os da tela de vínculos.
- **O que NÃO resolve:** Compactar e Reparar (`CompactDatabase`), `TableDefs.Delete` e mudar `Attributes` via DAO.
  Todos dão "sem permissão".
- **Resolve:** trocar o front por um limpo da mesma versão (atualização oficial Softcom) e revincular.
  Para comparar versão, use `dados.Modulos_Versoes` no cache.
- Lembretes: o SQL Server do cliente (todas as tabelas com PK e `sa` lendo) estava ok.
  O DSN da máquina tem que apontar para o servidor certo.

## Armadilhas do MCP com fronts

- O `msaccess` travou 30 min no front do diego (`access_vbe_search_all` e `access_vbe_module_info`), com o Access "Não respondendo".
  Para soltar, use `access_close`. **Não** use `taskkill`: o classificador bloqueia.
- O DAO 64 (`DAO.DBEngine.120` via PowerShell) lê vínculos, atributos e propriedades sem abrir o Access e sem AutoExec. Use-o para diagnóstico.
  Ele **não** lê `MSysObjects`: "sem permissão" é normal em qualquer front.
