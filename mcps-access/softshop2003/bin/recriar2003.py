"""Recria numa tela/relatório da versão nova o que o CLIENTE mudou em relação ao oficial da versão dele (3 vias), pelo próprio
Access 2003 (texto de tela editado à mão não entra no 2003). Desenho propriedade por propriedade; código procedimento por
procedimento. Altera o arquivo: use numa cópia.

  python -I recriar2003.py <front.mdb> <plano.json> [--simular]   (--simular: só mostra o que faria, não grava)
  plano.json: [{"objeto": "Consignacao", "tipo": "tela"|"relatório", "cliente": "<texto do cliente>", "oficial": "<texto do oficial>"}]

Desenho: controle novo do cliente -> criado com as propriedades dele; propriedade que o cliente mudou -> aplicada; controle que o
cliente tirou -> escondido (Visible = Não). Propriedades da tela que o cliente mudou -> aplicadas.
Código: procedimento só do cliente -> entra; só a nova mudou -> fica; os dois mudaram -> mescla de linhas (difflib); o que não
fecha fica com o do cliente e a marca 'Trator: CONFERIR (conflito com a versão nova)."""
import difflib
import json
import os
import re
import subprocess
import sys
MARCA = os.environ.get('MARCA_CLIENTE', 'Trator')  # marca das linhas de conflito no código ('Trator: CONFERIR ...)
import time

import pythoncom
import win32com.client
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -I não põe a pasta do script no path
import tela5  # noqa: E402

ACCESS = r'C:\Program Files (x86)\Microsoft Office\OFFICE11\MSACCESS.EXE'
TIPOS = {'Label': 100, 'Rectangle': 101, 'Line': 102, 'Image': 103, 'CommandButton': 104, 'OptionButton': 105, 'CheckBox': 106,
         'OptionGroup': 107, 'BoundObjectFrame': 108, 'TextBox': 109, 'ListBox': 110, 'ComboBox': 111, 'Subform': 112,
         'ObjectFrame': 114, 'PageBreak': 118, 'ToggleButton': 122, 'Tab': 123, 'Page': 124}
SECOES = {'Section': 0, 'FormHeader': 1, 'FormFooter': 2, 'PageHeader': 3, 'PageFooter': 4, 'BreakHeader': 5, 'BreakFooter': 6}
NAO_COPIAR = {'Name', 'GUID', 'LayoutCachedLeft', 'LayoutCachedTop', 'LayoutCachedWidth', 'LayoutCachedHeight', 'OverlapFlags',
              'ControlType', 'Section', 'Parent', 'TabIndex', 'ImageData', 'PictureData', 'NameMap', 'Checksum', 'Version',
              'ObjectPalette', 'PrtMip', 'PrtDevMode', 'PrtDevNames', 'PrtDevModeW', 'PrtDevNamesW', 'RecSrcDt', 'SourceObject_',
              'IMESentenceMode', 'IMEMode', 'Format_'}


# ------------------------------------------------------------------ leitura do texto exportado (SaveAsText)

def ler_desenho(arq):
    """{nome: {'tipo', 'secao', 'pai', 'props'}} dos controles e as propriedades da própria tela."""
    linhas = open(arq, encoding='cp1252', errors='replace').read().replace('\r', '').split('CodeBehindForm')[0].split('\n')
    pilha, ctl, tela = [], {}, {}
    i = 0
    while i < len(linhas):
        s = linhas[i].strip()
        if s.endswith('= Begin'):                       # bloco binário/de propriedade: pula inteiro
            prof = 1
            i += 1
            while i < len(linhas) and prof:
                t = linhas[i].strip()
                prof += t.endswith('= Begin') - (t == 'End')
                i += 1
            continue
        if s.startswith('Begin'):
            pilha.append([s[6:] or '?', {}])
        elif s == 'End' and pilha:
            tipo, p = pilha.pop()
            if tipo in TIPOS and 'Name' in p:
                sec = next((t for t, _ in reversed(pilha) if t in SECOES), 'Section')
                secoes = [q.get('Name') for t, q in pilha if t in SECOES]
                pai = next((q.get('Name', '') for t, q in reversed(pilha) if t in ('Page', 'OptionGroup')), '')
                ctl[p['Name']] = {'tipo': tipo, 'secao': SECOES[sec], 'pai': pai, 'props': p}
            elif tipo in ('Form', 'Report'):
                tela = p
        elif pilha:
            m = re.match(r'(\w+) =(.*)', s)
            if m:
                nome, val = m.group(1), m.group(2).strip()
                while i + 1 < len(linhas) and linhas[i + 1].strip().startswith('"') and val.startswith('"'):
                    i += 1
                    val = val[:-1] + linhas[i].strip()[1:]   # string quebrada em várias linhas
                if nome == 'Name':
                    val = val.strip('"')
                if nome not in pilha[-1][1]:
                    pilha[-1][1][nome] = val
        i += 1
    return ctl, tela


def valor(v):
    """Converte o texto do SaveAsText no valor para a automação."""
    if v.startswith('"') and v.endswith('"'):
        return v[1:-1].replace('\\"', '"').replace('\\015\\012', '\r\n')
    if v in ('NotDefault',):
        return None
    if re.fullmatch(r'-?\d+', v):
        return int(v)
    if re.fullmatch(r'-?\d+\.\d+', v):
        return float(v)
    return v


def ler_codigo(arq):
    t = open(arq, encoding='cp1252', errors='replace').read().replace('\r', '')
    return t.split('CodeBehindForm', 1)[1] if 'CodeBehindForm' in t else ''


def procs(codigo):
    """(cabeçalho de declarações, {nome: texto}) do código de um módulo."""
    linhas = [l for l in codigo.split('\n') if not l.startswith('Attribute ')]
    cab, r, atual, buf = [], {}, None, []
    for l in linhas:
        m = re.match(r'\s*(?:Public |Private |Friend )?(?:Static )?(?:Function|Sub|Property (?:Get|Let|Set)) (\w+)', l, re.I)
        if atual is None and m:
            atual, buf = m.group(1).lower() + ('#' + l.split()[2].lower() if ' Property ' in ' ' + l else ''), [l]
            continue
        if atual is not None:
            buf.append(l)
            if re.match(r'\s*End (Function|Sub|Property)\b', l, re.I):
                r[atual] = '\n'.join(buf)
                atual = None
        else:
            cab.append(l)
    return '\n'.join(cab), r


def norm(t):
    return re.sub(r'\s+', ' ', t.lower()).strip()


def mesclar3(o, a, b):
    """Mescla de linhas em 3 vias (o = oficial, a = cliente, b = nova). Devolve (texto, conflito?)."""
    lo, la, lb = o.split('\n'), a.split('\n'), b.split('\n')
    sa = difflib.SequenceMatcher(None, lo, la).get_opcodes()
    mudancas = [(i1, i2, la[j1:j2]) for tag, i1, i2, j1, j2 in sa if tag != 'equal']
    sb = difflib.SequenceMatcher(None, lo, lb).get_opcodes()
    mb = [(i1, i2) for tag, i1, i2, j1, j2 in sb if tag != 'equal']
    conflito = any(not (a2 < b1 or b2 < a1) for a1, a2, _ in mudancas for b1, b2 in mb)
    if conflito:
        return a, True
    # aplica as mudanças do cliente sobre a nova, mapeando posições do oficial para a nova
    mapa = {}
    for tag, i1, i2, j1, j2 in sb:
        if tag == 'equal':
            for k in range(i2 - i1):
                mapa[i1 + k] = j1 + k
    res = list(lb)
    for i1, i2, novas in sorted(mudancas, key=lambda x: -x[0]):
        ini = mapa.get(i1, mapa.get(i1 - 1, -1) + 1) if i1 < len(lo) else len(res)
        fim = mapa.get(i2 - 1, ini - 1) + 1 if i2 > i1 else ini
        res[ini:fim] = novas
    return '\n'.join(res), False


# ------------------------------------------------------------------ Access 2003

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


def aplicar_desenho(app, obj, nome_obj, relatorio, A, O, NV=None):
    ca, ta = ler_desenho(A)
    co, to = ler_desenho(O)
    cn, tn = ler_desenho(NV) if NV else ({}, {})
    falhas, conflitos_prop = [], []
    # propriedades da tela que o cliente mudou
    for p, v in ta.items():
        if p in NAO_COPIAR or to.get(p) == v or p in ('Width', 'Left', 'Top', 'Right', 'Bottom', 'OrderBy', 'OrderByOn', 'Filter', 'FilterOn'):
            continue
        if tn and tn.get(p) != to.get(p):
            conflitos_prop.append('tela.' + p)            # a versão nova também mudou: fica a dela
            continue
        try:
            setattr(obj, p, valor(v))
        except Exception:
            falhas.append('tela.' + p)
    if ta.get('Width') and ta.get('Width') != to.get('Width'):
        try:
            obj.Width = max(int(obj.Width), int(ta['Width']))
        except Exception:
            pass
    existe = set()
    for i in range(obj.Controls.Count):
        existe.add(obj.Controls(i).Name.lower())
    criar = app.CreateReportControl if relatorio else app.CreateControl
    # equivalentes: controle da nova com o mesmo tipo e a mesma legenda (ou o mesmo campo) que o novo do cliente
    alvo = {}
    for i in range(obj.Controls.Count):
        x = obj.Controls(i)
        for prop in ('Caption', 'ControlSource'):
            try:
                v = norm(str(getattr(x, prop) or '')).replace('&', '')
                if v:
                    alvo.setdefault((x.ControlType, prop, v), x.Name)
            except Exception:
                pass
    equivalentes = {}
    for n in [n for n in ca if n not in co]:
        c = ca[n]
        # só botões: mesma ação com outro nome (ex.: navegação que a versão nova também criou). Campos repetidos de propósito
        # (segunda via num relatório) não contam como equivalentes.
        if c['tipo'] not in ('CommandButton', 'ToggleButton'):
            continue
        v = c['props'].get('Caption')
        if v:
            v = norm(str(valor(v))).replace('&', '')
            e = alvo.get((TIPOS.get(c['tipo']), 'Caption', v))
            if e and e.lower() != n.lower():
                equivalentes[n] = e
    EQUIV.update(equivalentes)
    novos = [n for n in ca if n not in co and n not in equivalentes]
    # pais primeiro (abas/páginas/grupos), depois o resto
    novos.sort(key=lambda n: 0 if ca[n]['tipo'] in ('Tab', 'Page', 'OptionGroup') else 1)
    criados = 0
    # página de aba não se cria (CreateControl recusa): a página da nova que o cliente não tem, na mesma ordem,
    # recebe o título da página do cliente (Trator: Página727/728 -> "Dados Produtos"/"Fornecedor")
    paginas_nova = [obj.Controls(i).Name for i in range(obj.Controls.Count)
                    if obj.Controls(i).ControlType == 124 and obj.Controls(i).Name not in ca]
    for n in [x for x in novos if ca[x]['tipo'] == 'Page']:
        if paginas_nova and not SIMULAR:
            alvo = paginas_nova.pop(0)
            obj.Controls(alvo).Caption = ca[n]['props'].get('Caption') or n
            log(f'  página {alvo} recebeu o título "{obj.Controls(alvo).Caption}" (página {n} do cliente)')
        existe.add(n.lower())
    for n in novos:
        c = ca[n]
        if n.lower() in existe:
            continue
        p = c['props']
        pai = c['pai'] if c['pai'].lower() in existe else ''
        if SIMULAR:
            criados += 1
            CRIARIA.append(n)
            continue
        ctl = None
        for pai_tentativa in dict.fromkeys([pai, '']):  # rótulo dentro de grupo de opções: o 2003 recusa; vai solto na seção
            try:
                ctl = criar(nome_obj, TIPOS[c['tipo']], c['secao'], pai_tentativa, '', int(p.get('Left', 0)),
                            int(p.get('Top', 0)), int(p.get('Width', 0)) or -1, int(p.get('Height', 0)) or -1)
                ctl.Name = n
                break
            except Exception as e:
                erro = e
        if ctl is None:
            falhas.append(f'criar {n}: {str(erro)[:220]}')
            continue
        existe.add(n.lower())
        criados += 1
        for k, v in p.items():
            if k in NAO_COPIAR or k in ('Left', 'Top', 'Width', 'Height'):
                continue
            vv = valor(v)
            if vv is None:
                continue
            try:
                setattr(ctl, k, vv)
            except Exception:
                falhas.append(f'{n}.{k}')
    # propriedades que o cliente mudou em controles do oficial
    mudados = 0
    for n, c in ca.items():
        if n not in co or n.lower() not in existe:
            continue
        po = co[n]['props']
        pn_ = cn.get(n, {}).get('props') if cn else None
        for k, v in c['props'].items():
            if k in NAO_COPIAR or po.get(k) == v:
                continue
            if pn_ is not None and pn_.get(k) != po.get(k):
                conflitos_prop.append(f'{n}.{k}')         # a versão nova também mudou: fica a dela
                continue
            vv = valor(v)
            if vv is None:
                continue
            if SIMULAR:
                mudados += 1
                continue
            try:
                setattr(obj.Controls(n), k, vv)
                mudados += 1
            except Exception:
                falhas.append(f'{n}.{k}')
    # controles que o cliente tirou: escondidos (se a nova ainda tem)
    escondidos = [n for n in co if n not in ca and n.lower() in existe]
    for n in escondidos if not SIMULAR else []:
        try:
            obj.Controls(n).Visible = False
        except Exception:
            falhas.append(f'esconder {n}')
    # o Access alarga grupo/aba/retângulo sozinho ao receber controles dentro, e com isso alarga a tela
    # (Trator: grupo Classificacao foi a 11.668 twips e a Cotação a 26.730, com faixa branca à direita): devolve as medidas
    # do cliente aos contêineres e depois a largura da tela (só dá para encolher a tela depois dos controles)
    if not SIMULAR:
        for n, c in ca.items():
            if c['tipo'] in ('OptionGroup', 'TabCtl', 'Rectangle') and n.lower() in existe and c['props'].get('Width'):
                try:
                    ctl = obj.Controls(n)
                    if int(ctl.Width) > int(c['props']['Width']):
                        ctl.Width = int(c['props']['Width'])
                except Exception:
                    pass
        if ta.get('Width'):
            alvo = max(int(ta['Width']), int(tn.get('Width', 0) or 0)) if NV is not None else int(ta['Width'])
            try:
                if int(obj.Width) > alvo:
                    obj.Width = alvo
            except Exception:
                pass
    if conflitos_prop:
        log(f'  {len(conflitos_prop)} propriedades mudadas pelos dois (ficou a da versão nova): ' + ', '.join(conflitos_prop[:15]))
    if equivalentes:
        log('  equivalentes na nova (não recriados): ' + ', '.join(f'{k}={v}' for k, v in equivalentes.items()))
    if SIMULAR and CRIARIA:
        log('  criaria: ' + ', '.join(CRIARIA[-criados:])[:400])
    log(f'  desenho: {criados} controles criados, {mudados} propriedades do cliente aplicadas, {len(escondidos)} escondidos'
        + (f'; {len(falhas)} não aplicadas: {", ".join(falhas[:12])}' if falhas else ''))
    return falhas


def aplicar_codigo(obj, A, O):
    ca, co = ler_codigo(A), ler_codigo(O)
    if not ca.strip() and not co.strip():
        return []
    if not obj.HasModule:
        obj.HasModule = True
    mod = obj.Module
    atual = mod.Lines(1, mod.CountOfLines) if mod.CountOfLines else ''
    cab_n, pn = procs(atual.replace('\r', ''))
    cab_a, pa = procs(ca)
    _, po = procs(co)
    conflitos, entrou, mesclou = [], 0, 0
    final = dict(pn)
    for k, txt in pa.items():
        ctl_proc = k.rsplit('_', 1)[0]
        if any(ctl_proc == e.lower() for e in EQUIV):
            continue                                  # evento de controle que a nova já tem (equivalente)
        o, b = po.get(k), pn.get(k)
        if o is not None and norm(o) == norm(txt):
            continue                                  # cliente não mexeu
        if b is None or (o is not None and norm(o) == norm(b)):
            final[k] = txt                            # só o cliente mexeu (ou procedimento novo)
            entrou += 1
            continue
        if o is None:                                 # cliente e nova criaram com o mesmo nome
            conflitos.append(k)
            # fica o da versão nova (retrocompatibilidade); o do cliente vai comentado ao lado para enxertar à mão
            final[k] = b + "\n'" + MARCA + ": CONFERIR — versão do cliente (os dois criaram este procedimento):\n" + \
                '\n'.join("'" + x for x in txt.split('\n'))
            continue
        m, conf = mesclar3(o, txt, b)
        if conf:
            conflitos.append(k)
            # nunca trocar o da versão nova pelo do cliente: apaga recurso da Softcom e pode não compilar
            # (PesquisaPreco do Trator, 23/11/2026). Fica o da nova; o do cliente comentado para enxertar à mão.
            m = b + "\n'" + MARCA + ": CONFERIR — versão do cliente (o cliente e a Softcom mudaram este procedimento):\n" + \
                '\n'.join("'" + x for x in txt.split('\n'))
        else:
            mesclou += 1
        final[k] = m
    # declarações do cliente que a nova não tem (variáveis de módulo, Declare)
    extra = [l for l in cab_a.split('\n') if l.strip() and norm(l) not in {norm(x) for x in cab_n.split('\n')}
             and not l.strip().lower().startswith('option ')]
    novo = cab_n.rstrip() + ('\n' + "'" + MARCA + ": declarações do sistema antigo\n" + '\n'.join(extra) if extra else '') + '\n\n' + \
        '\n\n'.join(final[k] for k in final)
    if norm(novo) != norm(atual) and not SIMULAR:
        mod.DeleteLines(1, mod.CountOfLines)
        mod.AddFromString(novo.replace('\r', '').replace('\n', '\r\n'))
    log(f'  código: {entrou} procedimentos do cliente, {mesclou} mesclados, {len(conflitos)} para conferir'
        + (f' ({", ".join(conflitos[:8])})' if conflitos else ''))
    return conflitos


SIMULAR = '--simular' in sys.argv
EQUIV, CRIARIA = {}, []
front = os.path.abspath(sys.argv[1])
plano = json.load(open(sys.argv[2], encoding='utf-8'))


def processar(p):
    """Uma sessão do Access 2003 por objeto: uma tela que trava não derruba as outras."""
    nome, rel = p['objeto'], p.get('tipo') == 'relatório'
    log(('relatório ' if rel else 'tela ') + nome)
    proc = subprocess.Popen([ACCESS, '/NOSTARTUP', front], startupinfo=tela5.inicio())
    tela5.vigiar(proc.pid)  # tela 5, sem roubar o foco
    ok = True
    try:
        app = None
        for _ in range(120):
            time.sleep(1)
            app = do_rot(front)
            if app is not None:
                break
        time.sleep(4)
        app.DoCmd.SetWarnings(False)
        existe = app.CurrentProject.AllReports if rel else app.CurrentProject.AllForms
        try:
            existe.Item(nome)
        except Exception:
            log('  não existe na versão nova: entra inteiro (importar pelo Access 2003)')
            app.Quit(2)
            return 'importar'
        try:
            if rel:
                app.DoCmd.OpenReport(nome, 1)
                obj = app.Reports(nome)
            else:
                app.DoCmd.OpenForm(nome, 1)
                obj = app.Forms(nome)
            aplicar_desenho(app, obj, nome, rel, p['cliente'], p['oficial'], p.get('nova'))
            if p.get('codigo', True):
                aplicar_codigo(obj, p['cliente'], p['oficial'])
            else:
                log('  código: mantido o da versão nova (plano)')
            app.DoCmd.Close(3 if rel else 2, nome, 2 if SIMULAR else 1)
        except Exception as e:
            ok = False
            log('  ERRO', str(e)[:200])
        EQUIV.clear()
        try:
            app.Quit(2 if SIMULAR else 1)
        except Exception:
            pass
    finally:
        tela5.encerrar(proc)
        time.sleep(2)
    return 'ok' if ok else 'erro'


resultado = {}
for p in plano:
    resultado[p['objeto']] = processar(p)
log('RESUMO: ' + ', '.join(f'{k}={v}' for k, v in resultado.items() if v != 'ok'))
sys.exit(1 if 'erro' in resultado.values() else 0)
