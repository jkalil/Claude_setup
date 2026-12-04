import re

def ed(p, pares):
    s = open(p, encoding='utf-8', newline='').read()
    nl = '\r\n' if '\r\n' in s else '\n'
    for a, b in pares:
        a = a.replace('\n', nl); b = b.replace('\n', nl)
        assert a in s, (p, a[:90])
        s = s.replace(a, b, 1)
    open(p, 'w', encoding='utf-8', newline='').write(s)

# ---------------------------------------------------------------- EstruturaTela: controles novos
ed(r'G:\APP\importador-softshop\Motor\EstruturaTela.cs', [
('''        /// <summary>Texto do resumo (B = destino, A = com a alteração).</summary>''',
'''        /// <summary>Nomes dos controles que o customizado tem e o original não (para destacar no print).</summary>
        internal static List<string> NovosControles(string textoOriginal, string textoCustom)
        {
            Separar(textoOriginal ?? "", out var desO, out _);
            Separar(textoCustom ?? "", out var desC, out _);
            var o = Controles(desO);
            return Controles(desC).Keys.Where(k => !o.ContainsKey(k) && !k.StartsWith("(")).ToList();
        }

        /// <summary>Texto do resumo (B = destino, A = com a alteração).</summary>'''),
])

# ---------------------------------------------------------------- KitReuso
p = r'G:\APP\importador-softshop\Motor\KitReuso.cs'
ed(p, [
('''        public static string Criar(ComparacaoFront c, string nome, string pastaRaiz, ConexaoBanco bancoA, ConexaoBanco bancoBase, Action<string> log)
        {
            var exBase = c.Base ?? c.B; // de onde a customização partiu: a base oficial, ou o B quando a comparação é de 2 vias
            var pasta = Path.Combine(pastaRaiz, "Kits", Limpo(nome) + "_" + DateTime.Now.ToString("yyyy-MM-dd_HH-mm-ss"));''',
'''        /// <summary>
        /// Raiz do "Softcom Reuso": uma pasta por cliente, um kit_data por criação e um LEIA-ME geral. Lembrada em
        /// %LOCALAPPDATA%\\ImportadorSoftshop\\pasta_reuso.txt; sem ela, Documentos\\Importador SOFTSHOP\\Softcom Reuso.
        /// </summary>
        public static string PastaReusoPadrao()
        {
            try
            {
                var arq = ArquivoPreferencia();
                if (File.Exists(arq))
                {
                    var p = File.ReadAllText(arq).Trim();
                    if (p.Length > 0) return p;
                }
            }
            catch { }
            return Path.Combine(Relatorio.PastaPadrao(), "Softcom Reuso");
        }

        public static void LembrarPastaReuso(string pasta)
        {
            try { Directory.CreateDirectory(Path.GetDirectoryName(ArquivoPreferencia())); File.WriteAllText(ArquivoPreferencia(), pasta); } catch { }
        }

        static string ArquivoPreferencia() =>
            Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "ImportadorSoftshop", "pasta_reuso.txt");

        /// <param name="prints">Prints antes/depois das telas alteradas (abre o Access visível por alguns segundos por tela).</param>
        public static string Criar(ComparacaoFront c, string nome, string pastaRaiz, ConexaoBanco bancoA, ConexaoBanco bancoBase, Action<string> log, bool prints = false)
        {
            var exBase = c.Base ?? c.B; // de onde a customização partiu: a base oficial, ou o B quando a comparação é de 2 vias
            var pasta = Path.Combine(pastaRaiz, Limpo(nome), "kit_" + DateTime.Now.ToString("yyyy-MM-dd_HH-mm-ss"));'''),
('''            GravarManifesto(pasta, c, nome, front, banco, bancoA, bancoBase);
            GravarScripts(pasta, banco);
            GravarLeiaMe(pasta, c, nome, front, banco, fora, avisoBanco, bancoA, bancoBase);
            log?.Invoke($"Kit pronto: {front.Count} objetos de front, {banco.Count} mudanças de banco, {fora.Count} itens fora do kit.");
            return pasta;''',
'''            LigarFuncoes(pasta, front);
            var grupos = Funcionalidades(front, banco);
            var telasPrint = new List<string>();
            if (prints)
            {
                try { telasPrint = GerarPrints(pasta, c, exBase, front, log); }
                catch (Exception e) { log?.Invoke("Prints não saíram: " + e.Message); }
            }

            GravarManifesto(pasta, c, nome, front, banco, bancoA, bancoBase);
            GravarScripts(pasta, banco);
            GravarLeiaMe(pasta, c, nome, front, banco, fora, avisoBanco, bancoA, bancoBase, grupos, telasPrint);
            AtualizarIndice(pastaRaiz);
            log?.Invoke($"Kit pronto: {front.Count} objetos de front, {banco.Count} mudanças de banco, {grupos.Count} funcionalidades, {fora.Count} itens fora do kit.");
            return pasta;'''),
('''        /// <summary>Hash de comparação: documento sem ruído; consulta pelo SQL; tabela local pela estrutura.</summary>''',
'''        // ------------------------------------------------------------------ funcionalidades e prints

        static readonly Regex Rotina = new Regex(@"^\\s*(?:Public\\s+|Private\\s+|Friend\\s+)?(?:Function|Sub)\\s+(\\w+)", RegexOptions.Multiline | RegexOptions.IgnoreCase);

        /// <summary>Liga objetos do kit que se usam: tela que chama função de módulo do kit, módulo que abre consulta do kit...</summary>
        static void LigarFuncoes(string pasta, List<ItemKitFront> front)
        {
            var textos = front.ToDictionary(k => k, k => TextoKit(pasta, k));
            var definidas = new List<KeyValuePair<string, ItemKitFront>>();
            foreach (var k in front.Where(k => k.Tipo == FrontTexto.Modulo))
                foreach (Match m in Rotina.Matches(textos[k]))
                    if (m.Groups[1].Value.Length >= 6) definidas.Add(new KeyValuePair<string, ItemKitFront>(m.Groups[1].Value, k));
            foreach (var k in front)
            {
                var t = textos[k];
                foreach (var outro in front.Where(o => o != k && o.Nome.Length >= 4))
                    if (Contem(t, outro.Nome) && !k.Depende.Contains(outro.Tipo + " " + outro.Nome)) k.Depende.Add(outro.Tipo + " " + outro.Nome);
                foreach (var d in definidas.Where(d => d.Value != k))
                    if (Contem(t, d.Key) && !k.Depende.Contains(d.Value.Tipo + " " + d.Value.Nome)) k.Depende.Add(d.Value.Tipo + " " + d.Value.Nome);
            }
        }

        static string TextoKit(string pasta, ItemKitFront k)
        {
            var arq = Path.Combine(pasta, "objetos", "custom", k.Arquivo);
            return k.Tipo == FrontTexto.Consulta || k.Tipo == FrontTexto.TabelaLocal ? File.ReadAllText(arq, FrontTexto.Ansi) : FrontTexto.NormalizarArquivo(arq, k.Tipo);
        }

        /// <summary>
        /// Agrupa o kit em funcionalidades: objetos de front e de banco ligados (um usa o outro) ficam juntos.
        /// É um ponto de partida: quem documenta o cliente dá o nome de cada funcionalidade.
        /// </summary>
        static List<List<string>> Funcionalidades(List<ItemKitFront> front, List<ItemKitBanco> banco)
        {
            var pai = new Dictionary<string, string>();
            Func<string, string> raiz = null;
            raiz = x => { if (!pai.ContainsKey(x)) pai[x] = x; return pai[x] == x ? x : (pai[x] = raiz(pai[x])); };
            Action<string, string> unir = (x, y) => { var a = raiz(x); var b = raiz(y); if (a != b) pai[a] = b; };
            foreach (var k in front)
            {
                var eu = k.Tipo + " " + k.Nome;
                raiz(eu);
                foreach (var u in k.UsaBanco) unir(eu, "banco " + u);
                foreach (var d in k.Depende) unir(eu, d);
            }
            foreach (var b in banco) raiz("banco " + (b.Tipo == "coluna" ? b.Tabela + "." + b.Nome : b.Nome));
            return pai.Keys.GroupBy(raiz).Select(g => g.OrderBy(x => x.StartsWith("banco") ? 0 : x.StartsWith("tela") ? 1 : 2).ThenBy(x => x).ToList())
                      .OrderByDescending(g => g.Count).ToList();
        }

        /// <summary>Prints de cada tela do kit: depois (customizado, com o que entrou em vermelho) e antes (original).</summary>
        static List<string> GerarPrints(string pasta, ComparacaoFront c, ExportacaoFront exBase, List<ItemKitFront> front, Action<string> log)
        {
            var telas = front.Where(k => k.Tipo == FrontTexto.Tela).ToList();
            if (telas.Count == 0) return new List<string>();
            var dir = Path.Combine(pasta, "prints");
            var depois = new List<PrintsTela.Pedido>();
            var antes = new List<PrintsTela.Pedido>();
            foreach (var k in telas)
            {
                var custom = File.ReadAllText(Path.Combine(pasta, "objetos", "custom", k.Arquivo), FrontTexto.Ansi);
                var baseArq = Path.Combine(pasta, "objetos", "base", k.Arquivo);
                var original = File.Exists(baseArq) ? File.ReadAllText(baseArq, FrontTexto.Ansi) : "";
                var arqBase = Limpo(k.Nome);
                var d = new PrintsTela.Pedido { Tela = k.Nome, Arquivo = arqBase + "_depois.png" };
                if (original.Length > 0) d.Destacar.AddRange(EstruturaTela.NovosControles(original, custom));
                depois.Add(d);
                if (original.Length > 0) antes.Add(new PrintsTela.Pedido { Tela = k.Nome, Arquivo = arqBase + "_antes.png" });
            }
            log?.Invoke($"Prints de {telas.Count} telas (o Access aparece na tela por alguns segundos)...");
            PrintsTela.Capturar(c.A.Front, depois, dir, log);
            PrintsTela.Capturar(exBase.Front, antes, dir, log);
            return telas.Select(k => k.Nome).ToList();
        }

        /// <summary>LEIA-ME geral do Softcom Reuso: um cliente por linha, com o kit mais recente.</summary>
        public static void AtualizarIndice(string raiz)
        {
            try
            {
                var sb = new StringBuilder();
                sb.AppendLine("# Softcom Reuso").AppendLine();
                sb.AppendLine("Customizações de clientes SOFTSHOP mapeadas para reaproveitar em outro cliente ou levar para a versão nova.");
                sb.AppendLine("Cada cliente tem uma pasta; cada `kit_<data>` é um kit completo (LEIA-ME com o passo a passo, prints, front e banco).");
                sb.AppendLine("Gerado pelo Importador SOFTSHOP (5. Comparar fronts → Criar kit de reuso; 6. Aplicar kit de reuso).").AppendLine();
                sb.AppendLine("| Cliente | Kit mais recente | Front | Banco | Funcionalidades | Documentação |").AppendLine("|---|---|---:|---:|---:|---|");
                foreach (var cli in Directory.GetDirectories(raiz).Where(d => !Path.GetFileName(d).StartsWith("_")).OrderBy(d => d))
                {
                    var kit = Directory.GetDirectories(cli, "kit_*").OrderBy(d => d).LastOrDefault();
                    if (kit == null) continue;
                    int nf = 0, nb = 0, ng = 0;
                    try { nf = File.ReadAllLines(Path.Combine(kit, "kit.tsv")).Count(l => !l.StartsWith("#") && l.Trim().Length > 0); } catch { }
                    try { nb = File.ReadAllLines(Path.Combine(kit, "banco", "banco.tsv")).Count(l => !l.StartsWith("#") && l.Trim().Length > 0); } catch { }
                    try { ng = File.ReadAllLines(Path.Combine(kit, "LEIA-ME.md")).Count(l => l.StartsWith("### Funcionalidade ")); } catch { }
                    var nomeCli = Path.GetFileName(cli);
                    var doc = File.Exists(Path.Combine(cli, "FUNCIONALIDADES.md")) ? $"[funcionalidades]({nomeCli}/FUNCIONALIDADES.md)" : "";
                    sb.AppendLine($"| {nomeCli} | [{Path.GetFileName(kit)}]({nomeCli}/{Path.GetFileName(kit)}/LEIA-ME.md) | {nf} | {nb} | {ng} | {doc} |");
                }
                File.WriteAllText(Path.Combine(raiz, "LEIA-ME.md"), sb.ToString(), new UTF8Encoding(false));
            }
            catch { }
        }

        /// <summary>Hash de comparação: documento sem ruído; consulta pelo SQL; tabela local pela estrutura.</summary>'''),
('''        static void GravarLeiaMe(string pasta, ComparacaoFront c, string nome, List<ItemKitFront> front, List<ItemKitBanco> banco, List<string> fora,
                                 string avisoBanco, ConexaoBanco ba, ConexaoBanco bb)
        {''',
'''        static void GravarLeiaMe(string pasta, ComparacaoFront c, string nome, List<ItemKitFront> front, List<ItemKitBanco> banco, List<string> fora,
                                 string avisoBanco, ConexaoBanco ba, ConexaoBanco bb, List<List<string>> grupos, List<string> telasPrint)
        {'''),
('''            sb.AppendLine("## Como aplicar em outro SOFTSHOP (mesma versão ou mais nova)").AppendLine();
            sb.AppendLine("- Importador → **6. Aplicar kit de reuso**, ou `Teste kit-aplicar <esta pasta> <front alvo> [--banco-alvo=Base]`.");
            sb.AppendLine("- O front alvo não é alterado: sai uma cópia `<front>_kit_<data>.mdb`. O banco alvo ganha backup antes e tudo vai numa transação.");
            sb.AppendLine("- Objeto do alvo igual ao original → trocado; igual ao customizado → já tem; diferente dos dois → **conflito** (não mexe;");
            sb.AppendLine("  os textos ficam em `aplicacao_<data>/conflitos` para juntar à mão ou pedir ao Claude).").AppendLine();
''',
'''            ComoReproduzir(sb, c, ba, bb);
            var config = banco.Where(x => x.Detalhe.Contains("no customizado =")).ToList();
            foreach (var b in config)
                sb.AppendLine($"- `{b.Tabela}.{b.Nome}` = {b.Detalhe.Substring(b.Detalhe.IndexOf("no customizado =") + 16).Replace(" (configuração do cliente: não é copiada)", "").Trim()}");
            if (config.Count == 0) sb.AppendLine("- nenhum");
            sb.AppendLine();

            if (grupos.Count > 0)
            {
                sb.AppendLine("## Funcionalidades (agrupadas pelo que se usa entre si)").AppendLine();
                int n = 0;
                foreach (var g in grupos)
                {
                    var telas = g.Where(x => x.StartsWith("tela ")).Select(x => x.Substring(5)).ToList();
                    var titulo = telas.Count > 0 ? string.Join(", ", telas.Take(3)) : g[0];
                    sb.AppendLine($"### Funcionalidade {++n}: {titulo}").AppendLine();
                    foreach (var x in g) sb.AppendLine("- " + x);
                    foreach (var t in telas.Where(telasPrint.Contains))
                    {
                        var a = "prints/" + Limpo(t) + "_antes.png";
                        var d = "prints/" + Limpo(t) + "_depois.png";
                        sb.AppendLine().Append($"Tela `{t}`: ");
                        if (File.Exists(Path.Combine(pasta, a.Replace('/', '\\\\')))) sb.Append($"[antes]({Uri.EscapeUriString(a)}) · ");
                        sb.AppendLine($"[depois, com o que entrou em vermelho]({Uri.EscapeUriString(d)})");
                        sb.AppendLine().AppendLine($"![{t}]({Uri.EscapeUriString(d)})");
                    }
                    sb.AppendLine();
                }
            }
'''),
('''            sb.AppendLine("- `banco/banco.tsv` + `banco/itens/*.sql`: cada mudança de banco. `banco/kit.sql`: tudo junto, para rodar à mão.");''',
'''            sb.AppendLine("- `banco/banco.tsv` + `banco/itens/*.sql`: cada mudança de banco. `banco/kit.sql`: tudo junto, para rodar à mão.");
            sb.AppendLine("- `prints/`: telas em modo estrutura, `_antes` (original) e `_depois` (customizado, controles novos em vermelho).");'''),
('''        // ================================================================== aplicar''',
'''        static void ComoReproduzir(StringBuilder sb, ComparacaoFront c, ConexaoBanco ba, ConexaoBanco bb)
        {
            var orig = (c.Base ?? c.B).Front;
            sb.AppendLine("## Como reproduzir em outro SOFTSHOP (passo a passo)").AppendLine();
            sb.AppendLine("**Pré-requisitos**").AppendLine();
            sb.AppendLine($"- O alvo é um SOFTSHOP da mesma versão do original (`{Path.GetFileName(orig)}`) ou mais nova. Em versão mais nova o kit mescla a");
            sb.AppendLine("  customização por cima do que a versão mudou e separa como conflito o que os dois mexeram no mesmo trecho.");
            sb.AppendLine("- Importador SOFTSHOP 1.7 ou mais novo, Microsoft Access instalado, acesso de dono ao banco do alvo (sa ou db_owner).");
            sb.AppendLine("- Feche o SOFTSHOP nos computadores do alvo (o front não é alterado, mas o banco recebe colunas e procedimentos).").AppendLine();
            sb.AppendLine("**Pela tela**").AppendLine();
            sb.AppendLine("1. Abra o Importador → **6. Aplicar kit de reuso**.");
            sb.AppendLine("2. Kit: esta pasta. Front alvo: o `.mdb` do cliente (o banco é lido do front; confira o nome).");
            sb.AppendLine("3. Deixe marcado: aplicar banco, backup antes, ligar a cópia ao banco. Não marque \"forçar conflitos\" na 1ª vez.");
            sb.AppendLine("4. Aplicar. Leia o resumo: banco (aplicados / já tinha / conflitos) e front (aplicados / mesclados / conflitos).").AppendLine();
            sb.AppendLine("**Pela linha de comando**").AppendLine();
            sb.AppendLine("```");
            sb.AppendLine("Teste kit-aplicar \"<esta pasta>\" \"<front alvo>.mdb\" --banco-alvo=<BaseDoCliente> --religar");
            sb.AppendLine("```").AppendLine();
            sb.AppendLine("**Depois de aplicar**").AppendLine();
            sb.AppendLine("1. Use a cópia `<front>_kit_<data>.mdb` (o front original fica intacto). Abra no Access e compile: Alt+F11 → Depurar → Compilar.");
            sb.AppendLine("2. Confira se `Seguranca.SqlBase` da cópia é o banco do cliente: o SOFTSHOP roda procedimento por ali (o kit troca com \"ligar ao banco\").");
            sb.AppendLine("3. Teste cada funcionalidade abaixo. Os conflitos ficam em `aplicacao_<data>/conflitos` (alvo, original, customizado e");
            sb.AppendLine("   `.mesclado-com-conflitos` com as marcas `<<<<<<<`): junte à mão e aplique de novo, ou peça ao Claude.");
            sb.AppendLine("4. Conferência independente: 5. Comparar fronts (A = cliente de origem, B = cópia com o kit) deve mostrar só o que ficou fora do kit.").AppendLine();
            sb.AppendLine("**Desfazer**").AppendLine();
            sb.AppendLine("- Front: apague a cópia `_kit_` e volte a usar o original.");
            sb.AppendLine("- Banco: restaure o backup `<banco>_antes_do_kit_<data>.bak` (o caminho está no log da aplicação), ou remova as colunas e");
            sb.AppendLine("  procedimentos da tabela \"Banco\" abaixo.").AppendLine();
            sb.AppendLine("**Valores de configuração do cliente de origem** (não vão no kit; ajuste no cliente novo pela tela, se quiser igual):").AppendLine();
        }

        // ================================================================== aplicar'''),
])
print('ok')
