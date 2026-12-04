"""Gera o plano (JSON) de telas da 1ª versão do Trator sobre a 9.26, para o desenho2003.py.
Uso: python -I trator_plano_v1.py <saida.json>"""
import json
import sys

ROT = {"FontSize": 9, "FontWeight": 700, "BackColor": 52479}

FRACIONADA = '''    'Trator: quantidade quebrada só em mercadoria com "Venda Fracionada" marcada
    If Not Mercadoria_PermitirSaidaFracionada(Nz(Me.Código_da_Mercadoria, 0), Nz(Me.Quantidade, 0)) Then
        MsgBox "Mercadoria não pode ser Fracionada!", vbCritical, getNomeApp & " - Avisa"
        Me.Quantidade.Undo
        Cancel = -1
        Exit Sub
    End If'''


def fracionada(tela):
    return {"objeto": tela,
            "eventos": [{"controle": "Quantidade", "propriedade": "BeforeUpdate"}],
            "codigo": [{"proc": "Quantidade_BeforeUpdate", "inicio": FRACIONADA,
                        "criar": "Private Sub Quantidade_BeforeUpdate(Cancel As Integer)\n" + FRACIONADA + "\nEnd Sub"}]}


plano = [
    {"objeto": "Cadastro de Mercadorias", "controles": [
        {"tipo": "caixa", "nome": "PermitirVendaFracionada", "pai": "abaPrecoEstoque", "esquerda": 10000, "topo": 8030,
         "props": {"ControlSource": "PermitirVendaFracionada", "DefaultValue": "0",
                   "ControlTipText": "Trator: permite vender quantidade quebrada (ex.: 1,5)"},
         "rotulo": {"Caption": "Fracionada", "esquerda": 9000, "topo": 7985, "largura": 950, "altura": 255, "props": ROT}},
        {"tipo": "caixa", "nome": "PrecoFilial", "pai": "abaPrecoEstoque", "esquerda": 11420, "topo": 8030,
         "props": {"ControlSource": "PrecoFilial", "ControlTipText": "Trator: nas filiais vende pela tabela C"},
         "rotulo": {"Caption": "Preço Filial", "esquerda": 10350, "topo": 7985, "largura": 1030, "altura": 255, "props": ROT}}]},

    {"objeto": "Cadastro de Clientes", "controles": [
        {"tipo": "caixa", "nome": "ClienteConsignacao", "pai": "AbaFinanceiras", "esquerda": 9400, "topo": 1035,
         "props": {"ControlSource": "ClienteConsignacao", "ControlTipText": "Trator: cliente pode receber consignação"},
         "rotulo": {"Caption": "Consignação:", "esquerda": 8360, "topo": 1005, "largura": 1000, "altura": 285, "props": {"FontWeight": 700}}},
        {"tipo": "caixa", "nome": "ClienteDuplicata", "pai": "AbaFinanceiras", "esquerda": 10500, "topo": 1035,
         "props": {"ControlSource": "ClienteDuplicata", "ControlTipText": "Trator: vende em carteira (regra desligada, como no sistema antigo)"},
         "rotulo": {"Caption": "Carteira:", "esquerda": 9720, "topo": 1005, "largura": 760, "altura": 285, "props": {"FontWeight": 700}}},
        {"tipo": "caixa", "nome": "ClienteDuplicataBanco", "pai": "AbaFinanceiras", "esquerda": 11530, "topo": 1035,
         "props": {"ControlSource": "ClienteDuplicataBanco", "ControlTipText": "Trator: vende em boleto (regra desligada, como no sistema antigo)"},
         "rotulo": {"Caption": "Boleto:", "esquerda": 10860, "topo": 1005, "largura": 650, "altura": 285, "props": {"FontWeight": 700}}}]},

    fracionada("ConsignacaoSub"), fracionada("ConsignacaoDevolucaoSub"), fracionada("ConsignacaoVendasSub"),
    fracionada("Sub Inventário"), fracionada("subformulário orçamento"),

    {"objeto": "Consignacao", "controle_props": {"1": {"RowSource": "lista dos clientes_Consignacao"}}},
    {"objeto": "ConsignacaoDevolucao", "controle_props": {"1": {"RowSource": "lista dos clientes_Consignacao"}}},
    {"objeto": "ConsignacaoVendas", "controle_props": {"1": {"RowSource": "lista dos clientes_Consignacao"}}},

    {"objeto": "PainelOperacoes_Cotacoes",
     "trocar": [["\"=Util_OpenForm('GestaoCompras_Sugestao')\"", "\"=GestaoCompras_SugestaoAbrir()\""]]},

    {"objeto": "GestaoCompras_Cotacao", "controles": [
        {"tipo": "texto", "nome": "ObsEmail", "esquerda": 1300, "topo": 9715, "largura": 5950, "altura": 255,
         "props": {"ControlSource": "ObsEmail", "ControlTipText": "Trator: observação que vai na planilha enviada ao fornecedor"},
         "rotulo": {"Caption": "Obs. E-mail:", "esquerda": 165, "topo": 9715, "largura": 1100, "altura": 255, "props": {"FontWeight": 700}}}]},

    {"objeto": "GestaoCompras_CotacaoMercadorias",
     "controle_props": {"Produto": {"Width": 4000}, "btnExcluir": {"Left": 13950}},
     "controles": [
         {"tipo": "texto", "nome": "Fabricante", "esquerda": 8480, "topo": 60, "largura": 2300, "altura": 255,
          "props": {"ControlSource": "Fabricante"}},
         {"tipo": "texto", "nome": "PrecoCompra_Negociado", "esquerda": 11820, "topo": 60, "largura": 996, "altura": 255,
          "props": {"ControlSource": "PrecoCompra_Negociado", "Format": "Standard", "DecimalPlaces": 2, "AfterUpdate": "[Event Procedure]"}},
         {"tipo": "texto", "nome": "txtTotalNegociado", "esquerda": 12880, "topo": 60, "largura": 996, "altura": 255,
          "props": {"ControlSource": "=Nz([Quantidade],0)*Nz([PrecoCompra_Negociado],0)", "Format": "Standard", "Locked": True, "TabStop": False}},
         {"tipo": "rotulo", "nome": "lblFabricante", "secao": 1, "esquerda": 8480, "topo": 0, "largura": 1185, "altura": 240,
          "props": {"Caption": "Fabricante:", "FontWeight": 700}},
         {"tipo": "rotulo", "nome": "lblPrecoNegociado", "secao": 1, "esquerda": 11820, "topo": 0, "largura": 996, "altura": 240,
          "props": {"Caption": "Preço:", "FontWeight": 700}},
         {"tipo": "rotulo", "nome": "lblTotalNegociado", "secao": 1, "esquerda": 12880, "topo": 0, "largura": 996, "altura": 240,
          "props": {"Caption": "Total:", "FontWeight": 700}},
         {"tipo": "rotulo", "nome": "lblTotalGeralNegociado", "secao": 2, "esquerda": 4200, "topo": 0, "largura": 1095, "altura": 225,
          "props": {"Caption": "Total Geral:", "FontWeight": 700}},
         {"tipo": "texto", "nome": "txtTotalGeralNegociado", "secao": 2, "esquerda": 5320, "topo": 0, "largura": 1500, "altura": 225,
          "props": {"ControlSource": "=Sum(Nz([Quantidade],0)*Nz([PrecoCompra_Negociado],0))", "Format": "Standard", "Locked": True}}],
     "codigo": [
         {"proc": "CotacaoDefinirFabricante", "criar": '''Private Sub CotacaoDefinirFabricante()
    'Trator: fabricante do item vem do cadastro da mercadoria
    If Nz(Me.IDMercadoria, 0) = 0 Then Exit Sub
    Me.Fabricante = Nz(DLookup("[Fabricante]", "[Cadastro de Mercadorias]", "[Código da Mercadoria]=" & Me.IDMercadoria), "")
End Sub'''},
         {"proc": "CotacaoLancarProdFornecedor", "criar": '''Private Sub CotacaoLancarProdFornecedor()
    'Trator: o preço negociado vira o preço de cada fornecedor da cotação para o item
    On Error GoTo ERRO
    Dim rsFornecedor As DAO.Recordset
    Set rsFornecedor = CurrentDb.OpenRecordset("SELECT * FROM GestaoCompras_CotacaoFornecedores WHERE [IDCotacao]=" & Me.IDCotacao, dbOpenDynaset, dbSeeChanges)
    Do While Not rsFornecedor.EOF
        With CurrentDb.OpenRecordset("SELECT * FROM [GestaoCompras_CotacaoPrecos] WHERE [IDCotacao]=" & Me.IDCotacao & _
                                     " AND [IDCotacaoMercadoria]=" & Me.ID & " AND [IDMercadoria]=" & Me.IDMercadoria & _
                                     " AND [Fornecedor]='" & Replace(rsFornecedor.Fields("Fornecedor"), "'", "''") & "'", dbOpenDynaset, dbSeeChanges)
            If .EOF Then
                .AddNew
                .Fields("IDCotacao") = Me.IDCotacao
                .Fields("IDCotacaoMercadoria") = Me.ID
                .Fields("IDMercadoria") = Me.IDMercadoria
                .Fields("Fornecedor") = rsFornecedor.Fields("Fornecedor")
            Else
                .Edit
            End If
            .Fields("Quantidade") = Nz(Me.Quantidade, 0)
            .Fields("Fabricante") = Nz(Me.Fabricante, "")
            .Fields("Preco") = Nz(Me.PrecoCompra_Negociado, 0)
            .Update
        End With
        rsFornecedor.MoveNext
    Loop
    Exit Sub
ERRO:
    MsgBox Err.Description, vbInformation, getNomeApp & " - Aviso"
End Sub'''},
         {"proc": "PrecoCompra_Negociado_AfterUpdate", "criar": '''Private Sub PrecoCompra_Negociado_AfterUpdate()
    Util_SalvarRegistro
    CotacaoLancarProdFornecedor
End Sub'''},
         {"proc": "Código_da_Mercadoria_AfterUpdate", "inicio": "    CotacaoDefinirFabricante 'Trator"},
         {"proc": "Ctl1_AfterUpdate", "inicio": "    CotacaoDefinirFabricante 'Trator"},
         {"proc": "Ctl2_AfterUpdate", "inicio": "    CotacaoDefinirFabricante 'Trator"}]},

    {"objeto": "GestaoCompras_DetalhamentoCotacaoMercadorias",
     "controle_props": {"Mercadoria": {"Width": 3900}, "lblMercadoria": {"Width": 3900}},
     "controles": [
         {"tipo": "texto", "nome": "OutroFabricante", "esquerda": 6480, "topo": 30, "largura": 1750, "altura": 240,
          "props": {"ControlSource": "Outro Fabricante", "Locked": True}},
         {"tipo": "rotulo", "nome": "lblOutroFabricante", "secao": 1, "esquerda": 6480, "topo": 0, "largura": 1750, "altura": 405,
          "props": {"Caption": "Outro Fabricante\r\nFornecedor", "FontWeight": 700}}]},

    {"objeto": "GestaoCompras_PedidoMercadorias",
     "controle_props": {"Código da Mercadoria": {"Width": 3900}, "Produto": {"Width": 3700}},
     "controles": [
         {"tipo": "texto", "nome": "Fabricante", "esquerda": 6800, "topo": 75, "largura": 2050, "altura": 255,
          "props": {"ControlSource": "Fabricante"}},
         {"tipo": "rotulo", "nome": "lblFabricante", "secao": 1, "esquerda": 6800, "topo": 0, "largura": 1500, "altura": 240,
          "props": {"Caption": "Fabricante", "FontWeight": 700}}]},
]
json.dump(plano, open(sys.argv[1], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(plano), 'passos')
