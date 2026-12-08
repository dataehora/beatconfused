"""C5 step 4 (KiCad python): is the FFC connector's footprint on the ROUTED ruler and main board the Kinghelm one (pads of EasyEDA's C3250113 = what JLCPCB places)?
Pads compared as distances between every pair (rotation / mirror free), sizes, and count. -> fab/confere_ffc_c5.json"""
import itertools
import json
import math
import os
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
SLIM = os.path.dirname(HERE)
sys.path.insert(0, SLIM)
import verificacao as V  # noqa: E402

T0 = V.inicio()
raw = json.load(open(os.path.join(SLIM, "fornecimento", "easyeda_c3", "C3250113.json"), encoding="utf-8"))["result"]
ee = []
for s in raw["packageDetail"]["dataStr"]["shape"]:
    if s.startswith("PAD~"):
        a = s.split("~")
        ee.append((float(a[2]) * 0.254, float(a[3]) * 0.254, sorted((round(float(a[4]) * 0.254, 2), round(float(a[5]) * 0.254, 2)))))


def dists(pads):
    return sorted(round(math.dist(p[:2], q[:2]), 2) for p, q in itertools.combinations(pads, 2))


rep = {"easyeda": {"titulo": raw.get("title"), "pads": len(ee)}, "placas": {}}
for nome, path, refs in (("regua", "fab/regua/kicad/slim_regua.kicad_pcb", ["J1"]), ("principal", "fab/principal_micromod/kicad/slim_principal.kicad_pcb", ["J601", "J602", "J603", "J604"])):
    b = pcbnew.LoadBoard(os.path.join(SLIM, path))
    for r in refs:
        f = b.FindFootprintByReference(r)
        pads = [(pcbnew.ToMM(p.GetPosition().x), pcbnew.ToMM(p.GetPosition().y), sorted((round(pcbnew.ToMM(p.GetSizeX()), 2), round(pcbnew.ToMM(p.GetSizeY()), 2)))) for p in f.Pads()]
        a, c = dists(pads), dists(ee)
        worst = max(abs(x - y) for x, y in zip(a, c)) if len(a) == len(c) else None
        size = max(abs(x - y) for p, q in zip(sorted(p[2] for p in pads), sorted(p[2] for p in ee)) for x, y in zip(p, q))
        rep["placas"]["%s %s" % (nome, r)] = {"footprint": str(f.GetFPID().GetLibItemName()), "valor": f.GetValue(), "pads": len(pads),
                                             "pior_diferenca_de_distancia_mm": None if worst is None else round(worst, 3), "pior_diferenca_de_tamanho_mm": round(size, 3)}
print(json.dumps(rep, indent=1, ensure_ascii=False))
V.forcar("confere_ffc_c5")
out = os.path.join(HERE, "confere_ffc_c5.json")
json.dump(rep, open(out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
V.exige([out], T0, "confere_ffc_c5")
if any(v["pads"] != len(ee) or v["pior_diferenca_de_distancia_mm"] > 0.05 or v["pior_diferenca_de_tamanho_mm"] > 0.05 for v in rep["placas"].values()):
    V.falha("pegada diferente da Kinghelm")
