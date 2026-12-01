"""eTutti Slim (A8): is there a better spot than the electronics' H6 (-62.0; 52.5) / H7 (-87.0; 50.5)?  CadQuery venv python.

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/case/flecha_busca_a8.py   -> case/out/flecha_busca_a8.json

For each knob, every 0.5 mm grid point that is FREE in the placed board (pcb/principal/posicao_principal.json: the post's D6 disc (r 3.4) clear of every bottom-side courtyard, of every
through-hole pad (r 3.4 + pad), of the BGA escape and of the other posts (6 mm), 1.5 mm inside the outline) is scored by the sag at 10 N with that post added (the other knob's post already
in place).  Rank-one update of the compliance: sag' = sag - (N.c)(f.c)/c_d, c = column of the compliance for the new support.  Mesh 1.0 mm.
"""
import json
import math
import os
import sys

import numpy as np
import scipy.sparse.linalg as spl

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..")))
import case as C  # noqa: E402
import flecha_a8 as FA  # noqa: E402
import verificacao as V  # noqa: E402


def rect_dist(p, r):
    dx = max(r[0] - p[0], 0, p[0] - r[2])
    dy = max(r[1] - p[1], 0, p[1] - r[3])
    return math.hypot(dx, dy)


def free_points(center, r0, r1, others):
    POS = FA.POS
    out = []
    n = int(r1 / 0.5) + 1
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            p = (center[0] + i * 0.5, center[1] + j * 0.5)
            d = math.hypot(p[0] - center[0], p[1] - center[1])
            if not (r0 <= d <= r1):
                continue
            if not FA.inside(p, FA.POLY) or FA.dist_edge(p, FA.POLY) < 1.5:
                continue
            bad = False
            for ref, q in POS["pecas"].items():
                if q.get("lado") == "baixo" and q.get("patio") and rect_dist(p, q["patio"]) < 3.4:
                    bad = True
                    break
            if not bad:
                for pd in POS["pads"]:
                    if pd["furo"] > 0 and math.hypot(p[0] - pd["x"], p[1] - pd["y"]) < 3.4 + max(pd["w"], pd["h"]) / 2:
                        bad = True
                        break
            if not bad:
                e = POS["escape_bga"]["retangulo"]
                if rect_dist(p, e) < 3.4:
                    bad = True
            if not bad:
                for o in others:
                    if math.hypot(p[0] - o[0], p[1] - o[1]) < 6.0:
                        bad = True
                        break
            if not bad:
                out.append(p)
    return out


def main():
    T0 = V.inicio()
    g = FA.Grid(1.0, 0.0, 0.0)
    h6, h7 = C.NEW_POSTS
    res = {}
    for kn, axis, mine, other in (("registros", C.REG, h6, h7), ("volume", C.VOL, h7, h6)):
        sup = list(C.POSTS) + [other]
        fixed = sorted({3 * g.node(s) for s in sup})
        free = np.setdiff1d(np.arange(3 * g.N), fixed)
        pos = {d: n for n, d in enumerate(free)}
        Kf = g.K[free][:, free].tocsc()
        A = spl.splu(Kf)
        sh = g.bilinear(axis)
        f = np.zeros(3 * g.N)
        for n, w in sh:
            f[3 * n] += FA.F * w
        wl = np.zeros(3 * g.N)
        wl[free] = A.solve(f[free])
        sag0 = sum(w * wl[3 * n] for n, w in sh)
        pts = free_points(axis, 4.0, 22.0, list(C.POSTS) + [other])
        scored = []
        for p in pts:
            d = 3 * g.node(p)
            if d not in pos:
                continue
            e = np.zeros(len(free))
            e[pos[d]] = 1.0
            c = A.solve(e)
            cfull = np.zeros(3 * g.N)
            cfull[free] = c
            nc = sum(w * cfull[3 * n] for n, w in sh)
            fc = float(f @ cfull)
            s = sag0 - nc * fc / c[pos[d]]
            scored.append((round(float(s), 4), p))
        scored.sort()
        mine_s = [s for s, p in scored if math.hypot(p[0] - mine[0], p[1] - mine[1]) < 0.26]
        res[kn] = {"sem_pilar_proprio_mm": round(float(sag0), 4), "pontos_livres": len(scored), "melhores": [[s, list(p)] for s, p in scored[:8]],
                   "o_da_eletronica": {"ponto": list(mine), "flecha_mm": mine_s[0] if mine_s else None}}
        print(kn, res[kn]["sem_pilar_proprio_mm"], res[kn]["pontos_livres"], res[kn]["melhores"][:5], res[kn]["o_da_eletronica"])
    V.forcar("flecha_busca_a8")
    json.dump(res, open(os.path.join(HERE, "out", "flecha_busca_a8.json"), "w", encoding="utf-8"), indent=1)
    V.exige([os.path.join(HERE, "out", "flecha_busca_a8.json")], T0, "flecha_busca_a8")


if __name__ == "__main__":
    main()
