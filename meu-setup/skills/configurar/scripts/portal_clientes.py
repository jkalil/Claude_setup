"""CNPJs -> id no portal, nome, cidade/UF e URL do SoftcomShop (aba Backlog). Só GET.

Uso (cwd G:\\APP\\Supersoftcom):  python portal_clientes.py 44642175000178 46011454000169 ... --saida lotes\\2026-12-01\\clientes.json
"""
import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.getcwd())  # usa o cliente só-leitura do Super Softcom
from app.importer import _soup  # noqa: E402
from app.portal import Portal  # noqa: E402
from app.ficha_portal import parse_principal  # noqa: E402


def _achar(o, chaves):
    out = {}
    def walk(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if isinstance(v, str) and k.lower() in chaves:
                    out.setdefault(k.lower(), v)
                else:
                    walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    walk(o)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cnpjs", nargs="+")
    ap.add_argument("--saida", required=True)
    a = ap.parse_args()
    p = Portal()
    p.login()
    res = []
    for cnpj in [re.sub(r"\D", "", c) for c in a.cnpjs]:
        item = {"cnpj": cnpj, "tipo": "Matriz" if cnpj[8:12] == "0001" else "Filial"}
        ids = sorted(set(re.findall(r"cliente/index/detail/id/(\d+)", p.get(f"cliente/index?CGC={cnpj}") or "")))
        if len(ids) != 1:
            item["erro"] = f"portal achou {len(ids)} cadastros"
            res.append(item)
            print(cnpj, item["erro"])
            continue
        pid = ids[0]
        item["portal_id"] = pid
        d = _achar(parse_principal(p.get(f"cliente/index/detail/id/{pid}") or ""), {"cidade", "uf", "nome", "razão social", "razao social"})
        item.update({"cidade_portal": d.get("cidade", ""), "uf": d.get("uf", ""), "nome_portal": d.get("nome", "")})
        s = _soup(p.get(f"cliente/index/backlog/parent_id/{pid}/table/cliente_backlog") or "")
        t = next((x for x in s.select("div.section-title") if "URL" in x.get_text()), None)
        tb = t.find_next("table") if t else None
        urls = []
        for tr in (tb.find_all("tr") if tb else []):
            tds = [c.get_text(strip=True) for c in tr.find_all("td")][:2]  # só Produto e URL; nunca usuário/senha
            if len(tds) == 2 and "meusoftcom" in tds[1]:
                urls.append(tds[1])
        item["url"] = f"https://{urls[0]}" if urls else ""
        if not urls:
            item["erro"] = "sem URL no Backlog (ainda não liberado?)"
        res.append(item)
        print(cnpj, pid, item["cidade_portal"], item["url"] or item.get("erro"))
    os.makedirs(os.path.dirname(os.path.abspath(a.saida)), exist_ok=True)
    with open(a.saida, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
