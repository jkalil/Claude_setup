"""Mexe no desenho e no código de telas/relatórios de um front SOFTSHOP pelo próprio Access 2003 (altera o arquivo: só em
cópia). Texto de tela editado à mão não entra no 2003 (o Checksum do desenho não bate); controles criados em modo estrutura
pelo 2003 entram limpos.
Uso: python -I desenho2003.py <copia.mdb> <plano.json>
plano.json: lista de passos
  {"objeto": "Cadastro de Clientes", "tipo": "tela"|"relatório",
   "controles": [{"tipo": "caixa"|"texto"|"rotulo"|"botao"|"combo", "nome": "...", "secao": 0, "pai": "",
                  "esquerda": 0, "topo": 0, "largura": 0, "altura": 0, "props": {"ControlSource": "...", ...},
                  "rotulo": {"Caption": "...", "esquerda": 0, "topo": 0, "largura": 0, "altura": 0, "props": {}}}],
   "props": {"RecordSource": "..."},                 # propriedades do objeto
   "controle_props": {"NomeDoControle": {"RowSource": "..."}},
   "eventos": [{"controle": "Quantidade", "propriedade": "BeforeUpdate"}],   # liga [Event Procedure] se vazio
   "trocar": [["texto antigo", "texto novo"]],                              # troca em todas as linhas do código
   "codigo": [{"proc": "Quantidade_BeforeUpdate", "inicio": "linhas a pôr no começo do procedimento",
               "criar": "procedimento inteiro, se não existir"}]}"""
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
plano = json.load(open(sys.argv[2], encoding='utf-8'))
TIPOS = {'caixa': 106, 'texto': 109, 'rotulo': 100, 'botao': 104, 'combo': 111, 'lista': 110, 'linha': 102, 'retangulo': 101}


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


def log(*a):
    print(*a, flush=True)


def aplicar_codigo(modulo, passo):
    for de, para in passo.get('trocar', []):
        achou = False
        for n in range(1, modulo.CountOfLines + 1):
            l = modulo.Lines(n, 1)
            if de in l:
                modulo.ReplaceLine(n, l.replace(de, para))
                achou = True
        log('  código: troca', 'feita' if achou else 'NÃO ACHADA', de[:60])
    for c in passo.get('codigo', []):
        proc = c['proc']
        try:
            linha = modulo.ProcBodyLine(proc, 0)  # vbext_pk_Proc
        except Exception:
            linha = 0
        if linha == 0:
            if 'criar' in c:
                modulo.InsertLines(modulo.CountOfLines + 1, '\r\n' + c['criar'].replace('\n', '\r\n'))
                log('  código: criado', proc)
            else:
                log('  AVISO código: não achei', proc)
            continue
        if 'fim' in c:
            # antes do End Sub/Function do procedimento
            ini = modulo.ProcStartLine(proc, 0)
            ult = ini + modulo.ProcCountLines(proc, 0) - 1
            while not modulo.Lines(ult, 1).strip().lower().startswith('end '):
                ult -= 1
            # com tratamento de erro no fim ("Exit Sub" + rótulo:), o fim útil é antes do último Exit Sub/Function
            # (Trator: código posto depois do Exit Sub do Form_Current do Cadastro de Mercadorias nunca rodava)
            for n in range(ult - 1, ini, -1):
                if modulo.Lines(n, 1).strip().lower() in ('exit sub', 'exit function'):
                    ult = n
                    break
            modulo.InsertLines(ult, c['fim'].replace('\n', '\r\n'))
            log('  código: inserido no fim de', proc)
        if 'inicio' in c:
            # depois da declaração (e de continuações " _")
            n = linha
            while modulo.Lines(n, 1).rstrip().endswith(' _'):
                n += 1
            modulo.InsertLines(n + 1, c['inicio'].replace('\n', '\r\n'))
            log('  código: inserido no começo de', proc)


erros = 0
proc = subprocess.Popen([ACCESS, '/NOSTARTUP', front], startupinfo=tela5.inicio())
tela5.vigiar(proc.pid)  # tela 5, sem roubar o foco
try:
    app = None
    for _ in range(120):
        time.sleep(1)
        app = do_rot(front)
        if app is not None:
            break
    time.sleep(5)
    app.DoCmd.SetWarnings(False)
    for passo in plano:
        nome, relatorio = passo['objeto'], passo.get('tipo') == 'relatório'
        log(('relatório ' if relatorio else 'tela ') + nome)
        try:
            if relatorio:
                app.DoCmd.OpenReport(nome, 1)  # acViewDesign
                obj = app.Reports(nome)
            else:
                app.DoCmd.OpenForm(nome, 1)  # acDesign
                obj = app.Forms(nome)
            for p, v in passo.get('props', {}).items():
                setattr(obj, p, v)
                log('  propriedade', p)
            for cn, props in passo.get('controle_props', {}).items():
                for p, v in props.items():
                    setattr(obj.Controls(cn), p, v)
                log('  controle', cn, 'alterado:', ', '.join(props))
            for c in passo.get('controles', []):
                try:
                    obj.Controls(c['nome'])
                    log('  já tem', c['nome'])
                    continue
                except Exception:
                    pass
                criar = app.CreateReportControl if relatorio else app.CreateControl
                ctl = criar(nome, TIPOS[c['tipo']], c.get('secao', 0), c.get('pai', ''), '', c['esquerda'], c['topo'],
                            c.get('largura', 0) or -1, c.get('altura', 0) or -1)
                ctl.Name = c['nome']
                for p, v in c.get('props', {}).items():
                    setattr(ctl, p, v)
                if 'rotulo' in c:
                    r = c['rotulo']
                    lbl = criar(nome, 100, c.get('secao', 0), c['nome'], '', r['esquerda'], r['topo'],
                                r.get('largura', 0) or -1, r.get('altura', 0) or -1)
                    lbl.Caption = r['Caption']
                    for p, v in r.get('props', {}).items():
                        setattr(lbl, p, v)
                log('  controle criado', c['nome'])
            if passo.get('ordem_tab'):
                # TabIndex contínuo por seção, na ordem de leitura (linha, depois coluna); controles sem TabIndex são ignorados
                por_secao = {}
                for i in range(obj.Controls.Count):
                    ctl = obj.Controls(i)
                    try:
                        ti = ctl.TabIndex
                        if not ctl.TabStop or not ctl.Visible:
                            continue
                        por_secao.setdefault(ctl.Section, []).append((ctl.Top // 120, ctl.Left, ctl.Name))
                    except Exception:
                        continue
                for sec, lista in por_secao.items():
                    for n, (_, _, nome_c) in enumerate(sorted(lista)):
                        obj.Controls(nome_c).TabIndex = n
                    log('  ordem do Tab: seção', sec, '->', ' > '.join(x[2] for x in sorted(lista))[:200])
            for ctl_nome, depois_de in passo.get('tab_apos', {}).items():
                obj.Controls(ctl_nome).TabIndex = obj.Controls(depois_de).TabIndex + 1
                log('  Tab:', ctl_nome, 'logo depois de', depois_de)
            for ev in passo.get('eventos', []):
                ctl = obj.Controls(ev['controle'])
                atual = getattr(ctl, ev['propriedade']) or ''
                if atual == '':
                    setattr(ctl, ev['propriedade'], '[Event Procedure]')
                    log('  evento ligado', ev['controle'] + '.' + ev['propriedade'])
                elif atual != '[Event Procedure]':
                    log('  AVISO evento', ev['controle'] + '.' + ev['propriedade'], 'já usa', atual)
            if passo.get('codigo') or passo.get('trocar'):
                obj.HasModule = True
                aplicar_codigo(obj.Module, passo)
            if relatorio:
                app.DoCmd.Close(3, nome, 1)  # acReport, acSaveYes
            else:
                app.DoCmd.Close(2, nome, 1)  # acForm, acSaveYes
        except Exception as e:
            erros += 1
            log('  ERRO', e)
            try:
                app.DoCmd.Close(3 if relatorio else 2, nome, 2)
            except Exception:
                pass
    try:
        app.Quit(1)
    except Exception:
        pass
finally:
    tela5.encerrar(proc)
sys.exit(1 if erros else 0)
