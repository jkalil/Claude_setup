"""Abre uma cópia temporária do front no Access 2003 (tela 5), liga o Rubberduck no VBE e diz se ele carregou.
Uso: python -I rubberduck2003.py <front.mdb> [--manter]   (--manter: deixa aberto na tela 5 para usar as inspeções)"""
import os
import shutil
import subprocess
import sys
import tempfile
import time

import pythoncom
import win32com.client
import win32gui
import win32process
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -I não põe a pasta do script no path
import tela5  # noqa: E402

ACCESS = r'C:\Program Files (x86)\Microsoft Office\OFFICE11\MSACCESS.EXE'
front = sys.argv[1]
MANTER = '--manter' in sys.argv
temp = os.path.join(tempfile.gettempdir(), f'rubberduck2003_{os.getpid()}.mdb')
shutil.copyfile(front, temp)
proc = subprocess.Popen([ACCESS, '/NOSTARTUP', temp], startupinfo=tela5.inicio())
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


def janelas():
    out = []

    def f(h, _):
        if win32process.GetWindowThreadProcessId(h)[1] == proc.pid and win32gui.IsWindowVisible(h):
            out.append(win32gui.GetWindowText(h))
        return True
    win32gui.EnumWindows(f, None)
    return out


try:
    app = None
    for _ in range(120):
        time.sleep(1)
        app = do_rot(temp)
        if app is not None:
            break
    time.sleep(5)
    vbe = app.VBE
    vbe.MainWindow.Visible = True
    nomes = [vbe.Addins(i).ProgId for i in range(1, vbe.Addins.Count + 1)]
    print('add-ins do VBE:', nomes)
    rd = next((vbe.Addins(i) for i in range(1, vbe.Addins.Count + 1) if 'rubberduck' in vbe.Addins(i).ProgId.lower()), None)
    if rd is None:
        print('Rubberduck NÃO aparece no VBE do Access 2003')
    else:
        try:
            rd.Connect = True
            time.sleep(20)
            print('Rubberduck ligado:', rd.Connect)
        except Exception as e:
            print('Rubberduck falhou ao ligar:', e)
        print('janelas:', janelas())
    if MANTER:
        print('aberto na tela 5:', temp)
        sys.exit(0)
    app.Quit(2)
finally:
    if not MANTER:
        time.sleep(3)
        if proc.poll() is None:
            proc.kill()
        for a in (temp, temp[:-4] + '.ldb'):
            try:
                os.remove(a)
            except OSError:
                pass
