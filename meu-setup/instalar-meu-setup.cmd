@echo off
chcp 65001 >nul
title Meu setup do Claude
setlocal

rem Pode rodar de novo: atualiza skills, plugins e MCPs.
set "AQUI=%~dp0"
set "C=%USERPROFILE%\.claude"
set "PATH=%ProgramFiles%\Git\cmd;%ProgramFiles%\nodejs;%USERPROFILE%\.local\bin;%PATH%"

echo.
echo  ================================================
echo    Copiando o meu setup do Claude para esta maquina.
echo    Antes: instalador\instalar.cmd. Feche o Claude.
echo  ================================================
echo.
where claude >nul 2>nul || (echo  [X] Falta o Claude Code: rode antes instalador\instalar.cmd & pause & exit /b 1)
if not exist "%AQUI%segredos.env" (
  echo  [X] Falta meu-setup\segredos.env. Copie da maquina antiga ou
  echo      preencha uma copia de segredos.exemplo.env com esse nome.
  pause & exit /b 1
)
pause

echo  [1/5] CLAUDE.md, RTK.md e comandos...
if exist "%C%\CLAUDE.md" copy /Y "%C%\CLAUDE.md" "%C%\CLAUDE.md.bak" >nul
xcopy "%AQUI%claude" "%C%\" /E /I /Y /Q >nul

echo  [2/5] Skills...
xcopy "%AQUI%skills" "%C%\skills\" /E /I /Y /Q >nul
call :clonar composio https://github.com/ComposioHQ/awesome-claude-skills.git
call :clonar ui-ux-pro-max https://github.com/nextlevelbuilder/ui-ux-pro-max-skill.git

echo  [3/5] Plugins...
for %%M in (anthropics/claude-plugins-official JuliusBrussee/caveman DietrichGebert/ponytail EL4CTEO/fast-anything HKUDS/CLI-Anything) do call claude plugin marketplace add %%M >nul 2>nul
for %%P in (frontend-design@claude-plugins-official playground@claude-plugins-official postman@claude-plugins-official caveman@caveman ponytail@ponytail fast-anything@fast-anything cli-anything@cli-anything) do call claude plugin install %%P >nul 2>nul

echo  [4/5] MCPs...
for /f "usebackq eol=# tokens=1,* delims==" %%A in ("%AQUI%segredos.env") do set "%%A=%%B"
if defined ZAI_API_KEY (
  call :tirar zai-mcp-server web-search-prime web-reader zread
  call claude mcp add -s user zai-mcp-server -e Z_AI_MODE=ZAI -e "Z_AI_API_KEY=%ZAI_API_KEY%" -- cmd /c npx -y @z_ai/mcp-server >nul
  call claude mcp add -s user -t http web-search-prime https://api.z.ai/api/mcp/web_search_prime/mcp -H "Authorization: Bearer %ZAI_API_KEY%" >nul
  call claude mcp add -s user -t http web-reader https://api.z.ai/api/mcp/web_reader/mcp -H "Authorization: Bearer %ZAI_API_KEY%" >nul
  call claude mcp add -s user -t http zread https://api.z.ai/api/mcp/zread/mcp -H "Authorization: Bearer %ZAI_API_KEY%" >nul
)
if defined HOSTINGER_API_TOKEN for %%M in (hosting domains dns billing reach vps ecommerce) do (
  call :tirar hostinger-%%M
  call claude mcp add -s user hostinger-%%M -e "HOSTINGER_API_TOKEN=%HOSTINGER_API_TOKEN%" -- cmd /c npx --package=hostinger-api-mcp@latest hostinger-%%M-mcp >nul
)
if defined GHIDRA_INSTALL_DIR (
  call :tirar rea
  call claude mcp add -s user rea -e "GHIDRA_INSTALL_DIR=%GHIDRA_INSTALL_DIR%" -e "JAVA_HOME=%JAVA_HOME%" -e "REA_IDA_MCP_CONFIG=%REA_IDA_MCP_CONFIG%" -- cmd.exe /d /c npx -y rea-agents@6.7.0 mcp >nul
)
echo         MCPs do Access: rode mcps-access\instalar-mcps-access.cmd

echo  [5/5] Configuracoes (settings.json)...
powershell -NoProfile -ExecutionPolicy Bypass -File "%AQUI%aplicar-settings.ps1"

claude plugin list
claude mcp list
echo.
echo  ================================================
echo    PRONTO. Veja no README o que ficou de fora.
echo  ================================================
pause
exit /b 0

:clonar
if exist "%C%\skills\%1\.git" (git -C "%C%\skills\%1" pull --ff-only -q) else (git clone -q %2 "%C%\skills\%1")
exit /b

:tirar
for %%N in (%*) do call claude mcp remove -s user %%N >nul 2>nul
exit /b
