"""eTutti Slim (C3): smallest clearance of the parts that changed (PRS11R, volume knob, module screw, board screws, plus SW401 and battery) to every closed solid of the assembly.  -> case/out/folgas_c3.json
Distance = from the part's mesh points (vertices + edge midpoints) to the solid's surface; contacts that are meant (the part's own board, the battery on its floor) are listed apart.
"""
import json
import os
import sys

import numpy as np
import pyvista as pv

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import montagem as M  # noqa: E402
import fit_check as F  # noqa: E402
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..")))
import verificacao as V  # noqa: E402


def main():
    t0 = V.inicio()
    G, _ = M.build_groups()
    solids = {"bandeja": [m for m in G[1] if m[3] == "base"][0][0], "casca": pv.read(os.path.join(M.OUT, "tampo.stl")), "placa": [m for m in G[2] if m[3] == "placa"][0][0]}
    for r in range(4):
        solids["regua%d" % (r + 1)] = [m for m in G[3 + r] if m[3] == "regua%d" % r][0][0]
    for m, col, op, nm in M.CP.knobs():
        if col == "#1a1a1a":
            solids[nm] = m
    parts = [(nm, m) for m, col, op, nm in G[2] if nm in ("SW401", "modulo_espacador", "bateria", "RV401", "modulo_parafuso", "parafuso_placa")]
    parts += [(nm, m) for m, col, op, nm in M.CP.knobs() if nm == "knob_volume" and col == "#1a1a1a"]
    out = []
    for nm, m in parts:
        pts = F.dens(m.triangulate().subdivide(2) if nm == "bateria" else m)
        for sn, sol in solids.items():
            sb, bb = np.array(sol.bounds), np.array(m.bounds)
            if np.any(bb[0::2] > sb[1::2] + 5) or np.any(bb[1::2] < sb[0::2] - 5):
                continue
            if sn == nm or (sn == "placa" and nm != "bateria") or (nm == "parafuso_placa" and sn == "bandeja"):
                continue                                    # the part is mounted on it
            d = np.array(pv.PolyData(pts).compute_implicit_distance(sol)["implicit_distance"])
            i = int(np.argmin(np.abs(d)))
            out.append({"peca": nm, "solido": sn, "folga_mm": round(float(d.min()) if d.min() < 0 else float(np.abs(d).min()), 3), "em": [round(float(v), 2) for v in pts[i]]})
    out.sort(key=lambda r: r["folga_mm"])
    for r in out:
        print(r)
    p = os.path.join(M.OUT, "folgas_c3.json")
    json.dump(out, open(p, "w", encoding="utf-8"), indent=1)
    V.exige([p], t0, "folgas_c3")


if __name__ == "__main__":
    main()
