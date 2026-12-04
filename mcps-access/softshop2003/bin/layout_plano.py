"""Monta o plano de posições do desenho2003.py com as medidas do guia de layout do Windows (Microsoft, "Layout - Win32
apps"; 1 pixel = 15 twips), em vez de calcular twips à mão.
Uso: python -I layout_plano.py <spec.json> <plano_saida.json>
spec.json: lista de blocos
  {"objeto": "Cadastro de Mercadorias", "tipo": "tela",
   "pilha": {"x_rotulo": 9000, "x_campo": 11434, "topo": 7095, "altura": 255, "espaco": "relacionados",
             "linhas": [["Rótulo956", "PermitirVendaFracionada"], ["Rótulo954", "PrecoFilial"]]}}
  {"objeto": "...", "linha": {"topo": 7410, "esquerda": 255, "largura_total": 19365, "espaco": "relacionados",
             "controles": [["Sub1", 10575], ["Sub2", 6400], ["Sub3", null]]}}   # null = o que sobra
  {"objeto": "...", "quadro": {"nome": "grpMedidas", "conteudo": ["Peso", "Comprimento"]}}  # quadro abraça o conteúdo
Espaços (twips): rotulo_campo 75, relacionados 105, nao_relacionados 165, margem 165, quadro_topo 240, quadro_fundo 165,
quadro_lado 135."""
import json
import sys

ESPACO = {'rotulo_campo': 75, 'relacionados': 105, 'nao_relacionados': 165, 'margem': 165,
          'quadro_topo': 240, 'quadro_fundo': 165, 'quadro_lado': 135, 'nenhum': 0}


def montar(spec):
    plano = []
    for b in spec:
        props = {}
        if 'pilha' in b:
            p = b['pilha']
            passo = p.get('altura', 255) + (p['espaco'] if isinstance(p.get('espaco'), int) else ESPACO[p.get('espaco', 'nenhum')])
            y = p['topo']
            for linha in p['linhas']:
                rot, campo = (linha + [None])[:2]
                if rot:
                    props.setdefault(rot, {}).update({'Left': p['x_rotulo'], 'Top': y})
                if campo:
                    props.setdefault(campo, {}).update({'Left': p['x_campo'], 'Top': y})
                y += passo
            b.setdefault('_fim', y)
        if 'linha' in b:
            p = b['linha']
            gap = p['espaco'] if isinstance(p.get('espaco'), int) else ESPACO[p.get('espaco', 'relacionados')]
            fixos = sum(w for _, w in p['controles'] if w)
            livres = [n for n, w in p['controles'] if not w]
            sobra = p['largura_total'] - fixos - gap * (len(p['controles']) - 1)
            x = p['esquerda']
            for n, w in p['controles']:
                w = w or sobra // max(1, len(livres))
                props.setdefault(n, {}).update({'Left': x, 'Top': p['topo'], 'Width': w})
                if p.get('altura'):
                    props[n]['Height'] = p['altura']
                x += w + gap
        if 'quadro' in b:
            q = b['quadro']
            # precisa das caixas atuais do conteúdo: passe-as em "caixas": {"Nome": [left, top, width, height]}
            cx = [q['caixas'][n] for n in q['conteudo']]
            esq = min(c[0] for c in cx) - ESPACO['quadro_lado']
            topo = min(c[1] for c in cx) - ESPACO['quadro_topo']
            dir_ = max(c[0] + c[2] for c in cx) + ESPACO['quadro_lado']
            baixo = max(c[1] + c[3] for c in cx) + ESPACO['quadro_fundo']
            props.setdefault(q['nome'], {}).update({'Left': esq, 'Top': topo, 'Width': dir_ - esq, 'Height': baixo - topo})
        passo = {'objeto': b['objeto'], 'tipo': b.get('tipo', 'tela'), 'controle_props': props}
        if b.get('ordem_tab'):
            passo['ordem_tab'] = True
        plano.append(passo)
    return plano


def autoteste():
    p = montar([{'objeto': 'T', 'pilha': {'x_rotulo': 100, 'x_campo': 2000, 'topo': 1000, 'altura': 255, 'espaco': 'nenhum',
                                          'linhas': [['a', 'b'], ['c', 'd']]}},
                {'objeto': 'T', 'linha': {'topo': 50, 'esquerda': 0, 'largura_total': 1000, 'espaco': 100,
                                          'controles': [['x', 300], ['y', None]]}}])
    assert p[0]['controle_props']['d'] == {'Left': 2000, 'Top': 1255}, p
    assert p[1]['controle_props']['y'] == {'Left': 400, 'Top': 50, 'Width': 600}, p
    print('autoteste ok')


if __name__ == '__main__':
    if sys.argv[1] == 'teste':
        autoteste()
    else:
        plano = montar(json.load(open(sys.argv[1], encoding='utf-8')))
        json.dump(plano, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(len(plano), 'passos ->', sys.argv[2])
