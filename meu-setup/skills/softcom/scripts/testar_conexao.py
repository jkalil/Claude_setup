"""Testa (só leitura) a conexão com a base SOFTSHOP de um cliente.

Uso:  python testar_conexao.py "PROVIDER=SQLNCLI11;DATA SOURCE=26.x.x.x\\SQLEXPRESS,5433;DATABASE=BaseX;USER ID=sa;PASSWORD=..."
      python testar_conexao.py --self-test
Aceita a string do OLE DB (SQLOLEDB/SQLNCLI11) como o usuário cola. Não imprime a senha.
"""
import sys


def parse(s):
    kv = {}
    for part in s.strip().strip('"').split(';'):
        if '=' in part:
            k, v = part.split('=', 1)
            kv[k.strip().upper()] = v.strip()
    srv = kv.get('DATA SOURCE') or kv.get('SERVER') or ''
    return {
        'server': srv,
        'database': kv.get('DATABASE') or kv.get('INITIAL CATALOG') or 'master',
        'user': kv.get('USER ID') or kv.get('UID') or 'sa',
        'password': kv.get('PASSWORD') or kv.get('PWD') or '',
    }


def odbc(c, driver='ODBC Driver 17 for SQL Server'):
    # Driver 18 exige TLS; o 17 conecta em SQL 2014 Express sem certificado.
    return (f"DRIVER={{{driver}}};SERVER={c['server']};DATABASE={c['database']};"
            f"UID={c['user']};PWD={c['password']};Connection Timeout=10")


SQL = """
SELECT @@SERVERNAME, DB_NAME(), CAST(SERVERPROPERTY('ProductVersion') AS varchar(20)),
       CAST(LOGINPROPERTY('sa','IsLocked') AS int),
       (SELECT CONVERT(varchar(10), MAX(Data), 112) FROM [Vendas Efetuadas] WHERE Data <= GETDATE())
"""


def main(s):
    import pyodbc
    c = parse(s)
    print(f"servidor={c['server']} banco={c['database']} usuario={c['user']}")
    try:
        cn = pyodbc.connect(odbc(c), readonly=True)
    except pyodbc.Error as e:
        msg = str(e)
        print('FALHOU:', msg[:300])
        if '18456' in msg:
            print('dica: 18456 = senha errada ou sa bloqueado (estado 78). Ver conexao-odbc.md.')
        elif '08001' in msg or 'timeout' in msg.lower():
            print('dica: sem rota/porta. Radmin ligado? Porta 5433 liberada no firewall do cliente?')
        return 1
    try:
        row = cn.cursor().execute(SQL).fetchone()
        print(f"@@SERVERNAME={row[0]} DB={row[1]} versao={row[2]} sa_bloqueado={row[3]} ultima_venda={row[4]}")
    except pyodbc.Error as e:
        row = cn.cursor().execute("SELECT @@SERVERNAME, DB_NAME()").fetchone()
        print(f"@@SERVERNAME={row[0]} DB={row[1]} (sem [Vendas Efetuadas]: {str(e)[:120]})")
    return 0


def self_test():
    c = parse('PROVIDER=SQLNCLI11;DATA SOURCE=26.20.84.85\\SQLEXPRESS,5433;DATABASE=BaseDiegoCar;USER ID=sa;PASSWORD=a=b;')
    assert c == {'server': '26.20.84.85\\SQLEXPRESS,5433', 'database': 'BaseDiegoCar', 'user': 'sa', 'password': 'a=b'}, c
    assert 'SERVER=26.20.84.85\\SQLEXPRESS,5433;' in odbc(c)
    assert parse('Server=x;Initial Catalog=y;UID=u;PWD=p')['database'] == 'y'
    print('ok')
    return 0


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    sys.exit(self_test() if sys.argv[1] == '--self-test' else main(sys.argv[1]))
