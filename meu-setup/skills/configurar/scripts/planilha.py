"""Planilha final do lote: Cidade, CNPJ, Tipo, Nome (fantasia antiga), Razão Social, URL.

Uso: python planilha.py lotes\\2026-12-01\\clientes.json lotes\\2026-12-01\\empresa_lido.json
empresa_lido.json = {cnpj: {"fantasia": ..., "razao_social": ..., "auto_cidade_id": "CIDADE - UF", ...}} lido ANTES de trocar a fantasia.
"""
import json
import os
import re
import sys

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.worksheet.table import Table, TableStyleInfo

clientes = json.load(open(sys.argv[1], encoding="utf-8"))
lido = json.load(open(sys.argv[2], encoding="utf-8")) if len(sys.argv) > 2 else {}
fmt = lambda c: f"{c[:2]}.{c[2:5]}.{c[5:8]}/{c[8:12]}-{c[12:]}"

wb = Workbook()
ws = wb.active
ws.title = "Clientes"
ws.append(["Cidade", "CNPJ", "Tipo", "Nome (fantasia antiga)", "Razão Social", "URL"])
for c in clientes:
    e = lido.get(c["cnpj"], {})
    cidade = c.get("cidade") or (e.get("auto_cidade_id") or "").split(" - ")[0] or c.get("cidade_portal", "")
    nome = re.sub(r"\s+", " ", e.get("fantasia") or "").strip() or "(confirmar)"
    ws.append([cidade, fmt(c["cnpj"]), c.get("tipo", ""), nome, e.get("razao_social") or "(confirmar)", c.get("url", "")])
    if c.get("url"):
        ws.cell(ws.max_row, 6).hyperlink = c["url"]
        ws.cell(ws.max_row, 6).style = "Hyperlink"
for cell in ws[1]:
    cell.font = Font(bold=True, color="FFFFFF")
    cell.fill = PatternFill("solid", fgColor="1F4E5A")
t = Table(displayName="Clientes", ref=f"A1:F{ws.max_row}")
t.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True)
ws.add_table(t)
for col, w in zip("ABCDEF", [24, 20, 8, 48, 30, 58]):
    ws.column_dimensions[col].width = w
ws.freeze_panes = "A2"
lote = os.path.basename(os.path.dirname(os.path.abspath(sys.argv[1])))
out = os.path.join("relatorios", f"clientes_meusoftcom_{lote}.xlsx")
os.makedirs("relatorios", exist_ok=True)
wb.save(out)
print(out, ws.max_row - 1, "linhas")
