"""Cria uma tela nova pelo Access 2003 (CreateForm em modo estrutura; texto escrito à mão não entra no 2003) com
propriedades e código. Altera o arquivo: só em cópia. Recria se já existir.
Uso: python -I nova_tela2003.py <copia.mdb> <spec.json>
spec.json: {"nome": "Trator_Centralizador", "props": {"TimerInterval": 250, "OnTimer": "[Event Procedure]"},
            "codigo": "Private Sub Form_Timer()\\n    ...\\nEnd Sub"}"""
import json
import os
import subprocess
import sys
import time

import pythoncom
import win32com.client
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -I não põe a pasta do script no path
import tela5  # noqa: E402

ACCESS = r'C:\Program Files (x86)\Microsoft Office\OFFICE11\MSACCESS.EXE'
front = os.path.abspath(sys.argv[1])
spec = json.load(open(sys.argv[2], encoding='utf-8'))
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
        app.DoCmd.DeleteObject(2, spec['nome'])
    except Exception:
        pass
    frm = app.CreateForm()
    provisorio = frm.Name
    for k, v in spec.get('props', {}).items():
        setattr(frm, k, v)
    if spec.get('codigo'):
        frm.HasModule = True
        frm.Module.InsertLines(frm.Module.CountOfLines + 1, spec['codigo'].replace('\n', '\r\n'))
    app.DoCmd.Close(2, provisorio, 1)  # acForm, acSaveYes
    app.DoCmd.Rename(spec['nome'], 2, provisorio)
    print('tela criada:', spec['nome'])
    app.Quit(1)
finally:
    tela5.encerrar(proc)
