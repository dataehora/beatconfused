"""C8: side section (x-z) through each of the four FFC cables, cut from the assembled model.  CadQuery venv python (run case/ffc_s.py first).
    python etutti/hardware/slim/case/corte_ffc_c8.py -> case/renders/c8_corte_ffc.png
Grey = the cable as modelled in case/montagem.py (and in the fit check); red = the three-arc shape of the same length from case/ffc_s.json (the one whose bend radius is quoted)."""
import json
import math
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import LineCollection

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import verificacao as V  # noqa: E402
T0 = V.inicio()
import montagem as MO  # noqa: E402

import desenhos_a13 as D  # noqa: E402


def arcs(x0, z0, R, a, c, free=13.2):
    pts = [(x0, z0)]
    th, n = 0.0, 600
    b = a + c
    ds = free / n
    for i in range(n):
        s = (i + 0.5) * ds
        k = 1 / R if s < R * a else (-1 / R if s < R * (a + b) else 1 / R)
        th_m = th + k * ds / 2
        th += k * ds
        pts.append((pts[-1][0] + ds * math.cos(th_m), pts[-1][1] + ds * math.sin(th_m)))
    return np.array(pts)


G, _ = MO.build_groups()
allm = MO.CP.build()
ff = json.load(open(os.path.join(HERE, "out", "ffc_s.json"), encoding="utf-8"))["fileiras"]
fig, axs = plt.subplots(2, 2, figsize=(19, 12))
for r, ax in enumerate(axs.flat):
    ri = MO.ENV["fileiras"][r]
    f = [q for q in MO.ENV_P["ffc"] if q["fileira"] == r + 1][0]
    y, xe, xl = ri["y"], f["x_borda_placa"], ri["x_left"]
    zb = MO._C.BOARD_BOT - 0.5
    seen = [(m, "#1565c0") for m, col, op, nm in allm if nm == "tampo"] + [(G[1][0][0], "#777777")]
    seen += [(m, "#2e7d32") for m, col, op, nm in G[2]] + [(m, "#ef6c00" if not nm.startswith("cabo") else "#999999") for m, col, op, nm in G[3 + r]]
    for m, col in seen:
        segs = [((p[0], p[2]), (q[0], q[2])) for p, q in D.segments(m, (0, 1, 0), (0, y, 0))]
        if segs:
            ax.add_collection(LineCollection(segs, colors=col, linewidths=0.9))
    q = ff[r]
    c = arcs(xe, zb, q["tres_arcos_raio"], *q["tres_arcos_a_c"])
    ax.plot(c[:, 0], c[:, 1], color="#d50000", lw=2.0)
    ax.set_xlim(xe - 8, xl + 9)
    ax.set_ylim(-1.5, zb + 11)
    ax.set_aspect("equal")
    ax.grid(alpha=0.15)
    ax.set_title("fileira %d (y = %.1f): vão %.1f, dz %+.1f; raio do laço %.2f mm; S sem sobra R %.2f" % (r + 1, y, q["vao"], q["dz"], q["tres_arcos_raio"], q["S_curto_raio"]), fontsize=10)
fig.suptitle("C8 — corte pelos 4 cabos FFC de 20 mm (mm, lido do modelo). Vermelho: forma de três arcos com o comprimento livre do cabo; cinza: curva desenhada no modelo", fontsize=11)
fig.tight_layout()
p = os.path.join(HERE, "renders", "c8_corte_ffc.png")
fig.savefig(p, dpi=105)
V.exige([p], T0, "corte_ffc_c8")
