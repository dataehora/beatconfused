"""eTutti Slim C9 (gate P review): how the 30 mm FFC's bend radius depends on how deep its end goes into the connector (ffc30_c9.py assumes 2.5 mm; KH-FPC0.5-H1.0 asks for
1.5 +- 0.3 mm of exposed contact), and how far J601..J604 would have to move to the LEFT (mouth further from the ruler) to keep R >= 10 x T.  Changes NOTHING.
    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/case/ffc_insercao_c9.py   -> case/out/ffc_insercao_c9.json
Space for the move: pads of J60x shifted by -d against every through pad and every bottom SMD pad of the saved placement, plus courtyard overlaps
(pcb/principal/posicao_principal.json); no routing, no DRC.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import ffc30_c9 as F  # noqa: E402
import verificacao as V  # noqa: E402

INS = [2.5, 2.0, 1.8, 1.5, 1.2]
POS = json.load(open(os.path.join(HERE, "..", "pcb", "principal", "posicao_principal.json"), encoding="utf-8"))


def radius(row, ins, d=0.0, length=F.LEN):
    F.INS = ins
    res, _ = F.case_row(row, F.MOUTH_NEW[row] - d, F.EDGE_NEW[row], 0.7 if row == 3 else 1.0, F.STIFF, length)
    return res


def needed_shift(row, ins):
    """smallest d (0.1 mm steps) with R >= RMIN and a closed shape"""
    for i in range(0, 61):
        d = i / 10
        r = radius(row, ins, d)
        if r.get("fecha") and r["raio_min"] >= F.RMIN:
            return d, r
    return None, None


def pad_box(p):
    """the saved pad sizes are in the footprint's frame: swap them when the part is turned 90 degrees"""
    w, h = p["w"], p["h"]
    if round(POS["pecas"].get(p["ref"], {}).get("rot", 0.0)) % 180 == 90:
        w, h = h, w
    return (p["x"] - w / 2, p["y"] - h / 2, p["x"] + w / 2, p["y"] + h / 2)


def gap(a, b):
    return math.hypot(max(a[0] - b[2], b[0] - a[2], 0.0), max(a[1] - b[3], b[1] - a[3], 0.0))


def space(row, d):
    """J60x moved d mm to the left: its smallest pad-to-pad gap to through pads and to SMD pads, and the courtyards it overlaps"""
    ref = "J60%d" % (row + 1)
    mine = [(a - d, b, c - d, e) for a, b, c, e in (pad_box(p) for p in POS["pads"] if p["ref"] == ref)]
    tht = min((gap(m, pad_box(p)), "%s.%s" % (p["ref"], p["n"])) for p in POS["pads"] if p["ref"] != ref and p["furo"] > 0 for m in mine)
    smd = min((gap(m, pad_box(p)), "%s.%s" % (p["ref"], p["n"])) for p in POS["pads"]
              if p["ref"] != ref and p["furo"] == 0 and POS["pecas"].get(p["ref"], {}).get("lado") == "baixo" for m in mine)
    x0, y0, x1, y1 = POS["pecas"][ref]["patio"]
    court = [k for k, q in POS["pecas"].items() if k != ref and q["lado"] == "baixo" and x0 - d < q["patio"][2] and q["patio"][0] < x1 - d and y0 < q["patio"][3] and q["patio"][1] < y1]
    return {"pad_passante_mais_perto": tht[1], "folga_pad_passante_mm": round(tht[0], 2), "pad_smd_mais_perto": smd[1], "folga_pad_smd_mm": round(smd[0], 2), "patios_sobrepostos": court}


def main():
    T0 = V.inicio()
    out = {"cabo": "Molex 15266-0073", "raio_min_10T": F.RMIN, "reforco": F.STIFF, "tabela": [], "deslocamento": []}
    for ins in INS:
        row_res = []
        for row in range(4):
            r = radius(row, ins)
            row_res.append({"fileira": row + 1, "fecha": r.get("fecha"), "raio_min": r.get("raio_min"), "motivo": r.get("motivo"), "folga_piso": r.get("folga_piso"), "folga_pinos": r.get("folga_pinos")})
        out["tabela"].append({"insercao": ins, "fileiras": row_res})
        print("insercao %.1f:" % ins, [(x["raio_min"] if x["fecha"] else x["motivo"]) for x in row_res], flush=True)
    for row in range(4):
        rec = {"fileira": row + 1, "conector": "J60%d" % (row + 1), "hoje": space(row, 0.0)}
        for ins in INS[1:]:
            d, r = needed_shift(row, ins)
            rec["ins_%.1f" % ins] = None if d is None else {"deslocar_mm": d, "raio_min": r["raio_min"], "folga_pinos": r.get("folga_pinos"), "folga_piso": r.get("folga_piso"), "espaco": space(row, d)}
        for length in (32.0,):
            rec["cabo_%.0f_sem_mover" % length] = {"ins_%.1f" % i: (lambda r: r.get("raio_min") if r.get("fecha") else r.get("motivo"))(radius(row, i, 0.0, length)) for i in INS}
        out["deslocamento"].append(rec)
        print(json.dumps(rec, ensure_ascii=False), flush=True)
    F.INS = 2.5
    p = os.path.join(HERE, "out", "ffc_insercao_c9.json")
    V.forcar("ffc_insercao_c9")
    json.dump(out, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    V.exige([p], T0, "ffc_insercao_c9")


if __name__ == "__main__":
    main()
