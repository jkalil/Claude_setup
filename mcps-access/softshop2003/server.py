"""MCP softshop2003: as ferramentas de G:\\APP\\_softcom-fronts\\_bin (Access 2003 do SOFTSHOP, padrão visual, conferência
de VBA) como ferramentas do MCP. Cada ferramenta roda o script numa subprocess com tempo limite e devolve a saída.
Tudo que grava exige caminho de CÓPIA (nunca o front em C:\\Softcom\\Atualizações).
Tarefas longas (recriar2003 com dezenas de telas, kit-criar, fronts, bissecao2003) continuam pela linha de comando em
segundo plano. Guia completo: G:/APP/_softcom-fronts/_bin/LEIA-ME.md e a skill softcom (migracao-2003.md).
Regras: Access sempre na tela 5 (os scripts fazem); base = objeto da versão nova, do cliente só o acréscimo; compilar a cada etapa."""
import os
import subprocess
import sys

from mcp.server.fastmcp import FastMCP

BIN = os.environ.get('SOFTSHOP_BIN', r'G:\APP\_softcom-fronts\_bin')
PY = os.environ.get('SOFTSHOP_PY', sys.executable)
ACCESS = r'C:\Program Files (x86)\Microsoft Office\OFFICE11\MSACCESS.EXE'
mcp = FastMCP('softshop2003')


def copia(caminho: str) -> str:
    p = os.path.abspath(caminho)
    if 'atualiza' in p.lower() and 'softcom' in p.lower() and '_softcom-fronts' not in p.lower():
        raise ValueError('front original em C:\\Softcom\\Atualizações: copie para G:\\APP\\_softcom-fronts antes de gravar')
    if not os.path.exists(p):
        raise FileNotFoundError(p)
    return p


def rodar(script: str, *args: str, tempo: int = 900) -> str:
    env = {**os.environ, 'PYTHONIOENCODING': 'utf-8'}
    r = subprocess.run([PY, '-I', '-u', os.path.join(BIN, script), *args], capture_output=True, text=True,
                       encoding='utf-8', errors='replace', timeout=tempo, env=env)
    saida = (r.stdout + ('\n' + r.stderr if r.stderr.strip() else '')).strip()
    return f'[saída {r.returncode}]\n' + saida[-12000:]


@mcp.tool()
def exportar(front: str, pasta_saida: str, objetos: list[str]) -> str:
    """SaveAsText pelo Access 2003 (numa cópia temporária, só leitura). objetos: "2:Tela", "3:Relatório", "5:Módulo"."""
    return rodar('exportar2003.py', os.path.abspath(front), pasta_saida, *objetos)


@mcp.tool()
def compilar(front: str) -> str:
    """Compila o VBA no Access 2003 numa cópia temporária e diz se passou (e o erro, se não)."""
    return rodar('compilar2003.py', os.path.abspath(front))


@mcp.tool()
def desenho(copia_mdb: str, plano_json: str) -> str:
    """Aplica um plano do desenho2003.py (controles, propriedades, eventos, código, ordem do Tab) GRAVANDO na cópia."""
    return rodar('desenho2003.py', copia(copia_mdb), plano_json, tempo=1800)


@mcp.tool()
def religar(copia_mdb: str, banco: str) -> str:
    """Religa as tabelas vinculadas, consultas de passagem e Seguranca.SqlBase da cópia ao banco indicado."""
    return rodar('religar2003.py', copia(copia_mdb), banco)


@mcp.tool()
def compactar(copia_mdb: str) -> str:
    """Compacta a cópia pelo Access 2003 (/compact)."""
    return rodar('compactar2003.py', copia(copia_mdb), tempo=1300)


@mcp.tool()
def controles(arquivo_txt: str, nomes: list[str]) -> str:
    """Tipo, propriedades e rótulo de controles de uma tela exportada em texto."""
    return rodar('controle_info.py', arquivo_txt, *nomes, tempo=120)


@mcp.tool()
def layout(arquivo_txt: str, pai: str = '') -> str:
    """Controles de uma tela exportada, por seção/aba, com posição e tamanho (para achar espaço livre)."""
    return rodar('layout.py', arquivo_txt, *([pai] if pai else []), tempo=120)


@mcp.tool()
def padrao_mapa(pasta_textos: str, saida_md: str, lista_telas: str = '', plano_json: str = '',
                padrao_json: str = r'G:\APP\Softcom Reuso\_padrao\padrao_926.json') -> str:
    """Mapa das telas fora do padrão visual da 9.26 e, com plano_json, o plano de ajuste seguro para o desenho()."""
    extra = ([f'--telas={lista_telas}'] if lista_telas else []) + ([f'--plano={plano_json}'] if plano_json else [])
    return rodar('padrao_telas.py', 'mapa', padrao_json, pasta_textos, saida_md, *extra, tempo=600)


@mcp.tool()
def vba_lint(pasta_cache: str, saida_md: str, base_json: str = r'G:\APP\Softcom Reuso\_padrao\vba_lint_926.json',
             lista_objetos: str = '') -> str:
    """Confere o VBA sem abrir o Access (refs a controles/objetos inexistentes, duplicados, CONFERIR, Stop, erro engolido).
    pasta_cache: pasta do cache do Importador (com indice.txt e obj/). base_json vazio = mostra tudo."""
    extra = ([f'--base={base_json}'] if base_json else []) + ([f'--objetos={lista_objetos}'] if lista_objetos else [])
    return rodar('vba_lint.py', pasta_cache, saida_md, *extra, tempo=600)


@mcp.tool()
def acrescimos(obj_cliente: str, obj_oficial: str, itens: list[str]) -> str:
    """O que o cliente ACRESCENTOU/TIROU em procedimentos (cliente × oficial da mesma versão), para enxertar na versão nova.
    obj_*: pasta obj do cache do Importador. itens: "tela:Nome:proc1,proc2" (ou módulo:/relatório:).
    Fluxo: recriar2003 marca 'CONFERIR' -> acrescimos mostra o acréscimo -> desenho(plano com trocar/codigo) enxerta."""
    return rodar('acrescimos.py', obj_cliente, obj_oficial, *itens, tempo=300)


@mcp.tool()
def testar(front: str, pasta_saida: str, plano_json: str) -> str:
    """Teste EM USO (cópia temporária, tela 5, login por COM sem teclado): abre telas/consultas do plano com dados, registra
    toda mensagem (imagem do diálogo), tempo de abertura, print da tela e valores ('avaliar'), tempo de Requery
    ('tempo_requery'). Plano: [{"tela":..,"filtro":..,"antes":["Expr(…)"],"espera":s,"depois":[["campo",ctl,v],
    ["avaliar","[Forms]!…"],["tempo_requery",subform]]}, {"consulta": nome}]. Até ~15 min."""
    return rodar('testar2003.py', os.path.abspath(front), pasta_saida, plano_json, tempo=1800)


@mcp.tool()
def consultas_quebradas(front: str, front_base: str = '') -> str:
    """Consultas com coluna/tabela que não existe (viram 'parâmetro'). front_base: oficial, para mostrar só o novo."""
    return rodar('consultas_quebradas.py', os.path.abspath(front), *([f'--base={front_base}'] if front_base else []), tempo=900)


@mcp.tool()
def tabelas_locais(cliente: str, oficial: str, novo: str) -> str:
    """Campos de tabela LOCAL do front que o cliente criou e faltam na versão nova (o kit só informa; o código quebra em uso)."""
    return rodar('tabelas_locais3.py', cliente, oficial, novo, tempo=900)


@mcp.tool()
def conferir_bordas(arquivos_txt: list[str]) -> str:
    """Controles cortados por borda de quadro/linha ou sobrepostos, em telas exportadas (exportar)."""
    return rodar('conferir_bordas.py', *arquivos_txt, tempo=300)


@mcp.tool()
def layout_plano(spec_json: str, plano_saida: str) -> str:
    """Gera plano do desenho() com as medidas do guia de layout do Windows (pilha rótulo+campo, linha distribuída, quadro)."""
    return rodar('layout_plano.py', spec_json, plano_saida, tempo=120)


@mcp.tool()
def campos_faltando(front: str, telas_txt: list[str]) -> str:
    """Detector de #Nome?: controles cujo ControlSource não é campo da origem (RecordSource) da tela exportada."""
    return rodar('campos_faltando.py', os.path.abspath(front), *telas_txt, tempo=600)


@mcp.tool()
def nova_tela(copia_mdb: str, spec_json: str) -> str:
    """Cria tela nova pelo Access 2003 (CreateForm) com propriedades e código: {"nome","props","codigo"}. Grava na cópia."""
    return rodar('nova_tela2003.py', copia(copia_mdb), spec_json, tempo=900)


@mcp.tool()
def vincular(copia_mdb: str, nome_no_front: str, objeto_sql: str, tabela_modelo: str = 'Cadastro de mercadorias') -> str:
    """Vincula tabela/view do SQL Server (ex.: dbo.MinhaView) com a conexão de uma vinculada, salvando a senha."""
    return rodar('vincular2003.py', copia(copia_mdb), nome_no_front, objeto_sql, tabela_modelo, tempo=600)


@mcp.tool()
def importar(copia_mdb: str, itens: list[str]) -> str:
    """LoadFromText pelo Access 2003: itens "tipo:nome:arquivo.txt" (2 tela, 3 relatório, 5 módulo). Caminho Windows."""
    return rodar('importar2003.py', copia(copia_mdb), *itens, tempo=1800)


@mcp.tool()
def regravar(copia_mdb: str, itens: list[str]) -> str:
    """Regrava telas/relatórios pelo próprio Access 2003 (tira o que o 2016 gravou): itens "2:Tela"."""
    return rodar('regravar2003.py', copia(copia_mdb), *itens, tempo=1800)


@mcp.tool()
def recriar(copia_mdb: str, plano_json: str, simular: bool = False) -> str:
    """Recria em 3 vias (cliente × oficial da versão dele × nova) telas do plano. Longo: poucas telas por chamada;
    lote grande pela linha de comando em 2º plano. Conflito de código: fica o da nova + o do cliente comentado."""
    return rodar('recriar2003.py', copia(copia_mdb), plano_json, *(['--simular'] if simular else []), tempo=3600)


@mcp.tool()
def bissecao(front: str, suspeitos: list[str], pasta_versao_boa: str = '', varios: bool = True) -> str:
    """Acha o objeto que impede compilar: troca grupos pela versão boa (pasta do exportar de uma etapa que compila)
    e compila. suspeitos: "2:Tela"/"3:Relatório". Demora (~4 min por teste)."""
    extra = ([f'--trocar={pasta_versao_boa}'] if pasta_versao_boa else []) + (['--varios'] if varios else [])
    return rodar('bissecao2003.py', os.path.abspath(front), *suspeitos, *extra, tempo=3600)


@mcp.tool()
def entregar(trabalho_mdb: str, entrega_mdb: str) -> str:
    """Entrega segura: RECUSA se a entrega estiver aberta (.ldb; o usuário testa por ela — nunca sobrescrever nem encerrar
    o Access dele), copia, compacta, confere compilação (cópia temporária) e abre pelo DAO."""
    import shutil
    ldb = os.path.splitext(os.path.abspath(entrega_mdb))[0] + '.ldb'
    if os.path.exists(ldb):
        try:
            os.remove(ldb)
        except OSError:
            return f'DESTINO EM USO ({ldb}): peça ao usuário para fechar o SOFTSHOP/Access. Nada foi copiado.'
    shutil.copyfile(os.path.abspath(trabalho_mdb), os.path.abspath(entrega_mdb))
    saida = [rodar('compactar2003.py', os.path.abspath(entrega_mdb), tempo=1300),
             rodar('compilar2003.py', os.path.abspath(entrega_mdb), tempo=900)]
    try:
        import win32com.client
        db = win32com.client.Dispatch('DAO.DBEngine.120').OpenDatabase(os.path.abspath(entrega_mdb), False, True)
        saida.append(f'abre íntegro; telas: {db.Containers("Forms").Documents.Count}')
        db.Close()
    except Exception as e:
        saida.append(f'ERRO: a entrega não abre ({e})')
    return '\n'.join(saida)


if __name__ == '__main__':
    mcp.run()
