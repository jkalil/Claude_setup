"""Acha consultas que pedem "parâmetro" por apontar para coluna/tabela que não existe (ex.: coluna que mudou de lugar na
versão nova). Lê só a estrutura (DAO do Access 2016, cópia temporária, sem abrir o SOFTSHOP nem o banco).
Referências a telas (Forms!/Formulários!) e funções não contam. Com --base, mostra só o que é novo em relação a outro front.
Uso: python -I consultas_quebradas.py <front.mdb> [--base=<front oficial.mdb>]"""
import os
import re
import shutil
import sys
import tempfile

import win32com.client

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
FORM = re.compile(r'^\[?(forms|formulários|formularios|reports|relatórios)\]?[!.]', re.I)


def quebradas(front):
    temp = os.path.join(tempfile.gettempdir(), f'consultas_{os.getpid()}_{os.path.basename(front)}')
    shutil.copyfile(front, temp)
    try:
        db = win32com.client.Dispatch('DAO.DBEngine.120').OpenDatabase(temp, False, True)
        r = {}
        for q in db.QueryDefs:
            if q.Name.startswith('~') or q.Type == 112:  # temporárias e de passagem (SQL do servidor)
                continue
            try:
                ps = [p.Name for p in q.Parameters if not FORM.match(p.Name) and not p.Name.lower().startswith('[forms')]
            except Exception as e:
                ps = [f'(erro ao ler: {str(e)[:80]})']
            if ps:
                r[q.Name] = ps
        db.Close()
        return r
    finally:
        os.remove(temp)


atual = quebradas(sys.argv[1])
base = next((a.split('=', 1)[1] for a in sys.argv[2:] if a.startswith('--base=')), None)
velhas = quebradas(base) if base else {}
novas = {q: ps for q, ps in atual.items() if velhas.get(q) != ps}
print(f'{len(atual)} consultas com parâmetro desconhecido; {len(novas)} novas em relação à base' if base else f'{len(atual)} consultas')
for q, ps in sorted(novas.items()):
    print(f'- {q}: {", ".join(ps)}')
