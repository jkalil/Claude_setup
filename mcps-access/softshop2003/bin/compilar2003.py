"""Compila o VBA de um front SOFTSHOP no Access 2003 (o do SOFTSHOP) numa cópia temporária e diz se passou.
Uso: python -I compilar2003.py <front.mdb> [--gravar]
--gravar: na PRÓPRIA cópia indicada, descompila (/decompile: joga fora o p-code velho, que é onde o Access 2003 corrompe),
compila e salva compilado (acCmdCompileAndSaveAllModules). Depois rode /compact. Sequência de Allen Browne (allenbrowne.com/recover.html).
Erro de compilação abre uma janela do VBE/Access que trava a chamada: um vigia lê o texto das janelas do Access
(nada de print de tela) e encerra o processo."""
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time

import pythoncom
import win32com.client
import win32gui
import win32process
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -I não põe a pasta do script no path
import tela5  # noqa: E402

ACCESS = r'C:\Program Files (x86)\Microsoft Office\OFFICE11\MSACCESS.EXE'
front = sys.argv[1]
GRAVAR = '--gravar' in sys.argv
if GRAVAR:
    tela5.exigir_livre(front)
    temp = os.path.abspath(front)
else:
    temp = os.path.join(tempfile.gettempdir(), 'compilar2003_' + str(os.getpid()) + '.mdb')
    shutil.copyfile(front, temp)
proc = subprocess.Popen([ACCESS, '/NOSTARTUP', temp] + (['/decompile'] if GRAVAR else []), startupinfo=tela5.inicio())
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


def textos_do_access():
    """Títulos e textos das janelas visíveis do processo do Access (onde aparece a mensagem de erro)."""
    saida = []

    def filho(h, acc):
        t = win32gui.GetWindowText(h)
        if t.strip():
            acc.append(t.strip())
        return True

    def topo(h, _):
        if win32process.GetWindowThreadProcessId(h)[1] == proc.pid and win32gui.IsWindowVisible(h):
            partes = [win32gui.GetWindowText(h)]
            try:
                win32gui.EnumChildWindows(h, filho, partes)
            except Exception:
                pass
            saida.append(' | '.join(p for p in partes if p))
        return True

    win32gui.EnumWindows(topo, None)
    return saida


resultado = {}


def fechar_dialogos():
    """Aperta OK nas caixas de mensagem do Access (erro de compilação): a compilação devolve o controle e o VBE fica
    parado na linha do erro, que lemos depois pelo ActiveCodePane."""
    achou = []

    def topo(h, _):
        if win32process.GetWindowThreadProcessId(h)[1] == proc.pid and win32gui.IsWindowVisible(h) \
                and win32gui.GetClassName(h) == '#32770':
            partes = []
            win32gui.EnumChildWindows(h, lambda c, a: a.append(win32gui.GetWindowText(c)) or True, partes)
            achou.append(' | '.join(p for p in partes if p.strip()))
            win32gui.PostMessage(h, 0x0111, 1, 0)  # WM_COMMAND IDOK
        return True

    win32gui.EnumWindows(topo, None)
    return achou


def vigia():
    for _ in range(180):  # projeto grande: a compilação inteira do SOFTSHOP passa de 90 s
        time.sleep(2)
        if 'fim' in resultado:
            return
        msgs = fechar_dialogos()
        if msgs:
            resultado.setdefault('mensagens', []).extend(msgs)
    if 'fim' not in resultado:
        resultado['travou'] = textos_do_access()
        proc.kill()


try:
    app = None
    for _ in range(120):
        time.sleep(1)
        app = do_rot(temp)
        if app is not None:
            break
    if app is None:
        sys.exit('Access não abriu')
    time.sleep(8)
    threading.Thread(target=vigia, daemon=True).start()
    try:
        try:
            app.VBE.MainWindow.Visible = True  # o erro de compilação aparece no editor VBA (o SOFTSHOP esconde o Access)
        except Exception:
            pass
        app.RunCommand(126 if GRAVAR else 125)  # acCmdCompileAndSaveAllModules / acCmdCompileAllModules
        resultado['fim'] = True
        print('compilado:', bool(app.IsCompiled))
        if resultado.get('mensagens'):
            print('mensagens:', resultado['mensagens'])
        if not app.IsCompiled:
            print('janelas:', textos_do_access())
            try:
                p = app.VBE.ActiveCodePane
                print('parou em:', p.CodeModule.Parent.Name, 'linha', p.GetSelection()[0], '|', p.CodeModule.Lines(p.GetSelection()[0], 1).strip())
            except Exception as e:
                print('sem posição:', e)
    except Exception as e:
        resultado['fim'] = True
        print('erro ao compilar:', e)
        print('janelas:', textos_do_access())
    if 'travou' in resultado:
        print('travou na compilação; janelas do Access:', resultado['travou'])
    try:
        app.Quit(2)
    except Exception:
        pass
finally:
    tela5.encerrar(proc)
    time.sleep(1)
    for arq in ((temp[:-4] + '.ldb',) if GRAVAR else (temp, temp[:-4] + '.ldb')):
        try:
            os.remove(arq)
        except OSError:
            pass
