"""clientes.json -> .bat que cria um atalho .url por cidade na Área de Trabalho (e roda o .bat).

Uso: python atalhos.py lotes\\2026-12-01\\clientes.json   (campo "cidade" ou "cidade_portal", e "url")
"""
import json
import os
import subprocess
import sys

lote = sys.argv[1]
clientes = [c for c in json.load(open(lote, encoding="utf-8")) if c.get("url")]
linhas = [
    "@echo off",
    "rem Cria na Area de Trabalho um atalho (.url) por cidade para o SoftcomShop de cada cliente.",
    "chcp 65001 >nul",
    'for /f "usebackq delims=" %%D in (`powershell -NoProfile -Command "[Environment]::GetFolderPath(\'Desktop\')"`) do set "DESK=%%D"',
]
for c in clientes:
    nome = (c.get("cidade") or c.get("cidade_portal") or c["cnpj"]).replace('"', "")
    linhas.append(f'call :atalho "{nome}" {c["url"]}/')
linhas += ["echo Pronto: atalhos em \"%DESK%\"", "exit /b", "", ":atalho",
           '> "%DESK%\\%~1.url" (', "  echo [InternetShortcut]", "  echo URL=%~2", ")", "echo criado: %~1", "exit /b", ""]
bat = os.path.join(os.path.dirname(os.path.abspath(lote)), "atalhos.bat")
with open(bat, "w", encoding="utf-8", newline="\r\n") as f:  # CRLF: labels do cmd falham com LF
    f.write("\n".join(linhas))
print(bat)
subprocess.run(["cmd", "/c", bat], check=False)
