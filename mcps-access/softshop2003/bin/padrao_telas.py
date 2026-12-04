"""Padrão visual das telas do SOFTSHOP: tira o perfil da versão oficial, mapeia as telas fora do padrão e gera o plano de
ajuste para o desenho2003.py (que grava pelo Access 2003).
Uso:
  python -I padrao_telas.py perfil <pasta de textos da oficial> <padrao.json>
  python -I padrao_telas.py mapa   <padrao.json> <pasta de textos> <saida.md> [--telas=lista.txt] [--plano=plano.json] [--json=mapa.json]
A pasta de textos é a saída do SaveAsText (arquivos tela.<nome>.<hash>.txt do Importador, ou <nome>.txt do exportar2003.py).
O plano só mexe no que é seguro: alinhar linha/coluna (diferença até 60 twips), igualar altura/fonte dos botões de uma
mesma linha, espaçar botões por igual, trocar fonte e cor fora da paleta pela mais próxima da oficial. Nunca muda a
largura da tela (tela mais larga continua mais larga) nem a ordem do Tab."""
import collections
import json
import os
import re
import sys

TIPOS = ('Label', 'TextBox', 'ComboBox', 'ListBox', 'CommandButton', 'CheckBox', 'OptionGroup', 'Rectangle', 'Line',
         'Subform', 'ToggleButton', 'Image', 'TabCtl')
SECOES = ('FormHeader', 'Section', 'FormFooter', 'PageHeader', 'PageFooter', 'ReportHeader', 'ReportFooter',
          'BreakHeader', 'BreakFooter')
PROPS = ('FontName', 'FontSize', 'FontWeight', 'ForeColor', 'BackColor', 'BorderColor', 'SpecialEffect', 'BackStyle')
CORES = ('ForeColor', 'BackColor', 'BorderColor')
CAMPOS = ('TextBox', 'ComboBox', 'ListBox', 'CheckBox', 'CommandButton', 'ToggleButton')
TOL = 60  # twips: diferença até isso é desalinhamento; acima é intenção do desenho
MIN = 8  # twips: abaixo disso não aparece na tela (1 pixel = 15 twips)
COR_PERTO = 30  # distância RGB: tom quase igual ao da paleta é unificado; mais longe é cor com significado (só aviso)
LINHA = ('Label', 'TextBox', 'ComboBox', 'CheckBox', 'CommandButton', 'ToggleButton')
FONTE_PROPRIA = re.compile(r'UPC|EAN|code|barra|bar ?code|3 of 9|wingdings|webdings|symbol|marlett|cpi', re.I)


def valor(v):
    v = v.strip()
    if v.startswith('"'):
        return v.strip('"')
    if v == 'NotDefault':
        return True
    try:
        return int(v)
    except ValueError:
        return v


def ler(arq):
    """{'largura', 'secoes': {idx: (tipo, props)}, 'controles': [...]} da parte de desenho do texto."""
    texto = open(arq, encoding='cp1252', errors='replace').read().replace('\r', '')
    texto = texto.split('CodeBehindForm')[0].split('CodeBehindReport')[0]
    tipo_obj = 'relatório' if re.search(r'^Begin Report', texto, re.M) else 'tela'
    pilha, padroes, secoes, ctls, largura, n_sec = [], {}, {}, [], 0, -1
    for l in texto.split('\n'):
        s = l.strip()
        if not s or s.startswith('0x') or s.startswith('"'):
            continue
        if s.endswith('= Begin'):
            pilha.append(['=', {}])
        elif s == 'Begin':
            pilha.append(['', {}])
        elif s.startswith('Begin '):
            tipo = s[6:].strip()
            if tipo in SECOES:
                n_sec += 1
            pilha.append([tipo, {}])
        elif s == 'End':
            if not pilha:
                continue
            tipo, p = pilha.pop()
            if tipo in ('Form', 'Report'):
                largura = p.get('Width', 0)
            elif tipo in SECOES:
                secoes[n_sec] = (tipo, p)
            elif tipo in TIPOS:
                if 'Name' not in p:  # bloco de padrões da tela (antes das seções)
                    padroes[tipo] = p
                    continue
                pai = next((q.get('Name', '') for t, q in reversed(pilha) if t in ('OptionGroup', 'Page', 'TabCtl')), '')
                rotulo_de = next((q.get('Name', '') for t, q in reversed(pilha) if t in CAMPOS), '')
                pagina = next((q.get('Name', '') for t, q in reversed(pilha) if t == 'Page'), '')
                ctls.append({'tipo': tipo, 'secao': n_sec, 'pai': pai, 'pagina': pagina,
                             'rotulo_de': rotulo_de if tipo == 'Label' else '',
                             'p': {**padroes.get(tipo, {}), **p}})
        elif pilha and ' =' in s:
            k, v = s.split(' =', 1)
            if pilha[-1][0] != '=':
                pilha[-1][1][k.strip()] = valor(v)
    return {'tipo': tipo_obj, 'largura': largura, 'secoes': secoes, 'controles': ctls}


def arquivos(pasta):
    for f in sorted(os.listdir(pasta)):
        m = re.match(r'^(?:tela|relatório|relatorio)\.(.+)\.[0-9a-f]{6}\.txt$', f) or re.match(r'^(.+)\.txt$', f)
        if m and not f.startswith(('consulta.', 'módulo.', 'macro.')):
            yield m.group(1), os.path.join(pasta, f)


def rgb(v):
    return '#%02X%02X%02X' % (v & 255, (v >> 8) & 255, (v >> 16) & 255) if isinstance(v, int) and v >= 0 else str(v)


def perfil(pasta, saida):
    cont = collections.defaultdict(collections.Counter)
    n = 0
    for nome, arq in arquivos(pasta):
        t = ler(arq)
        n += 1
        for c in t['controles']:
            for k in PROPS + ('Height',):
                cont[t['tipo'] + ':' + c['tipo'] + '.' + k][str(c['p'].get(k, '(padrão)'))] += 1
        for tipo, p in t['secoes'].values():
            cont[t['tipo'] + ':' + tipo + '.BackColor'][str(p.get('BackColor', '(padrão)'))] += 1
    out = {'telas': n, 'props': {}}
    for k, c in sorted(cont.items()):
        tot = sum(c.values())
        out['props'][k] = [[v, q, round(100 * q / tot, 2)] for v, q in c.most_common(12)]
    json.dump(out, open(saida, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('perfil de', n, 'telas/relatórios ->', saida)


def comum(padrao, chave, minimo=1.0):
    """Valores da oficial com pelo menos `minimo`% de uso naquele tipo.propriedade."""
    return {v for v, q, pc in padrao['props'].get(chave, []) if pc >= minimo}


def cor_proxima(v, permitidas):
    alvo = [int(x) for x in permitidas if x.lstrip('-').isdigit() and int(x) >= 0]
    if not alvo or not isinstance(v, int) or v < 0:
        return None
    f = lambda c: (c & 255, (c >> 8) & 255, (c >> 16) & 255)
    a = f(v)
    return min(alvo, key=lambda c: sum((x - y) ** 2 for x, y in zip(f(c), a)))


def caixa(c):
    p = c['p']
    return p.get('Left', 0), p.get('Top', 0), p.get('Width', 0), p.get('Height', 0)


def visivel(c):
    return c['p'].get('Visible', None) is not True  # "Visible = NotDefault" = escondido


def analisar(t, padrao):
    """Lista de (regra, controle, detalhe, correções {controle: {prop: valor}})."""
    achados = []
    ctls = [c for c in t['controles'] if visivel(c)]
    # controle que cobre outros (fundo da linha, ex.: "back" das listas contínuas) não é âncora nem conta sobreposição
    dentro = lambda a, b: a is not b and caixa(a)[0] <= caixa(b)[0] and caixa(a)[1] <= caixa(b)[1] and         caixa(a)[0] + caixa(a)[2] >= caixa(b)[0] + caixa(b)[2] and caixa(a)[1] + caixa(a)[3] >= caixa(b)[1] + caixa(b)[3]
    fundos = {id(a) for a in ctls if sum(1 for b in ctls if a['secao'] == b['secao'] and dentro(a, b)) >= 2}
    # 1. fonte e cor fora da paleta da oficial
    for c in ctls:
        nome = c['p']['Name']
        for k in PROPS:
            if k not in c['p']:
                continue
            v = c['p'][k]
            chave = t['tipo'] + ':' + c['tipo'] + '.' + k
            ok = comum(padrao, chave)
            if not ok or str(v) in ok:
                continue
            if k in CORES:
                novo = cor_proxima(v, ok)
                if novo is None:
                    continue
                dist = sum((((v >> s_) & 255) - ((novo >> s_) & 255)) ** 2 for s_ in (0, 8, 16)) ** .5
                if dist <= COR_PERTO:
                    achados.append(('cor', nome, f'{c["tipo"]}.{k} {rgb(v)} -> {rgb(novo)} (tom quase igual)', {nome: {k: novo}}))
                else:
                    achados.append(('aviso', nome, f'{c["tipo"]}.{k} {rgb(v)}: cor própria (significado?), conferir', {}))
            elif k == 'FontName' and not FONTE_PROPRIA.search(str(v)):
                # só aviso: trocar a fonte muda a largura do texto e pode cortar o campo
                novo = next(v2 for v2, _, _ in padrao['props'][chave] if v2 != '(padrão)')
                achados.append(('aviso', nome, f'{c["tipo"]}.FontName {v} (padrão {novo}), conferir', {}))
            elif k == 'FontSize':
                achados.append(('aviso', nome, f'{c["tipo"]}.FontSize {v} incomum, conferir', {}))
    # 2. linhas e colunas quase alinhadas, por seção e pai
    grupos = collections.defaultdict(list)
    for c in ctls:
        if c['tipo'] not in LINHA or caixa(c)[3] > 600 or id(c) in fundos:
            continue
        grupos[(c['secao'], c['pai'])].append(c)
    for lista in grupos.values():
        usados = set()
        for c in sorted(lista, key=lambda x: (caixa(x)[1], caixa(x)[0])):
            if id(c) in usados:
                continue
            l, tp, w, h = caixa(c)
            linha = [d for d in lista if id(d) not in usados and abs(caixa(d)[1] + caixa(d)[3] / 2 - (tp + h / 2)) <= TOL]
            for d in linha:
                usados.add(id(d))
            if len(linha) < 2:
                continue
            # âncora: o campo mais comum da linha (caixa/combo), senão o primeiro
            ancora = next((d for d in linha if d['tipo'] in ('TextBox', 'ComboBox')), linha[0])
            al, at, aw, ah = caixa(ancora)
            centro = at + ah / 2
            for d in linha:
                dl, dt, dw, dh = caixa(d)
                novo = max(0, at if dh == ah else round(centro - dh / 2))
                if MIN <= abs(dt - novo) <= TOL:
                    achados.append(('linha', d['p']['Name'], f'Top {dt} -> {novo} (alinhar com {ancora["p"]["Name"]})',
                                    {d['p']['Name']: {'Top': novo}}))
            # botões da mesma linha: mesma altura, mesma fonte, espaço igual
            bts = sorted([d for d in linha if d['tipo'] in ('CommandButton', 'ToggleButton')], key=lambda x: caixa(x)[0])
            if len(bts) >= 2:
                alt = collections.Counter(caixa(b)[3] for b in bts).most_common(1)[0][0]
                fs = collections.Counter(b['p'].get('FontSize', 8) for b in bts).most_common(1)[0][0]
                for b in bts:
                    corr = {}
                    if caixa(b)[3] != alt and abs(caixa(b)[3] - alt) <= 3 * TOL:
                        corr['Height'] = alt
                        corr['Top'] = bts[0]['p'].get('Top', 0) if caixa(bts[0])[3] == alt else caixa(b)[1]
                    if b['p'].get('FontSize', 8) != fs:
                        corr['FontSize'] = fs
                    if corr:
                        achados.append(('botão', b['p']['Name'], 'botão da linha: ' + ', '.join(f'{k}={v}' for k, v in corr.items()),
                                        {b['p']['Name']: corr}))
                vaos = [caixa(b2)[0] - (caixa(b1)[0] + caixa(b1)[2]) for b1, b2 in zip(bts, bts[1:])]
                if all(0 <= v <= 600 for v in vaos) and max(vaos) - min(vaos) > TOL:
                    vao = sorted(vaos)[len(vaos) // 2]
                    x = caixa(bts[0])[0] + caixa(bts[0])[2]
                    for b in bts[1:]:
                        x += vao
                        if b['p'].get('Left') != x:
                            achados.append(('botão', b['p']['Name'], f'espaço entre botões {vaos} -> {vao}', {b['p']['Name']: {'Left': x}}))
                        x += caixa(b)[2]
        # colunas: mesmo tipo empilhado com Left quase igual
        por_tipo = collections.defaultdict(list)
        for c in lista:
            por_tipo[c['tipo']].append(c)
        for tipo, cs in por_tipo.items():
            usados = set()
            for c in cs:
                if id(c) in usados:
                    continue
                col = [d for d in cs if abs(caixa(d)[0] - caixa(c)[0]) <= TOL]
                if len(col) < 3:
                    continue
                for d in col:
                    usados.add(id(d))
                alvo = collections.Counter(caixa(d)[0] for d in col).most_common(1)[0][0]
                for d in col:
                    if abs(caixa(d)[0] - alvo) >= MIN:
                        achados.append(('coluna', d['p']['Name'], f'Left {caixa(d)[0]} -> {alvo} (coluna de {len(col)} {tipo})',
                                        {d['p']['Name']: {'Left': alvo}}))
    # 3. só aviso: fora da largura e campos sobrepostos
    for c in ctls:
        l, tp, w, h = caixa(c)
        if t['largura'] and c['tipo'] != 'Line' and l + w > t['largura'] + 15:
            achados.append(('aviso', c['p']['Name'], f'passa da largura da tela ({l + w} > {t["largura"]})', {}))
    # borda de quadro/linha passando por cima de um controle (ex.: "Venda Fracionada" cortado pela borda do quadro Medidas)
    quadros = [c for c in ctls if c['tipo'] in ('Rectangle', 'OptionGroup')]
    linhas = [c for c in ctls if c['tipo'] == 'Line']
    for c in ctls:
        if c['tipo'] in ('Rectangle', 'OptionGroup', 'Line', 'Subform', 'TabCtl', 'Image') or id(c) in fundos:
            continue
        l, tp, w, h = caixa(c)
        if w <= 0 or h <= 0:
            continue
        for q in quadros:
            if q['secao'] != c['secao'] or q['pagina'] != c['pagina'] or q['p']['Name'] == c['pai']:
                continue
            ql, qt, qw, qh = caixa(q)
            for borda in (qt, qt + qh):  # borda horizontal cortando o controle (folga de 30 twips)
                if tp + 30 < borda < tp + h - 30 and l < ql + qw and l + w > ql:
                    achados.append(('borda', c['p']['Name'], f'a borda de {q["p"]["Name"]} corta o controle (y={borda})', {}))
            for borda in (ql, ql + qw):
                if l + 30 < borda < l + w - 30 and tp < qt + qh and tp + h > qt:
                    achados.append(('borda', c['p']['Name'], f'a borda de {q["p"]["Name"]} corta o controle (x={borda})', {}))
        for ln in linhas:
            if ln['secao'] != c['secao'] or ln['pagina'] != c['pagina']:
                continue
            xl, yl, wl, hl = caixa(ln)
            if hl == 0 and tp + 30 < yl < tp + h - 30 and xl < l + w and xl + wl > l:
                achados.append(('borda', c['p']['Name'], f'a linha {ln["p"]["Name"]} passa por cima (y={yl})', {}))
            if wl == 0 and l + 30 < xl < l + w - 30 and yl < tp + h and yl + hl > tp:
                achados.append(('borda', c['p']['Name'], f'a linha {ln["p"]["Name"]} passa por cima (x={xl})', {}))
    campos = [c for c in ctls if c['tipo'] in CAMPOS and t['tipo'] == 'tela' and id(c) not in fundos]
    for i, a in enumerate(campos):
        for b in campos[i + 1:]:
            if a['secao'] != b['secao'] or a['pai'] != b['pai']:
                continue
            al, at, aw, ah = caixa(a)
            bl, bt, bw, bh = caixa(b)
            if min(al + aw, bl + bw) - max(al, bl) > 30 and min(at + ah, bt + bh) - max(at, bt) > 30:
                achados.append(('aviso', a['p']['Name'], f'sobrepõe {b["p"]["Name"]}', {}))
    return achados


def mapa(arq_padrao, pasta, saida, telas=None, plano=None, saida_json=None):
    padrao = json.load(open(arq_padrao, encoding='utf-8'))
    linhas, passos, resumo = [], [], {}
    for nome, arq in arquivos(pasta):
        if telas is not None and nome not in telas:
            continue
        try:
            t = ler(arq)
        except Exception as e:
            linhas.append(f'| {nome} | erro ao ler: {e} | | |')
            continue
        if t['tipo'] != 'tela':  # relatório: layout de impressão, fica fora
            continue
        ach = analisar(t, padrao)
        cont = collections.Counter(a[0] for a in ach)
        resumo[nome] = dict(cont)
        if not ach:
            continue
        linhas.append(f'| {nome} | {len(t["controles"])} | ' + ', '.join(f'{k} {v}' for k, v in cont.most_common()) + ' | '
                      + '; '.join(f'{a[1]}: {a[2]}' for a in ach[:4]).replace('|', '/') + (' …' if len(ach) > 4 else '') + ' |')
        corr = collections.defaultdict(dict)
        for _, _, _, c in ach:
            for ctl, props in c.items():
                corr[ctl].update(props)
        if corr:
            passos.append({'objeto': nome, 'tipo': t['tipo'],
                           'controle_props': dict(corr)})
    fora = sum(1 for v in resumo.values() if v)
    md = ['# Telas fora do padrão visual', '',
          f'Comparadas com o perfil da oficial ({padrao["telas"]} telas/relatórios): fonte e cor fora da paleta, '
          f'linha/coluna quase alinhada (até {TOL} twips), botões da mesma linha com altura/fonte/espaço diferentes, '
          'controle além da largura e campos sobrepostos.', '',
          f'Analisadas: **{len(resumo)}**; fora do padrão: **{fora}**.', '',
          '| Tela/relatório | Controles | Achados | Exemplos |', '|---|---|---|---|'] + linhas
    open(saida, 'w', encoding='utf-8').write('\n'.join(md) + '\n')
    if plano:
        json.dump(passos, open(plano, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if saida_json:
        json.dump(resumo, open(saida_json, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'{len(resumo)} analisadas, {fora} fora do padrão, {len(passos)} com ajuste no plano ->', saida)


def autoteste():
    """python -I padrao_telas.py teste: tela sintética com linha torta, fundo de linha e fonte de código de barras."""
    import tempfile
    def ctl(tipo, nome, l, t, w, h, extra=()):
        return [f'Begin {tipo}', f'Left ={l}', f'Top ={t}', f'Width ={w}', f'Height ={h}', f'Name ="{nome}"', *extra, 'End']
    linhas = (['Version =20', 'Begin Form', 'Width =6000', 'Begin', 'Begin Section', 'Height =2000', 'Begin']
              + ctl('TextBox', 'back', 0, 0, 6000, 400)
              + ctl('TextBox', 'A', 100, 50, 1000, 255) + ctl('TextBox', 'B', 1200, 70, 1000, 255)
              + ctl('TextBox', 'C', 2300, 50, 1000, 255, ['FontName ="UPCEANM"'])
              + ['End', 'End', 'End', 'End'])
    txt = chr(10).join(linhas)
    arq = os.path.join(tempfile.mkdtemp(), 'T.txt')
    open(arq, 'w', encoding='cp1252').write(txt)
    t = ler(arq)
    assert t['tipo'] == 'tela' and len(t['controles']) == 4, t
    padrao = {'telas': 1, 'props': {'tela:TextBox.FontName': [['Tahoma', 9, 90.0]]}}
    ach = analisar(t, padrao)
    assert ('linha', 'B') in {(a[0], a[1]) for a in ach} and any(a[3] == {'B': {'Top': 50}} for a in ach), ach
    assert not any(a[1] == 'back' and a[0] == 'linha' for a in ach), ach  # fundo não se move
    assert not any(a[1] == 'C' and 'FontName' in a[2] for a in ach), ach  # fonte de código de barras fica
    print('autoteste ok')


if __name__ == '__main__':
    if sys.argv[1] == 'teste':
        autoteste()
    elif sys.argv[1] == 'perfil':
        perfil(sys.argv[2], sys.argv[3])
    else:
        op = dict(a[2:].split('=', 1) for a in sys.argv[5:] if a.startswith('--'))
        telas = set(l.strip() for l in open(op['telas'], encoding='utf-8') if l.strip()) if 'telas' in op else None
        mapa(sys.argv[2], sys.argv[3], sys.argv[4], telas, op.get('plano'), op.get('json'))
