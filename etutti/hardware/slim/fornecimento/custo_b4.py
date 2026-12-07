"""eTutti Slim (B4, step 3, R41SL): H101 soldered at home: catalogue cost per board before (A19) x after, the home-soldered list and the assembly type of every JLCPCB part.

    python etutti/hardware/slim/fornecimento/custo_b4.py   -> fornecimento/custo_b4.json, fornecimento/em_casa_principal.csv

componentProductType comes from JLCPCB's parts search (0 = ordinary SMT part; 2 = the standoff, which Economic PCBA refused in the Student Lite). Nothing is quoted.
"""
import csv
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SL = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, SL)
import busca_jlc as B  # noqa: E402
import verificacao as V  # noqa: E402


def main():
    T0 = V.inicio()
    a19 = json.load(open(os.path.join(HERE, "custo_a19.json"), encoding="utf-8"))["depois"]
    bom = list(csv.DictReader(open(os.path.join(SL, "pcb", "bom_esquema.csv"), encoding="utf-8")))
    codes = sorted({r["lcsc"] for r in bom if r["montagem"] == "JLC" and r["lcsc"] != "-"})
    tipo, ext = {}, []
    for c in codes:
        it = next((x for x in B.jlc(c, 5) if x.get("componentCode") == c), None)
        if it is None:
            V.falha("sem resposta da JLCPCB para " + c)
        tipo[c] = it.get("componentProductType")
        if it.get("componentLibraryType") == "expand":
            ext.append(c)
        time.sleep(1.5)
    h = next(r for r in bom if r["referencias"] == "H101")
    price = float(h["preco_unit_usd_est"])
    out = {"antes": {"pecas_jlc_usd": a19["pecas_jlc_e_consignadas_usd"], "pecas_em_casa_usd": a19["pecas_em_casa_usd"], "extended_tipos": a19["extended_tipos"], "taxa_extended_por_pedido_usd": a19["taxa_extended_usd"]},
           "depois": {"pecas_jlc_usd": round(a19["pecas_jlc_e_consignadas_usd"] - price, 2), "pecas_em_casa_usd": round(a19["pecas_em_casa_usd"] + price, 2),
                      "extended_tipos": len(ext), "taxa_extended_por_pedido_usd": round(3.09 * len(ext), 2)},
           "pecas_na_jlc": sum(int(r["qtd"]) for r in bom if r["montagem"] == "JLC"), "codigos_jlc": len(codes), "tipo_produto_diferente_de_0": {c: t for c, t in tipo.items() if t != 0},
           "preco_h101": "catalogo JLCPCB US$ 0,63 (1 un.); a BOM usa 0,60"}
    p = os.path.join(HERE, "custo_b4.json")
    json.dump(out, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    q = os.path.join(HERE, "em_casa_principal.csv")
    with open(q, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["referencias", "qtd", "peca", "lcsc", "onde"])
        for r in bom:
            if r["montagem"].startswith("casa"):
                w.writerow([r["referencias"], r["qtd"], r["valor_peca"], r["lcsc"], r["montagem"]])
    print(json.dumps(out, indent=1, ensure_ascii=False))
    V.exige([p, q], T0, "custo_b4")


if __name__ == "__main__":
    main()
