def ed(p, pares):
    s = open(p, encoding='utf-8', newline='').read()
    nl = '\r\n' if '\r\n' in s else '\n'
    for a, b in pares:
        a = a.replace('\n', nl); b = b.replace('\n', nl)
        assert a in s, (p, a[:90])
        s = s.replace(a, b, 1)
    open(p, 'w', encoding='utf-8', newline='').write(s)

ed(r'G:\APP\importador-softshop\Motor\KitReuso.cs', [
('''            log?.Invoke($"Prints de {telas.Count} telas (o Access aparece na tela por alguns segundos)...");
            PrintsTela.Capturar(c.A.Front, depois, dir, log);
            PrintsTela.Capturar(exBase.Front, antes, dir, log);''',
'''            if (SoftshopLogado.Disponivel(out var motivo))
            {
                // Como o operador vê: cópia aberta no SOFTSHOP, login pela entradaatendente, cada tela em uso.
                log?.Invoke($"Prints de {telas.Count} telas com o SOFTSHOP logado (o SOFTSHOP aparece na tela; não mexa no mouse)...");
                try
                {
                    SoftshopLogado.Capturar(c.A.Front, depois, dir, log);
                    SoftshopLogado.Capturar(exBase.Front, antes, dir, log);
                }
                catch (Exception e) { log?.Invoke("Prints logados falharam (" + e.Message + "): uso o modo estrutura."); }
            }
            else log?.Invoke("Prints em modo estrutura (" + motivo + ").");
            var faltam = depois.Where(p => !File.Exists(Path.Combine(dir, p.Arquivo))).ToList();
            var faltamAntes = antes.Where(p => !File.Exists(Path.Combine(dir, p.Arquivo))).ToList();
            if (faltam.Count > 0) PrintsTela.Capturar(c.A.Front, faltam, dir, log);
            if (faltamAntes.Count > 0) PrintsTela.Capturar(exBase.Front, faltamAntes, dir, log);'''),
])

ed(r'G:\APP\importador-softshop\Teste\Program.cs', [
('''        if (cmd == "prints")''',
'''        if (cmd == "login-softshop")
        {
            // Guarda o usuário/senha do SOFTSHOP (variáveis SOFTSHOP_USUARIO e SOFTSHOP_SENHA) criptografados pelo Windows.
            var u = Environment.GetEnvironmentVariable("SOFTSHOP_USUARIO");
            var s = Environment.GetEnvironmentVariable("SOFTSHOP_SENHA");
            if (string.IsNullOrEmpty(u) || string.IsNullOrEmpty(s)) { Console.WriteLine("defina SOFTSHOP_USUARIO e SOFTSHOP_SENHA"); return 2; }
            CredencialSoftshop.Salvar(u, s);
            Console.WriteLine("login do SOFTSHOP guardado (DPAPI) para o usuário " + u);
            return 0;
        }
        if (cmd == "prints-logado")
        {
            // prints-logado <front> <pasta> <tela1;tela2>
            var ped = a[3].Split(';').Select(t => new PrintsTela.Pedido { Tela = t, Arquivo = t + ".png" }).ToList();
            return SoftshopLogado.Capturar(a[1], ped, a[2], Console.WriteLine).Count == ped.Count ? 0 : 2;
        }
        if (cmd == "prints")'''),
])

ed(r'G:\APP\importador-softshop\Teste\Teste.csproj', [
('''<PackageReference Include="System.Drawing.Common" Version="8.0.0" />''',
'''<PackageReference Include="System.Drawing.Common" Version="8.0.0" />
    <PackageReference Include="System.Security.Cryptography.ProtectedData" Version="8.0.0" />'''),
])

ed(r'G:\APP\importador-softshop\App\TelaFronts.cs', [
('''                                            "Kit de reuso", MessageBoxButtons.YesNo, MessageBoxIcon.Question) == DialogResult.Yes;''',
'''                                            "Kit de reuso", MessageBoxButtons.YesNo, MessageBoxIcon.Question) == DialogResult.Yes;
            if (comPrints && !CredencialSoftshop.Existe)
                using (var l = new TelaLoginSoftshop())
                    if (l.ShowDialog(this) != DialogResult.OK) Log("Sem login do SOFTSHOP: prints em modo estrutura.");'''),
])

p = r'G:\APP\importador-softshop\App\ImportadorSoftshop.csproj'
s = open(p, encoding='utf-8', newline='').read()
if 'System.Security' not in s:
    s = s.replace('<Reference Include="Microsoft.VisualBasic" />', '<Reference Include="Microsoft.VisualBasic" />\n    <Reference Include="System.Security" />', 1)
open(p, 'w', encoding='utf-8', newline='').write(s)
print('ok')
