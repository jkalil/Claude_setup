"""Compacta um front pelo Access 2003 (/compact), com a janela na tela 5. Altera o arquivo: só em cópia.
Uso: python -I compactar2003.py <copia.mdb>"""
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -I não põe a pasta do script no path
import tela5  # noqa: E402

ACCESS = r'C:\Program Files (x86)\Microsoft Office\OFFICE11\MSACCESS.EXE'
tela5.exigir_livre(sys.argv[1])
proc = subprocess.Popen([ACCESS, os.path.abspath(sys.argv[1]), '/compact'], startupinfo=tela5.inicio())
tela5.vigiar(proc.pid)
proc.wait(timeout=1200)
print('compactado, saída', proc.returncode)
