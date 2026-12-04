"""Pacote de texto (módulos, consultas, macro) da 1ª versão do Trator sobre a 9.26.
Uso: python -I trator_pacote.py <obj cliente> <obj 9.26> <saida>"""
import os
import re
import sys

C, N, SAIDA = sys.argv[1:4]
ENC = 'cp1252'
itens = []


def ler(pasta, prefixo):
    arqs = [f for f in os.listdir(pasta) if f.startswith(prefixo)]
    assert len(arqs) == 1, (prefixo, arqs)
    return arqs[0], open(os.path.join(pasta, arqs[0]), encoding=ENC, newline='').read()


def trocar(s, a, b, rotulo):
    nl = '\r\n' if '\r\n' in s else '\n'
    padrao = r'[ \t]*\r?\n'.join(re.escape(l.rstrip()) for l in a.split('\n'))
    achados = list(re.finditer(padrao, s))
    assert len(achados) == 1, (rotulo, len(achados), a[:80])
    m = achados[0]
    return s[:m.start()] + b.replace('\n', nl) + s[m.end():]


def gravar(tipo, nome, arquivo, texto, situacao='alterado', tipo_consulta=0):
    os.makedirs(os.path.join(SAIDA, 'objetos', 'A'), exist_ok=True)
    open(os.path.join(SAIDA, 'objetos', 'A', arquivo), 'w', encoding=ENC, newline='').write(texto)
    itens.append('\t'.join(['1', tipo, nome, arquivo, str(tipo_consulta), '1', situacao]))


# --- módulos novos do cliente (venda fracionada; duplicata por cliente, desligada como no cliente)
for nome in ('Cliente', 'basCliente'):
    arq, t = ler(C, 'módulo.' + nome + '.')
    gravar('módulo', nome, arq, t, 'novo')

# --- Softshop_Vendas: venda fracionada na tela de vendas
arq, t = ler(N, 'módulo.Softshop_Vendas.')
t = trocar(t, '''    If PermitirTroca And quantItem = 0 Then
        MsgBox "Quantidade Inválida!", vbCritical, getNomeApp & " - Avisa"
        Exit Function
    End If
''', '''    If PermitirTroca And quantItem = 0 Then
        MsgBox "Quantidade Inválida!", vbCritical, getNomeApp & " - Avisa"
        Exit Function
    End If

    'Trator: quantidade quebrada só em mercadoria com "Venda Fracionada" marcada
    If Not Mercadoria_PermitirSaidaFracionada(Nz(frmVendasSub.Controls("Código da Mercadoria"), 0), quantItem) Then
        MsgBox "Mercadoria não pode ser Fracionada!", vbCritical, getNomeApp & " - Avisa"
        Exit Function
    End If
''', 'Softshop_Vendas')
gravar('módulo', 'Softshop_Vendas', arq, t)

# --- Promocoes: preço de filial (tabela C fora da MATRIZ) no preço padrão do produto
arq, t = ler(N, 'módulo.Promocoes.')
t = trocar(t, '''    precoProdutoTipo = Nz(rsProduto("Preço de Venda"), 0)

    If Not rsPromocaoItem.EOF Then''', '''    precoProdutoTipo = Promocao_PrecoPadrao(rsProduto, LojaPromocao)

    If Not rsPromocaoItem.EOF Then''', 'Promocoes inicial')
t = trocar(t, '''    Case Else: precoProdutoTipo = Nz(rsProduto("Preço de Venda"), 0)''',
           '''    Case Else: precoProdutoTipo = Promocao_PrecoPadrao(rsProduto, LojaPromocao)''', 'Promocoes case else')
t = trocar(t, '''Public Function Promocao_PesquisaPrecoGetValorProduto(''', ''''Trator: mercadoria com "Preço Filial" marcado vende pela tabela C nas lojas que não são a MATRIZ.
Private Function Promocao_PrecoPadrao(ByVal rsProduto As Object, ByVal Loja As String) As Double
    Promocao_PrecoPadrao = Nz(rsProduto("Preço de Venda"), 0)
    If Nz(rsProduto("PrecoFilial"), 0) <> 0 And Loja <> "MATRIZ" And Nz(rsProduto("VendaC"), 0) > 0 Then Promocao_PrecoPadrao = rsProduto("VendaC")
End Function

Public Function Promocao_PesquisaPrecoGetValorProduto(''', 'Promocoes nova função')
gravar('módulo', 'Promocoes', arq, t)

# --- Softshop_GestaoCompras: Sugestão a partir da cotação, observação no e-mail, fabricante na ordem
arq, t = ler(N, 'módulo.Softshop_GestaoCompras.')
t = trocar(t, '''    ExportacaoArquivos_Run "GestaoCompras_DadosExportar", NomeArquivo:=CotacaoNomeAnexo & IDCotacao, caminhoArquivo:=cotacaoStrCaminhoPlanilha, mensagemConcluido:=False

    Util_OpenFormLoad tpBarra''', '''    ExportacaoArquivos_Run "GestaoCompras_DadosExportar", NomeArquivo:=CotacaoNomeAnexo & IDCotacao, caminhoArquivo:=cotacaoStrCaminhoPlanilha, mensagemConcluido:=False
    'Trator: planilha formatada com a observação do e-mail da cotação
    FormatarPlanilha cotacaoStrCaminhoPlanilha & "\\" & CotacaoNomeAnexo & IDCotacao, DCount("*", "GestaoCompras_DadosExportarFiltrar"), Nz(DLookup("ObsEmail", "GestaoCompras_Cotacao", "ID=" & IDCotacao), "")

    Util_OpenFormLoad tpBarra''', 'GC envio')
t = re.sub(r'(Set rsMercadoria = CurrentDb\.OpenRecordset\("SELECT )\[Produto\], \[Produto_Referencia\]( FROM \[GestaoCompras_CotacaoMercadorias\])', r'\1*\2', t, count=1)
t = trocar(t, '''        rsOrdemItens("Preco") = rsGestaoComprasCotacaoPrecos("Preco")
        rsOrdemItens.Update''', '''        rsOrdemItens("Preco") = rsGestaoComprasCotacaoPrecos("Preco")
        rsOrdemItens("Fabricante") = rsMercadoria("Fabricante") 'Trator
        rsOrdemItens.Update''', 'GC ordem')
t = t.rstrip('\r\n') + '''\r
\r
'Trator: abre a Sugestão de Compras já na cotação selecionada (menu do Painel de Cotações)\r
Public Function GestaoCompras_SugestaoAbrir()\r
    GestaoCompras_AbrirCotacaoSelecionada (gestaoCompras_Cotacao)\r
    Util_OpenForm ("GestaoCompras_Sugestao")\r
End Function\r
'''
gravar('módulo', 'Softshop_GestaoCompras', arq, t)

# --- basExcel: a planilha da cotação leva a observação do e-mail (parâmetro opcional: as chamadas da 9.26 não mudam).
#     No cliente a observação ia em linhas novas no topo; aqui vai abaixo dos dados, para não deslocar as colunas que a
#     importação da planilha (ImportarPlanilha da 9.26) lê de volta.
arq, t = ler(N, 'módulo.basExcel.')
t = trocar(t, '''Public Sub FormatarPlanilha(ByVal strCaminho As String, ByVal QuantidadeRegistros As Long)''',
           '''Public Sub FormatarPlanilha(ByVal strCaminho As String, ByVal QuantidadeRegistros As Long, Optional ByVal Mensagem As String = "")''', 'basExcel assinatura')
t = trocar(t, '''        .Cells(contarRegistros + 4, 1) = "ATENÇÃO: DIGITAR INFORMAÇÕES APENAS NAS COLUNAS DE COR VERDE."''',
           '''        .Cells(contarRegistros + 4, 1) = "ATENÇÃO: DIGITAR INFORMAÇÕES APENAS NAS COLUNAS DE COR VERDE."
        'Trator: observação do e-mail da cotação, abaixo do aviso (não desloca as linhas de dados)
        If Len(Mensagem) > 0 Then
            .Cells(contarRegistros + 5, 1) = "OBS: " & Mensagem
            .Cells(contarRegistros + 5, 1).Font.Bold = True
        End If''', 'basExcel obs')
gravar('módulo', 'basExcel', arq, t)

# --- consultas: pesquisa por prateleira (no campo nativo prateleira_loja) e clientes de consignação
arq, t = ler(C, 'consulta.PesquisaPreco_Prateleira.')
t = t.replace('[cadastro de mercadoriasLojas].Prateleiras', '[cadastro de mercadoriasLojas].prateleira_loja AS Prateleiras')
gravar('consulta', 'PesquisaPreco_Prateleira', arq, t, 'novo')
arq, t = ler(N, 'consulta.lista dos clientes5.')
t = t.replace('[Cadastro de Clientes].[Desativado]\r\nFROM', '[Cadastro de Clientes].[Desativado], [Cadastro de Clientes].ClienteConsignacao\r\nFROM', 1)
t = t.replace('[forms]![entradaatendente]![senhaid])))', '[forms]![entradaatendente]![senhaid])) AND (([Cadastro de Clientes].ClienteConsignacao)=Yes))', 1)
assert 'ClienteConsignacao)=Yes' in t
gravar('consulta', 'lista dos clientes_Consignacao', 'consulta.lista dos clientes_Consignacao.txt.sql', t, 'novo')

# --- Autokeys: Shift+F10 abre a pesquisa por prateleira (como no cliente)
arq, t = ler(N, 'macro.Autokeys.')
assert '"+{F10}"' not in t
bloco = 'Begin\r\n    MacroName ="+{F10}"\r\n    Action ="OpenForm"\r\n    Comment ="Trator: alterar prateleira"\r\n    Argument ="PesquisaPreco_Prateleira"\r\n' \
        '    Argument ="0"\r\n    Argument =""\r\n    Argument =""\r\n    Argument ="-1"\r\n    Argument ="0"\r\nEnd\r\n'
i = t.rfind('End\r\n')
t = t[:i + 5] + bloco + t[i + 5:]
gravar('macro', 'Autokeys', arq, t)

open(os.path.join(SAIDA, 'aplicar.tsv'), 'w', encoding='utf-8', newline='\n').write(
    '# marcado\ttipo\tnome\tarquivo\ttipo_consulta\tdevolve_linhas\tsituacao\n' + '\n'.join(itens) + '\n')
print('pacote:', len(itens), 'objetos')
