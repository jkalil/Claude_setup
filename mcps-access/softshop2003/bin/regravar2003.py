"""Regrava telas/relatórios pelo Access 2003 (SaveAsText + LoadFromText dele) num front SOFTSHOP. Altera o arquivo: só em cópia.
Tela gravada pelo Access 2016 deixa o projeto VBA sem compilar no 2003; regravada pelo próprio 2003, compila.
Uso: python -I regravar2003.py <copia.mdb> <tipo:nome> [...]   (tipo: 2=tela, 3=relatório)"""
import os
import re
import subprocess
import sys
import tempfile
import time

import pythoncom
import win32com.client
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -I não põe a pasta do script no path
import tela5  # noqa: E402

ACCESS = r'C:\Program Files (x86)\Microsoft Office\OFFICE11\MSACCESS.EXE'
front = os.path.abspath(sys.argv[1])
proc = subprocess.Popen([ACCESS, '/NOSTARTUP', front], startupinfo=tela5.inicio())
tela5.vigiar(proc.pid)  # tela 5, sem roubar o foco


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


erros = 0
try:
    app = None
    for _ in range(120):
        time.sleep(1)
        app = do_rot(front)
        if app is not None:
            break
    time.sleep(5)
    for i, item in enumerate(sys.argv[2:]):
        tipo, nome = item.split(':', 1)
        arq = os.path.join(tempfile.gettempdir(), f'regravar2003_{os.getpid()}_{i}.txt')
        try:
            app.SaveAsText(int(tipo), nome, arq)
            # Bloco que só o Access 2016 grava ("UnknownProp = {...} Begin / End"): o 2003 trava ao ler de volta.
            with open(arq, encoding='cp1252', newline='') as f:
                texto = f.read()
            limpo = re.sub(r'[ \t]*UnknownProp = \{[^}]*\} Begin\r?\n(?:[^\r\n]*\r?\n)*?[ \t]*End\r?\n', '', texto)
            if limpo != texto:
                with open(arq, 'w', encoding='cp1252', newline='') as f:
                    f.write(limpo)
            app.LoadFromText(int(tipo), nome, arq)
            print('regravado', nome)
        except Exception as e:
            erros += 1
            print('ERRO', nome, e)
        finally:
            try:
                os.remove(arq)
            except OSError:
                pass
    try:
        app.Quit(1)  # acQuitSaveAll
    except Exception:
        pass
finally:
    tela5.encerrar(proc)
sys.exit(1 if erros else 0)
