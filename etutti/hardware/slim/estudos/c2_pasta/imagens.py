"""C2 step 3: before/after of copper, mask opening, paste and vias of the three thermal pads (reads pads.json, written by pcb/principal/mascara_c2.py)."""
import json, os, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Circle
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..")))
import verificacao as V
T0 = V.inicio()
D = json.load(open(os.path.join(HERE, "pads.json")))
COV = {"U204": "70,9 %", "U202": "67,9 %", "U301": "64,5 %"}
fig, ax = plt.subplots(3, 2, figsize=(9, 13))
for i, ref in enumerate(("U204", "U202", "U301")):
    for j, k in enumerate(("antes", "depois")):
        d, a = D[k][ref], ax[i][j]
        cx, cy = d["c"]
        rel = lambda p: [(x - cx, y - cy) for x, y in p]
        for p in d["copper"]: a.add_patch(Polygon(rel(p), fc="#c98a3c", ec="none"))
        for p in d["paste"]: a.add_patch(Polygon(rel(p), fc="#8c8f94", ec="#222", lw=0.6, alpha=0.9))
        for x, y, w, dr in d["vias"]:
            if abs(x - cx) < 1 and abs(y - cy) < 1.3:
                a.add_patch(Circle((x - cx, y - cy), w / 2, fc="none", ec="#1b5e20", lw=1))
                a.add_patch(Circle((x - cx, y - cy), dr / 2, fc="black"))
        a.set_xlim(-2.1, 2.1); a.set_ylim(2.1, -2.1); a.set_aspect("equal")
        a.set_title("%s %s%s" % (ref, k, ": pasta " + COV[ref] if k == "depois" else ""))
fig.suptitle("Pads térmicos (lado das peças): cobre (laranja), pasta (cinza), via 0,5/0,3 (verde/preto)")
fig.tight_layout(rect=(0, 0, 1, 0.98))
OUT = os.path.join(HERE, "pasta_antes_depois.png")
V.forcar("imagens_pasta")
fig.savefig(OUT, dpi=130)
V.exige([OUT], T0, "imagens_pasta")
