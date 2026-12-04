@echo off
chcp 65001 >nul
title Instalador do curso Claude_setup
setlocal

set "REPO=https://github.com/jkalil/Claude_setup.git"
set "PASTA=%USERPROFILE%\Claude_setup"
set "FALHOU="

echo.
echo  ================================================
echo    Oi! Eu vou deixar seu computador prontinho.
echo    Pode ir pegar uma agua. Eu aviso quando acabar.
echo  ================================================
echo.

where winget >nul 2>nul || goto :sem_winget

echo  [1/6] Instalando os programas...
call :instalar Git.Git "Git - a caixinha que guarda seu trabalho"
call :instalar OpenJS.NodeJS.LTS "Node.js - o motor que roda programas"
call :instalar Anthropic.Claude "Claude - o seu ajudante"
echo         - Claude Code - o Claude que mexe nos seus arquivos
powershell -NoProfile -ExecutionPolicy Bypass -Command "irm https://claude.ai/install.ps1 | iex" >nul 2>nul
if defined FALHOU goto :erro

rem Programas recem-instalados ainda nao estao no PATH desta janela.
set "PATH=%ProgramFiles%\Git\cmd;%ProgramFiles%\nodejs;%USERPROFILE%\.local\bin;%PATH%"
where git >nul 2>nul || (set "FALHOU=Git" & goto :erro)
where npx >nul 2>nul || (set "FALHOU=Node.js" & goto :erro)
where claude >nul 2>nul || (set "FALHOU=Claude Code" & goto :erro)

echo.
echo  [2/6] Baixando o material do curso...
if exist "%PASTA%\.git" (
  git -C "%PASTA%" pull --ff-only -q
) else (
  git clone -q "%REPO%" "%PASTA%"
)
if errorlevel 1 (set "FALHOU=material do curso" & goto :erro)

echo  [3/6] Ensinando truques novos ao Claude - plugins...
call :plugin JuliusBrussee/caveman caveman@caveman
call :plugin DietrichGebert/ponytail ponytail@ponytail
call :plugin nextlevelbuilder/ui-ux-pro-max-skill ui-ux-pro-max@ui-ux-pro-max-skill
call :plugin anthropics/claude-plugins-official frontend-design@claude-plugins-official
call npx -y get-shit-done-cc@latest --claude --global >nul 2>nul
xcopy "%PASTA%\instalador\skills" "%USERPROFILE%\.claude\skills\" /E /I /Y /Q >nul

echo  [4/6] Dando maos extras ao Claude - MCP...
call :mcp context7 @upstash/context7-mcp@latest
call :mcp playwright @playwright/mcp@latest
call :mcp chrome-devtools chrome-devtools-mcp@latest

echo  [5/6] Colocando o botao "Novo projeto" na sua area de trabalho...
for /f "usebackq delims=" %%D in (`powershell -NoProfile -Command "[Environment]::GetFolderPath('Desktop')"`) do set "DESKTOP=%%D"
> "%DESKTOP%\Novo projeto.cmd" echo @call "%PASTA%\instalador\novo-projeto.bat" %%*

echo  [6/6] Conferindo...
claude plugin list
claude mcp list

echo.
echo  ================================================
echo    PRONTO! Agora o Claude vai abrir.
echo    Entre com a sua conta e volte para a aula.
echo  ================================================
echo.
if exist "%LOCALAPPDATA%\AnthropicClaude\claude.exe" (
  start "" "%LOCALAPPDATA%\AnthropicClaude\claude.exe"
) else (
  start "" "shell:AppsFolder\Claude_pzs8sxrjxfjjc!Claude"
)
pause
exit /b 0

:instalar
echo         - %~2
winget install -e --id %1 --silent --accept-package-agreements --accept-source-agreements >nul 2>nul
winget list -e --id %1 --accept-source-agreements >nul 2>nul || set "FALHOU=%~2"
exit /b

:plugin
rem Ja instalado da erro: tudo bem, a conferencia no passo 6 mostra o resultado.
call claude plugin marketplace add %1 >nul 2>nul
call claude plugin install %2 >nul 2>nul
exit /b

:mcp
call claude mcp add -s user %1 -- cmd /c npx -y %2 >nul 2>nul
exit /b

:sem_winget
echo  [X] Falta o "Instalador de Aplicativo" da Microsoft.
echo      A loja vai abrir. Clique em Instalar ou Atualizar
echo      e depois rode este arquivo de novo.
start "" "ms-windows-store://pdp/?productid=9NBLGGH4NNS1"
pause
exit /b 1

:erro
echo.
echo  [X] Algo deu errado: %FALHOU%
echo      Tire um print desta tela e mande no grupo do curso.
pause
exit /b 1
