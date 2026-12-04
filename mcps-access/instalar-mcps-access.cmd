@echo off
chcp 65001 >nul
title MCPs do Access
setlocal

rem Pode rodar de novo: reinstala e registra tudo outra vez (serve de atualizador).
set "AQUI=%~dp0"
set "D=%USERPROFILE%\mcp-servers"
set "FRONTS=G:\APP\_softcom-fronts"
set "FALHOU="

echo.
echo  ================================================
echo    Instalando os 5 MCPs do Access em %D%
echo    Feche o Claude antes de continuar.
echo  ================================================
echo.
pause

where winget >nul 2>nul || (set "FALHOU=winget (Instalador de Aplicativo da Microsoft)" & goto :erro)

echo  [1/7] Programas: Python 3.12, Git e .NET 8 SDK...
call :instalar Python.Python.3.12 "Python 3.12"
call :instalar Git.Git "Git"
call :instalar Microsoft.DotNet.SDK.8 ".NET 8 SDK"
if defined FALHOU goto :erro
set "PATH=%LOCALAPPDATA%\Programs\Python\Python312;%ProgramFiles%\Git\cmd;%ProgramFiles%\dotnet;%USERPROFILE%\.local\bin;%PATH%"
set "PY=%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
if not exist "%PY%" set "PY=python"
"%PY%" --version >nul 2>nul || (set "FALHOU=Python" & goto :erro)
where git >nul 2>nul || (set "FALHOU=Git" & goto :erro)
where dotnet >nul 2>nul || (set "FALHOU=.NET SDK" & goto :erro)
where claude >nul 2>nul || (set "FALHOU=Claude Code - rode antes o instalador\instalar.cmd" & goto :erro)

echo  [2/7] access-mcp...
xcopy "%AQUI%access-mcp" "%D%\access-mcp\" /E /I /Y /Q >nul
call :venv access-mcp -r "%D%\access-mcp\requirements.txt" || goto :erro

echo  [3/7] softshop2003 e scripts do _bin...
xcopy "%AQUI%softshop2003" "%D%\softshop2003\" /E /I /Y /Q >nul
call :venv softshop2003 -r "%D%\softshop2003\requirements.txt" || goto :erro

echo  [4/7] msaccess...
call :venv msaccess "git+https://github.com/jcolozzi/MCP-Access@4395bdc14de57ff3284f435c345695057554ada9" || goto :erro

echo  [5/7] msaccess-vcs e o add-in Version Control...
call :venv msaccess-vcs "git+https://github.com/joyfullservice/msaccess-vcs-mcp@3cd5a3ed1e7ede9e234c92082d23917a1ceed8e0" || goto :erro
powershell -NoProfile -Command "Expand-Archive -Force '%AQUI%msaccess-vcs\vcs.zip' '%D%\msaccess-vcs\addin\v5.1.0'"

echo  [6/7] ms-access-360 - compila com o .NET, demora uns minutos...
if not exist "%D%\ms-access-360\.git" git clone -q https://github.com/brickly26/MS-Access-mcp "%D%\ms-access-360"
git -C "%D%\ms-access-360" fetch -q
git -C "%D%\ms-access-360" checkout -q 2c62422ddace062911255949e7b167778ac24048
dotnet publish "%D%\ms-access-360\MS.Access.MCP.Official\MS.Access.MCP.Official.csproj" -c Release -r win-x64 --self-contained true -o "%D%\ms-access-360\mcp-server-official-x64" >nul
if errorlevel 1 (set "FALHOU=compilar o ms-access-360" & goto :erro)

echo  [7/7] Registrando no Claude...
for %%M in (access-mcp softshop2003 msaccess msaccess-vcs ms-access-360) do call claude mcp remove -s user %%M >nul 2>nul
call claude mcp add -s user access-mcp -- "%D%\access-mcp\.venv\Scripts\python.exe" "%D%\access-mcp\server.py"
rem -e vem depois do nome: antes dele o -e engole o nome.
call claude mcp add -s user softshop2003 -e "SOFTSHOP_BIN=%D%\softshop2003\bin" -e "SOFTSHOP_PY=%D%\softshop2003\.venv\Scripts\python.exe" -- "%D%\softshop2003\.venv\Scripts\python.exe" "%D%\softshop2003\server.py"
call claude mcp add -s user msaccess -- "%D%\msaccess\.venv\Scripts\mcp-msaccess-database.exe"
call claude mcp add -s user msaccess-vcs -e "ACCESS_VCS_PROJECT_DIR=%FRONTS%" -- "%D%\msaccess-vcs\.venv\Scripts\msaccess-vcs-mcp.exe"
call claude mcp add -s user ms-access-360 -- "%D%\ms-access-360\mcp-server-official-x64\MS.Access.MCP.Official.exe"
claude mcp list

echo.
echo  ================================================
echo    PRONTO. Falta 1 passo manual (so na 1a vez):
echo    abra "%D%\msaccess-vcs\addin\v5.1.0\Version Control.accda"
echo    e clique em Install Add-In.
echo  ================================================
pause
exit /b 0

:instalar
echo         - %~2
winget list -e --id %1 --accept-source-agreements >nul 2>nul && exit /b
winget install -e --id %1 --silent --accept-package-agreements --accept-source-agreements >nul 2>nul
winget list -e --id %1 --accept-source-agreements >nul 2>nul || set "FALHOU=%~2"
exit /b

:venv
if not exist "%D%\%1\.venv\Scripts\python.exe" "%PY%" -m venv "%D%\%1\.venv"
"%D%\%1\.venv\Scripts\python.exe" -m pip install -q --disable-pip-version-check --upgrade %2 %3
if errorlevel 1 (set "FALHOU=pip install do %1" & exit /b 1)
exit /b 0

:erro
echo.
echo  [X] Algo deu errado: %FALHOU%
pause
exit /b 1
