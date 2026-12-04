"""Lista os controles de uma tela exportada em texto, agrupados pelo pai (página de aba ou seção), com posição e tamanho
(twips), para achar espaço livre. Uso: python -I layout.py <arquivo.txt> [<pai>]"""
import re
import sys

L = open(sys.argv[1], encoding='cp1252', errors='replace').read().replace('\r', '').split('CodeBehindForm')[0].split('\n')
filtro = sys.argv[2] if len(sys.argv) > 2 else None


def ind(s):
    return len(s) - len(s.lstrip())


pilha, itens = [], []
for i, l in enumerate(L):
    s = l.strip()
    if s.endswith('= Begin'):
        pilha.append(['=', i, {}])  # bloco de propriedade (GUID, NameMap...): fecha no End dele
    elif s.startswith('Begin'):
        pilha.append([s[6:] or '?', i, {}])
    elif s == 'End' and pilha:
        tipo, ini, p = pilha.pop()
        if tipo != '=' and 'Name' in p:
            pai = next((f"{t} {q.get('Name', '')}" for t, _, q in reversed(pilha) if t in ('Page', 'Section', 'FormHeader', 'FormFooter', 'OptionGroup')), '')
            itens.append((pai, tipo, p))
    elif pilha and pilha[-1][0] != '=':
        m = re.match(r'(Name|Left|Top|Width|Height|ControlSource|Caption|Visible) =(.*)', s)
        if m and m.group(1) not in pilha[-1][2]:
            pilha[-1][2][m.group(1)] = m.group(2).strip().strip('"')

for pai in sorted({x[0] for x in itens}):
    if filtro and filtro not in pai:
        continue
    print('==', pai)
    for p_, tipo, p in sorted((x for x in itens if x[0] == pai), key=lambda x: (int(x[2].get('Top', 0)), int(x[2].get('Left', 0)))):
        print(f"  {tipo:10} {p.get('Name', '')[:28]:28} L={p.get('Left', '0'):>6} T={p.get('Top', '0'):>6} W={p.get('Width', '-'):>6} H={p.get('Height', '-'):>5} "
              f"{('src=' + p['ControlSource']) if 'ControlSource' in p else ''}{(' cap=' + p['Caption']) if 'Caption' in p else ''}{' INVISIVEL' if p.get('Visible') == '0' else ''}"[:170])
