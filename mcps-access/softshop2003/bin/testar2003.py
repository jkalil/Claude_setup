"""Teste em uso das telas de um front SOFTSHOP, sem teclado e sem roubar o foco (dá para rodar com o usuário usando o PC):
abre uma CÓPIA temporária no Access 2003 (tela 5), entra no SOFTSHOP pelo próprio login (usuário escolhido no combo, a
macro Acessos.verificasenha do SOFTSHOP confere, AcessosConfirmarLiberar libera — tornado Public só na memória da cópia),
abre cada tela do plano, roda as ações e registra TODA mensagem/erro que aparecer (aperta Fim/Não/OK) e o print da janela.
Uso: python -I testar2003.py <front.mdb> <pasta_saida> <plano.json> [--usuario=softcom]
plano.json: [{"tela": "GestaoCompras_Cotacao", "filtro": "ID=1870",
              "antes": ["GestaoCompras_SetCotacaoSelecionada(1870)"],      # expressões (app.Eval) antes de abrir
              "depois": [["campo", "Classificacao", 2], ["requery"], ["proximo"], ["metodo", "NomePublico"]]}]
            ["sobreposicao"] ou ["sobreposicao", "<subformulário>"]: posição final dos controles visíveis (depois do código
            da tela) e as sobreposições, em sobreposicao_<tela>_<alvo>.txt (rode também na 9.26 pura: só o que é novo conta)
Saída: <pasta>/resultado.md (por tela: OK ou as mensagens) + <tela>.png."""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time

import pythoncom
import win32com.client
import win32con
import win32gui
import win32process
import win32ui
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -I não põe a pasta do script no path
import tela5  # noqa: E402

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
ACCESS = r'C:\Program Files (x86)\Microsoft Office\OFFICE11\MSACCESS.EXE'
front, saida, arq_plano = sys.argv[1:4]
USUARIO = next((a.split('=', 1)[1] for a in sys.argv[4:] if a.startswith('--usuario=')), 'softcom')
# prints menores custam menos tokens para ler (1350x736 ~1300 tokens; a 60% ~470); --escala=1 para tamanho cheio
ESCALA = float(next((a.split('=', 1)[1] for a in sys.argv[4:] if a.startswith('--escala=')), '0.6'))
plano = json.load(open(arq_plano, encoding='utf-8'))
os.makedirs(saida, exist_ok=True)
temp = os.path.join(tempfile.gettempdir(), f'testar2003_{os.getpid()}.mdb')
shutil.copyfile(front, temp)
proc = subprocess.Popen([ACCESS, '/NOSTARTUP', temp], startupinfo=tela5.inicio())
tela5.vigiar(proc.pid)
mensagens = []          # (quando, texto) de toda caixa de diálogo do Access
PREFERIDOS = ('&Fim', 'Fim', '&End', '&Não', 'Não', '&No', 'OK', 'Cancelar', 'Cancel')  # nunca "Sim": não gravar nada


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


def vigia():
    """Responde as caixas de diálogo do Access (#32770) com o botão mais seguro e guarda o texto."""
    vistos = set()
    while proc.poll() is None:
        def topo(h, _):
            if win32process.GetWindowThreadProcessId(h)[1] != proc.pid or not win32gui.IsWindowVisible(h) \
                    or win32gui.GetClassName(h) != '#32770':
                return True
            filhos = []
            win32gui.EnumChildWindows(h, lambda c, a: a.append((c, win32gui.GetWindowText(c), win32gui.GetClassName(c))) or True, filhos)
            texto = ' | '.join(t for _, t, k in filhos if t.strip() and k != 'Button')
            if (h, texto) not in vistos:
                vistos.add((h, texto))
                img = f'dialogo_{len(mensagens) + 1:02d}.png'
                try:
                    print_janela(h, os.path.join(saida, img))
                except Exception:
                    img = ''
                mensagens.append((time.strftime('%H:%M:%S'), (win32gui.GetWindowText(h) + ': ' + texto).replace('\r\n', ' ')
                                  + (f' [{img}]' if img else '')))
            botoes = {t.replace('&', ''): c for c, t, k in filhos if k == 'Button'}
            for b in PREFERIDOS:
                if b.replace('&', '') in botoes:
                    win32gui.PostMessage(botoes[b.replace('&', '')], win32con.BM_CLICK, 0, 0)
                    break
            return True
        try:
            win32gui.EnumWindows(topo, None)
        except Exception:
            pass
        time.sleep(0.5)


def print_janela(hwnd, arq):
    """Print da janela pelo PrintWindow (não precisa estar na frente)."""
    l, t, r, b = win32gui.GetWindowRect(hwnd)
    w, h = r - l, b - t
    hdc = win32gui.GetWindowDC(hwnd)
    dc = win32ui.CreateDCFromHandle(hdc)
    mem = dc.CreateCompatibleDC()
    bmp = win32ui.CreateBitmap()
    bmp.CreateCompatibleBitmap(dc, w, h)
    mem.SelectObject(bmp)
    import ctypes
    ctypes.windll.user32.PrintWindow(hwnd, mem.GetSafeHdc(), 2)
    info = bmp.GetInfo()
    img = Image.frombuffer('RGB', (info['bmWidth'], info['bmHeight']), bmp.GetBitmapBits(True), 'raw', 'BGRX', 0, 1)
    if ESCALA < 1:
        img = img.resize((max(1, int(img.width * ESCALA)), max(1, int(img.height * ESCALA))), Image.LANCZOS)
    img.save(arq)
    mem.DeleteDC()
    dc.DeleteDC()
    win32gui.ReleaseDC(hwnd, hdc)
    win32gui.DeleteObject(bmp.GetHandle())


def esperar(cond, segundos):
    fim = time.time() + segundos
    while time.time() < fim:
        try:
            if cond():
                return True
        except Exception:
            pass
        time.sleep(0.5)
    return False


def aberta(app, nome):
    return any(app.Forms(i).Name.lower() == nome.lower() for i in range(app.Forms.Count))


def entrar(app):
    """Login do próprio SOFTSHOP, sem teclado: a senha certa vem da macro do SOFTSHOP, nunca de arquivo ou log."""
    vbe = app.VBE.VBProjects(1).VBComponents('Form_entradaatendente').CodeModule
    for n in range(1, vbe.CountOfLines + 1):
        if vbe.Lines(n, 1).startswith('Private Function AcessosConfirmarLiberar'):
            vbe.ReplaceLine(n, vbe.Lines(n, 1).replace('Private Function', 'Public Function'))  # só na memória da cópia
            break
    app.DoCmd.OpenForm('entradaatendente')
    frm = app.Forms('entradaatendente')
    rs = app.CurrentDb().OpenRecordset('Acessos_Usuarios', 4, 512)  # dbOpenSnapshot, dbSeeChanges
    ident = None
    while not rs.EOF:
        valores = [rs.Fields(i).Value for i in range(rs.Fields.Count)]
        if any(isinstance(v, str) and v.strip().lower() == USUARIO.lower() for v in valores):
            ident = valores[0]
            break
        rs.MoveNext()
    rs.Close()
    if ident is None:
        raise RuntimeError(f'usuário {USUARIO} não está em Acessos_Usuarios')
    frm.Controls('senhaid').Value = ident
    # o que a macro Acessos.verificasenha faz (ela usa referência relativa e não roda pelo COM)
    certa = frm.Controls('senhaid').Column(2)
    frm.Controls('senhacorreta').Value = certa
    frm.Controls('senhaac').Value = certa
    try:
        frm.AcessosConfirmarLiberar()
    except Exception as e:
        print('  chamada AcessosConfirmarLiberar:', str(e)[:300], flush=True)
    if not esperar(lambda: aberta(app, 'entrada'), 90):
        telas = [app.Forms(i).Name for i in range(app.Forms.Count)]
        raise RuntimeError(f'o login não abriu a tela "entrada" (usuário id {ident}; senha certa preenchida: '
                           f'{bool(frm.Controls("senhacorreta").Value)}; telas abertas: {telas}; mensagens: {mensagens})')


resultado = ['# Teste em uso das telas', '', f'Front: `{front}` (cópia temporária), usuário `{USUARIO}`.', '']
threading.Thread(target=vigia, daemon=True).start()
try:
    app = None
    for _ in range(120):
        time.sleep(1)
        app = do_rot(temp)
        if app is not None:
            break
    time.sleep(6)
    entrar(app)
    time.sleep(5)
    resultado.append(f'- login: OK; mensagens no login: {len(mensagens)}')
    for m in mensagens:
        resultado.append(f'  - {m[0]} {m[1][:300]}')
    for passo in plano:
        if 'consulta' in passo:
            # consulta: parâmetro que não é tela = coluna/tabela que não existe; SELECT é aberta (só leitura) para ver se roda
            q = passo['consulta']
            antes = len(mensagens)
            try:
                qd = app.CurrentDb().QueryDefs(q)
                ps = [qd.Parameters(i).Name for i in range(qd.Parameters.Count)]
                faltam = [p for p in ps if not re.match(r'^\[?(forms|formulários|formularios|reports)\]?[!.]', p, re.I)]
                if faltam:
                    situacao = 'ERRO: não acha ' + ', '.join(faltam)
                elif qd.Type == 0 and not ps:
                    rs = qd.OpenRecordset(4, 512)  # dbOpenSnapshot, dbSeeChanges
                    n = 0
                    while not rs.EOF and n < 1:
                        rs.MoveNext()
                        n += 1
                    rs.Close()
                    situacao = 'OK (abriu)'
                else:
                    situacao = 'OK' + (' (depende de tela aberta: ' + ', '.join(ps)[:120] + ')' if ps else ' (ação: não executada)')
            except Exception as e:
                situacao = 'ERRO: ' + str(e)[:250]
            resultado.append(f'- consulta **{q}**: {situacao}')
            for m in mensagens[antes:]:
                resultado.append(f'  - {m[0]} {m[1][:300]}')
            print(resultado[-1], flush=True)
            continue
        tela = passo.get('tela') or passo.get('relatorio')
        rel = 'relatorio' in passo
        antes = len(mensagens)
        erros, notas = [], []
        try:
            for f in passo.get('antes', []):  # expressões VBA avaliadas no Access, ex.: "GestaoCompras_SetCotacaoSelecionada(1870)"
                app.Eval(f)
            t_abrir = time.perf_counter()
            if rel:
                app.DoCmd.OpenReport(tela, 2, '', passo.get('filtro') or '')  # acViewPreview
            elif passo.get('filtro'):
                app.DoCmd.OpenForm(tela, 0, '', passo['filtro'])
            else:
                app.DoCmd.OpenForm(tela)
            notas.append(f'abriu em {time.perf_counter() - t_abrir:.2f} s')
            time.sleep(passo.get('espera', 4))
            frm = app.Reports(tela) if rel else app.Forms(tela)
            for acao, *args in passo.get('depois', []):
                if acao == 'campo':
                    frm.Controls(args[0]).Value = args[1]
                    try:
                        app.Run('Form_' + tela + '.' + args[0] + '_AfterUpdate')
                    except Exception:
                        pass
                elif acao == 'requery':
                    frm.Requery()
                elif acao == 'proximo':
                    app.DoCmd.GoToRecord(2, tela, 2)  # acDataForm, acNext
                elif acao == 'metodo':
                    getattr(frm, args[0])(*args[1:])
                elif acao == 'tempo_requery':  # quanto um subformulário leva para recarregar
                    t0 = time.perf_counter()
                    frm.Controls(args[0]).Requery()
                    notas.append(f'Requery {args[0]}: {time.perf_counter() - t0:.2f} s')
                elif acao == 'tempo_proximo':  # passa a lista (subformulário) para o próximo item, como um clique
                    sub = frm.Controls(args[0]).Form
                    for _ in range(args[1] if len(args) > 1 else 3):
                        t0 = time.perf_counter()
                        sub.Recordset.MoveNext()
                        notas.append(f'próximo item em {args[0]}: {time.perf_counter() - t0:.2f} s')
                elif acao == 'centro':  # distância do centro da tela ao centro da área útil do monitor (pixels)
                    import win32api
                    l, t, r, b = win32gui.GetWindowRect(int(frm.hWnd))
                    wl, wt, wr, wb = win32api.GetMonitorInfo(win32api.MonitorFromWindow(int(frm.hWnd), 2))['Work']
                    notas.append(f'centro: dx={(l + r) // 2 - (wl + wr) // 2} dy={(t + b) // 2 - (wt + wb) // 2} px')
                elif acao == 'sobreposicao':  # posição FINAL (depois do código da tela) dos controles visíveis; acusa sobreposição
                    alvo = frm.Controls(args[0]).Form if args else frm
                    nome_alvo = args[0] if args else tela
                    # fora: quadro, linha, grupo, quebra, aba, página e subformulário (contêineres); controle de até 30 twips
                    fora = {101, 102, 107, 112, 118, 123, 124}
                    vis = []
                    for i in range(alvo.Controls.Count):
                        c = alvo.Controls(i)
                        try:
                            if c.ControlType in fora or not c.Visible or c.Width <= 30 or c.Height <= 30:
                                continue
                            pag = ''
                            try:
                                if c.Parent.ControlType == 124:
                                    pag = c.Parent.Name
                            except Exception:
                                pass
                            vis.append((c.Section, pag, c.Name, c.Left, c.Top, c.Left + c.Width, c.Top + c.Height))
                        except Exception:
                            pass
                    achados = []
                    for ia, a in enumerate(vis):
                        for b in vis[ia + 1:]:
                            if a[0] != b[0] or a[1] != b[1]:
                                continue
                            # mais de 15 twips (1 px) de área comum nos dois eixos: borda encostada não conta
                            if min(a[5], b[5]) - max(a[3], b[3]) > 15 and min(a[6], b[6]) - max(a[4], b[4]) > 15:
                                achados.append(f'{a[2]} x {b[2]} (seção {a[0]})')
                    arq_s = re.sub(r'[^\w\-]+', '_', f'sobreposicao_{tela}_{nome_alvo}') + '.txt'
                    open(os.path.join(saida, arq_s), 'w', encoding='utf-8').write(
                        '\n'.join('\t'.join(map(str, v)) for v in vis) + '\n' + '\n'.join('SOBREPOE\t' + x for x in achados) + '\n')
                    notas.append(f'sobreposicao {nome_alvo}: {len(vis)} visíveis, {len(achados)} sobreposições (lista em {arq_s})')
                elif acao == 'avaliar':  # expressão do Access com a tela aberta; o valor vai para o resultado
                    try:
                        notas.append(f'{args[0]} = {app.Eval(args[0])!r}'[:300])
                    except Exception as e:
                        erros.append(f'avaliar {args[0]} -> erro {str(e)[:150]}')
                time.sleep(2)
            time.sleep(1)
            nome_png = re.sub(r'[^\w\-]+', '_', tela + ('_' + passo['filtro'] if passo.get('filtro') else '')) + '.png'
            # a janela da própria tela (o SOFTSHOP esconde a janela principal do Access; telas são pop-up)
            print_janela(int(frm.hWnd), os.path.join(saida, nome_png))
            try:
                app.DoCmd.Close(3 if rel else 2, tela, 2)  # acReport/acForm, acSaveNo
            except Exception:
                pass
        except Exception as e:
            erros.append(str(e)[:300])
            nome_png = None
        time.sleep(1)
        novas = mensagens[antes:]
        situacao = 'OK' if not novas and not erros else 'ERRO'
        resultado.append(f'- **{tela}** {passo.get("filtro") or ""}: {situacao}' + (f' — print `{nome_png}`' if nome_png else ''))
        for m in novas:
            resultado.append(f'  - {m[0]} {m[1][:300]}')
        for e in erros:
            resultado.append(f'  - exceção: {e}')
        for nota in notas:
            resultado.append(f'  - valor: {nota}')
        print(resultado[-1 - len(novas) - len(erros)], flush=True)
    try:
        app.Quit(2)
    except Exception:
        pass
finally:
    open(os.path.join(saida, 'resultado.md'), 'w', encoding='utf-8').write('\n'.join(resultado) + '\n')
    for _ in range(20):
        if proc.poll() is not None:
            break
        time.sleep(1)
    if proc.poll() is None:
        proc.kill()
    time.sleep(1)
    for a in (temp, temp[:-4] + '.ldb'):
        try:
            os.remove(a)
        except OSError:
            pass
# saída curta (o resultado completo fica em resultado.md): contagem + só o que não está OK
telas = [l for l in resultado if l.startswith('- ')]
ruins = [l for l in resultado if l.startswith('- ') and 'ERRO' in l]
print(f'== {len(telas)} itens; {len(ruins)} com erro; detalhes e valores em {os.path.join(saida, "resultado.md")}')
for l in ruins:
    print(l[:200])
