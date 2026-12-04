# MCPs do Access

Os 5 MCPs para mexer em bancos Microsoft Access (`.mdb`/`.accdb`) e nos fronts do SOFTSHOP pelo Claude.
Não fazem parte do instalador do aluno: são para a máquina de trabalho.

## Instalar em outra máquina

1. Rode antes `instalador\instalar.cmd` (Git, Node e Claude Code).
2. Feche o Claude e rode `mcps-access\instalar-mcps-access.cmd`. Ele instala Python 3.12, Git e .NET 8 SDK pelo
   winget, monta tudo em `%USERPROFILE%\mcp-servers` e registra os MCPs no Claude (escopo user).
3. Só na 1ª vez: abra `%USERPROFILE%\mcp-servers\msaccess-vcs\addin\v5.1.0\Version Control.accda` e clique em
   **Install Add-In**.

Rodar de novo reinstala e registra outra vez (serve para atualizar depois de um `git pull`).

## O que vai em cada um

| MCP | Origem | Observação |
|---|---|---|
| `access-mcp` | código próprio em `access-mcp/` | sem banco padrão: passe sempre `db_path` de uma cópia |
| `softshop2003` | código próprio em `softshop2003/` + scripts em `softshop2003/bin` (cópia de `G:\APP\_softcom-fronts\_bin`) | exige Access 2003 em `C:\Program Files (x86)\Microsoft Office\OFFICE11` |
| `msaccess` | github.com/jcolozzi/MCP-Access, commit `4395bdc` | |
| `msaccess-vcs` | github.com/joyfullservice/msaccess-vcs-mcp, commit `3cd5a3e` + add-in v5.1.0 (`msaccess-vcs/vcs.zip`) | `ACCESS_VCS_PROJECT_DIR=G:\APP\_softcom-fronts` (troque `FRONTS` no `.cmd`) |
| `ms-access-360` | github.com/brickly26/MS-Access-mcp, commit `2c62422`, compilado com `dotnet publish` | |

Os commits ficam fixos para a outra máquina ter a mesma versão desta. Para subir de versão, troque o commit no `.cmd`.

## Atualizar o repositório com mudanças desta máquina

`access-mcp`, `softshop2003` e o `_bin` são editados fora daqui. Depois de mexer neles, copie de novo:

```
xcopy "%USERPROFILE%\mcp-servers\access-mcp\*.py" "mcps-access\access-mcp\" /Y
xcopy "%USERPROFILE%\mcp-servers\softshop2003\server.py" "mcps-access\softshop2003\" /Y
robocopy "G:\APP\_softcom-fronts\_bin" "mcps-access\softshop2003\bin" /E /XD __pycache__
```

Os padrões `G:\APP\Softcom Reuso\_padrao\*.json`, usados como valor padrão por `padrao_mapa` e `vba_lint`, não
vão no repositório: na outra máquina, passe o caminho do JSON na chamada.
