"""A19 (R40SL): old (chip-down, commit f383f48) x new (MicroMod) main-board BOM: parts out / in, lines, Basic / Extended, stock for 2 boards, catalogue cost. Nothing is quoted.

    python etutti/hardware/slim/fornecimento/custo_a19.py   -> fornecimento/custo_a19.json

Prices: first price tier of LCSC / JLCPCB's catalogue (bom_conferido.json for the new parts, fab_conferido.json of C1 for those that left); parts without a catalogue price use
the BOM's own estimate and are listed as such. Extended fee US$ 3.09 per type (the JLCPCB quote of 18 Nov 2026 of the Student).
"""
import csv
import io
import json
import os
import re
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))
FEE = 3.09


def rows(text):
    return list(csv.DictReader(io.StringIO(text)))


def main():
    new = rows(open(os.path.join(HERE, "..", "pcb", "bom_esquema.csv"), encoding="utf-8").read())
    old = rows(subprocess.run(["git", "show", "f383f48:etutti/hardware/slim/pcb/bom_esquema.csv"], cwd=ROOT, capture_output=True, check=True).stdout.decode("utf-8"))
    cat = {}
    fab = json.load(open(os.path.join(HERE, "fab_conferido.json"), encoding="utf-8"))
    for lc, d in fab.items():
        p = (d.get("precos") or d.get("precos_jlc") or [[0, None]])[0][1]
        cat[lc] = {"preco": p, "classe": d.get("classe"), "estoque_jlc": d.get("estoque_jlc")}
    for d in json.load(open(os.path.join(HERE, "bom_conferido.json"), encoding="utf-8")):
        e = cat.setdefault(d["lcsc"], {"preco": None})
        e.update({"classe": d["classe"], "estoque_jlc": d["estoque_jlc"]})
        if d["preco_usd"]:
            e["preco"] = d["preco_usd"]

    def summary(bom):
        jlc = [r for r in bom if r["montagem"] == "JLC"]
        codes = {r["lcsc"] for r in jlc if r["lcsc"] != "-"}
        ext = sorted(c for c in codes if cat.get(c, {}).get("classe") == "Extended")
        basic = sorted(c for c in codes if cat.get(c, {}).get("classe") == "Basic")
        cost, home, estim, low = 0.0, 0.0, [], []
        for r in bom:
            if r["montagem"].startswith("sem peca") or r["montagem"] == "nao montar":
                continue
            c, n = r["lcsc"], int(r["qtd"])
            p = cat.get(c, {}).get("preco")
            if p is None:
                p = float(r["preco_unit_usd_est"] or 0)
                estim.append("%s %s US$ %.2f" % (r["referencias"], r["valor_peca"][:30], p * n))
            if r["montagem"] == "JLC" or r["montagem"].startswith("consignada"):
                cost += p * n
            else:
                home += p * n
            st = cat.get(c, {}).get("estoque_jlc")
            if c != "-" and (st is None or st < 2 * n):
                low.append("%s (%s): estoque JLC %s, precisa %d" % (r["referencias"], c, st, 2 * n))
        return {"linhas": len(bom), "pecas": sum(int(r["qtd"]) for r in bom), "basic_tipos": len(basic), "extended_tipos": len(ext), "extended": ext,
                "taxa_extended_usd": round(FEE * len(ext), 2), "pecas_jlc_e_consignadas_usd": round(cost, 2), "pecas_em_casa_usd": round(home, 2), "estimados": estim,
                "sem_estoque_para_2": low, "sem_codigo": [r["referencias"] for r in bom if r["lcsc"] == "-" and not r["montagem"].startswith("sem peca")]}

    refs = lambda b: {x for r in b for x in r["referencias"].split()}   # noqa: E731
    key = lambda x: (re.sub(r"\d", "", x), int(re.sub(r"\D", "", x) or 0))   # noqa: E731
    out = {"antes": summary(old), "depois": summary(new), "sairam": sorted(refs(old) - refs(new), key=key), "entraram": sorted(refs(new) - refs(old), key=key),
           "entraram_lcsc": {r["referencias"]: r["lcsc"] for r in new if set(r["referencias"].split()) & (refs(new) - refs(old))}}
    json.dump(out, open(os.path.join(HERE, "custo_a19.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
