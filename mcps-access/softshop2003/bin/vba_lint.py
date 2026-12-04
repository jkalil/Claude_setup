"""Confere o VBA de um front SOFTSHOP sem abrir o Access, pelo texto exportado (cache do Importador: pasta com indice.txt e obj/).
Pega o que a compilação do 2003 NÃO pega e quebra em uso (erro 2465/7874/2102 na hora), mais o que sobra de uma mesclagem:
  - ref        Me!x / Me("x") / Forms!Tela!x apontando para controle que a tela não tem (nem aparece no desenho dela);
  - objeto     DoCmd.OpenForm/OpenReport/OpenQuery, Forms!X e DLookup/DSum/DCount/... ("...", "Dominio") com objeto que não existe;
  - duplicado  procedimento com o mesmo nome duas vezes no módulo (sobra de mesclagem);
  - conferir   marcas "CONFERIR" deixadas pelo modulos3.py/recriar2003.py;
  - stop       Stop esquecido;
  - engole     On Error Resume Next sem volta (On Error GoTo) num procedimento que grava (Execute/RunSQL/.Update/.AddNew);
  - explicit   módulo sem Option Explicit.
Uso: python -I vba_lint.py <pasta do cache do front> <saida.md> [--objetos=lista.txt] [--json=saida.json] [--base=oficial.json]
     --base: json da conferência da versão oficial; mostra só o que a migração/customização trouxe de novo.
Inspirado nas inspeções do Rubberduck (UnhandledOnErrorResumeNext, OptionExplicit, StopKeyword), focado no SOFTSHOP."""
import collections
import json
import os
import re
import sys

PROC = re.compile(r'^\s*(?:Public\s+|Private\s+|Friend\s+)?(?:Static\s+)?(Sub|Function|Property\s+(?:Get|Let|Set))\s+(\w+)', re.I)
FIM = re.compile(r'^\s*End\s+(Sub|Function|Property)\b', re.I)
NOME = r'(?:\[([^\]]+)\]|(\w+))'
REF_ME = re.compile(r'\bMe\s*(?:!\s*' + NOME + r'|\(\s*"([^"]+)"\s*\)|\.Controls\s*\(\s*"([^"]+)"\s*\))', re.I)
REF_FORMS = re.compile(r'\bForms\s*(?:!\s*' + NOME + r'|\(\s*"([^"]+)"\s*\))\s*(?:!\s*' + NOME + r'|\.Controls\s*\(\s*"([^"]+)"\s*\))?', re.I)
ABRIR = re.compile(r'DoCmd\.(OpenForm|OpenReport|OpenQuery)\s*\(?\s*"([^"]+)"', re.I)
DOMINIO = re.compile(r'\bD(?:Lookup|Sum|Count|Max|Min|First|Last|Avg)\s*\(\s*"[^"]*"\s*,\s*"([^"]+)"', re.I)
GRAVA = re.compile(r'\.Execute\b|RunSQL|\.Update\b|\.AddNew\b|\.Delete\b', re.I)
TIPO_ABRIR = {'openform': 'tela', 'openreport': 'relatório', 'openquery': 'consulta'}


def carregar(pasta):
    """{(tipo, nome): arquivo} pelo indice.txt do cache do Importador."""
    objs = {}
    for l in open(os.path.join(pasta, 'indice.txt'), encoding='utf-8-sig'):
        c = l.rstrip('\n').split('\t')
        if l.startswith('#') or len(c) < 3:
            continue
        objs[(c[0], c[1])] = os.path.join(pasta, 'obj', c[2])
    return objs


def partes(arq):
    """(desenho, código) de um texto do SaveAsText."""
    t = open(arq, encoding='cp1252', errors='replace').read().replace('\r', '')
    for marca in ('CodeBehindForm', 'CodeBehindReport'):
        if marca in t:
            d, c = t.split(marca, 1)
            return d, c
    if re.match(r'\s*(Version =|Begin (Form|Report))', t):  # tela/relatório sem código
        return t, ''
    return '', t


def sem_comentario(l):
    """Linha sem o comentário (fora de string)."""
    dentro = False
    for i, ch in enumerate(l):
        if ch == '"':
            dentro = not dentro
        elif ch == "'" and not dentro:
            return l[:i]
    return l


def controles(desenho):
    return set(re.findall(r'^\s*Name ="([^"]+)"', desenho, re.M))


def analisar(objs, filtro=None):
    nomes = collections.defaultdict(set)
    for tipo, nome in objs:
        nomes[tipo].add(nome.lower())
    dominios = nomes['consulta'] | nomes['tabela vinculada'] | nomes['tabela local'] | nomes['tabelavinculada'] | nomes['tabelalocal']
    telas = {n: a for (t, n), a in objs.items() if t == 'tela'}
    cache_ctl = {}

    def ctl_de(tela):
        a = telas.get(tela) or next((v for k, v in telas.items() if k.lower() == tela.lower()), None)
        if a is None:
            return None
        if a not in cache_ctl:
            d, _ = partes(a)
            cache_ctl[a] = (controles(d), d.lower())
        return cache_ctl[a]

    achados = []
    for (tipo, nome), arq in sorted(objs.items()):
        if tipo not in ('tela', 'relatório', 'módulo') or (filtro and nome not in filtro):
            continue
        desenho, codigo = partes(arq)
        if tipo != 'módulo' and not codigo.strip():
            continue
        linhas = codigo.split('\n')
        meus = (controles(desenho), desenho.lower()) if tipo != 'módulo' else None
        add = lambda regra, n, msg: achados.append({'objeto': nome, 'tipo': tipo, 'regra': regra, 'linha': n, 'msg': msg})
        if not re.search(r'^\s*Option\s+Explicit', codigo, re.I | re.M):
            add('explicit', 0, 'sem Option Explicit')
        vistos, proc, inicio, resume, grava, volta = {}, None, 0, 0, False, False
        for n, bruta in enumerate(linhas, 1):
            if 'CONFERIR' in bruta and "'" in bruta:
                add('conferir', n, bruta.strip()[:120])
            l = sem_comentario(bruta)
            m = PROC.match(l)
            if m:
                chave = (m.group(1).split()[-1].lower() if m.group(1).lower().startswith('property') else 'proc', m.group(2).lower())
                if chave in vistos:
                    add('duplicado', n, f'{m.group(2)} já declarado na linha {vistos[chave]}')
                vistos[chave] = n
                proc, inicio, resume, grava, volta = m.group(2), n, 0, False, False
                continue
            if FIM.match(l):
                if resume and grava and not volta:
                    add('engole', resume, f'{proc}: On Error Resume Next sem On Error GoTo, e o procedimento grava dados')
                proc = None
                continue
            if re.match(r'^\s*Stop\s*$', l, re.I):
                add('stop', n, 'Stop esquecido')
            if re.search(r'On\s+Error\s+Resume\s+Next', l, re.I):
                resume = resume or n
            elif re.search(r'On\s+Error\s+GoTo', l, re.I) and resume:
                volta = True
            if GRAVA.search(l):
                grava = True
            if meus:
                for g in REF_ME.finditer(l):
                    x = next(v for v in g.groups() if v)
                    if x not in meus[0] and x.lower() not in meus[1]:
                        add('ref', n, f'Me!{x}: a tela não tem esse controle nem campo no desenho')
            for g in REF_FORMS.finditer(l):
                tela = g.group(1) or g.group(2) or g.group(3)
                x = g.group(4) or g.group(5) or g.group(6)
                info = ctl_de(tela)
                if info is None:
                    if tela.lower() not in nomes['tela']:
                        add('objeto', n, f'Forms!{tela}: tela não existe no front')
                elif x and x not in info[0] and x.lower() not in info[1]:
                    add('ref', n, f'Forms!{tela}!{x}: a tela não tem esse controle')
            for g in ABRIR.finditer(l):
                t2, alvo = TIPO_ABRIR[g.group(1).lower()], g.group(2)
                if alvo.lower() not in nomes[t2]:
                    add('objeto', n, f'DoCmd.{g.group(1)} "{alvo}": {t2} não existe no front')
            for g in DOMINIO.finditer(l):
                dom = g.group(1).strip('[]')
                if not re.fullmatch(r'[\w ]+', dom):  # nome montado na hora ("[" & x & "]")
                    continue
                if ' ' not in dom.strip() or dom.lower() in dominios:  # "Tabela WHERE ..." não é nome simples
                    if dom.lower() not in dominios and not dom.lower().startswith('msys') and not re.search(r'\bselect\b', dom, re.I):
                        add('objeto', n, f'D...("...", "{dom}"): tabela/consulta não existe no front')
    return achados


def relatorio(achados, saida):
    por = collections.Counter(a['regra'] for a in achados)
    graves = [a for a in achados if a['regra'] in ('ref', 'objeto', 'duplicado', 'conferir', 'stop')]
    md = ['# Conferência do VBA (sem abrir o Access)', '',
          'Regras: ' + ', '.join(f'{k} {v}' for k, v in por.most_common()) + '.', '',
          '`ref`/`objeto` quebram em uso (erro na hora, a compilação não pega); `duplicado`/`conferir` são sobra de mesclagem.', '',
          '| Objeto | Tipo | Regra | Linha (no texto exportado) | O quê |', '|---|---|---|---|---|']
    md += [f"| {a['objeto']} | {a['tipo']} | {a['regra']} | {a['linha']} | {a['msg'].replace('|', '/')} |" for a in graves]
    leves = collections.Counter((a['objeto'], a['regra']) for a in achados if a not in graves)
    if leves:
        md += ['', '## Avisos leves (contagem por objeto)', '', '| Objeto | Regra | Quantos |', '|---|---|---|']
        md += [f'| {o} | {r} | {q} |' for (o, r), q in sorted(leves.items())]
    open(saida, 'w', encoding='utf-8').write('\n'.join(md) + '\n')
    print(f'{len(achados)} achados ({len(graves)} graves) ->', saida, dict(por))


def autoteste():
    import tempfile
    p = tempfile.mkdtemp()
    os.makedirs(os.path.join(p, 'obj'))
    tela = ['Version =20', 'Begin Form', 'Begin', 'Begin TextBox', 'Name ="txtA"', 'End', 'End', 'End', 'CodeBehindForm',
            'Option Compare Database', 'Private Sub Form_Load()', '    Me!txtA = 1', '    Me!txtB = 2',
            '    DoCmd.OpenForm "NaoExiste"', '    x = DLookup("a", "Clientes")', '    y = DLookup("a", "Fantasma")',
            '    Stop', 'End Sub', 'Private Sub Form_Load()', 'End Sub']
    open(os.path.join(p, 'obj', 't.txt'), 'w', encoding='cp1252').write('\n'.join(tela))
    open(os.path.join(p, 'indice.txt'), 'w', encoding='utf-8').write(
        '# tipo\tnome\tarquivo\ntela\tT\tt.txt\ntabela vinculada\tClientes\tc.txt\n')
    regras = sorted((a['regra'], a['linha']) for a in analisar(carregar(p)))
    esperado = [('duplicado', 11), ('explicit', 0), ('objeto', 6), ('objeto', 8), ('ref', 5), ('stop', 9)]  # linha dentro do texto do código
    assert regras == esperado, regras
    print('autoteste ok')


if __name__ == '__main__':
    if sys.argv[1] == 'teste':
        autoteste()
    else:
        op = dict(a[2:].split('=', 1) for a in sys.argv[3:] if a.startswith('--'))
        filtro = {l.strip() for l in open(op['objetos'], encoding='utf-8') if l.strip()} if 'objetos' in op else None
        ach = analisar(carregar(sys.argv[1]), filtro)
        if 'base' in op:  # só o que é novo em relação à conferência da versão oficial (o resto já vem da Softcom)
            velhos = {(a['objeto'], a['regra'], a['msg']) for a in json.load(open(op['base'], encoding='utf-8'))}
            ach = [a for a in ach if (a['objeto'], a['regra'], a['msg']) not in velhos]
        relatorio(ach, sys.argv[2])
        if 'json' in op:
            json.dump(ach, open(op['json'], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
