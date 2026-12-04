def ed(p, pares):
    s = open(p, encoding='utf-8', newline='').read()
    nl = '\r\n' if '\r\n' in s else '\n'
    for a, b in pares:
        a = a.replace('\n', nl); b = b.replace('\n', nl)
        assert a in s, (p, a[:90])
        s = s.replace(a, b, 1)
    open(p, 'w', encoding='utf-8', newline='').write(s)

ed(r'G:\APP\importador-softshop\Teste\Program.cs', [
('''                var nome = Opc("nome") ?? Path.GetFileNameWithoutExtension(arqs[0]);
                KitReuso.Criar(comp, nome, Opc("saida") ?? Relatorio.PastaPadrao(), bc, bo, Console.WriteLine);''',
'''                var nome = Opc("nome") ?? Path.GetFileNameWithoutExtension(arqs[0]);
                // kit-criar ... [--saida=<raiz do Softcom Reuso>] [--prints]
                KitReuso.Criar(comp, nome, Opc("saida") ?? KitReuso.PastaReusoPadrao(), bc, bo, Console.WriteLine, opc.Contains("--prints"));'''),
])

ed(r'G:\APP\importador-softshop\App\TelaFronts.cs', [
('''            var original = comparacao.Base ?? comparacao.B;
            var nome = Path.GetFileNameWithoutExtension(comparacao.A.Front);''',
'''            var original = comparacao.Base ?? comparacao.B;
            var nome = Microsoft.VisualBasic.Interaction.InputBox("Nome do cliente (vira a pasta dele no Softcom Reuso):", "Kit de reuso",
                                                                  Path.GetFileNameWithoutExtension(comparacao.A.Front)).Trim();
            if (nome.Length == 0) return;
            string raiz;
            using (var d = new FolderBrowserDialog { Description = "Pasta do Softcom Reuso (uma pasta por cliente fica dentro dela)", SelectedPath = KitReuso.PastaReusoPadrao() })
            {
                if (d.ShowDialog(this) != DialogResult.OK) return;
                raiz = d.SelectedPath;
            }
            KitReuso.LembrarPastaReuso(raiz);
            var comPrints = MessageBox.Show(this, "Gerar os prints das telas alteradas (antes e depois, com o que entrou em vermelho)?\\n\\n" +
                                                  "O Access aparece na tela por alguns segundos por tela; não mexa no mouse enquanto isso.",
                                            "Kit de reuso", MessageBoxButtons.YesNo, MessageBoxIcon.Question) == DialogResult.Yes;'''),
('''                    return KitReuso.Criar(c, nome, Relatorio.PastaPadrao(), ba, bo, Log);''',
'''                    return KitReuso.Criar(c, nome, raiz, ba, bo, Log, comPrints);'''),
])

p = r'G:\APP\importador-softshop\App\ImportadorSoftshop.csproj'
s = open(p, encoding='utf-8', newline='').read()
a = '<Reference Include="Microsoft.CSharp" />'
assert a in s
if 'Microsoft.VisualBasic' not in s:
    s = s.replace(a, a + '\n    <Reference Include="Microsoft.VisualBasic" />', 1)
open(p, 'w', encoding='utf-8', newline='').write(s)
print('ok')
