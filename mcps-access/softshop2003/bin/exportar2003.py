"""Exporta (SaveAsText) objetos de um front pelo Access 2003, numa cópia temporária.
Uso: python -I exportar2003.py <front.mdb> <pasta_saida> <tipo:nome> [<tipo:nome> ...]   (tipo: 2=tela, 5=módulo)"""
import os
import shutil
import subprocess
import sys
import tempfile
import time

import pythoncom
import win32com.client
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -I não põe a pasta do script no path
import tela5  # noqa: E402

ACCESS = r'C:\Program Files (x86)\Microsoft Office\OFFICE11\MSACCESS.EXE'
front, saida = sys.argv[1], sys.argv[2]
os.makedirs(saida, exist_ok=True)
temp = os.path.join(tempfile.gettempdir(), 'exportar2003_' + str(os.getpid()) + '.mdb')
shutil.copyfile(front, temp)
proc = subprocess.Popen([ACCESS, '/NOSTARTUP', temp], startupinfo=tela5.inicio())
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


try:
    app = None
    for _ in range(120):
        time.sleep(1)
        app = do_rot(temp)
        if app is not None:
            break
    time.sleep(5)
    for item in sys.argv[3:]:
        tipo, nome = item.split(':', 1)
        arq = os.path.join(saida, ('relatório.' if tipo == '3' else '') + nome + '.txt')  # há tela e relatório com o mesmo nome
        for tentativa in range(3):  # Access ainda carregando devolve 2501 ("Você cancelou a operação anterior")
            try:
                app.SaveAsText(int(tipo), nome, arq)
                print('exportado', nome, os.path.getsize(arq))
                break
            except Exception as e:  # objeto que não existe nesta versão não derruba os outros
                if tentativa == 2:
                    print('ERRO', nome, e)
                time.sleep(5)
    try:
        app.Quit(2)
    except Exception:
        pass
finally:
    tela5.encerrar(proc, 120)
    time.sleep(1)
    for a in (temp, temp[:-4] + '.ldb'):
        try:
            os.remove(a)
        except OSError:
            pass
