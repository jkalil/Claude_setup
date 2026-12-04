"""Copia uma tela/relatório dentro do mesmo front pelo Access 2003 (DoCmd.CopyObject). Altera o arquivo: só em cópia.
Uso: python -I copiar_tela2003.py <copia.mdb> <origem> <novo_nome> [3]   (3 = relatório; padrão 2 = tela)"""
import os
import subprocess
import sys
import time

import pythoncom
import win32com.client
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -I não põe a pasta do script no path
import tela5  # noqa: E402

ACCESS = r'C:\Program Files (x86)\Microsoft Office\OFFICE11\MSACCESS.EXE'
front, origem, novo = os.path.abspath(sys.argv[1]), sys.argv[2], sys.argv[3]
tipo = int(sys.argv[4]) if len(sys.argv) > 4 else 2
tela5.exigir_livre(front)
proc = subprocess.Popen([ACCESS, '/NOSTARTUP', front], startupinfo=tela5.inicio())
tela5.vigiar(proc.pid)


def do_rot(caminho):
    rot = pythoncom.GetRunningObjectTable()
    ctx = pythoncom.CreateBindCtx(0)
    for mk in rot:
        try:
            if os.path.normcase(mk.GetDisplayName(ctx, None)) == os.path.normcase(caminho):
                return win32com.client.Dispatch(rot.GetObject(mk).QueryInterface(pythoncom.IID_IDispatch))
        except Exception:
            pass
    return None


try:
    app = None
    for _ in range(120):
        time.sleep(1)
        app = do_rot(front)
        if app is not None:
            break
    time.sleep(5)
    app.DoCmd.SetWarnings(False)
    try:
        app.DoCmd.DeleteObject(tipo, novo)
    except Exception:
        pass
    app.DoCmd.CopyObject('', novo, tipo, origem)
    print('copiado', origem, '->', novo)
    app.Quit(1)
finally:
    tela5.encerrar(proc)
