"""Grava objetos (LoadFromText) num front SOFTSHOP pelo Access 2003. Altera o arquivo indicado: use só em cópia.
Uso: python -I importar2003.py <copia.mdb> <tipo:nome:arquivo.txt> [...]   (tipo: 2=tela, 3=relatório, 5=módulo)
Tela gravada pelo Access 2016 deixa o projeto VBA sem compilar no 2003; por isso telas vão pelo 2003."""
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

# Texto exportado pelo Access 2016: o 2003 recusa a linha NoSaveCTIWhenDisabled ("não pode criar o arquivo de saída") e
# trava no bloco UnknownProp. Sem os dois, é o mesmo texto que o 2003 exporta.
SO_2016 = [re.compile(r'(?m)^[ \t]*NoSaveCTIWhenDisabled[^\r\n]*\r?\n'),
           re.compile(r'[ \t]*UnknownProp = \{[^}]*\} Begin\r?\n(?:[^\r\n]*\r?\n)*?[ \t]*End\r?\n')]


def para_2003(texto):
    for r in SO_2016:
        texto = r.sub('', texto)
    return texto


assert para_2003('a\r\n    NoSaveCTIWhenDisabled =1\r\nb\r\n    UnknownProp = {1 ,2 } Begin\r\n    End\r\nc\r\n') == 'a\r\nb\r\nc\r\n'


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
proc = subprocess.Popen([ACCESS, '/NOSTARTUP', front], startupinfo=tela5.inicio())
tela5.vigiar(proc.pid)  # tela 5, sem roubar o foco
try:
    app = None
    for _ in range(120):
        time.sleep(1)
        app = do_rot(front)
        if app is not None:
            break
    time.sleep(5)
    for item in sys.argv[2:]:
        tipo, nome, arq = item.split(':', 2)
        limpo = os.path.join(tempfile.gettempdir(), f'importar2003_{os.getpid()}.txt')
        try:
            with open(arq, encoding='cp1252', newline='') as f:
                texto = para_2003(f.read())
            with open(limpo, 'w', encoding='cp1252', newline='') as f:
                f.write(texto)
            app.LoadFromText(int(tipo), nome, limpo)
            print('gravado', nome, flush=True)
        except Exception as e:
            erros += 1
            print('ERRO', nome, e, flush=True)
        finally:
            try:
                os.remove(limpo)
            except OSError:
                pass
    try:
        app.Quit(1)  # acQuitSaveAll
    except Exception:
        pass
finally:
    tela5.encerrar(proc)
sys.exit(1 if erros else 0)
