"""Gera um passo do desenho2003.py que dá a uma tela da versão nova o layout da mesma tela no sistema do cliente.
- controle nas duas: recebe Left/Top/Width/Height/FontSize/FontWeight do cliente;
- controle só da nova: anda junto com o vizinho comum mais próximo (mesma faixa de altura, à esquerda dele);
- largura da tela: a do cliente.
Uso: python -I copiar_layout.py <tela_cliente.txt> <tela_nova.txt> <objeto> <saida.json> [cliente=nova ...]
     (cliente=nova: controle que tem outro nome na nova, ex.: Texto77=txtTotalNegociado)"""
import json
import re
import sys

ARQ_C, ARQ_N, OBJETO, SAIDA = sys.argv[1:5]
APELIDOS = dict(a.split('=', 1) for a in sys.argv[5:])
PROPS = ('Left', 'Top', 'Width', 'Height', 'FontSize', 'FontWeight')


def ler(arq):
    """Nome -> (pai, propriedades) de cada controle da parte de desenho; e a largura da tela."""
    linhas = open(arq, encoding='cp1252', errors='replace').read().replace('\r', '').split('CodeBehindForm')[0].split('\n')
    pilha, itens, largura = [], {}, None
    for l in linhas:
        s = l.strip()
        if s.endswith('= Begin'):
            pilha.append(['=', {}])
        elif s.startswith('Begin'):
            pilha.append([s[6:] or '?', {}])
        elif s == 'End' and pilha:
            tipo, p = pilha.pop()
            if tipo not in ('=', '?', 'Form', 'Section', 'FormHeader', 'FormFooter') and 'Name' in p:
                pai = next((q.get('Name', '') for t, q in reversed(pilha) if t in ('Page', 'OptionGroup', 'Tab')), '')
                itens[p['Name']] = (tipo, pai, p)
        elif pilha and pilha[-1][0] != '=':
            m = re.match(r'(Name|Left|Top|Width|Height|FontSize|FontWeight) =(.*)', s)
            if m and m.group(1) not in pilha[-1][1]:
                pilha[-1][1][m.group(1)] = m.group(2).strip().strip('"')
            if s.startswith('Width =') and len(pilha) == 1 and largura is None:
                largura = int(s.split('=')[1])
    return itens, largura


cli, larg_c = ler(ARQ_C)
nova, larg_n = ler(ARQ_N)
nome_nova = {c: APELIDOS.get(c, c) for c in cli}
props, deltas = {}, []
for c, (tipo, pai, p) in cli.items():
    n = nome_nova[c]
    if n not in nova:
        continue
    q = nova[n][2]
    mud = {k: int(p[k]) for k in PROPS if k in p and p.get(k) != q.get(k)}
    if mud:
        props[n] = mud
    if 'Left' in p and 'Left' in q:
        deltas.append((int(q.get('Top', 0)), int(q['Left']), int(p['Left']) - int(q['Left']), int(p.get('Top', 0)) - int(q.get('Top', 0))))

comuns = set(nome_nova.values())
for n, (tipo, pai, q) in nova.items():
    if n in comuns or 'Left' not in q:
        continue
    top, left = int(q.get('Top', 0)), int(q['Left'])
    # vizinho comum mais próximo: mesma faixa de altura (±400) e à esquerda; senão o mais perto em qualquer direção
    cand = [d for d in deltas if abs(d[0] - top) <= 400 and d[1] <= left] or deltas
    d = min(cand, key=lambda d: (abs(d[0] - top) + abs(d[1] - left)))
    if d[2] or d[3]:
        props[n] = {'Left': left + d[2], 'Top': top + d[3]}

passo = {'objeto': OBJETO, 'controle_props': props}
if larg_c and larg_n and larg_c != larg_n:
    passo['props'] = {'Width': larg_c}
so_cliente = [c for c in cli if nome_nova[c] not in nova]
json.dump(passo, open(SAIDA, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(f'{OBJETO}: {len(props)} controles ajustados; largura {larg_n} -> {larg_c}; só no cliente (criar à parte): {", ".join(so_cliente)[:300]}')
