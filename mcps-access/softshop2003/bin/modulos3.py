"""Mescla em 3 vias, procedimento por procedimento, os módulos que o cliente alterou (oficial da versão dele -> cliente) sobre os
módulos da versão nova, e grava um pacote para o Importador (fronts-aplicar).
Uso: python -I modulos3.py <obj cliente> <obj oficial> <obj nova> <kit.tsv> <saida_pacote>"""
import importlib.util
import os
import re
import sys
MARCA = os.environ.get('MARCA_CLIENTE', 'Trator')  # marca das linhas de conflito no código ('Trator: CONFERIR ...)

OC, OB, ON, KIT, SAIDA = sys.argv[1:6]
src = open(os.path.join(os.path.dirname(__file__), 'recriar2003.py'), encoding='utf-8').read().split('# ------------------------------------------------------------------ Access 2003')[0]
g = {}
exec(src, g)
procs, mesclar3, norm = g['procs'], g['mesclar3'], g['norm']


def ler(pasta, tipo, nome):
    for f in os.listdir(pasta):
        if re.match(re.escape(f'{tipo}.{nome}.') + r'[0-9a-f]{6}\.txt$', f):
            return f, open(os.path.join(pasta, f), encoding='cp1252', errors='replace').read()
    return None, None


itens, relatorio = [], []
for l in open(KIT, encoding='utf-8'):
    c = l.rstrip('\n').split('\t')
    if l.startswith('#') or len(c) < 3 or c[0] != 'módulo':
        continue
    nome = c[1]
    fa, ta = ler(OC, 'módulo', nome)
    fb, tb = ler(OB, 'módulo', nome)
    fn, tn = ler(ON, 'módulo', nome)
    if ta is None:
        continue
    if tn is None or tb is None:
        final, nota = ta, 'novo do cliente: entra inteiro'
    else:
        cab_n, pn = procs(tn.replace('\r', ''))
        cab_a, pa = procs(ta.replace('\r', ''))
        _, po = procs(tb.replace('\r', ''))
        final_p, conf, entrou, mesc = dict(pn), [], 0, 0
        for k, txt in pa.items():
            o, b = po.get(k), pn.get(k)
            if o is not None and norm(o) == norm(txt):
                continue
            if b is None or (o is not None and norm(o) == norm(b)):
                final_p[k] = txt
                entrou += 1
                continue
            if o is None:
                conf.append(k)
                final_p[k] = "'" + MARCA + ": CONFERIR (o cliente e a versão nova criaram este procedimento)\n" + txt
                continue
            m, cf = mesclar3(o, txt, b)
            if cf:
                conf.append(k)
                # fica o da versão nova (mais atual) com o do cliente comentado ao lado, para conferir
                m = b + "\n'" + MARCA + ": CONFERIR — versão do sistema antigo deste procedimento (o cliente e a Softcom mudaram):\n" + \
                    '\n'.join("'" + x for x in txt.split('\n'))
            else:
                mesc += 1
            final_p[k] = m
        extra = [x for x in cab_a.split('\n') if x.strip() and norm(x) not in {norm(y) for y in cab_n.split('\n')}
                 and not x.strip().lower().startswith('option ')]
        cab = cab_n.rstrip() + ('\n' + "'" + MARCA + ": declarações do sistema antigo\n" + '\n'.join(extra) if extra else '')
        final = cab + '\n\n' + '\n\n'.join(final_p.values()) + '\n'
        nota = f'{entrou} procedimentos do cliente, {mesc} mesclados, {len(conf)} para conferir {conf[:6]}'
        # mantém as linhas Attribute do cabeçalho da nova (o SaveAsText as tem)
        attrs = [x for x in tn.replace('\r', '').split('\n') if x.startswith('Attribute ')]
        final = '\n'.join(attrs) + ('\n' if attrs else '') + final
    os.makedirs(os.path.join(SAIDA, 'objetos', 'A'), exist_ok=True)
    arq = fn or fa
    open(os.path.join(SAIDA, 'objetos', 'A', arq), 'w', encoding='cp1252', errors='replace', newline='').write(final.replace('\n', '\r\n'))
    itens.append('\t'.join(['1', 'módulo', nome, arq, '0', '1', 'alterado']))
    relatorio.append(f'{nome}: {nota}')
open(os.path.join(SAIDA, 'aplicar.tsv'), 'w', encoding='utf-8', newline='\n').write(
    '# marcado\ttipo\tnome\tarquivo\ttipo_consulta\tdevolve_linhas\tsituacao\n' + '\n'.join(itens) + '\n')
print('\n'.join(relatorio))
