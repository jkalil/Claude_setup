"""Religa um front SOFTSHOP a outro banco pelo Access 2003 (32 bits: o DSN ODBC do SOFTSHOP é de 32 bits; pelo Access de
64 bits o RefreshLink falha). Troca DATABASE= nas tabelas vinculadas e nas consultas de passagem e Seguranca.SqlBase.
Altera o arquivo: use numa cópia. Uso: python -I religar2003.py <front.mdb> <banco>"""
import os
import re
import subprocess
import sys
import time

import pythoncom
import win32com.client
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -I não põe a pasta do script no path
import tela5  # noqa: E402

ACCESS = r'C:\Program Files (x86)\Microsoft Office\OFFICE11\MSACCESS.EXE'
front, banco = os.path.abspath(sys.argv[1]), sys.argv[2]
re_db = re.compile(r'DATABASE=[^;]*', re.I)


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


proc = subprocess.Popen([ACCESS, '/NOSTARTUP', front], startupinfo=tela5.inicio())
tela5.vigiar(proc.pid)  # tela 5, sem roubar o foco
erros = []
try:
    app = None
    for _ in range(120):
        time.sleep(1)
        app = do_rot(front)
        if app is not None:
            break
    time.sleep(5)
    db = app.CurrentDb()
    tabelas = consultas = 0
    for i in range(db.TableDefs.Count):
        td = db.TableDefs(i)
        c = td.Connect
        if not c or not c.upper().startswith('ODBC;'):
            continue
        try:
            td.Connect = re_db.sub('DATABASE=' + banco, c)
            td.RefreshLink()
            tabelas += 1
        except Exception as e:
            erros.append((td.Name, str(e)[:150]))
    for i in range(db.QueryDefs.Count):
        q = db.QueryDefs(i)
        try:
            if q.Type != 112 or not q.Connect:
                continue
            q.Connect = re_db.sub('DATABASE=' + banco, q.Connect)
            consultas += 1
        except Exception as e:
            erros.append((q.Name, str(e)[:150]))
    db.Execute("UPDATE Seguranca SET SqlBase = '" + banco.replace("'", "''") + "'", 128)
    print(f'religado a {banco}: {tabelas} tabelas, {consultas} consultas de passagem, {len(erros)} erros', flush=True)
    for n, e in erros[:10]:
        print('  ERRO', n, e, flush=True)
    try:
        app.Quit(1)
    except Exception:
        pass
finally:
    tela5.encerrar(proc)
sys.exit(1 if erros else 0)
