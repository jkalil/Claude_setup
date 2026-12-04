# Meu setup do Claude

Skills, plugins, MCPs e configurações da máquina de trabalho, para repetir em outra máquina.
Não faz parte do instalador do aluno.

## Instalar em outra máquina

1. `instalador\instalar.cmd` (Git, Node, Claude Code, GSD, context7, playwright, chrome-devtools).
2. Copie `meu-setup\segredos.env` da máquina antiga, por pendrive ou gerenciador de senhas, **nunca pelo Git**. Sem
   ele, copie `segredos.exemplo.env` para `segredos.env` e preencha. Ajuste os caminhos do `rea` (Ghidra, Java,
   IDA) para a máquina nova, ou deixe `GHIDRA_INSTALL_DIR` vazio para pular o `rea`.
3. Feche o Claude e rode `meu-setup\instalar-meu-setup.cmd`.
4. `mcps-access\instalar-mcps-access.cmd` para os MCPs do Access.

Rodar de novo atualiza tudo.

## O que vai

| Item | Onde |
|---|---|
| `CLAUDE.md`, `RTK.md`, comandos `brainstorm`, `write-plan`, `execute-plan` | `claude/` → `%USERPROFILE%\.claude` (o `CLAUDE.md` antigo vira `CLAUDE.md.bak`) |
| 41 skills próprias e de terceiros sem repositório | `skills/` → `%USERPROFILE%\.claude\skills` |
| `composio`, `ui-ux-pro-max` | clonadas do GitHub pelo instalador |
| Plugins: frontend-design, playground, postman, caveman, ponytail, fast-anything, cli-anything | instalados pelo instalador |
| MCPs: zai-mcp-server, web-search-prime, web-reader, zread, hostinger-* (7), rea | registrados com os valores do `segredos.env` |
| `settings.json`: modo auto, workflows, avisos desligados, auto-compact 1M | `settings.base.json`, mesclado pelo `aplicar-settings.ps1` |

## O que fica de fora (fazer à mão, se precisar)

- **EDIT-IA-PRO** (`editor-video`): licença proíbe redistribuir. Copie `%USERPROFILE%\EDIT-IA-PRO` e rode o
  `instalar.py` dele.
- **TermCanvas**: o plugin, as skills ligadas a ele (`challenge`, `code-review`, `hydra`, `investigate`, `qa`,
  `security-audit`, `using-termcanvas`) e os hooks dele moram em `G:\APP\orquestrador`.
- **OmniRoute**: o bloco `env` do `settings.json` aponta o Claude para o proxy local `localhost:20128`. Sem o
  OmniRoute instalado, o Claude não responde, por isso não vai.
- **Hooks** do Emdash e do `127.0.0.1:9876`: dependem desses programas. Os hooks do GSD o próprio GSD instala.
- **RTK**: copie `%USERPROFILE%\.local\bin\rtk.exe`.
- **Memória** dos projetos (`%USERPROFILE%\.claude\projects\*\memory`).

## Atualizar o repositório com mudanças desta máquina

```
xcopy "%USERPROFILE%\.claude\CLAUDE.md" "meu-setup\claude\" /Y
xcopy "%USERPROFILE%\.claude\RTK.md" "meu-setup\claude\" /Y
robocopy "%USERPROFILE%\.claude\skills\<skill>" "meu-setup\skills\<skill>" /E /XD .venv node_modules .git __pycache__
```

Antes de cada commit, confira que nenhum token entrou: `git diff --cached | findstr /i "Bearer sk- token"`.
