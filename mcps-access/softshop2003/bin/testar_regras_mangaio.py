"""Confere no Access 2003 (cópia temporária, só leitura) as expressões novas das regras do Mangaio:
consulta Vendas_ValidarPagamentoAvista, subtotal sem desconto e contagem de itens na tabela à vista.
Uso: python -I testar_regras_mangaio.py <front.mdb> <venda1,venda2,...>"""
import os
import shutil
import subprocess
import sys
import tempfile
import time

import pythoncom
import win32com.client
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -I não põe a pasta do script no path
import tela5  # noqa: E402

ACCESS = r'C:\Program Files (x86)\Microsoft Office\OFFICE11\MSACCESS.EXE'
front, vendas = sys.argv[1], [int(v) for v in sys.argv[2].split(',')]
temp = os.path.join(tempfile.gettempdir(), 'testar_regras_' + str(os.getpid()) + '.mdb')
shutil.copyfile(front, temp)
proc = subprocess.Popen([ACCESS, '/NOSTARTUP', temp], startupinfo=tela5.inicio())
tela5.vigiar(proc.pid)  # tela 5, sem roubar o foco


def do_rot(caminho):
    rot = pythoncom.GetRunningObjectTable()
    ctx = pythoncom.CreateBindCtx(0)
    for mk in rot:
        try:
            if os.path.normcase(mk.GetDisplayName(ctx, None)) == os.path.normcase(caminho):
                return win32com.client.Dispatch(rot.GetObject(mk).QueryInterface(pythoncom.IID_IDispatch))
        except Exception:
            pass
    return None


try:
    app = None
    for _ in range(120):
        time.sleep(1)
        app = do_rot(temp)
        if app is not None:
            break
    time.sleep(5)
    db = app.CurrentDb()
    sql = db.QueryDefs('Vendas_ValidarPagamentoAvista').SQL
    for v in vendas:
        rs = db.OpenRecordset(sql.replace('GetPedidoSelecionado()', str(v)), 2, 512)  # dbOpenDynaset, dbSeeChanges
        bloqueadas = []
        while not rs.EOF:
            bloqueadas.append(f"{rs.Fields('Pagto').Value} (DEB={rs.Fields('CartaoDebito').Value}, parcelas={rs.Fields('Parcelas').Value})")
            rs.MoveNext()
        sub = app.Eval(f'Round(Nz(DSum("[Quantidade]*IIf(Nz([PrecoBruto],0)>0,[PrecoBruto],[Preço])","[Vendas Efetuadas]",'
                       f'"[ItemCancelado]=0 AND [Código da Venda]={v}"),0),2)')
        itens_a = app.Eval(f'DCount("*","[Vendas Efetuadas]","[ItemCancelado]=0 AND [TipoPrecoItem]=\'A\' AND [Código da Venda]={v}")')
        print(f'venda {v}: subtotal sem desconto = {sub}; itens na tabela A = {itens_a}; parcelas bloqueadas = {bloqueadas or "nenhuma"}')
    rs = db.OpenRecordset("SELECT GRP_DESCRI FROM pagamento WHERE (Avista<>0 OR GRP_DESCRI='PIX') AND GRP_DESCRI<>'CARTÃO' ORDER BY GRP_DESCRI", 2, 512)
    lista = []
    while not rs.EOF:
        lista.append(rs.Fields('GRP_DESCRI').Value)
        rs.MoveNext()
    print('lista da mensagem:', ', '.join(lista) + ', CARTÃO (só débito)')
    try:
        app.Quit(2)
    except Exception:
        pass
finally:
    time.sleep(3)
    if proc.poll() is None:
        proc.kill()
    time.sleep(1)
    for a in (temp, temp[:-4] + '.ldb'):
        try:
            os.remove(a)
        except OSError:
            pass
