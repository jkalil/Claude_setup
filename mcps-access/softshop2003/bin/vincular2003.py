"""Vincula tabela/view do SQL Server no front pelo Access 2003 (DSN de 32 bits), com a mesma conexão de uma tabela já vinculada.
Altera o arquivo: só em cópia. Uso: python -I vincular2003.py <copia.mdb> <nome_no_front> <dbo.objeto_no_sql> [<tabela_modelo>]"""
import os
import subprocess
import sys
import time

import pythoncom
import win32com.client
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -I não põe a pasta do script no path
import tela5  # noqa: E402

ACCESS = r'C:\Program Files (x86)\Microsoft Office\OFFICE11\MSACCESS.EXE'
front, nome, origem = os.path.abspath(sys.argv[1]), sys.argv[2], sys.argv[3]
modelo = sys.argv[4] if len(sys.argv) > 4 else 'Cadastro de mercadorias'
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
    db = app.CurrentDb()
    con = db.TableDefs(modelo).Connect
    try:
        db.TableDefs.Delete(nome)
    except Exception:
        pass
    td = db.CreateTableDef(nome, 131072, origem, con)  # dbAttachSavePWD: sem isso o SQL Server pede login a cada uso
    db.TableDefs.Append(td)
    db.TableDefs.Refresh()
    print('vinculado', nome, '->', origem, '| campos:', [f.Name for f in db.TableDefs(nome).Fields])
    app.Quit(1)
finally:
    tela5.encerrar(proc)
