"""Lista controles cortados por borda de quadro ou linha numa tela exportada (regra 'borda' do padrao_telas.py).
Uso: python -I conferir_bordas.py <tela.txt> [<tela2.txt> ...]"""
import json
import os
import sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'padrao_telas.py'), encoding='utf-8').read()
g = {}
exec(src.split("if __name__ == '__main__':")[0], g)
padrao = json.load(open(r'G:\APP\Softcom Reuso\_padrao\padrao_926.json', encoding='utf-8'))
for arq in sys.argv[1:]:
    achados = [a for a in g['analisar'](g['ler'](arq), padrao) if a[0] in ('borda', 'aviso') and ('borda' in a[2] or 'linha' in a[2] or 'sobrepõe' in a[2])]
    print(f'== {os.path.basename(arq)}: {len(achados)}')
    for a in achados:
        print(f'  {a[1]}: {a[2]}')
