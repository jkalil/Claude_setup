import re
p = r'G:\APP\importador-softshop\Motor\KitReuso.cs'
s = open(p, encoding='utf-8', newline='').read()
nl = '\r\n' if '\r\n' in s else '\n'
ini = s.index('        static List<List<string>> Funcionalidades(List<ItemKitFront> front, List<ItemKitBanco> banco)')
fim = s.index('        /// <summary>Prints de cada tela do kit')
novo = '''        static List<List<string>> Funcionalidades(List<ItemKitFront> front, List<ItemKitBanco> banco)
        {
            // Cada tela (e cada macro) é o centro de uma funcionalidade: entra o que ela usa direto (consultas, módulos, tabela
            // local, colunas e procedimentos) e o banco que as consultas dela usam. Módulo compartilhado aparece em mais de uma.
            // Assim um módulo utilitário (Util, Softshop_Vendas) não junta o kit inteiro num grupo só.
            var porNome = front.ToDictionary(k => k.Tipo + " " + k.Nome, k => k);
            var usados = new HashSet<string>();
            var grupos = new List<List<string>>();
            foreach (var centro in front.Where(k => k.Tipo == FrontTexto.Tela || k.Tipo == FrontTexto.Macro))
            {
                var g = new List<string> { centro.Tipo + " " + centro.Nome };
                g.AddRange(centro.UsaBanco.Select(u => "banco " + u));
                foreach (var d in centro.Depende.Where(porNome.ContainsKey))
                {
                    var dep = porNome[d];
                    g.Add(d + (dep.Tipo == FrontTexto.Modulo && front.Count(o => o.Depende.Contains(d)) > 1 ? " (compartilhado)" : ""));
                    if (dep.Tipo == FrontTexto.Consulta || dep.Tipo == FrontTexto.TabelaLocal || dep.Tipo == FrontTexto.Modulo)
                        g.AddRange(dep.UsaBanco.Select(u => "banco " + u));
                }
                g = g.Distinct().ToList();
                foreach (var x in g) usados.Add(Regex.Replace(x, @" \\(compartilhado\\)$", ""));
                grupos.Add(g);
            }
            var resto = front.Select(k => k.Tipo + " " + k.Nome).Where(x => !usados.Contains(x))
                             .Concat(banco.Select(b => "banco " + (b.Tipo == "coluna" ? b.Tabela + "." + b.Nome : b.Nome)).Where(x => !usados.Contains(x)))
                             .ToList();
            if (resto.Count > 0) grupos.Add(resto);
            return grupos.Select(g => g.OrderBy(x => x.StartsWith("tela") || x.StartsWith("macro") ? 0 : x.StartsWith("banco") ? 2 : 1).ThenBy(x => x).ToList())
                         .OrderByDescending(g => g.Count(x => x.StartsWith("banco"))).ThenByDescending(g => g.Count).ToList();
        }

'''.replace('\n', nl)
s = s[:ini] + novo + s[fim:]
open(p, 'w', encoding='utf-8', newline='').write(s)
print('ok')
