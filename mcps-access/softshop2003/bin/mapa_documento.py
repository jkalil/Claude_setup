"""Gera MAPA_TELAS.md (+ .html no visual do Softcom Reuso) a partir do mapa.tsv do mapa_telas.py.
Uso: python -I mapa_documento.py <mapa.tsv> <pasta do cliente no Softcom Reuso> <situacao.json>
situacao.json: {"nome da tela": "feito na v1" | "parcial na v1: ..." | "pendente" ...}"""
import collections
import csv
import importlib.util
import json
import os
import re
import sys

MAPA, PASTA, SIT = sys.argv[1:4]
linhas = list(csv.DictReader(open(MAPA, encoding='utf-8'), delimiter='\t'))
sit = json.load(open(SIT, encoding='utf-8'))
cont = collections.Counter(l['categoria'] for l in linhas)


def familia(nome):
    m = re.match(r'([A-Za-z]+?)(?:_|(?=[A-Z][a-z])|$)', nome)
    return (m.group(1) if m else nome)[:20]


md = ['# Trator Peças — mapa completo de telas e relatórios', '',
      f'Gerado do front do cliente (`SOFTSHOP_21.mdb`) contra a 9.26: **{len(linhas)}** telas e relatórios. '
      'Para cada um: situação na comparação, datas, nomes que só o cliente tem (assinatura), origem de dados e registros do '
      'cliente nela, e mudança de layout (largura, controles a mais, fonte). Planilha completa: `mapa.tsv` em '
      '`G:\\APP\\_softcom-fronts\\trator\\mapa`.', '',
      '**Limite do método.** O front de jan/2021 do cliente já veio com customizações (ex.: a F8 usa Prateleiras e PrecoFilial e '
      'tem data de jan/2021). Sem o SOFTSHOP **oficial** da mesma versão do cliente (9.0.1, mai/2021), uma alteração do cliente '
      'que não usa campo novo nem muda o layout fica escondida em "diferença de versão". Com o oficial dá para comparar em 3 vias '
      'e o mapa fica exato.', '',
      '| Categoria | Telas/relatórios | O que fazer |', '|---|---|---|']
acao = {'REFAZER NA 9.26': 'refazer em cima da tela da 9.26 (lista abaixo)',
        'DÚVIDA: só no cliente, com dados': '**perguntar** (lista abaixo)',
        'diferença de versão (Softcom)': 'fica a da 9.26 (salvo o limite acima)',
        'igual à 9.26': 'nada',
        'módulo descontinuado (sem dados)': 'não levar',
        'provável módulo antigo da Softcom (sem dados)': 'não levar',
        'cópia/teste de técnico': 'não levar'}
for c in acao:
    md.append(f'| {c} | {cont.get(c, 0)} | {acao[c]} |')

md += ['', '## Refazer na 9.26', '', '| Tela/relatório | Tipo | Alterado em | Registros do cliente | Layout | Usa (só do cliente) | Situação |', '|---|---|---|---|---|---|---|']
for l in sorted((x for x in linhas if x['categoria'] == 'REFAZER NA 9.26'), key=lambda x: x['nome'].lower()):
    md.append(f"| {l['nome']} | {l['tipo']} | {l['alterado']} | {int(l['registros']):,} | {l['layout'] or '—'} | {l['assinatura'][:60] or '—'} | {sit.get(l['nome'], 'pendente')} |".replace(',', '.'))

md += ['', '## Dúvidas (só no cliente, com dados)', '',
       'Telas/relatórios que a 9.26 não tem e cujas tabelas o cliente tem preenchidas. Muitas são de módulos antigos da Softcom '
       '(PetShop, Coletor…) e só parecem "com dados" porque juntam tabelas comuns (clientes, vendas). Preciso que você diga, '
       'por grupo, se o cliente usa:', '', '| Grupo | Telas/relatórios |', '|---|---|']
grupos = collections.defaultdict(list)
for l in linhas:
    if l['categoria'].startswith('DÚVIDA'):
        grupos[familia(l['nome'])].append(f"{l['nome']} ({l['tipo'][:4]})")
for g, itens in sorted(grupos.items(), key=lambda x: -len(x[1])):
    md.append(f"| {g} | {', '.join(sorted(itens))} |")

open(os.path.join(PASTA, 'MAPA_TELAS.md'), 'w', encoding='utf-8').write('\n'.join(md) + '\n')
spec = importlib.util.spec_from_file_location('g', os.path.join(os.path.dirname(PASTA), '_ferramentas', 'gerar_html.py'))
g = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g)
titulo, corpo, menu = g.render('\n'.join(md), PASTA)
html = g.pagina(titulo, corpo, menu)
open(os.path.join(PASTA, 'MAPA_TELAS.html'), 'w', encoding='utf-8').write(html)
print('ok', {c: cont.get(c, 0) for c in acao})
