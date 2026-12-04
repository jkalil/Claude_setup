"""Campos de TABELA LOCAL do front que o cliente criou (cliente × oficial da versão dele) e que faltam na versão nova.
O kit/Importador só informa tabela local; sem esses campos o código do cliente quebra em uso (ex.: etiquetafor.NotaFiscal).
Lê só a estrutura por DAO (cópias temporárias). Com --aplicar, cria os campos que faltam no front indicado como novo (só em cópia).
Uso: python -I tabelas_locais3.py <cliente.mdb> <oficial_mesma_versao.mdb> <novo.mdb> [--aplicar]"""
import os
import shutil
import sys
import tempfile

import win32com.client

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
TIPOS = {1: 'YESNO', 2: 'BYTE', 3: 'SHORT', 4: 'LONG', 5: 'CURRENCY', 6: 'SINGLE', 7: 'DOUBLE', 8: 'DATETIME', 10: 'TEXT', 12: 'MEMO'}
eng = win32com.client.Dispatch('DAO.DBEngine.120')


def locais(front, copiar=True):
    arq = front
    if copiar:
        arq = os.path.join(tempfile.gettempdir(), f'locais_{os.getpid()}_{os.path.basename(front)}')
        shutil.copyfile(front, arq)
    db = eng.OpenDatabase(arq, False, True)
    r = {}
    for t in db.TableDefs:
        if t.Connect == '' and not t.Name.lower().startswith(('msys', '~')):
            r[t.Name.lower()] = (t.Name, {f.Name.lower(): (f.Name, f.Type, f.Size) for f in t.Fields})
    db.Close()
    if copiar:
        os.remove(arq)
    return r


cli, ofi, novo = (locais(a) for a in sys.argv[1:4])
faltam = []
for k, (nome, campos) in cli.items():
    base = ofi.get(k, (None, {}))[1]
    alvo = novo.get(k)
    for c, (cn, tp, tam) in campos.items():
        if c in base:  # já existia no oficial: não é do cliente
            continue
        if alvo is None:
            faltam.append((nome, None, cn, tp, tam))
        elif c not in alvo[1]:
            faltam.append((alvo[0], alvo[0], cn, tp, tam))
for tab, existe, c, tp, tam in faltam:
    print(f'- {tab}.{c} ({TIPOS.get(tp, tp)}{"(" + str(tam) + ")" if tp == 10 else ""})' + ('' if existe else '  [tabela inteira não existe na nova]'))
if '--aplicar' in sys.argv:
    db = eng.OpenDatabase(sys.argv[3], True, False)  # exclusivo, escrita: só em cópia
    for tab, existe, c, tp, tam in faltam:
        if existe:
            tipo = TIPOS.get(tp, 'TEXT') + (f'({tam})' if tp == 10 else '')
            db.Execute(f'ALTER TABLE [{tab}] ADD COLUMN [{c}] {tipo}')
            print('  criado', tab + '.' + c)
    db.Close()
