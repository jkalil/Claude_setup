"""Mapa completo das telas e relatórios de um front SOFTSHOP de cliente contra a versão nova.
Cruza: situação na comparação (igual/alterado/novo), datas do front, assinatura (nomes que só o cliente tem), origem de dados e
quantos registros o cliente tem nela, e o tamanho da diferença. Classifica e grava mapa.tsv + MAPA_TELAS.md.
Uso: python -I mapa_telas.py <obj cliente> <obj nova> <pacote comparação> <front_datas.tsv> <assinaturas.json> <banco cliente> <banco nova> <saida_pasta>"""
import collections
import json
import os
import re
import subprocess
import sys

OC, ON, PAC, DATAS, ASSIN, BANCO_C, BANCO_N, SAIDA = sys.argv[1:9]
SERVIDOR = 'localhost\\SQLEXPRESS,5433'
ULTIMA_SOFTCOM = '2021-06'  # última atualização da Softcom no cliente (banco 52, mai/2021)
LIXO = re.compile(r'(_old|_bkp|_bk\d*|backup|^consulta\d|^_{2,}|teste|copia|cópia|_\d{3,}$)', re.I)


def sql(banco, q):
    r = subprocess.run(['sqlcmd', '-S', SERVIDOR, '-E', '-d', banco, '-h', '-1', '-W', '-s', '\t', '-Q', 'set nocount on;' + q],
                       capture_output=True)
    return [l.split('\t') for l in r.stdout.decode('cp850', 'replace').splitlines() if l.strip()]


linhas_c = {n.lower(): int(r) for n, r in sql(BANCO_C, "select t.name, sum(p.rows) from sys.tables t join sys.partitions p on p.object_id=t.object_id and p.index_id<2 group by t.name")}
tabs_n = {n[0].lower() for n in sql(BANCO_N, "select name from sys.tables union select name from sys.views")}

situacao = {}
for l in open(os.path.join(PAC, 'aplicar.tsv'), encoding='utf-8'):
    if not l.startswith('#'):
        c = l.rstrip('\n').split('\t')
        if len(c) > 6:
            situacao[(c[1], c[2].lower())] = c[6]
datas = {}
for l in open(DATAS, encoding='utf-8'):
    d, cr, t, n = l.rstrip('\n').split('\t')
    datas[(t, n.lower())] = (cr, d)
custom_names = set()
for r in json.load(open(ASSIN, encoding='utf-8')):
    if r['n926'] == 0 and (r['tipo'].startswith('coluna') or r['tipo'] in ('tabela', 'programa')):
        custom_names.add(r['nome'].lower())
assin_obj = collections.defaultdict(set)
for r in json.load(open(ASSIN, encoding='utf-8')):
    if r['n926'] == 0 and r['tipo'].startswith('coluna'):
        for f in r['trator']:
            assin_obj[f].add(r['nome'])

arquivos = {}
for f in os.listdir(OC):
    m = re.match(r'(tela|relatório)\.(.+)\.[0-9a-f]{6}\.txt$', f)
    if m:
        arquivos[(m.group(1), m.group(2))] = f
consultas = {}
for f in os.listdir(OC):
    m = re.match(r'consulta\.(.+)\.[0-9a-f]{6}\.sql$', f)
    if m:
        consultas[m.group(1).lower()] = f


def texto(pasta, f):
    try:
        return open(os.path.join(pasta, f), encoding='cp1252', errors='replace').read()
    except OSError:
        return ''


def origem(t):
    m = re.search(r'^\s*RecordSource ="((?:[^"]|"")*)"((?:\r?\n\s*"(?:[^"]|"")*")*)', t, re.M)
    if not m:
        return ''
    return (m.group(1) + ''.join(re.findall(r'"((?:[^"]|"")*)"', m.group(2)))).replace('""', '"')


def tabelas_de(rs, prof=0):
    if not rs or prof > 3:
        return set()
    if rs.lower() in linhas_c:
        return {rs.lower()}
    if rs.lower() in consultas:
        return tabelas_de(texto(OC, consultas[rs.lower()]), prof + 1)
    nomes = set(x.lower() for x in re.findall(r'\[([^\]]+)\]', rs)) | set(x.lower() for x in re.findall(r'\b([A-Za-z_][\w]*)\b', rs))
    r = {n for n in nomes if n in linhas_c}
    for n in nomes:
        if n in consultas and n not in r:
            r |= tabelas_de(texto(OC, consultas[n]), prof + 1)
    return r


def diff_tamanho(f):
    """Linhas de diferença (sem hexadecimal) da comparação, se houver."""
    d = os.path.join(PAC, 'diffs', f.rsplit('.', 1)[0] + '.diff')
    if not os.path.exists(d):
        return 0
    return sum(1 for l in open(d, encoding='utf-8', errors='replace') if l[:1] in '+-' and l[:3] not in ('+++', '---') and not re.match(r'[+-]\s*0x', l))


def metrica(t):
    """Largura da tela, nº de controles e maior fonte da parte de desenho."""
    d = t.split('CodeBehindForm')[0]
    w = re.search(r'^    Width =(\d+)', d, re.M)
    fontes = [int(x) for x in re.findall(r'^\s*FontSize =(\d+)', d, re.M)]
    return (int(w.group(1)) if w else 0, len(re.findall(r'^\s*Name ="', d, re.M)), max(fontes) if fontes else 0)


arquivos_n = {}
for f in os.listdir(ON):
    m = re.match(r'(tela|relatório)\.(.+)\.[0-9a-f]{6}\.txt$', f)
    if m:
        arquivos_n[(m.group(1), m.group(2).lower())] = f

mapa = []
for (tipo, nome), f in sorted(arquivos.items(), key=lambda x: x[0][1].lower()):
    sit = situacao.get((tipo, nome.lower()), 'igual à 9.26')
    criado, alterado = datas.get((tipo, nome.lower()), ('?', '?'))
    t = texto(OC, f)
    rs = origem(t)
    tabs = tabelas_de(rs)
    registros = sum(linhas_c.get(x, 0) for x in tabs)
    so_cliente = sorted(x for x in tabs if x not in tabs_n)
    assin = sorted(assin_obj.get(f, set()))
    depois = alterado >= ULTIMA_SOFTCOM or criado >= ULTIMA_SOFTCOM
    dif = diff_tamanho(f) if sit == 'alterado' else 0
    wc, nc, fc = metrica(t)
    fn_ = arquivos_n.get((tipo, nome.lower()))
    wn, nn_, fnn = metrica(texto(ON, fn_)) if fn_ else (0, 0, 0)
    layout = []
    if fn_ and wc - wn >= 1500:
        layout.append(f'largura +{wc - wn}')
    if fn_ and nc - nn_ >= 5:
        layout.append(f'+{nc - nn_} controles')
    if fn_ and fc > fnn:
        layout.append(f'fonte {fnn}->{fc}')
    if sit == 'igual à 9.26':
        cat = 'igual à 9.26'
    elif LIXO.search(nome):
        cat = 'cópia/teste de técnico'
    elif so_cliente and sum(linhas_c.get(x, 0) for x in so_cliente) <= 10 and not depois:  # tabelas só do cliente vazias (ou só cadastro de exemplo)
        cat = 'módulo descontinuado (sem dados)'
    elif depois or assin or (sit == 'alterado' and len(layout) >= 2):
        cat = 'REFAZER NA 9.26'
    elif sit == 'novo' and registros > 0:
        cat = 'DÚVIDA: só no cliente, com dados'
    elif sit == 'novo':
        cat = 'provável módulo antigo da Softcom (sem dados)'
    else:
        cat = 'diferença de versão (Softcom)'
    mapa.append(dict(tipo=tipo, nome=nome, situacao=sit, criado=criado, alterado=alterado, origem=rs[:120], tabelas=','.join(sorted(tabs))[:120],
                     registros=registros, layout='; '.join(layout), tabelas_so_cliente=','.join(so_cliente)[:120], assinatura=','.join(assin)[:150], diff=dif, categoria=cat))

os.makedirs(SAIDA, exist_ok=True)
chaves = list(mapa[0].keys())
with open(os.path.join(SAIDA, 'mapa.tsv'), 'w', encoding='utf-8') as f:
    f.write('\t'.join(chaves) + '\n')
    for m in mapa:
        f.write('\t'.join(str(m[k]).replace('\t', ' ').replace('\n', ' ') for k in chaves) + '\n')
cont = collections.Counter((m['categoria'], m['tipo']) for m in mapa)
for (c, t), n in sorted(cont.items()):
    print(f'{n:5}  {t:10} {c}')
