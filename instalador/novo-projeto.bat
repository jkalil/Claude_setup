@echo off
chcp 65001 >nul
title Novo projeto
setlocal

set "KIT=%~dp0..\kit-projeto"
set "PATH=%ProgramFiles%\Git\cmd;%PATH%"
set "NOME=%~1"

echo.
echo  ================================================
echo    Vamos criar um projeto novo, ja arrumadinho!
echo  ================================================
echo.
if not defined NOME set /p "NOME= Qual o nome do projeto? Exemplo, lista-de-compras: "
if not defined NOME exit /b 1
set "NOME=%NOME: =-%"
set "DESTINO=%USERPROFILE%\Projetos\%NOME%"
if not exist "%KIT%\CLAUDE.md" (
  echo  [X] Nao achei o kit em %KIT%
  pause
  exit /b 1
)

echo  [1/3] Montando as pastas...
rem /XC /XN /XO: nunca sobrescreve arquivo que ja existe no projeto.
robocopy "%KIT%" "%DESTINO%" /E /XC /XN /XO /NFL /NDL /NJH /NJS /NP >nul
if errorlevel 8 goto :erro
for %%D in (src tests tmp) do if not exist "%DESTINO%\%%D" mkdir "%DESTINO%\%%D"
powershell -NoProfile -Command "$h=(Get-Date).ToString('dd/MM/yyyy'); foreach($f in 'CLAUDE.md','README.md','docs\PROGRESSO.md'){ $p=Join-Path $env:DESTINO $f; if(Test-Path $p){ $t=[IO.File]::ReadAllText($p); [IO.File]::WriteAllText($p, $t.Replace('{{NOME}}',$env:NOME).Replace('{{DATA}}',$h)) } }"

echo  [2/3] Ligando o Git...
git config --global user.name >nul 2>nul || call :pergunta user.name "Seu nome, para o historico do Git"
git config --global user.email >nul 2>nul || call :pergunta user.email "Seu e-mail"
if exist "%DESTINO%\.git" (
  echo         Este projeto ja tinha Git. Copiei so o que faltava, sem commit.
) else (
  git -C "%DESTINO%" init -q -b main
  git -C "%DESTINO%" add -A 2>nul
  git -C "%DESTINO%" commit -q -m "Começa o projeto com o kit de boas práticas" || echo  [X] O commit falhou. Peça ajuda ao Claude: "faça o primeiro commit".
)

echo  [3/3] Pronto!
echo.
echo  Abra o Claude, aba Code, e escolha esta pasta:
echo  %DESTINO%
echo.
start "" explorer "%DESTINO%"
pause
exit /b 0

:pergunta
set "VALOR="
set /p "VALOR=         %~2: "
if defined VALOR git config --global %1 "%VALOR%"
exit /b

:erro
for %%D in (src tests tmp) do if not exist "%DESTINO%\%%D" mkdir "%DESTINO%\%%D"
powershell -NoProfile -Command "$h=(Get-Date).ToString('dd/MM/yyyy'); foreach($f in 'CLAUDE.md','README.md','docs\PROGRESSO.md'){ $p=Join-Path $env:DESTINO $f; if(Test-Path $p){ $t=[IO.File]::ReadAllText($p); [IO.File]::WriteAllText($p, $t.Replace('{{NOME}}',$env:NOME).Replace('{{DATA}}',$h)) } }"

echo  [2/3] Ligando o Git...
git config --global user.name >nul 2>nul || call :pergunta user.name "Seu nome, para o historico do Git"
git config --global user.email >nul 2>nul || call :pergunta user.email "Seu e-mail"
if exist "%DESTINO%\.git" (
  echo         Este projeto ja tinha Git. Copiei so o que faltava, sem commit.
) else (
  git -C "%DESTINO%" init -q -b main
  git -C "%DESTINO%" add -A 2>nul
  git -C "%DESTINO%" commit -q -m "Começa o projeto com o kit de boas práticas" || echo  [X] O commit falhou. Peça ajuda ao Claude: "faça o primeiro commit".
)

echo  [3/3] Pronto!
echo.
echo  Abra o Claude, aba Code, e escolha esta pasta:
echo  %DESTINO%
echo.
start "" explorer "%DESTINO%"
pause
exit /b 0

:identidade
echo         O Git quer saber quem voce e. Isso aparece no historico.
set "GNOME=" & set "GEMAIL="
set /p "GNOME=         Seu nome: "
set /p "GEMAIL=         Seu e-mail: "
if not defined GNOME goto :identidade
if not defined GEMAIL goto :identidade
git config --global user.name "%GNOME%"
git config --global user.email "%GEMAIL%"
exit /b

:erro
echo  [X] Nao consegui copiar o kit para %DESTINO%
pause
exit /b 1
