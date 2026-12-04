"""O que o cliente ACRESCENTOU/TIROU num procedimento: cliente × oficial da mesma versão (3 vias, lado do cliente).
Base para enxertar à mão na versão nova (princípio: a nova fica, entra só o acréscimo do cliente).
Uso: python -I acrescimos.py <obj cliente> <obj oficial> <tela|módulo|relatório>:<nome>:<proc1,proc2,...> [...]
(obj = pasta obj do cache do Importador)"""
import difflib
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
PROC = re.compile(r'^\s*(?:Public\s+|Private\s+|Friend\s+)?(?:Static\s+)?(?:Sub|Function|Property\s+\w+)\s+(\w+)', re.I)


def achar(pasta, tipo, nome):
    for f in os.listdir(pasta):
        if f.startswith(f'{tipo}.{nome}.') and f.endswith('.txt'):
            return os.path.join(pasta, f)
    return None


def procs(arq):
    t = open(arq, encoding='cp1252', errors='replace').read().replace('\r', '')
    for m in ('CodeBehindForm', 'CodeBehindReport'):
        if m in t:
            t = t.split(m, 1)[1]
    d, k = {}, None
    for l in t.split('\n'):
        m = PROC.match(l)
        if m:
            k = m.group(1).lower()
            d[k] = []
        if k:
            d[k].append(l)
        if re.match(r'^\s*End\s+(Sub|Function|Property)', l):
            k = None
    return d


cli, ofi = sys.argv[1], sys.argv[2]
for item in sys.argv[3:]:
    tipo, nome, lista = item.split(':', 2)
    ac, ao = achar(cli, tipo, nome), achar(ofi, tipo, nome)
    pc, po = procs(ac) if ac else {}, procs(ao) if ao else {}
    for p in lista.split(','):
        p = p.strip().lower()
        c, o = pc.get(p, []), po.get(p, [])
        lim = lambda L: [x.rstrip() for x in L if x.strip() and not x.strip().startswith("'")]
        print(f'===== {nome} / {p}  (cliente {len(c)} linhas, oficial {len(o)})')
        for l in difflib.unified_diff(lim(o), lim(c), lineterm='', n=0):
            if l[:1] in '+-' and l[:3] not in ('+++', '---'):
                print(l[:200])
