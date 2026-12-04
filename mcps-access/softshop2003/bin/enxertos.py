"""Para telas/relatórios/módulos: o que o front do cliente tem a mais que a versão nova.
- controles (por Name) que só o cliente tem, com ControlSource/Caption/eventos;
- procedimentos VBA só do cliente ou com corpo diferente (com o diff do corpo).
Uso: python -I enxertos.py <obj cliente> <obj nova> <saida.md> <nome1> [<nome2> ...]   (nome = arquivo sem a pasta)"""
import difflib
import re
import sys

C, N, SAIDA = sys.argv[1:4]
NOMES = sys.argv[4:]


def ler(pasta, nome):
    try:
        return open(pasta + '/' + nome, encoding='cp1252', errors='replace').read().replace('\r', '')
    except OSError:
        return None


def controles(t):
    """Name -> (tipo, propriedades principais) dos blocos Begin <Tipo> ... End da parte de desenho."""
    r = {}
    desenho = t.split('CodeBehindForm')[0]
    for m in re.finditer(r'^(\s*)Begin (\w+)\n', desenho, re.M):
        # Bloco até o End da mesma indentação; controles dentro de abas (Begin Page) também são visitados.
        fim = re.search(r'^' + m.group(1) + r'End\n', desenho[m.end():], re.M)
        tipo = m.group(2)
        corpo = desenho[m.end():m.end() + (fim.start() if fim else 0)]
        # Só as propriedades do próprio controle (até o primeiro bloco interno).
        corpo = re.split(r'^\s*Begin \w+\n', corpo, maxsplit=1, flags=re.M)[0]
        nome = re.search(r'^\s*Name ="([^"]*)"', corpo, re.M)
        if not nome:
            continue
        props = {}
        for p in ('ControlSource', 'Caption', 'RowSource', 'OnClick', 'AfterUpdate', 'BeforeUpdate', 'OnDblClick', 'SourceObject', 'Left', 'Top'):
            v = re.search(r'^\s*' + p + r' ="?(.*?)"?$', corpo, re.M)
            if v:
                props[p] = v.group(1)[:120]
        r[nome.group(1)] = (tipo, props)
    return r


def procedimentos(t):
    codigo = t.split('CodeBehindForm')[-1] if 'CodeBehindForm' in t else t
    r = {}
    for m in re.finditer(r'^(?:Public |Private )?(?:Function|Sub|Property \w+) (\w+)\b.*?^End (?:Function|Sub|Property)\n', codigo, re.S | re.M | re.I):
        r[m.group(1).lower()] = m.group(0)
    return r


saida = []
for nome in NOMES:
    tc, tn = ler(C, nome), ler(N, nome)
    saida.append(f'\n## {nome}\n')
    if tc is None:
        saida.append('(não existe no cliente)')
        continue
    if tn is None:
        saida.append('**objeto só do cliente** (entra inteiro)')
        continue
    cc, cn = controles(tc), controles(tn)
    novos = [k for k in cc if k not in cn]
    if novos:
        saida.append('Controles só do cliente:')
        for k in novos:
            saida.append(f'- `{k}` ({cc[k][0]}): ' + '; '.join(f'{p}={v}' for p, v in cc[k][1].items()))
    mudou = [k for k in cc if k in cn and cc[k][1].get('ControlSource') != cn[k][1].get('ControlSource')]
    if mudou:
        saida.append('Controles com outra origem: ' + ', '.join(f"`{k}` ({cn[k][1].get('ControlSource')} → {cc[k][1].get('ControlSource')})" for k in mudou))
    pc, pn = procedimentos(tc), procedimentos(tn)
    for k, corpo in pc.items():
        if k not in pn:
            saida.append(f'\nProcedimento só do cliente `{k}`:\n```vb\n{corpo.strip()}\n```')
        elif re.sub(r'\s+', ' ', corpo.lower()) != re.sub(r'\s+', ' ', pn[k].lower()):
            d = '\n'.join(l for l in difflib.unified_diff(pn[k].splitlines(), corpo.splitlines(), 'nova', 'cliente', n=1, lineterm='')
                          if not l.startswith(('---', '+++')))
            if d.strip():
                saida.append(f'\nProcedimento diferente `{k}` (− nova, + cliente):\n```diff\n{d}\n```')
    so_nova = [k for k in pn if k not in pc]
    if so_nova:
        saida.append('\nProcedimentos só da nova (manter): ' + ', '.join(so_nova))
open(SAIDA, 'w', encoding='utf-8').write('\n'.join(saida))
print('ok', SAIDA)
