"""C3: catalogue cost per main board (JLC parts / home parts / module) and, per LCSC code of the package, package x footprint, stock for 2 boards, class.
    python etutti/hardware/slim/fornecimento/custo_c3.py -> fab/principal_micromod/bom_conferida_c3.csv, custo_c3.json.  Reads bom_conferido.json (run conferir_bom_slim.py first). Nothing quoted."""
import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SL = os.path.dirname(HERE)
OUT = os.path.join(SL, "fab", "principal_micromod")
sys.path.insert(0, SL)
import verificacao as V  # noqa: E402

T0 = V.inicio()
lib = {r["lcsc"]: r for r in json.load(open(os.path.join(HERE, "bom_conferido.json"), encoding="utf-8"))}
est = {r["lcsc"]: float(r["preco_unit_usd_est"]) for r in csv.DictReader(open(os.path.join(SL, "pcb", "bom_esquema.csv"), encoding="utf-8")) if r["lcsc"].startswith("C")}
rows, total, parts, ext, short, sem_preco = [], 0.0, 0, [], [], []
for r in csv.DictReader(open(os.path.join(OUT, "slim_principal_micromod_bom.csv"), encoding="utf-8")):
    c, refs = r["LCSC Part #"], r["Designator"].split(",")
    d = lib[c]
    p = d["preco_usd"]
    if p is None:
        p = est[c]
        sem_preco.append(c)
    stock = d["estoque_jlc"] or 0
    total += float(p) * len(refs)
    parts += len(refs)
    if d["classe"] == "Extended":
        ext.append(c)
    if stock < 2 * len(refs):
        short.append(c)
    rows.append([c, d["peca"] or r["Comment"], d["encapsulamento"] or "(sem resposta da LCSC)", r["Footprint"], len(refs), 2 * len(refs), stock, d["classe"], p])
home = {r["referencias"]: float(r["preco_unit_usd_est"]) for r in csv.DictReader(open(os.path.join(SL, "pcb", "bom_esquema.csv"), encoding="utf-8")) if r["montagem"].startswith("casa")}
res = {"linhas": len(rows), "pecas": parts, "basic": len(rows) - len(ext), "extended": len(ext), "taxa_extended_usd_por_pedido": round(3.09 * len(ext), 2), "sem_estoque_para_2": short,
       "pecas_jlc_usd_por_placa": round(total, 2), "pecas_em_casa_usd_por_placa": round(sum(home.values()), 2), "em_casa": home, "modulo_usd": 24.95,
       "preco_estimado_sem_catalogo": sem_preco, "nota": "preco de 1 unidade (LCSC); modulo = SparkFun US$ 24,95 (visto 15 nov 2026); nada cotado"}
with open(os.path.join(OUT, "bom_conferida_c3.csv"), "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["lcsc", "peca", "encapsulamento (catalogo)", "footprint da placa", "por placa", "para 2", "estoque JLC", "classe", "US$ un"])
    w.writerows(rows)
json.dump(res, open(os.path.join(OUT, "custo_c3.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(json.dumps(res, indent=1, ensure_ascii=False))
for x in rows:
    print("%-10s %-28s %-22s %-36s %s" % (x[0], x[1][:28], x[2][:22], x[3][:36], x[7]))
V.exige([os.path.join(OUT, n) for n in ("bom_conferida_c3.csv", "custo_c3.json")], T0, "custo_c3")
