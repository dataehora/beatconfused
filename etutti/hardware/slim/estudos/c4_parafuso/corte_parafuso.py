"""C4 step 2: scale drawing of the three module screw heads under the MicroMod card (numbers: case/out/folga_modulo_c4.json and Accu's spec pages). CadQuery venv (matplotlib)."""
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
SLIM = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, SLIM)
import verificacao as V  # noqa: E402

T0 = V.inicio()
d = json.load(open(os.path.join(SLIM, "case", "out", "folga_modulo_c4.json"), encoding="utf-8"))
floor, board, so = d["piso_do_rebaixo_z"], d["face_de_baixo_da_placa_z"], d["espacador_mm"]
card_top, card_bot = board - so, board - so - 0.8
opts = [("SPP-M2.5-3-A2 panela (SPEC)\nD5,0  H 2,12 max", 5.0, 2.12), ("SHCL-M2.5-3-A2 baixa Torx\nD4,5  H 1,85 max (recomendado)", 4.5, 1.85), ("SIK escareado (C3, hoje)\nD4,7  0,6 abaixo do cartao", 4.7, 0.6)]
fig, axs = plt.subplots(1, 3, figsize=(15, 5.6), sharey=True)
for ax, (nm, dk, k) in zip(axs, opts):
    ax.add_patch(Rectangle((-4, 0), 8, floor, color="#b9b4a8"))
    ax.add_patch(Rectangle((-4, board), 8, 0.5, color="#1f6b4a"))
    ax.add_patch(Rectangle((-2.1, card_top), 4.2, so, color="#c9a04a"))
    for x0 in (-4, 1.75):
        ax.add_patch(Rectangle((x0, card_bot), 2.25, 0.8, color="#b3261e"))
    if nm.startswith("SIK"):
        ax.add_patch(Polygon([(-2.35, card_bot - k), (2.35, card_bot - k), (1.25, card_bot - k + 1.1), (-1.25, card_bot - k + 1.1)], color="#8a8f96"))
    else:
        ax.add_patch(Rectangle((-dk / 2, card_bot - k), dk, k, color="#8a8f96"))
    ax.add_patch(Rectangle((-1.25, card_bot), 2.5, 3.0 - 0.6 if nm.startswith("SIK") else 3.0, color="#8a8f96"))
    gap = card_bot - k - floor
    ax.annotate("", (3.1, floor), (3.1, card_bot - k), arrowprops=dict(arrowstyle="<->"))
    ax.text(3.2, floor + gap / 2, ("%.2f" % gap).replace(".", ","), va="center", fontsize=13, color="#b3261e" if gap < 0.3 else "black", weight="bold")
    ax.set_title(nm, fontsize=10)
    ax.set_xlim(-4, 4.4)
    ax.set_ylim(-0.1, board + 0.6)
    ax.set_aspect("equal")
    ax.set_xlabel("mm")
axs[0].set_ylabel("z (mm)")
fig.suptitle("Parafuso do modulo: folga da cabeca ao piso do rebaixo (cartao 0,8; minimo 0,30). Placa verde, espacador H101 dourado, cartao vermelho. Esquematico, sem a rosca.", fontsize=11)
fig.tight_layout()
out = os.path.join(HERE, "corte_parafuso_modulo.png")
V.forcar("corte_parafuso")
fig.savefig(out, dpi=110)
V.exige([out], T0, "corte_parafuso")
