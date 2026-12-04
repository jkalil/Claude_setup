import sys
"""Protótipo: abre uma cópia do front SOFTSHOP como um usuário, loga pela entradaatendente e tira print de telas em uso.
Uso: python poc_login.py <copia.mdb> <pasta_prints> <tela1;tela2>   (usuário/senha nas variáveis SOFTSHOP_USUARIO/SOFTSHOP_SENHA)"""
import os, sys, time, subprocess, ctypes
import win32com.client, win32gui, win32con, pythoncom
from PIL import ImageGrab
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -I não põe a pasta do script no path
import tela5  # noqa: E402

front, pasta, telas = sys.argv[1], sys.argv[2], sys.argv[3].split(';')
usuario, senha = os.environ['SOFTSHOP_USUARIO'], os.environ['SOFTSHOP_SENHA']
os.makedirs(pasta, exist_ok=True)
# O SOFTSHOP roda no Access 2003 (32 bits): o VBA dele não compila no 2016 de 64 bits.
ACCESS = r'C:\Program Files (x86)\Microsoft Office\OFFICE11\MSACCESS.EXE'
proc = subprocess.Popen([ACCESS, '/NOSTARTUP', front], startupinfo=tela5.inicio())
tela5.vigiar(proc.pid)  # tela 5, sem roubar o foco
shell = win32com.client.Dispatch('WScript.Shell')

def log(*a): print(time.strftime('%H:%M:%S'), *a, flush=True)

def do_rot(caminho):
    """Só pega instância que já existe (nunca cria): procura o arquivo na tabela de objetos em execução."""
    rot = pythoncom.GetRunningObjectTable()
    ctx = pythoncom.CreateBindCtx(0)
    for mk in rot:
        try:
            nome = mk.GetDisplayName(ctx, None)
        except Exception:
            continue
        if os.path.normcase(nome) == os.path.normcase(caminho):
            return win32com.client.Dispatch(rot.GetObject(mk).QueryInterface(pythoncom.IID_IDispatch))
    return None

app = None
for _ in range(120):
    time.sleep(1)
    app = do_rot(front)
    if app is not None: break
if app is None:
    sys.exit('não achei o Access no ROT')
log('anexado ao Access')

def carregado(nome):
    try: return bool(app.CurrentProject.AllForms(nome).IsLoaded)
    except Exception: return False

for _ in range(120):
    if carregado('entradaatendente'): break
    time.sleep(1)
else:
    abertos = [app.Forms(i).Name for i in range(app.Forms.Count)]
    try: app.Quit(2)
    except Exception: pass
    if proc.poll() is None: proc.kill()
    sys.exit(f'login não apareceu; telas abertas: {abertos}')
log('tela de login aberta')
hwnd = app.hWndAccessApp()

def frente(h):
    try:
        shell.SendKeys('%')
        win32gui.ShowWindow(h, win32con.SW_SHOW)
        win32gui.SetForegroundWindow(h)
    except Exception as e:
        log('frente:', e)

frm = app.Forms('entradaatendente')
frente(frm.hWnd if hasattr(frm, 'hWnd') else hwnd)
time.sleep(0.5)
frm.Controls('senhaid').SetFocus()
time.sleep(0.3)
shell.SendKeys(usuario, 0); time.sleep(0.4)
shell.SendKeys('{TAB}', 0); time.sleep(0.8)
frm.Controls('senhaac').SetFocus(); time.sleep(0.3)
shell.SendKeys(senha, 0); time.sleep(0.3)
shell.SendKeys('{ENTER}', 0)
log('login enviado')

for _ in range(90):
    time.sleep(1)
    if not carregado('entradaatendente') and carregado('entrada'):
        break
abertos = [app.Forms(i).Name for i in range(app.Forms.Count)]
log('telas abertas depois do login:', abertos)

for t in telas:
    try:
        app.DoCmd.OpenForm(t)
        time.sleep(2.5)
        f = app.Forms(t)
        h = f.hWnd
        frente(h); time.sleep(0.8)
        r = win32gui.GetWindowRect(h)
        img = ImageGrab.grab(bbox=r, all_screens=True)
        arq = os.path.join(pasta, t + '.png'); img.save(arq)
        log('print', t, r)
        app.DoCmd.Close(2, t, 2)
    except Exception as e:
        log('falhou', t, e)
try:
    app.Quit(2)
except Exception:
    pass
time.sleep(3)
if proc.poll() is None: proc.kill()
log('fim')
