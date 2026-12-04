# Conectar na base do cliente (ODBC / SQL Server)

O usuário cola uma string do OLE DB, por exemplo:
`PROVIDER=SQLNCLI11;DATA SOURCE=26.x.x.x\SQLEXPRESS,5433;DATABASE=BaseCliente;USER ID=sa;PASSWORD=...;`
(às vezes `PROVIDER=SQLOLEDB`). Apareceu em 5 conversas: OvosMaster, DiegoCar, Farma Arena, sa bloqueado e baixa de empresa.

## Testar primeiro (só leitura)

```bash
python ~/.claude/skills/softcom/scripts/testar_conexao.py "<string colada>"
```

O script mostra `@@SERVERNAME`, o banco, a versão, se o `sa` está bloqueado e a data da última venda, sem imprimir a senha.
Clientes de linha de comando na máquina: `sqlcmd` (ODBC 17) e `pyodbc`, com drivers 11/17/18 e Native Client 11.
Use o **ODBC Driver 17**: o 18 exige TLS e falha em SQL 2014 Express sem certificado.

## Endereços

- IPs `26.x.x.x` são do **Radmin VPN**. Se der timeout ou 08001, pergunte se o Radmin está ligado nas duas pontas e se a porta 5433 está liberada no firewall do cliente.
- **`26.20.84.85` = HOMELAB\SQLEXPRESS**: é a máquina de cópias e testes (BaseDiegoCar, BaseTratorPecasNovo, a antiga cópia da Farma Arena). Ela **não** é a base de produção de ninguém.
- Farma Arena real: `26.83.193.63\SQLEXPRESS,5433` (servidor `FARMARENA`).

## Erros comuns

| Erro | Causa | O que fazer |
|---|---|---|
| 18456 "senha não correspondeu" | senha errada | confirmar a senha com o usuário |
| 18456 estado 78 / "conta bloqueada" | `sa` com `CHECK_POLICY=ON` bloqueou depois de várias tentativas erradas | ver abaixo |
| 08001 / timeout | sem rota | Radmin, porta 5433, instância `\SQLEXPRESS` com porta fixa |
| "Login timeout" só pelo front | DSN do Windows aponta para outro servidor | conferir o DSN `Softcom_Softshop9.26.0.0` e a tabela local `Seguranca` (ver SKILL.md) |

**`sa` bloqueado (22/11/2026):** uma máquina com a senha antiga ficou tentando entrar e bloqueou o `sa`. Trocar a senha **sem** `UNLOCK` não desbloqueia.
Para desbloquear sem trocar a senha, logado como Windows no SSMS:
```sql
ALTER LOGIN sa WITH CHECK_POLICY = OFF;
ALTER LOGIN sa WITH CHECK_POLICY = ON;
```
Se a senha também mudou: `ALTER LOGIN sa WITH PASSWORD = '<senha>' UNLOCK;`.
Depois descubra qual IP do log continua tentando com a senha antiga. Senão o `sa` bloqueia de novo.
Isso é configuração de segurança: rode só quando o usuário pedir.

## Antes de gravar qualquer coisa

1. Confira `@@SERVERNAME` e a data da última venda. Gravar na cópia em vez da base real já aconteceu uma vez (Farma Arena, 18/11).
2. Faça backup `COPY_ONLY` antes. Não use backup normal, que quebra a cadeia de backup do cliente.
3. Ensaie com `BEGIN TRAN … ROLLBACK`, mostre o antes e o depois e só então rode com `COMMIT`.
4. Escreva datas como `'yyyymmdd'`: os servidores estão em português e `'2026-11-24'` pode virar dia/mês trocado.
5. Salve os scripts em `G:\APP\Supersoftcom\relatorios\<cliente>\`.

Nunca grave a senha do `sa` em arquivo, log ou commit.
