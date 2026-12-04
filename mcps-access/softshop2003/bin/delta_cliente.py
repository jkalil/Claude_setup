"""Tamanho da mudança do cliente em cada tela/relatório: front do cliente contra o oficial da mesma versão (3 vias).
Separa desenho (controles novos, movidos, propriedades) e código (linhas de VBA), sem binário de imagem nem ruído.
Uso: python -I delta_cliente.py <obj cliente> <obj oficial mesma versão> <aplicar.tsv da comparação 3 vias> <saida.tsv>"""
import difflib
import os
import re
import sys

OC, OB, APLICAR, SAIDA = sys.argv[1:5]
RUIDO = re.compile(r'^\s*(Checksum|Version|VersionRequired|NoSaveCTIWhenDisabled|PrtMip|PrtDevMode|PrtDevNames|RecSrcDt|GUID|NameMap|0x)', re.I)


def ler(pasta, prefixo):
    for f in os.listdir(pasta):
        if f.startswith(prefixo) and re.match(re.escape(prefixo) + r'[0-9a-f]{6}\.txt$', f):
            return open(os.path.join(pasta, f), encoding='cp1252', errors='replace').read().replace('\r', '')
    return None


def partes(t):
    d, _, c = t.partition('CodeBehindForm')
    d = [l.strip() for l in d.split('\n') if l.strip() and not RUIDO.match(l) and l.strip() not in ('Begin', 'End')]
    c = [l.strip() for l in c.split('\n') if l.strip() and not l.strip().startswith("'") and not l.startswith('Attribute ')]
    return d, c


def nomes(desenho):
    return {l[6:].strip('"') for l in desenho if l.startswith('Name =')}


saida = ['tipo\tnome\tsituacao\tcontroles_novos\tcontroles_tirados\tlinhas_desenho\tlinhas_codigo\tnovos']
for l in open(APLICAR, encoding='utf-8'):
    if l.startswith('#'):
        continue
    c = l.rstrip('\n').split('\t')
    if len(c) < 7 or c[1] not in ('tela', 'relatório') or c[6] in ('só no destino', 'já igual'):
        continue
    tipo, nome, sit = c[1], c[2], c[6]
    a = ler(OC, f'{tipo}.{nome}.')
    b = ler(OB, f'{tipo}.{nome}.')
    if a is None:
        continue
    da, ca = partes(a)
    db, cb = partes(b) if b else ([], [])
    novos, tirados = sorted(nomes(da) - nomes(db)), sorted(nomes(db) - nomes(da))
    dd = sum(1 for x in difflib.ndiff(db, da) if x[:1] in '+-')
    dc = sum(1 for x in difflib.ndiff(cb, ca) if x[:1] in '+-') if (ca or cb) else 0
    saida.append(f'{tipo}\t{nome}\t{sit}\t{len(novos)}\t{len(tirados)}\t{dd}\t{dc}\t{", ".join(novos)[:300]}')
open(SAIDA, 'w', encoding='utf-8').write('\n'.join(saida) + '\n')
print(len(saida) - 1, 'telas/relatórios medidos')
