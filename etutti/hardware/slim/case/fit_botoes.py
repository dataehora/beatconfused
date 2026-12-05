"""eTutti Slim (R23SL / A13 item 2): the 32 buttons and the 32 switch stems against the new lid, at rest and at the bottom of the stroke. CadQuery STL + PyVista.

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/case/fit_botoes.py   -> case/out/fit_botoes.json

Method (same as fit_check.py): the vertices of the button (densified) and of the stem box (9.4 x 6.5, 3.5 above the housing top at rest, 3.5 lower at the bottom of the stroke) are
tested against the CLOSED lid mesh with `compute_implicit_distance`: deeper than 0.05 mm inside = interference; the smallest positive distance is the clearance reported.
The clearances that matter: neck D6 in the D7 hole (0.5 radial), head base over the floor at the bottom of the stroke (2.0), head against the risers and the wall, stem under the pocket (0.2).
"""
import json
import os
import sys

import numpy as np
import pyvista as pv

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..")))
import layout_slim as L  # noqa: E402
import verificacao as V  # noqa: E402

OUT = os.path.join(HERE, "out")
BOT = os.path.join(HERE, "..", "estudos", "botao")
STEM_W, STEM_D = 9.4, 6.5                                    # KS-33D stem top (x, y)


def dense(m):
    pts = np.array(m.points)
    e = m.extract_all_edges()
    pairs = e.lines.reshape(-1, 3)[:, 1:]
    p = np.array(e.points)
    return np.vstack([pts, (p[pairs[:, 0]] + p[pairs[:, 1]]) / 2])


def main():
    T0 = V.inicio()
    lid = pv.read(os.path.join(OUT, "tampo.stl"))
    btn = pv.read(os.path.join(BOT, "botao.stl"))
    env = json.load(open(os.path.join(HERE, "envelope_regua.json"), encoding="utf-8"))
    bp = dense(btn)
    res = {"botao_vs_tampo": [], "haste_vs_tampo": []}
    worst_in, min_out = 0.0, 1e9
    bad = []
    per_row = {}
    for r, row in enumerate(env["fileiras"]):
        for k in row["keys"]:
            for state, drop in (("repouso", 0.0), ("apertado", L.BTN_TRAVEL)):
                zb = L.BTN_BASE[r] - drop
                pts = bp + np.array([k["x"], k["y"], zb])
                d = pv.PolyData(pts).compute_implicit_distance(lid, inplace=False)["implicit_distance"]
                worst_in = max(worst_in, float(-d.min()) if d.min() < 0 else 0.0)
                key = (r, state)
                per_row[key] = min(per_row.get(key, 1e9), float(d[d > 0].min()) if (d > 0).any() else 1e9)
                if (d < -0.05).any():
                    bad.append({"peca": "botao %d" % k["idx"], "estado": state, "penetracao_mm": round(float(-d.min()), 3)})
                # stem box (top at STEM_TOP - drop; goes down to the housing)
                z0, z1 = L.HOUSING_TOP[r], L.STEM_TOP[r] - drop
                box = pv.Box(bounds=(k["x"] - STEM_W / 2, k["x"] + STEM_W / 2, k["y"] - STEM_D / 2, k["y"] + STEM_D / 2, z0, z1))
                dd = pv.PolyData(dense(box.triangulate())).compute_implicit_distance(lid, inplace=False)["implicit_distance"]
                kk = ("haste", r, state)
                per_row[kk] = min(per_row.get(kk, 1e9), float(dd[dd > 0].min()) if (dd > 0).any() else 1e9)
                if (dd < -0.05).any():
                    bad.append({"peca": "haste %d" % k["idx"], "estado": state, "penetracao_mm": round(float(-dd.min()), 3)})
    for r in range(4):
        res["botao_vs_tampo"].append({"fileira": r + 1, "folga_min_repouso_mm": round(per_row[(r, "repouso")], 3), "folga_min_apertado_mm": round(per_row[(r, "apertado")], 3)})
        res["haste_vs_tampo"].append({"fileira": r + 1, "folga_min_repouso_mm": round(per_row[("haste", r, "repouso")], 3), "folga_min_apertado_mm": round(per_row[("haste", r, "apertado")], 3)})
    V.forcar("fit_botoes")
    out = {"revisao": "R23SL/A13", "pares": 32 * 2 * 2, "profundidade_limite_mm": 0.05, "interferencias": bad, **res,
           "folga_fim_do_curso_sobre_o_piso_mm": [round(L.BTN_BASE[r] - L.BTN_TRAVEL - L.TREAD[r], 3) for r in range(4)]}
    json.dump(out, open(os.path.join(OUT, "fit_botoes.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(json.dumps(out, indent=1, ensure_ascii=False))
    V.exige([os.path.join(OUT, "fit_botoes.json")], T0, "fit_botoes")
    if bad:
        V.falha("%d interferencias botao/haste x tampo" % len(bad))


if __name__ == "__main__":
    main()
