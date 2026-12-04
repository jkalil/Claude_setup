"""Pacote de correções das regras de desconto/pagamento do Mangaio (furos D1-D3, P1-P4, P6).
Lê os textos do Mangaio do kit (custom), aplica as trocas e grava <saida>/aplicar.tsv + objetos/A/.
Uso: python -I mangaio_correcoes.py <pasta objetos/custom do kit> <saida> [<pasta com as telas exportadas pelo Access 2003>]
As telas precisam vir do Access 2003 (SaveAsText dele): o 2003 não aceita tela exportada pelo 2016 e tela gravada pelo
2016 deixa o projeto sem compilar no 2003. Grave as telas com importar2003.py."""
import os
import re
import sys

ORIG, SAIDA = sys.argv[1], sys.argv[2]
TELAS2003 = sys.argv[3] if len(sys.argv) > 3 else None
ENC = 'cp1252'


def ler(nome):
    if TELAS2003 and nome.startswith('tela.'):
        caminho = os.path.join(TELAS2003, nome[len('tela.'):].rsplit('.', 2)[0] + '.txt')
    else:
        caminho = os.path.join(ORIG, nome)
    with open(caminho, encoding=ENC, newline='') as f:
        return f.read()


def trocar(s, a, b, nome):
    # O VBA exportado tem espaços no fim de linhas "em branco": compara ignorando espaço no fim de cada linha.
    nl = '\r\n' if '\r\n' in s else '\n'
    padrao = r'[ \t]*\r?\n'.join(re.escape(l.rstrip()) for l in a.split('\n'))
    achados = list(re.finditer(padrao, s))
    assert len(achados) == 1, (nome, len(achados), a[:90])
    m = achados[0]
    return s[:m.start()] + b.replace('\n', nl) + s[m.end():]


itens = []


def gravar(tipo, nome, arquivo, texto, tipo_consulta=0):
    os.makedirs(os.path.join(SAIDA, 'objetos', 'A'), exist_ok=True)
    with open(os.path.join(SAIDA, 'objetos', 'A', arquivo), 'w', encoding=ENC, newline='') as f:
        f.write(texto)
    itens.append('\t'.join(['1', tipo, nome, arquivo, str(tipo_consulta), '1', 'alterado']))


# ---------------------------------------------------------------- módulo Softshop_Vendas
arq = 'módulo.Softshop_Vendas.33bfc3.txt'
s = ler(arq)
s = trocar(s, '''Dim MouseHook As Object
''', '''Dim MouseHook As Object

'Pedido mínimo para desconto: pedido que o supervisor já liberou (vale enquanto o SOFTSHOP estiver aberto)
Private descontoMinimoLiberadoPedido As Long
''', arq)

# D1/D2/D3: a regra do mínimo vira função própria, usada no desconto geral, no desconto por item e no salvar.
s = trocar(s, '''    Dim valorMinimoDesconto As Double
    valorMinimoDesconto = Nz(Util_getCampoEmpresa("DescontoValorMinimo"), 0)
    If valorMinimoDesconto > 0 And Vendas_GetSubTotal < valorMinimoDesconto Then
        If Util_MsgBox("Pedido mínimo(R$ " & Format(valorMinimoDesconto, "0.00") & ") não atingido." & vbCrLf & "Deseja informar a senha supervisor?" & vbCrLf & "(tecle ESC para cancelar)", vbQuestion) = vbYes Then
            With Util_getSenhaSupervisorUser
                Select Case .Return
                    Case YES_RETURN
                        Vendas_VerificarDescontoGetCancel = 0

                        Dim nomeSupervisor As String
                        nomeSupervisor = Util_getCampoUsuario("Nome", .UserID)

                        Auditoria_Lancar "O Supervisor: " & nomeSupervisor & " autorizou aplicar o desconto com o pedido abaixo do mínimo configurado(R$ " & Format(valorMinimoDesconto, "0.00") & ")."
                        Exit Function
                    Case NO_RETURN
                        Util_MsgBox "Senha Inválida.", vbCritical, "SOFTSHOP"
                    Case Else
                        Util_MsgBox "Ação Cancelada.", vbCritical, "SOFTSHOP"
                End Select
            End With
        End If

        Vendas_VerificarDescontoGetCancel = 1
        Exit Function
    End If

End Function
''', '''    If Vendas_DescontoMinimoGetCancel Then
        Vendas_VerificarDescontoGetCancel = 1
        Exit Function
    End If

End Function

'Pedido mínimo para desconto: itens não cancelados, a preço cheio (antes do desconto por item).
Public Function Vendas_SubTotalSemDesconto() As Double
    Vendas_SubTotalSemDesconto = Round(Nz(DSum("[Quantidade]*IIf(Nz([PrecoBruto],0)>0,[PrecoBruto],[Preço])", "[Vendas Efetuadas]", _
                                       "[ItemCancelado]=0 AND [Código da Venda]=" & GetPedidoSelecionado), 0), 2)
End Function

'Pedido mínimo para desconto (Empresa.DescontoValorMinimo). Verdadeiro = cancelar o desconto: pedido abaixo do mínimo
'e o supervisor não liberou. Chamada no desconto geral, no desconto por item e ao salvar a venda.
Public Function Vendas_DescontoMinimoGetCancel() As Boolean

    Dim valorMinimoDesconto As Double
    valorMinimoDesconto = Nz(Util_getCampoEmpresa("DescontoValorMinimo"), 0)
    If valorMinimoDesconto <= 0 Then Exit Function
    If Vendas_SubTotalSemDesconto >= valorMinimoDesconto Then Exit Function
    If descontoMinimoLiberadoPedido <> 0 And descontoMinimoLiberadoPedido = GetPedidoSelecionado Then Exit Function

    If Util_MsgBox("Pedido mínimo(R$ " & Format(valorMinimoDesconto, "0.00") & ") não atingido." & vbCrLf & "Deseja informar a senha supervisor?" & vbCrLf & "(tecle ESC para cancelar)", vbQuestion) = vbYes Then
        With Util_getSenhaSupervisorUser
            Select Case .Return
                Case YES_RETURN
                    descontoMinimoLiberadoPedido = GetPedidoSelecionado
                    Auditoria_Lancar "O Supervisor: " & Util_getCampoUsuario("Nome", .UserID) & " autorizou aplicar o desconto com o pedido " & GetPedidoSelecionado & _
                                     " abaixo do mínimo configurado(R$ " & Format(valorMinimoDesconto, "0.00") & ")."
                    Exit Function
                Case NO_RETURN
                    Util_MsgBox "Senha Inválida.", vbCritical, "SOFTSHOP"
                Case Else
                    Util_MsgBox "Ação Cancelada.", vbCritical, "SOFTSHOP"
            End Select
        End With
    End If

    Vendas_DescontoMinimoGetCancel = True

End Function

'Venda com desconto geral (% ou R$) ou com desconto em algum item.
Public Function Vendas_PossuiDesconto(ByVal frm As Form) As Boolean
    Vendas_PossuiDesconto = Nz(frm("Descontar"), 0) > 0 Or Nz(frm("Descontar2"), 0) > 0 Or Vendas_PossuiDescontoNoItem
End Function
''', arq)

# P1/P2/P3: à vista pelos itens; PIX conta como à vista; lista montada com a mesma condição da consulta.
s = trocar(s, '''    'Pagamento a vista
    If Util_getCampoEmpresa("HabilitarTipoPreco") Then
        If Util_getCampoEmpresa("PrecoAvista") = frm("TipoPrecoVenda") And DCount("*", "Vendas_ValidarPagamentoAvista") > 0 Then
            Dim Msg, arrPag As String
            With CurrentDb.OpenRecordset("SELECT * FROM pagamento WHERE Avista<>0 AND GRP_DESCRI<>'CARTÃO' AND GRP_DESCRI NOT LIKE 'PIX*' AND GRP_DESCRI NOT LIKE 'CHEQUE*'", dbOpenDynaset, dbSeeChanges)
                Do Until .EOF
                    If arrPag <> "" Then arrPag = arrPag & vbCrLf
                    arrPag = arrPag & .Fields("GRP_DESCRI")
                    .MoveNext
                Loop
                If arrPag <> "" Then arrPag = arrPag & vbCrLf
                arrPag = arrPag & "CARTÃO DÉBITO" & vbCrLf & _
                                  "PIX"
            End With
            Msg = "Para o tipo de preço '" & frm("TipoPrecoVenda") & "' só são permitidos pagamentos à vista:" & vbCrLf & vbCrLf & arrPag
            Util_MsgBox Msg, vbCritical
            Exit Function
        End If
    End If
''', '''    'Pedido mínimo para desconto: confere de novo ao salvar (itens podem ter saído ou sido cancelados depois do desconto)
    If Vendas_PossuiDesconto(frm) Then
        If Vendas_DescontoMinimoGetCancel Then Exit Function
    End If

    'Pagamento à vista: vale quando algum item (não cancelado) está na tabela de preço à vista
    If Util_getCampoEmpresa("HabilitarTipoPreco") Then
        Dim precoAvista As String
        precoAvista = Nz(Util_getCampoEmpresa("PrecoAvista"), "")
        If precoAvista <> "" Then
            If DCount("*", "[Vendas Efetuadas]", "[ItemCancelado]=0 AND [TipoPrecoItem]='" & precoAvista & "' AND [Código da Venda]=" & GetPedidoSelecionado) > 0 Then
                If DCount("*", "Vendas_ValidarPagamentoAvista") > 0 Then
                    Dim Msg As String, arrPag As String
                    'Mesma condição da consulta Vendas_ValidarPagamentoAvista
                    With CurrentDb.OpenRecordset("SELECT GRP_DESCRI FROM pagamento WHERE (Avista<>0 OR GRP_DESCRI='PIX') AND GRP_DESCRI<>'CARTÃO' ORDER BY GRP_DESCRI", dbOpenDynaset, dbSeeChanges)
                        Do Until .EOF
                            arrPag = arrPag & .Fields("GRP_DESCRI") & vbCrLf
                            .MoveNext
                        Loop
                    End With
                    arrPag = arrPag & "CARTÃO (só débito: marque DEB, em 1 parcela)"
                    Msg = "Esta venda tem itens na tabela de preço '" & precoAvista & "' (à vista). Só são permitidos pagamentos à vista:" & vbCrLf & vbCrLf & arrPag
                    Util_MsgBox Msg, vbCritical
                    Exit Function
                End If
            End If
        End If
    End If
''', arq)

# P6: caixa DEB só para CARTÃO (não para CARTÃO PRESENTE).
s = trocar(s, '''    subFrmBloquetes("CartaoDebito") = IIf(subFrmBloquetes("Pagto") Like "cartão*", subFrmBloquetes("CartaoDebito"), 0)
    subFrmBloquetes("CartaoDebito").Enabled = subFrmBloquetes("Pagto") Like "cartão*"''',
           '''    subFrmBloquetes("CartaoDebito") = IIf(Nz(subFrmBloquetes("Pagto"), "") = "CARTÃO", subFrmBloquetes("CartaoDebito"), 0)
    subFrmBloquetes("CartaoDebito").Enabled = (Nz(subFrmBloquetes("Pagto"), "") = "CARTÃO")''', arq)
gravar('módulo', 'Softshop_Vendas', arq, s)

# ---------------------------------------------------------------- consulta (P2 + P4)
gravar('consulta', 'Vendas_ValidarPagamentoAvista', 'consulta.Vendas_ValidarPagamentoAvista.179b87.sql',
       'SELECT Bloquetes.Pagto, Bloquetes.CartaoDebito, Bloquetes.Parcelas, Bloquetes.[Valor da Parcela], Bloquetes.[Código da Venda]\r\n'
       'FROM Bloquetes INNER JOIN pagamento ON Bloquetes.Pagto = pagamento.GRP_DESCRI\r\n'
       'WHERE Bloquetes.[Valor da Parcela]>0 AND Bloquetes.[Código da Venda]=GetPedidoSelecionado()\r\n'
       'AND ((pagamento.Avista=0 AND Bloquetes.Pagto<>"PIX") OR (Bloquetes.Pagto="CARTÃO" AND (Bloquetes.CartaoDebito=0 OR Nz(Bloquetes.Parcelas,1)>1)));\r\n')

# ---------------------------------------------------------------- subformulário vendas2 (D1)
arq = 'tela.subformulário vendas2.ece561.txt'
s = ler(arq)
s = trocar(s, '''    If CDbl(Me.DescontoItem) > CDbl(Util_getCampoUsuario("DescontoMaximo")) Then
''', '''    'Pedido mínimo para desconto vale também para o desconto por item
    If Nz(Me.DescontoItem, 0) > 0 Then
        If Vendas_DescontoMinimoGetCancel Then
            Cancel = 1
            Me.DescontoItem.Undo
            Exit Sub
        End If
    End If

    If CDbl(Me.DescontoItem) > CDbl(Util_getCampoUsuario("DescontoMaximo")) Then
''', arq)
gravar('tela', 'subformulário vendas2', arq, s)

# ---------------------------------------------------------------- subformulário bloquetes2 (P6)
arq = 'tela.subformulário bloquetes2.218e44.txt'
s = ler(arq)
s = trocar(s, '''    Me.CartaoDebito.Enabled = Me.Pagto Like "cartão*"''',
           '''    Me.CartaoDebito.Enabled = (Nz(Me.Pagto, "") = "CARTÃO")''', arq)
gravar('tela', 'subformulário bloquetes2', arq, s)

with open(os.path.join(SAIDA, 'aplicar.tsv'), 'w', encoding='utf-8', newline='\n') as f:
    f.write('# marcado\ttipo\tnome\tarquivo\ttipo_consulta\tdevolve_linhas\tsituacao\n')
    f.write('\n'.join(itens) + '\n')
print('pacote:', SAIDA, len(itens), 'objetos')
