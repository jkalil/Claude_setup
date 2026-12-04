"""
Conhecimento da instalação da Softcom (C:\\Program Files (x86)\\Softcom Tecnologia) para o access-mcp.

Tudo só lê: type libraries das DLLs COM, JSONs fiscais do Emissor NF-e e do SPED, scripts SQL oficiais do
SetupSoftcomDLLs e o VBA do front. Nunca chama serviço da Softcom, não abre WebView2Data, *.config,
SPEDConfig.db nem as pastas de empresa/log (podem ter credencial, certificado ou dado de cliente).
"""

import json
import os
import re
import winreg
from typing import Optional

PASTA = os.environ.get("SOFTCOM_DIR", r"C:\Program Files (x86)\Softcom Tecnologia")
CACHE = os.path.join(os.environ.get("LOCALAPPDATA", os.path.expanduser("~")), "access-mcp")

# Bibliotecas de terceiros que vêm junto: ficam fora do mapa da API da Softcom.
TERCEIROS = ("Microsoft", "System", "Newtonsoft", "AutoMapper", "Dapper", "FSharp", "HtmlAgility", "HtmlRenderer", "LiteDB",
             "LiveCharts", "MySql", "Nemiro", "QRCoder", "RestSharp", "BarcodeLib", "BetterSplit", "msadox", "zxing",
             "ThoughtWorks", "Salient", "ToggleSwitch", "netstandard")
IGNORAR_MEMBROS = {"QueryInterface", "AddRef", "Release", "GetTypeInfoCount", "GetTypeInfo", "GetIDsOfNames", "Invoke",
                   "ToString", "Equals", "GetHashCode", "GetType"}

FISCAL = {
    "cclasstrib": (r"EmissorNFe\json\nfe_classificacao_tributaria.json", "Reforma tributária: CST e cClassTrib de IBS/CBS"),
    "aliquota_uf": (r"EmissorNFe\Aliquotas_UF.json", "ICMS interno/externo por UF de origem e destino"),
    "cest_ncm": (r"SPED\json\nfe_cest.json", "CEST por NCM, com descrição"),
    "piscofins": (r"SPED\json\nfe_piscofins.json", "CST de PIS/COFINS usados pelo SPED"),
    "gnre": (r"EmissorNFe\json\gnre_produtos.json", "Produtos da GNRE"),
    "tef": (r"EmissorNFe\json\credenciadoras_tef.json", "Credenciadoras de cartão (TEF) e CNPJ"),
    "nfe_erros": (r"EmissorNFe\json\erros_mapeados_nfe.json",
                  "Rejeições da NF-e que o Emissor trata sozinho (o que pede e como corrige)"),
}

TIPO_SQL = re.compile(r"\bCREATE\s+(?:OR\s+ALTER\s+)?(VIEW|PROCEDURE|PROC|FUNCTION|TRIGGER|TABLE)\s+(?:\[?dbo\]?\.)?\[?([\w ]+?)\]?(?:\s|\(|$)",
                      re.IGNORECASE)
URL = re.compile(r"https?://[A-Za-z0-9._~:/%-]+", re.IGNORECASE)
CREATE_OBJECT = re.compile(r'CreateObject\(\s*"([^"]+)"', re.IGNORECASE)


def _ler_json(caminho: str):
    with open(caminho, encoding="utf-8-sig") as f:
        return json.load(f)


# ---------------------------------------------------------------- API COM

def _progid(clsid: str) -> str:
    """ProgID registrado no Windows para o CLSID (o nome que o VBA usa no CreateObject)."""
    for chave in (rf"CLSID\{clsid}\ProgID", rf"WOW6432Node\CLSID\{clsid}\ProgID"):
        try:
            with winreg.OpenKey(winreg.HKEY_CLASSES_ROOT, chave) as k:
                return winreg.QueryValue(k, None)
        except OSError:
            continue
    return ""


def _ler_typelibs() -> dict:
    import pythoncom
    kind = {pythoncom.TKIND_COCLASS: "classe", pythoncom.TKIND_DISPATCH: "interface",
            pythoncom.TKIND_INTERFACE: "interface", pythoncom.TKIND_ENUM: "enum"}
    libs = {}
    for pasta, _, arqs in os.walk(PASTA):
        if "WebView2Data" in pasta:
            continue
        for a in arqs:
            if not a.lower().endswith(".tlb") or a.startswith(TERCEIROS) or a in libs:
                continue
            try:
                tl = pythoncom.LoadTypeLib(os.path.join(pasta, a))
            except Exception:
                continue
            lib = {"arquivo": os.path.join(pasta, a), "biblioteca": tl.GetDocumentation(-1)[0], "classes": [], "interfaces": [], "enums": []}
            for i in range(tl.GetTypeInfoCount()):
                ti = tl.GetTypeInfo(i)
                attr = ti.GetTypeAttr()
                k = kind.get(attr.typekind)
                nome = ti.GetDocumentation(-1)[0]
                if k == "classe":
                    lib["classes"].append({"nome": nome, "progid": _progid(str(attr.iid))})
                elif k == "enum":
                    vals = []
                    for v in range(attr.cVars):
                        vd = ti.GetVarDesc(v)
                        vals.append(f"{ti.GetNames(vd.memid)[0]}={vd.value}")
                    lib["enums"].append({"nome": nome, "valores": vals})
                elif k == "interface":
                    membros = []
                    for f in range(attr.cFuncs):
                        fd = ti.GetFuncDesc(f)
                        nomes = ti.GetNames(fd.memid)
                        if nomes[0] in IGNORAR_MEMBROS:
                            continue
                        pre = {2: "get ", 4: "let ", 8: "set "}.get(fd.invkind, "")
                        membros.append(f"{pre}{nomes[0]}({', '.join(nomes[1:])})")
                    if membros:
                        lib["interfaces"].append({"nome": nome, "membros": membros})
            if lib["classes"] or lib["interfaces"]:
                libs[a[:-4]] = lib
    return libs


def mapa_com(recarregar: bool = False) -> dict:
    """Mapa das DLLs COM da Softcom, guardado em cache; refaz se algum .tlb mudar."""
    os.makedirs(CACHE, exist_ok=True)
    arq = os.path.join(CACHE, "softcom_com.json")
    assinatura = 0.0
    for pasta, _, arqs in os.walk(PASTA):
        if "WebView2Data" in pasta:
            continue
        assinatura += sum(os.path.getmtime(os.path.join(pasta, a)) for a in arqs if a.lower().endswith(".tlb"))
    if not recarregar and os.path.exists(arq):
        d = _ler_json(arq)
        if d.get("assinatura") == assinatura:
            return d["libs"]
    libs = _ler_typelibs()
    with open(arq, "w", encoding="utf-8") as f:
        json.dump({"assinatura": assinatura, "pasta": PASTA, "libs": libs}, f, ensure_ascii=False)
    return libs


def api_com(biblioteca: str = "", busca: str = "") -> dict:
    libs = mapa_com()
    if busca:
        b = busca.lower()
        achados = []
        for nome, lib in libs.items():
            for c in lib["classes"]:
                if b in c["nome"].lower() or b in c["progid"].lower():
                    achados.append({"biblioteca": nome, "classe": c["nome"], "progid": c["progid"]})
            for itf in lib["interfaces"]:
                for m in itf["membros"]:
                    if b in m.lower() or b in itf["nome"].lower():
                        achados.append({"biblioteca": nome, "interface": itf["nome"], "membro": m})
        return {"busca": busca, "achados": achados[:300], "total": len(achados)}
    if biblioteca:
        chave = next((k for k in libs if k.lower() == biblioteca.lower() or libs[k]["biblioteca"].lower() == biblioteca.lower()), None)
        if not chave:
            raise ValueError(f"Biblioteca não encontrada: {biblioteca}. Chame sem parâmetros para a lista.")
        lib = dict(libs[chave])
        # Classes geradas por XSD (DanfeImport/NuvemFiscal têm centenas): só as com ProgID ou poucas.
        if len(lib["classes"]) > 60:
            lib["classes"] = [c for c in lib["classes"] if c["progid"]][:60] + [{"nome": f"... {len(libs[chave]['classes'])} classes no total"}]
        return lib
    return {"pasta": PASTA, "bibliotecas": [
        {"biblioteca": k, "classes": len(v["classes"]), "com_progid": sum(1 for c in v["classes"] if c["progid"]),
         "metodos": sum(len(i["membros"]) for i in v["interfaces"])} for k, v in sorted(libs.items())]}


# ---------------------------------------------------------------- integrações do front

def _sem_query(url: str) -> str:
    # Parâmetro de URL pode levar chave/token: fica só esquema + host + caminho.
    return url.split("?")[0].split("#")[0].rstrip("/.,;")


def integracoes(app, host: str = "") -> dict:
    """URLs e CreateObject no VBA de cada módulo (inclusive o código de telas e relatórios)."""
    por_host, por_progid = {}, {}
    proj = app.VBE.VBProjects(1)
    for comp in proj.VBComponents:
        cm = comp.CodeModule
        n = cm.CountOfLines
        if n == 0:
            continue
        codigo = cm.Lines(1, n)
        for u in URL.findall(codigo):
            u = _sem_query(u)
            h = re.match(r"https?://([^/]+)", u, re.IGNORECASE).group(1).lower()
            if host and host.lower() not in h:
                continue
            e = por_host.setdefault(h, {"host": h, "urls": set(), "modulos": set()})
            e["urls"].add(u)
            e["modulos"].add(comp.Name)
        if not host:
            for p in CREATE_OBJECT.findall(codigo):
                por_progid.setdefault(p, set()).add(comp.Name)
    hosts = sorted(por_host.values(), key=lambda x: -len(x["modulos"]))
    for h in hosts:
        h["urls"] = sorted(h["urls"])[:30]
        h["modulos"] = sorted(h["modulos"])[:40]
    resultado = {"hosts": hosts}
    if not host:
        resultado["create_object"] = [{"progid": p, "modulos": sorted(m)[:20], "qtd_modulos": len(m)}
                                      for p, m in sorted(por_progid.items(), key=lambda x: -len(x[1]))]
    return resultado


# ---------------------------------------------------------------- tabelas fiscais

def fiscal(tabela: str = "", busca: str = "", max_linhas: int = 200) -> dict:
    if not tabela:
        return {"tabelas": [{"tabela": k, "arquivo": v[0], "o_que_e": v[1],
                             "existe": os.path.exists(os.path.join(PASTA, v[0]))} for k, v in FISCAL.items()]}
    if tabela not in FISCAL:
        raise ValueError(f"Tabela desconhecida: {tabela}. Use uma de: {', '.join(FISCAL)}")
    caminho = os.path.join(PASTA, FISCAL[tabela][0])
    linhas = _ler_json(caminho)
    if busca:
        # NCM/CEST aparecem com e sem ponto ("8708.99.90"): a busca ignora pontuação também.
        b = busca.lower()
        so = re.sub(r"[.\-/ ]", "", b)
        linhas = [l for l in linhas if b in (t := json.dumps(l, ensure_ascii=False).lower()) or (so and so in re.sub(r"[.\-/ ]", "", t))]
    if tabela == "cest_ncm" and busca and re.sub(r"\D", "", busca):
        # A tabela traz prefixos de NCM ("8708" vale para 87089990): casa pelo começo do NCM pedido também.
        ncm = re.sub(r"\D", "", busca)
        todas = _ler_json(caminho)
        extras = [l for l in todas if l.get("ncm") and ncm.startswith(re.sub(r"\D", "", str(l["ncm"]))) and l not in linhas]
        linhas = linhas + extras
    return {"tabela": tabela, "o_que_e": FISCAL[tabela][1], "arquivo": caminho, "total": len(linhas), "linhas": linhas[:max_linhas]}


# ---------------------------------------------------------------- scripts SQL oficiais

def _scripts() -> dict:
    pasta = os.path.join(PASTA, "SetupSoftcomDLLs", "Migrations", "Scripts")
    d = {}
    if not os.path.isdir(pasta):
        return d
    for a in sorted(os.listdir(pasta)):
        if not a.lower().endswith(".sql"):
            continue
        caminho = os.path.join(pasta, a)
        with open(caminho, encoding="utf-8-sig", errors="replace") as f:
            texto = f.read()
        m = TIPO_SQL.search(texto)
        tipo, nome = (m.group(1).upper(), m.group(2).strip()) if m else ("?", a[:-4])
        d[nome.lower()] = {"objeto": nome, "tipo": "PROCEDURE" if tipo == "PROC" else tipo, "arquivo": caminho, "texto": texto}
    return d


def scripts_sql(nome: str = "") -> dict:
    s = _scripts()
    if not nome:
        return {"pasta": os.path.join(PASTA, r"SetupSoftcomDLLs\Migrations\Scripts"),
                "objetos": [{"objeto": v["objeto"], "tipo": v["tipo"], "linhas": v["texto"].count("\n") + 1} for v in s.values()]}
    v = s.get(nome.lower())
    if not v:
        return {"objeto": nome, "oficial": False,
                "observacao": "Não está nos scripts do SetupSoftcomDLLs desta máquina (pode ser do SOFTSHOP base ou customização do cliente)."}
    return {"objeto": v["objeto"], "tipo": v["tipo"], "oficial": True, "arquivo": v["arquivo"], "definicao": v["texto"]}


def _normal_sql(s: str) -> str:
    s = re.sub(r"--[^\n]*", "", s)
    s = re.sub(r"/\*.*?\*/", "", s, flags=re.S)
    s = re.sub(r"\bCREATE\s+OR\s+ALTER\b|\bALTER\b", "CREATE", s, flags=re.I)
    return re.sub(r"\s+", " ", s).strip().lower()


def comparar_com_oficial(definicoes: dict) -> list:
    """definicoes = {nome: texto do banco}. Diz se cada objeto é oficial e se está igual ao script da Softcom."""
    s = _scripts()
    saida = []
    for nome, texto in definicoes.items():
        v = s.get(nome.lower())
        if not v:
            saida.append({"objeto": nome, "situacao": "não é dos scripts oficiais"})
        elif _normal_sql(v["texto"]) == _normal_sql(texto or ""):
            saida.append({"objeto": nome, "situacao": "oficial, igual ao script"})
        else:
            import difflib
            # Espaço no fim da linha muda entre o script e o banco sem ninguém mexer: fica fora do diff.
            dif = list(difflib.unified_diff([l.rstrip() for l in v["texto"].splitlines()], [l.rstrip() for l in (texto or "").splitlines()],
                                            "script oficial", "no banco", n=2, lineterm=""))
            saida.append({"objeto": nome, "situacao": "oficial, mas DIFERENTE do script (alterado ou de outra versão)",
                          "diff": "\n".join(dif[:120]) + ("\n... (diff cortado)" if len(dif) > 120 else "")})
    return saida
