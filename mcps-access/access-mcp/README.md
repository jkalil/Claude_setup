# access-mcp

Servidor MCP para bancos Microsoft Access (`.mdb`/`.accdb`) via COM (`win32com`) e para o que a instalação da
Softcom tem na máquina. Primeiro tenta se anexar a um Access já aberto (`GetObject`); se não houver, abre uma
instância oculta com o **VBA do arquivo desligado** (`AutomationSecurity = 3`: nem AutoExec nem tela de entrada).

Use sempre `db_path` de uma **cópia** do front (`G:\APP\_softcom-fronts\<cliente>\`): o `ACCESS_DB_PATH`
padrão aponta para um front real de cliente.

## Ferramentas de Access

- Leitura: `list_tables`, `get_table_columns`, `list_queries`, `get_query_sql`, `run_query` (só SELECT/WITH,
  até `max_rows`), `list_forms`, `list_reports`, `list_modules`, `get_module_code`, `describe_form`.
- Escrita: `create_query`, `update_query`, `create_module`, `set_module_code`, `create_form`, `create_control`,
  `set_form_property`, `set_control_property`.
- Exclusão (exige `allow_destructive=True`): `delete_query`, `delete_module`, `delete_form`, `delete_control`.

## Ferramentas da Softcom (`softcom.py`, só leitura)

Leem `C:\Program Files (x86)\Softcom Tecnologia` (troque com `SOFTCOM_DIR`). Nunca chamam serviço da Softcom e não
abrem `WebView2Data`, `*.config`, `SPEDConfig.db` nem pastas de empresa/log.

- `softcom_api_com(biblioteca, busca)`: classes (com ProgID do `CreateObject`), interfaces e métodos das DLLs COM
  da Softcom, lidos das type libraries. Cache em `%LOCALAPPDATA%\access-mcp\softcom_com.json` (refeito se um `.tlb` mudar).
- `softcom_integracoes(db_path, host)`: URLs (sem query string) e `CreateObject` no VBA do front, por módulo.
- `softcom_fiscal(tabela, busca)`: `cclasstrib` (reforma tributária IBS/CBS), `aliquota_uf`, `cest_ncm` (casa NCM por
  prefixo), `piscofins`, `gnre`, `tef`, `nfe_erros` (rejeições que o Emissor trata sozinho).
- `softcom_scripts_sql(nome)`: os scripts oficiais do `SetupSoftcomDLLs\Migrations\Scripts`.
- `softcom_conferir_oficiais(db_path)`: confere no SQL Server do front se cada objeto oficial existe e está igual ao
  script (diff quando difere). Usa consulta de passagem direta **temporária** (não gravada) com SELECT em `sys.sql_modules`.

Testado em 22/11/2026 no front `Ideal` (`BaseIdealNew`): 25 de 26 objetos oficiais no banco, 24 iguais,
`USP_BalancoRealizar` mais nova no banco (estoque por setor), `GestaoEstoque_Temp` ausente.

## Configuração

```
claude mcp get access-mcp
```

Depois de mudar o código, reconecte o servidor (`/mcp` no terminal do Claude Code) ou abra uma sessão nova.
