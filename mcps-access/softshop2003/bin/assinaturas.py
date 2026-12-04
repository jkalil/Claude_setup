"""Acha customizações num front antigo pela "assinatura": objetos do front que usam nomes que a versão nova não tem
(colunas/tabelas/programas só do banco do cliente, objetos novos do front, funções VBA que só o cliente tem).
Uso: python -I assinaturas.py <obj do cliente> <obj da versão nova> <pacote da comparação> <pasta banco com *_so_*.txt> <saida>"""
import collections
import json
import os
import re
import sys

T, N, P, B, S = sys.argv[1:6]


def limpo(d):
    """Textos sem as linhas hexadecimais (imagens embutidas nas telas), em minúsculas."""
    r = {}
    for f in os.listdir(d):
        try:
            x = open(os.path.join(d, f), encoding='cp1252', errors='replace').read()
        except OSError:
            continue
        r[f] = '\n'.join(l for l in x.splitlines() if not re.match(r'\s*0x[0-9a-fA-F]+', l)).lower()
    return r


def linhas_tabela(arq):
    return [l.split('|') for l in open(arq, encoding='utf-8').read().splitlines()[2:] if '|' in l]


tt, nn = limpo(T), limpo(N)
alvos = []
for c in linhas_tabela(os.path.join(B, 'colunas_so_trator.txt')):
    if c[0] != 'Cadastro de Vendedores':  # permissões antigas da Softcom (a 9.26 guarda em outra tabela)
        alvos.append(('coluna ' + c[0], c[1]))
for c in linhas_tabela(os.path.join(B, 'tabelas_so_trator.txt')):
    alvos.append(('tabela', c[0]))
for c in linhas_tabela(os.path.join(B, 'programas_so_trator.txt')):
    alvos.append(('programa', c[1]))
for l in open(os.path.join(P, 'aplicar.tsv'), encoding='utf-8'):
    if not l.startswith('#'):
        c = l.rstrip('\n').split('\t')
        if len(c) > 6 and c[6] == 'novo':
            alvos.append(('objeto ' + c[1], c[2]))


def funcoes(textos):
    s = set()
    for x in textos.values():
        s.update(re.findall(r'^\s*(?:public\s+|private\s+)?(?:function|sub)\s+([a-z0-9_]+)', x, re.M))
    return s


for f in sorted(funcoes({k: v for k, v in tt.items() if k.startswith('módulo.')}) - funcoes(nn)):
    alvos.append(('função', f))

res = []
for tipo, nome in alvos:
    n = nome.lower()
    pat = re.compile(r'(?<![a-z0-9_])' + re.escape(n) + r'(?![a-z0-9_])')
    ft = sorted(f for f, x in tt.items() if n in x and pat.search(x))
    n926 = sum(1 for x in nn.values() if n in x and pat.search(x))
    res.append({'tipo': tipo, 'nome': nome, 'trator': ft, 'n926': n926})

uso = collections.defaultdict(list)
for r in res:
    if r['n926'] == 0:
        for f in r['trator']:
            uso[f].append(r['tipo'] + ': ' + r['nome'])
os.makedirs(S, exist_ok=True)
json.dump(res, open(os.path.join(S, 'assinaturas.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
json.dump(uso, open(os.path.join(S, 'objetos_com_assinatura.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(len(alvos), 'nomes;', len(uso), 'objetos do cliente usam algum nome que a versão nova não tem')
