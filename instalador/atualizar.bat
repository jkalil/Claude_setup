@echo off
chcp 65001 >nul
title Atualizador do curso Claude_setup
setlocal

set "PASTA=%USERPROFILE%\Claude_setup"
set "PATH=%ProgramFiles%\Git\cmd;%ProgramFiles%\nodejs;%USERPROFILE%\.local\bin;%PATH%"

echo.
echo  ================================================
echo    Vou deixar tudo novinho em folha.
echo    FECHE o Claude antes de continuar.
echo  ================================================
echo.
pause

echo  [1/5] Atualizando os programas...
for %%P in (Git.Git OpenJS.NodeJS.LTS Anthropic.Claude) do (
  echo         - %%P
  winget upgrade -e --id %%P --silent --accept-package-agreements --accept-source-agreements >nul 2>nul
)
echo         - Claude Code
call claude update >nul 2>nul

echo  [2/5] Atualizando o material do curso...
if exist "%PASTA%\.git" git -C "%PASTA%" pull --ff-only -q

echo  [3/5] Atualizando os plugins...
call claude plugin marketplace update >nul 2>nul
for %%P in (caveman@caveman ponytail@ponytail ui-ux-pro-max@ui-ux-pro-max-skill frontend-design@claude-plugins-official) do (
  call claude plugin update %%P >nul 2>nul
)
call npx -y get-shit-done-cc@latest --claude --global >nul 2>nul
if exist "%PASTA%\instalador\skills" xcopy "%PASTA%\instalador\skills" "%USERPROFILE%\.claude\skills\" /E /I /Y /Q >nul

rem MCPs rodam com npx: cada vez que o Claude abre, ja pega a versao nova.
echo  [4/5] MCPs se atualizam sozinhos. Nada a fazer.

echo  [5/5] Conferindo...
claude plugin list
claude mcp list

echo.
echo  ================================================
echo    PRONTO! Pode abrir o Claude de novo.
echo  ================================================
pause
