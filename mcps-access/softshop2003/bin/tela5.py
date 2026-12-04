"""Mantém as janelas do Access/SOFTSHOP aberto pela automação na tela 5 (\\\\.\\DISPLAY5), longe do monitor principal do
usuário, sem roubar o foco. Pedido do usuário (23/11/2026): nunca abrir no monitor principal.
Uso nos scripts:  import tela5; proc = subprocess.Popen(cmd, startupinfo=tela5.inicio()); tela5.vigiar(proc.pid)
Outra tela: variável SOFTSHOP_TELA (padrão 5). Sem a tela (monitor desligado): não mexe em nada."""
import os
import subprocess
import threading
import time

import win32api
import win32con
import win32gui
import win32process

TELA = os.environ.get('SOFTSHOP_TELA', '5')


def area():
    """Retângulo de trabalho (esq, topo, dir, baixo) da tela escolhida, ou None."""
    for h, _, _ in win32api.EnumDisplayMonitors():
        m = win32api.GetMonitorInfo(h)
        if m['Device'].upper().endswith('DISPLAY' + TELA):
            return m['Work']
    return None


def inicio():
    """startupinfo para o Popen: abre minimizado e sem ativar (o vigia leva para a tela certa)."""
    si = subprocess.STARTUPINFO()
    si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    si.wShowWindow = win32con.SW_SHOWMINNOACTIVE
    return si


def _mover(pid, alvo):
    esq, topo, dir_, baixo = alvo

    def cada(h, _):
        try:
            if win32process.GetWindowThreadProcessId(h)[1] != pid or not win32gui.IsWindowVisible(h):
                return True
            if win32gui.IsIconic(h):
                # restaura já dentro da tela escolhida e sem ativar (o Access começa minimizado para não aparecer no
                # monitor principal; minimizado, as telas dele ficam minimizadas e o print sai 160x39)
                flags, _, ptmin, ptmax, (nl, nt, nr, nb) = win32gui.GetWindowPlacement(h)
                w, hh = min(max(nr - nl, 800), dir_ - esq), min(max(nb - nt, 600), baixo - topo)
                win32gui.SetWindowPlacement(h, (flags, win32con.SW_SHOWNOACTIVATE, ptmin, ptmax,
                                                (esq, topo, esq + w, topo + hh)))
            l, t, r, b = win32gui.GetWindowRect(h)
            cx, cy = (l + r) // 2, (t + b) // 2
            if not (esq <= cx < dir_ and topo <= cy < baixo):
                w, hh = min(r - l, dir_ - esq), min(b - t, baixo - topo)
                win32gui.SetWindowPos(h, 0, esq + (dir_ - esq - w) // 2, topo + (baixo - topo - hh) // 2, w, hh,
                                      win32con.SWP_NOZORDER | win32con.SWP_NOACTIVATE)
        except Exception:
            pass
        return True

    win32gui.EnumWindows(cada, None)


def vigiar(pid, segundos=7200):
    """Fio em segundo plano: a cada 0,3 s leva para a tela escolhida toda janela visível do processo (tela, VBE, diálogo)."""
    alvo = area()
    if alvo is None:
        return

    def laco():
        # não usar os.kill(pid, 0): no Windows isso MATA o processo
        try:
            hp = win32api.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
        except Exception:
            return
        fim = time.time() + segundos
        while time.time() < fim and win32process.GetExitCodeProcess(hp) == 259:  # STILL_ACTIVE
            _mover(pid, alvo)
            time.sleep(0.3)

    threading.Thread(target=laco, daemon=True).start()


def encerrar(proc, segundos=300):
    """Espera o Access fechar sozinho depois do Quit. Matar o processo enquanto ele grava o .mdb CORROMPE o arquivo
    (23/11/2026: o compilar2003 --gravar esperava 3 s e a entrega do Trator precisava de 'compactar e reparar')."""
    mdb = next((a for a in (proc.args if isinstance(proc.args, (list, tuple)) else []) if str(a).lower().endswith('.mdb')), None)
    for i in range(segundos):
        if proc.poll() is not None:
            return True
        # .ldb sumiu = o Access já fechou e gravou o banco; o processo só fica vivo por referência COM do Python
        if mdb and i >= 3 and not os.path.exists(mdb[:-4] + '.ldb') and not janelas(proc.pid):
            proc.kill()
            return True
        if i and i % 20 == 0:
            responder_dialogos(proc.pid)  # diálogo modal segura o Quit
        time.sleep(1)
    print(f'ATENÇÃO: o Access não fechou em {segundos} s e foi encerrado à força: o arquivo pode ter corrompido '
          f'(rode compactar2003.py e confira). Janelas: {janelas(proc.pid)}', flush=True)
    proc.kill()
    return False


def janelas(pid):
    """Título (e textos, para diálogos) das janelas visíveis do processo: diagnóstico de Access que não fecha."""
    saida = []

    def cada(h, _):
        if win32process.GetWindowThreadProcessId(h)[1] == pid and win32gui.IsWindowVisible(h):
            textos = [win32gui.GetWindowText(h)]
            if win32gui.GetClassName(h) == '#32770':
                win32gui.EnumChildWindows(h, lambda c, a: a.append(win32gui.GetWindowText(c)) or True, textos)
            saida.append(' | '.join(t for t in textos if t.strip())[:200])
        return True
    win32gui.EnumWindows(cada, None)
    return saida


def responder_dialogos(pid):
    """Responde caixas de diálogo do processo com o botão mais seguro (Não/OK/Fim/Cancelar; nunca Sim) e mostra o texto."""
    def cada(h, _):
        if win32process.GetWindowThreadProcessId(h)[1] != pid or win32gui.GetClassName(h) != '#32770' \
                or not win32gui.IsWindowVisible(h):
            return True
        filhos = []
        win32gui.EnumChildWindows(h, lambda c, a: a.append((c, win32gui.GetWindowText(c), win32gui.GetClassName(c))) or True, filhos)
        print('  diálogo do Access:', ' | '.join(t for _, t, k in filhos if t.strip() and k != 'Button')[:250], flush=True)
        botoes = {t.replace('&', ''): c for c, t, k in filhos if k == 'Button'}
        for b in ('Não', 'No', 'OK', 'Fim', 'End', 'Cancelar', 'Cancel'):
            if b in botoes:
                win32gui.PostMessage(botoes[b], win32con.BM_CLICK, 0, 0)
                break
        return True
    win32gui.EnumWindows(cada, None)


def exigir_livre(mdb):
    """Recusa mexer num .mdb que outro Access mantém aberto (.ldb presente): gravar nele assim corrompe o arquivo."""
    ldb = os.path.splitext(os.path.abspath(mdb))[0] + '.ldb'
    if os.path.exists(ldb):
        try:
            os.remove(ldb)  # .ldb órfão (sem processo) sai; preso por um Access aberto, o Windows não deixa apagar
        except OSError:
            raise SystemExit(f'ARQUIVO EM USO por outro Access ({ldb}): feche-o antes. Nada foi alterado.')
