"""Mapa exato (3 vias) das telas/relatórios que o cliente alterou: MAPA_TELAS.md + .html no Softcom Reuso.
Uso: python -I mapa3.py <delta_cliente.tsv> <pasta do cliente no Softcom Reuso> <situacao.json> <resumo_banco.md>"""
import collections
import csv
import importlib.util
import json
import os
import re
import sys

DELTA, PASTA, SIT, BANCO = sys.argv[1:5]
rows = list(csv.DictReader(open(DELTA, encoding='utf-8'), delimiter='\t'))
sit = json.load(open(SIT, encoding='utf-8'))
LIXO = re.compile(r'(_old|_bkp|_bk\d|_OLD|_Old)$')
GRUPOS = [('Gestão de Compras', r'^(GestaoCompras|PainelOperacoes|MercadoriasEmTransito|Fornecedores|Compras_)'),
          ('Consignação', r'^Consig'), ('Pesquisa de preço (F8)', r'^PesquisaPreco'),
          ('Falta de produtos', r'(FaltaProdutos)'), ('Etiquetas', r'(Etiquetas|Gerador)'),
          ('Pedido de venda / separação', r'^(Pedido|subformulário)'),
          ('Cadastros e estoque', r'^(Cadastro|Mercadorias_|Inventário|Sub Inventário|GestorPrecos)'),
          ('Fiscal', r'^(NotaFiscal|XML_|Relatorios_Fiscal|IB_)'), ('Relatórios e gráficos', r'^(Relatorios|Clientes_)'), ('Outros', r'.')]


def grupo(n):
    return next(g for g, p in GRUPOS if re.search(p, n))


def classe(r):
    if LIXO.search(r['nome']):
        return 'cópia de segurança do técnico — não levar'
    if r['novos'] and not r['novos_so_cliente'] and r['na926'] != 'não existe':
        return 'trazido da Softcom — a 9.26 já tem'
    nov, cod, des = r['novos_so_cliente'], int(r['linhas_codigo']), int(r['linhas_desenho'])
    if r['situacao'] == 'novo':
        return 'tela/relatório novo do cliente — levar'
    if nov:
        return 'customização — refazer na 9.26'
    if cod >= 5:
        return 'código alterado — refazer na 9.26'
    if des >= 100:
        return 'layout alterado — conferir'
    return 'ajuste mínimo (regravação) — conferir'


por_grupo = collections.defaultdict(list)
for r in rows:
    r['classe'] = classe(r)
    por_grupo[grupo(r['nome'])].append(r)
cont = collections.Counter(r['classe'] for r in rows)

md = ['# Trator Peças — mapa exato de telas e relatórios (3 vias)', '',
      'Comparação em **3 vias**: front do Trator × SOFTSHOP **oficial 9.0.1 (mai/2021)**, a mesma versão do cliente, × **9.26**. '
      'O que o Trator tem diferente do oficial de 2021 é do cliente; o que a Softcom mudou até a 9.26 fica separado. '
      f'Telas/relatórios que o cliente mexeu: **{len(rows)}**.', '',
      '| Classe | Quantos | O que fazer |', '|---|---|---|']
for c, n in cont.most_common():
    md.append(f'| {c.split(" — ")[0]} | {n} | {c.split(" — ")[1] if " — " in c else ""} |')
md += ['', open(BANCO, encoding='utf-8').read().strip(), '']
for g, _ in GRUPOS:
    if g not in por_grupo:
        continue
    md += [f'## {g}', '', '| Tela/relatório | Tipo | O que o cliente mudou | Classe | Na versão 1 |', '|---|---|---|---|---|']
    for r in sorted(por_grupo[g], key=lambda x: (x['classe'], x['nome'].lower())):
        mud = []
        if r['novos_so_cliente']:
            mud.append('controles novos: ' + r['novos_so_cliente'][:110])
        if int(r['linhas_codigo']):
            mud.append(f"{r['linhas_codigo']} linhas de código")
        if int(r['linhas_desenho']) and not r['novos_so_cliente']:
            mud.append(f"layout ({r['linhas_desenho']} linhas)")
        v1 = sit.get(r['nome'], '—' if 'não levar' in r['classe'] or 'já tem' in r['classe'] else 'pendente')
        md.append(f"| {r['nome']} | {r['tipo']} | {'; '.join(mud) or '—'} | {r['classe'].split(' — ')[0]} | {v1} |")
    md.append('')

open(os.path.join(PASTA, 'MAPA_TELAS.md'), 'w', encoding='utf-8').write('\n'.join(md) + '\n')
spec = importlib.util.spec_from_file_location('g', os.path.join(os.path.dirname(PASTA), '_ferramentas', 'gerar_html.py'))
g = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g)
titulo, corpo, menu = g.render('\n'.join(md), PASTA)
open(os.path.join(PASTA, 'MAPA_TELAS.html'), 'w', encoding='utf-8').write(g.pagina(titulo, corpo, menu))
print(dict(cont))
