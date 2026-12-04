"""Acha o objeto que impede a compilação no Access 2003 ("Não é possível compilar o projeto", sem linha): numa cópia
temporária apaga um grupo de objetos suspeitos e compila; divide até sobrar o culpado. Não altera o front indicado.
Uso: python -I bissecao2003.py <front.mdb> <tipo:nome> [<tipo:nome> ...] [--trocar=<pasta>]   (tipo: 2=tela, 3=relatório)
--varios: acha todos os culpados (quando há mais de um).
--trocar: em vez de apagar, regrava o grupo com a versão boa da pasta (saída do exportar2003.py de um front que compila).
Apagar engana quando o código usa a tela como classe (Form_X): sem ela nada compila. Prefira --trocar."""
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
BIN = os.path.dirname(os.path.abspath(__file__))
front = sys.argv[1]
TROCAR = next((a.split('=', 1)[1] for a in sys.argv[2:] if a.startswith('--trocar=')), None)
suspeitos = [s.strip() for s in sys.argv[2:] if s.strip() and not s.startswith('--')]  # lista vinda de arquivo CRLF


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


def compila_sem(grupo):
    """True se a cópia compila depois de apagar os objetos do grupo."""
    temp = os.path.join(tempfile.gettempdir(), f'bissecao2003_{os.getpid()}.mdb')
    shutil.copyfile(front, temp)
    proc = subprocess.Popen([ACCESS, '/NOSTARTUP', temp], startupinfo=tela5.inicio())
    tela5.vigiar(proc.pid)  # tela 5, sem roubar o foco
    try:
        app = None
        for _ in range(120):
            time.sleep(1)
            app = do_rot(temp)
            if app is not None:
                break
        time.sleep(5)
        # o tipo vem do próprio front: DeleteObject de objeto inexistente abre diálogo modal que trava tudo
        db = app.CurrentDb()
        doc = lambda c: {db.Containers(c).Documents(i).Name for i in range(db.Containers(c).Documents.Count)}
        telas, relatorios = doc('Forms'), doc('Reports')
        if not telas:
            raise RuntimeError('não consegui listar as telas do front')
        for item in grupo:
            pedido, nome = item.split(':', 1)
            existe = {2: nome in telas, 3: nome in relatorios}
            # o tipo pedido vale quando existe (há nomes que são tela E relatório, ex.: GestaoCompras_Cotacao)
            tipo = int(pedido) if existe.get(int(pedido)) else 2 if existe[2] else 3 if existe[3] else None
            if tipo is None:
                print('  não existe no front:', nome)
                continue
            try:
                if TROCAR:
                    app.LoadFromText(tipo, nome, os.path.join(TROCAR, ('relatório.' if tipo == 3 else '') + nome + '.txt'))
                else:
                    app.DoCmd.DeleteObject(tipo, nome)
            except Exception as e:
                print('  não mexeu em', nome, e)
        app.Quit(1)
    finally:
        tela5.encerrar(proc)
    r = subprocess.run([sys.executable, '-I', os.path.join(BIN, 'compilar2003.py'), temp], capture_output=True, text=True,
                       encoding='utf-8', errors='replace', env={**os.environ, 'PYTHONIOENCODING': 'utf-8'})
    for a in (temp, temp[:-4] + '.ldb'):
        try:
            os.remove(a)
        except OSError:
            pass
    ok = 'compilado: True' in r.stdout
    print(f'{"trocando" if TROCAR else "sem"} {len(grupo)} ({", ".join(g.split(":", 1)[1] for g in grupo)[:150]}): {"COMPILA" if ok else "não compila"}', flush=True)
    return ok


if not compila_sem(suspeitos):
    sys.exit('mesmo mexendo em todos os suspeitos não compila: o culpado está fora da lista')
if '--varios' in sys.argv:
    # mais de um culpado: S = os que ficam como estão (ruins); os outros suspeitos são trocados/apagados
    def culpados(S):
        if compila_sem([x for x in suspeitos if x not in S]):
            return []
        if len(S) == 1:
            return S
        a, b = S[:len(S) // 2], S[len(S) // 2:]
        r = culpados(a) + culpados(b)
        return r or S  # nenhum sozinho: só juntos quebram
    print('CULPADOS:', culpados(suspeitos))
    sys.exit(0)
grupo = suspeitos
while len(grupo) > 1:
    metade = grupo[:len(grupo) // 2]
    grupo = metade if compila_sem(metade) else grupo[len(grupo) // 2:]
print('CULPADO:', grupo[0])
