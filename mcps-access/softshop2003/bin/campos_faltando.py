"""Detector de #Nome?: controles cujo ControlSource não é campo da origem da tela (RecordSource), em telas exportadas.
Lê os campos da origem por DAO numa cópia do front (consulta salva, tabela ou SQL da tela). Origem com função VBA não abre
fora do Access: aí avisa e use o testar2003.py.
Uso: python -I campos_faltando.py <front.mdb> <tela.txt> [<tela2.txt> ...]"""
import os
import re
import shutil
import sys
import tempfile

import win32com.client

sys.stdout.reconfigure(encoding='utf-8', errors='replace')


def origem(texto):
    """RecordSource da tela (junta as linhas continuadas do SaveAsText)."""
    d = texto.split('CodeBehindForm')[0].split('CodeBehindReport')[0]
    m = re.search(r'\n    RecordSource =(".*?")(?=\n    [A-Za-z])', d, re.S)
    if not m:
        return '', d
    partes = re.findall(r'"((?:[^"\\]|\\.)*)"', m.group(1))
    return ''.join(partes).replace('\\"', '"'), d


front = sys.argv[1]
tmp = os.path.join(tempfile.gettempdir(), f'campos_{os.getpid()}.mdb')
shutil.copyfile(front, tmp)
db = win32com.client.Dispatch('DAO.DBEngine.120').OpenDatabase(tmp, False, False)
try:
    for arq in sys.argv[2:]:
        texto = open(arq, encoding='cp1252', errors='replace').read().replace('\r', '')
        rs, desenho = origem(texto)
        nome = os.path.basename(arq)
        if not rs:
            print(f'== {nome}: sem RecordSource (a origem é posta pelo código)')
            continue
        try:
            if rs.lower().lstrip().startswith('select'):
                try:
                    db.QueryDefs.Delete('zz_campos_faltando')
                except Exception:
                    pass
                qd = db.CreateQueryDef('zz_campos_faltando', rs)  # consulta com nome: a temporária vem sem Fields
                campos = {f.Name.lower() for f in db.QueryDefs('zz_campos_faltando').Fields}
            elif rs in {q.Name for q in db.QueryDefs}:
                campos = {f.Name.lower() for f in db.QueryDefs(rs).Fields}
            else:
                campos = {f.Name.lower() for f in db.TableDefs(rs).Fields}
        except Exception as e:
            print(f'== {nome}: origem não abre fora do Access ({str(e)[:100]}); use testar2003.py')
            continue
        fontes = re.findall(r'Name ="([^"]+)"[^\n]*(?:\n(?!\s*Begin)[^\n]*){0,60}?\n\s*ControlSource ="([^"]+)"', desenho)
        fontes += [(n, c) for c, n in re.findall(r'ControlSource ="([^"]+)"(?:\n(?!\s*Begin)[^\n]*){0,60}?\n\s*Name ="([^"]+)"', desenho)]
        faltam = sorted({(n, c) for n, c in fontes if not c.startswith('=') and c.strip('[]').lower() not in campos})
        print(f'== {nome}: {len(campos)} campos na origem; {len(faltam)} controle(s) com campo inexistente (#Nome?)')
        for n, c in faltam:
            print(f'  {n}: {c}')
finally:
    db.Close()
    os.remove(tmp)
