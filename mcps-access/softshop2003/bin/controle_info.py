"""Mostra, de uma tela/relatório exportado em texto, os controles pedidos: tipo, propriedades e o rótulo anexado, com a seção
e o controle-pai (aba). Uso: python -I controle_info.py <arquivo.txt> <nome1> [<nome2> ...]  (ou --todos-secoes para ver as seções)"""
import json
import re
import sys

t = open(sys.argv[1], encoding='cp1252', errors='replace').read().replace('\r', '')
desenho = t.split('CodeBehindForm')[0]
linhas = desenho.split('\n')


def bloco(i):
    ind = len(linhas[i]) - len(linhas[i].lstrip())
    j = i + 1
    while j < len(linhas) and not (linhas[j].strip() == 'End' and len(linhas[j]) - len(linhas[j].lstrip()) == ind):
        j += 1
    return i, j


def props(i, j):
    p = {}
    k = i + 1
    while k < j:
        l = linhas[k].strip()
        if l.startswith('Begin ') or l.endswith('= Begin'):
            k = bloco(k)[1] + 1
            continue
        m = re.match(r'(\w+) =(.*)', l)
        if m:
            p[m.group(1)] = m.group(2).strip().strip('"')
        k += 1
    return p


def contexto(i):
    """Seção e pai (Page/Tab) do controle na linha i."""
    pilha = []
    for k in range(i):
        l = linhas[k].strip()
        if l.startswith('Begin '):
            pilha.append(k)
        elif l == 'End' and pilha:
            pilha.pop()
    sec, pai = None, None
    for k in pilha:
        tipo = linhas[k].strip()[6:]
        if tipo in ('Section', 'FormHeader', 'FormFooter', 'PageHeader', 'PageFooter', 'BreakHeader', 'BreakFooter'):
            sec = tipo + ' ' + props(*bloco(k)).get('Name', '')
        if tipo in ('Page', 'Tab', 'OptionGroup'):
            pai = tipo + ' ' + props(*bloco(k)).get('Name', '')
    return sec, pai


for nome in sys.argv[2:]:
    for i, l in enumerate(linhas):
        if l.strip() == f'Name ="{nome}"':
            k = i
            while not linhas[k].strip().startswith('Begin '):
                k -= 1
            a, b = bloco(k)
            p = props(a, b)
            rot = None
            for x in range(a + 1, b):
                if linhas[x].strip() == 'Begin Label':
                    rot = props(*bloco(x))
            sec, pai = contexto(k)
            print(json.dumps({'nome': nome, 'tipo': linhas[k].strip()[6:], 'secao': sec, 'pai': pai,
                              'props': {q: p[q] for q in p if q not in ('GUID',)}, 'rotulo': rot}, ensure_ascii=False))
            break
    else:
        print(json.dumps({'nome': nome, 'erro': 'não achei'}, ensure_ascii=False))
