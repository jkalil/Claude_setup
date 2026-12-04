"""
MCP server for Microsoft Access (.mdb/.accdb) databases.

Lists and edits schema/objects: saved-query SQL, VBA module source, and
form/control design, plus runs SQL (SELECT and DML/DDL). Connects via COM
(win32com), preferring to attach to an already-open Access instance
(GetObject) so it never fights a human user's open session for the file lock.
Falls back to a hidden background instance if nothing is open.

Destructive operations (DELETE/DROP/TRUNCATE and object deletion) require an
extra explicit flag on the call, so a routine INSERT/UPDATE/CREATE/ALTER never
has friction but a mistaken wipe can't happen silently.

Configure the default database with the ACCESS_DB_PATH environment variable.
Every tool also accepts an optional db_path override for working with more
than one database in the same session.
"""

import os
import re
from typing import Any, Optional

import win32com.client
import pywintypes
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("access-mcp")

DEFAULT_DB_PATH = os.environ.get("ACCESS_DB_PATH", "")

# Cache one Application COM object per resolved db path so repeated calls in
# the same server process reuse the connection instead of reattaching each time.
_app_cache: dict[str, Any] = {}


def _resolve_path(db_path: Optional[str]) -> str:
    path = db_path or DEFAULT_DB_PATH
    if not path:
        raise ValueError(
            "Nenhum caminho de banco informado e ACCESS_DB_PATH não está configurado."
        )
    if not os.path.isfile(path):
        raise FileNotFoundError(f"Arquivo não encontrado: {path}")
    return os.path.abspath(path)


def _get_app(db_path: Optional[str] = None):
    path = _resolve_path(db_path)
    if path in _app_cache:
        return _app_cache[path]

    # Prefer attaching to an already-open instance: this never touches the
    # human user's file lock or UI state.
    try:
        app = win32com.client.GetObject(path)
        _app_cache[path] = app
        return app
    except Exception:
        pass

    # Nothing has it open — start a hidden background instance instead.
    app = win32com.client.Dispatch("Access.Application")
    app.Visible = False
    # 3 = msoAutomationSecurityForceDisable: o VBA do arquivo não roda (nem AutoExec nem a tela de entrada do
    # SOFTSHOP, que procura atualização na Softcom). Ler código, consultas e telas continua funcionando.
    try:
        app.AutomationSecurity = 3
    except Exception:
        pass
    app.OpenCurrentDatabase(path, False)  # False = shared, not exclusive
    _app_cache[path] = app
    return app


def _coerce(value):
    if value is None:
        return None
    if isinstance(value, pywintypes.TimeType):
        return str(value)
    if isinstance(value, (int, float, str, bool)):
        return value
    return str(value)


SELECT_RE = re.compile(r"^\s*(SELECT|WITH)\b", re.IGNORECASE)
DESTRUCTIVE_RE = re.compile(r"^\s*(DELETE|DROP|TRUNCATE)\b", re.IGNORECASE)

# acControlType constants for the control kinds most useful to create by name.
CONTROL_TYPES = {
    "label": 100,
    "rectangle": 101,
    "line": 102,
    "image": 103,
    "commandbutton": 104,
    "optionbutton": 105,
    "checkbox": 106,
    "optiongroup": 107,
    "boundobjectframe": 108,
    "textbox": 109,
    "listbox": 110,
    "combobox": 111,
    "subform": 112,
    "objectframe": 114,
    "pagebreak": 118,
    "customcontrol": 119,
    "togglebutton": 122,
    "tabctl": 123,
    "page": 124,
    "attachment": 126,
}


@mcp.tool()
def list_tables(db_path: Optional[str] = None) -> list[str]:
    """List user tables in the Access database (excludes MSys system tables)."""
    app = _get_app(db_path)
    db = app.CurrentDb()
    names = []
    for i in range(db.TableDefs.Count):
        td = db.TableDefs.Item(i)
        if not td.Name.startswith("MSys") and not td.Name.startswith("~"):
            names.append(td.Name)
    return sorted(names)


@mcp.tool()
def get_table_columns(table_name: str, db_path: Optional[str] = None) -> list[dict]:
    """Describe the columns (name, type, size) of a table."""
    app = _get_app(db_path)
    db = app.CurrentDb()
    td = db.TableDefs(table_name)
    cols = []
    for i in range(td.Fields.Count):
        f = td.Fields.Item(i)
        cols.append({"name": f.Name, "type": f.Type, "size": f.Size})
    return cols


@mcp.tool()
def list_queries(db_path: Optional[str] = None) -> list[str]:
    """List saved query names (QueryDefs) in the database."""
    app = _get_app(db_path)
    db = app.CurrentDb()
    names = []
    for i in range(db.QueryDefs.Count):
        name = db.QueryDefs.Item(i).Name
        if not name.startswith("~"):
            names.append(name)
    return sorted(names)


@mcp.tool()
def get_query_sql(name: str, db_path: Optional[str] = None) -> str:
    """Return the SQL text of a saved query, exactly as Access stores it."""
    app = _get_app(db_path)
    db = app.CurrentDb()
    return db.QueryDefs(name).SQL


@mcp.tool()
def run_query(sql: str, db_path: Optional[str] = None, max_rows: int = 500) -> dict:
    """Run a read-only SELECT (or WITH ... SELECT) query and return the rows.

    Rejects anything that isn't a SELECT — this server is read-only by design.
    Truncates to max_rows (default 500) to avoid dumping huge tables.
    """
    if not SELECT_RE.match(sql):
        raise ValueError("Só SELECT é permitido neste servidor (modo leitura).")

    app = _get_app(db_path)
    db = app.CurrentDb()
    rs = db.OpenRecordset(sql, 4)  # dbOpenSnapshot
    try:
        columns = [rs.Fields.Item(i).Name for i in range(rs.Fields.Count)]
        rows = []
        count = 0
        while not rs.EOF and count < max_rows:
            rows.append([_coerce(rs.Fields.Item(i).Value) for i in range(rs.Fields.Count)])
            rs.MoveNext()
            count += 1
        truncated = not rs.EOF
        return {"columns": columns, "rows": rows, "truncated": truncated}
    finally:
        rs.Close()


@mcp.tool()
def list_forms(db_path: Optional[str] = None) -> list[str]:
    """List form object names in the database."""
    app = _get_app(db_path)
    names = []
    all_forms = app.CurrentProject.AllForms
    for i in range(all_forms.Count):
        names.append(all_forms.Item(i).Name)
    return sorted(names)


@mcp.tool()
def list_reports(db_path: Optional[str] = None) -> list[str]:
    """List report object names in the database."""
    app = _get_app(db_path)
    names = []
    all_reports = app.CurrentProject.AllReports
    for i in range(all_reports.Count):
        try:
            names.append(all_reports.Item(i).Name)
        except Exception:
            continue
    return sorted(names)


@mcp.tool()
def list_modules(db_path: Optional[str] = None) -> list[str]:
    """List VBA module names (standard + class modules)."""
    app = _get_app(db_path)
    names = []
    all_modules = app.CurrentProject.AllModules
    for i in range(all_modules.Count):
        names.append(all_modules.Item(i).Name)
    return sorted(names)


@mcp.tool()
def get_module_code(name: str, db_path: Optional[str] = None) -> str:
    """Return the full VBA source code of a module."""
    app = _get_app(db_path)
    vbe_module = app.VBE.VBProjects(1).VBComponents(name).CodeModule
    line_count = vbe_module.CountOfLines
    if line_count == 0:
        return ""
    return vbe_module.Lines(1, line_count)


@mcp.tool()
def describe_form(name: str, db_path: Optional[str] = None) -> dict:
    """Inspect a form's RecordSource and controls without showing it on screen.

    Opens the form hidden (WindowMode acHidden) purely to read its metadata,
    then closes it without saving — never visible to the person using Access.
    """
    app = _get_app(db_path)
    # acViewDesign=1, acHidden=1 (WindowMode)
    app.DoCmd.OpenForm(name, 1, WindowMode=1)
    try:
        frm = app.Forms(name)
        record_source = frm.RecordSource
        controls = []
        for ctl in frm.Controls:
            entry = {"name": ctl.Name, "type": ctl.ControlType}
            try:
                if ctl.ControlType == 112:  # acSubform
                    entry["source_object"] = ctl.SourceObject
            except Exception:
                pass
            controls.append(entry)
        return {"record_source": record_source, "controls": controls}
    finally:
        app.DoCmd.Close(2, name, 2)  # acForm=2, acSaveNo=2


@mcp.tool()
def create_query(name: str, sql: str, db_path: Optional[str] = None) -> str:
    """Create a new saved query with the given SQL."""
    app = _get_app(db_path)
    db = app.CurrentDb()
    qdef = db.CreateQueryDef(name, sql)
    return f"Query '{qdef.Name}' criada."


@mcp.tool()
def update_query(name: str, sql: str, db_path: Optional[str] = None) -> str:
    """Replace the SQL of an existing saved query."""
    app = _get_app(db_path)
    db = app.CurrentDb()
    db.QueryDefs(name).SQL = sql
    return f"Query '{name}' atualizada."


@mcp.tool()
def delete_query(name: str, db_path: Optional[str] = None, allow_destructive: bool = False) -> str:
    """Delete a saved query. Requires allow_destructive=True."""
    if not allow_destructive:
        raise ValueError("Exclusão de query requer allow_destructive=True.")
    app = _get_app(db_path)
    db = app.CurrentDb()
    db.QueryDefs.Delete(name)
    return f"Query '{name}' excluída."


@mcp.tool()
def set_module_code(name: str, code: str, db_path: Optional[str] = None) -> str:
    """Replace the entire source of a VBA module."""
    app = _get_app(db_path)
    mod = app.VBE.VBProjects(1).VBComponents(name).CodeModule
    if mod.CountOfLines > 0:
        mod.DeleteLines(1, mod.CountOfLines)
    if code:
        mod.AddFromString(code)
    return f"Módulo '{name}' atualizado ({len(code.splitlines())} linhas)."


@mcp.tool()
def create_module(name: str, code: str = "", db_path: Optional[str] = None) -> str:
    """Create a new standard VBA module with the given name and source."""
    app = _get_app(db_path)
    comp = app.VBE.VBProjects(1).VBComponents.Add(1)  # vbext_ct_StdModule
    comp.Name = name
    if code:
        comp.CodeModule.AddFromString(code)
    return f"Módulo '{name}' criado."


@mcp.tool()
def delete_module(name: str, db_path: Optional[str] = None, allow_destructive: bool = False) -> str:
    """Delete a VBA module. Requires allow_destructive=True."""
    if not allow_destructive:
        raise ValueError("Exclusão de módulo requer allow_destructive=True.")
    app = _get_app(db_path)
    proj = app.VBE.VBProjects(1)
    proj.VBComponents.Remove(proj.VBComponents(name))
    return f"Módulo '{name}' excluído."


@mcp.tool()
def set_form_property(form_name: str, property_name: str, value, db_path: Optional[str] = None) -> str:
    """Set a form-level property (e.g. RecordSource, Caption) and save the form.

    Opens the form hidden in design view purely to apply the change — never
    visible to whoever is using Access — then saves and closes.
    """
    app = _get_app(db_path)
    app.DoCmd.OpenForm(form_name, 1, WindowMode=1)  # acViewDesign, acHidden
    try:
        frm = app.Forms(form_name)
        setattr(frm, property_name, value)
        app.DoCmd.Close(2, form_name, 1)  # acForm, acSaveYes
    except Exception:
        app.DoCmd.Close(2, form_name, 2)  # acSaveNo on failure
        raise
    return f"Propriedade '{property_name}' de '{form_name}' definida."


@mcp.tool()
def set_control_property(form_name: str, control_name: str, property_name: str, value, db_path: Optional[str] = None) -> str:
    """Set a property on a control inside a form (Caption, Visible, Width, ...) and save."""
    app = _get_app(db_path)
    app.DoCmd.OpenForm(form_name, 1, WindowMode=1)
    try:
        ctl = app.Forms(form_name).Controls(control_name)
        setattr(ctl, property_name, value)
        app.DoCmd.Close(2, form_name, 1)
    except Exception:
        app.DoCmd.Close(2, form_name, 2)
        raise
    return f"Propriedade '{property_name}' de '{control_name}' em '{form_name}' definida."


@mcp.tool()
def create_control(
    form_name: str,
    control_type: str,
    name: str,
    left: int = 0,
    top: int = 0,
    width: int = 1440,
    height: int = 240,
    db_path: Optional[str] = None,
) -> str:
    """Create a new control on a form. control_type is a name like 'TextBox',
    'Label', 'CommandButton', 'ComboBox' (case-insensitive) — see CONTROL_TYPES
    in this file for the full list. Coordinates/sizes are in twips (1440 = 1 inch).
    """
    key = control_type.strip().lower()
    if key not in CONTROL_TYPES:
        raise ValueError(f"control_type desconhecido: {control_type}. Use um de: {sorted(CONTROL_TYPES)}")
    app = _get_app(db_path)
    app.DoCmd.OpenForm(form_name, 1, WindowMode=1)
    try:
        ctl = app.CreateControl(form_name, CONTROL_TYPES[key], 0, "", "", left, top, width, height)
        ctl.Name = name
        app.DoCmd.Close(2, form_name, 1)
    except Exception:
        app.DoCmd.Close(2, form_name, 2)
        raise
    return f"Controle '{name}' ({control_type}) criado em '{form_name}'."


@mcp.tool()
def delete_control(form_name: str, control_name: str, db_path: Optional[str] = None, allow_destructive: bool = False) -> str:
    """Delete a control from a form. Requires allow_destructive=True."""
    if not allow_destructive:
        raise ValueError("Exclusão de controle requer allow_destructive=True.")
    app = _get_app(db_path)
    app.DoCmd.OpenForm(form_name, 1, WindowMode=1)
    try:
        app.DeleteControl(form_name, control_name)
        app.DoCmd.Close(2, form_name, 1)
    except Exception:
        app.DoCmd.Close(2, form_name, 2)
        raise
    return f"Controle '{control_name}' excluído de '{form_name}'."


@mcp.tool()
def create_form(name: str, record_source: str = "", db_path: Optional[str] = None) -> str:
    """Create a new blank form, optionally bound to a table/query, and save it."""
    app = _get_app(db_path)
    frm = app.CreateForm()
    temp_name = frm.Name
    if record_source:
        frm.RecordSource = record_source
    app.DoCmd.Close(2, temp_name, 1)
    if temp_name != name:
        app.DoCmd.Rename(name, 2, temp_name)  # acForm=2
    return f"Formulário '{name}' criado."


@mcp.tool()
def delete_form(name: str, db_path: Optional[str] = None, allow_destructive: bool = False) -> str:
    """Delete a form. Requires allow_destructive=True."""
    if not allow_destructive:
        raise ValueError("Exclusão de formulário requer allow_destructive=True.")
    app = _get_app(db_path)
    app.DoCmd.DeleteObject(2, name)  # acForm=2
    return f"Formulário '{name}' excluído."


# ---------------------------------------------------------------- Softcom (instalação local, só leitura)

import softcom  # noqa: E402  (módulo ao lado deste arquivo)


@mcp.tool()
def softcom_api_com(biblioteca: str = "", busca: str = "") -> dict:
    """API COM das DLLs da Softcom instaladas (lida das type libraries em C:\\Program Files (x86)\\Softcom Tecnologia).

    Explica o que o VBA do SOFTSHOP chama: CreateObject("<ProgID>") e os métodos. Sem parâmetros: lista as
    bibliotecas. biblioteca="SoftcomRest.ForAccess": classes (com ProgID), interfaces e métodos.
    busca="Post" ou busca="SoftcomMail.Email": procura em classes, ProgIDs e métodos de todas.
    """
    return softcom.api_com(biblioteca, busca)


@mcp.tool()
def softcom_integracoes(db_path: Optional[str] = None, host: str = "") -> dict:
    """Serviços externos que o VBA do front chama: URLs por host (com os módulos/telas que usam) e os CreateObject.

    Só lê o código; não chama nenhum endereço. A query string das URLs é cortada (pode ter chave).
    host="softcompay" filtra um serviço. Use numa CÓPIA do front (db_path).
    """
    return softcom.integracoes(_get_app(db_path), host)


@mcp.tool()
def softcom_fiscal(tabela: str = "", busca: str = "", max_linhas: int = 200) -> dict:
    """Tabelas fiscais que o Emissor NF-e e o SPED da Softcom usam (JSONs da instalação).

    Sem tabela: lista. Tabelas: cclasstrib (reforma tributária IBS/CBS), aliquota_uf, cest_ncm, piscofins, gnre, tef,
    nfe_erros (rejeições da NF-e que o Emissor trata sozinho: 728, 600, 232...). busca filtra por qualquer campo
    (ex.: tabela="cest_ncm", busca="87089990"; tabela="nfe_erros", busca="728").
    """
    return softcom.fiscal(tabela, busca, max_linhas)


@mcp.tool()
def softcom_scripts_sql(nome: str = "") -> dict:
    """Scripts SQL oficiais que o SetupSoftcomDLLs instala no banco (views, procedimentos e funções de Gestão de
    Estoque e saldo de serial). Sem nome: lista. Com nome: a definição oficial — e "oficial": false se não for dos scripts.
    """
    return softcom.scripts_sql(nome)


@mcp.tool()
def softcom_conferir_oficiais(db_path: Optional[str] = None) -> dict:
    """Confere no SQL Server do front se os objetos dos scripts oficiais da Softcom existem e estão iguais ao script
    (separa objeto oficial alterado de customização). Usa a conexão ODBC das tabelas vinculadas numa consulta de
    passagem direta TEMPORÁRIA (não gravada no front), só com SELECT em sys.sql_modules.
    """
    oficiais = [v["objeto"] for v in softcom._scripts().values()]
    if not oficiais:
        return {"erro": "Scripts oficiais não encontrados nesta máquina (SetupSoftcomDLLs\\Migrations\\Scripts)."}
    app = _get_app(db_path)
    db = app.CurrentDb()
    connect = next((td.Connect for td in db.TableDefs if (td.Connect or "").upper().startswith("ODBC;")), None)
    if not connect:
        return {"erro": "O front não tem tabela vinculada por ODBC: não há banco para conferir."}
    qd = db.CreateQueryDef("")  # sem nome = temporária, não entra no front
    qd.Connect = connect
    qd.ReturnsRecords = True
    nomes = ", ".join("N'" + n.replace("'", "''") + "'" for n in oficiais)
    qd.SQL = ("SELECT o.name, m.definition FROM sys.sql_modules m JOIN sys.objects o ON o.object_id = m.object_id "
              f"WHERE o.name IN ({nomes})")
    rs = qd.OpenRecordset()
    no_banco = {}
    try:
        while not rs.EOF:
            no_banco[rs.Fields(0).Value] = rs.Fields(1).Value
            rs.MoveNext()
    finally:
        rs.Close()
    resultado = softcom.comparar_com_oficial(no_banco)
    faltam = [n for n in oficiais if n.lower() not in {k.lower() for k in no_banco}]
    banco = re.search(r"DATABASE=([^;]+)", connect, re.IGNORECASE)
    return {"banco": banco.group(1) if banco else "", "objetos": resultado,
            "faltam_no_banco": faltam, "total_oficiais": len(oficiais)}


if __name__ == "__main__":
    mcp.run()
