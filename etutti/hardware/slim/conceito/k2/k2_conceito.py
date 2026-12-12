"""Concept K2 of the new Slim layout (approved by J, 12 Dec 2026): knobs in a column, USB-C and jack on the left wall.
Study drawing: keyboard from case/layout_slim.py, proposed positions are not yet placed or checked."""
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Rectangle

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "case"))
import layout_slim as L

OUT = os.path.dirname(os.path.abspath(__file__))
# courtyards of the two knobs about their axis, from pcb/principal/posicao_principal.json
REG_C = (-8.55, -9.94, 8.54, 10.95)
VOL_C = (-8.74, -6.19, 7.84, 6.20)
MODULE = (-66.3, 4.7, -43.5, 34.4)  # M.2 socket, card and standoff (bottom face)


def base(ax, title):
    ax.set_title(title, fontsize=11)
    ax.add_patch(FancyBboxPatch((-97, -12.5), 240, 77.1, boxstyle="round,pad=6", fc="#f3efe4", ec="black", lw=1.4))
    for r in range(4):
        a = L.ROW_X0[r] - L.U_KEY1
        ax.add_patch(Rectangle((a, L.ROW_Y[r] - 7.5), L.RULER_L, 15, fc="#d9e8d0", ec="#3c6b35", lw=0.7))
        for k in range(8):
            n = L.NOTES[r][k]
            x = L.ROW_X0[r] + 18.5 * k
            sharp = "#" in n
            ax.add_patch(Circle((x, L.ROW_Y[r]), 7.5, fc="#333333" if sharp else "white", ec="black", lw=0.7))
            ax.text(x, L.ROW_Y[r], n, ha="center", va="center", fontsize=6.5, color="white" if sharp else "black")
        ax.text(150, L.ROW_Y[r], "fileira %d" % (r + 1), fontsize=7, va="center")
    ax.set_aspect("equal")
    ax.set_xlim(-110, 165)
    ax.set_ylim(-26, 76)


def knob(ax, x, y, name, court):
    ax.add_patch(Rectangle((x + court[0], y + court[1]), court[2] - court[0], court[3] - court[1], fc="none", ec="#555555", ls="--", lw=0.9))
    ax.add_patch(Circle((x, y), 8, fc="#555555", ec="black"))
    ax.text(x, y, name, ha="center", va="center", fontsize=7, color="white")


def rect(ax, x0, y0, x1, y1, fc, txt, **kw):
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc=fc, ec=kw.get("ec", "black"), lw=0.9, ls=kw.get("ls", "-"), alpha=kw.get("alpha", 1)))
    ax.text((x0 + x1) / 2, y0 + 3.5 if kw.get("low") else (y0 + y1) / 2, txt, ha="center", va="center", fontsize=7)


def conns(ax):
    # flush with the outer face (x = -103): USB-C towards the back, jack nearer the player
    rect(ax, -103, 55.5, -95.1, 64.5, "#bbbbbb", "USB")
    rect(ax, -103, 38.4, -88, 45.6, "#444444", "")
    ax.text(-95.5, 42, "fone", fontsize=7, color="white", ha="center", va="center")


fig = plt.figure(figsize=(14, 11))
gs = fig.add_gridspec(2, 1, height_ratios=[1, 0.55])

ax = fig.add_subplot(gs[0])
base(ax, "K2 (aprovada): knobs no x dos registros de hoje; bateria atual; módulo atrás, à esquerda; J202 ao lado da bateria")
ax.add_patch(Polygon([(-101, 37.5), (-66.3, 37.5), (-66.3, -9), (-36.3, -9), (-36.3, 68.1), (-101, 68.1)], closed=True, fc="#2f7d4f", alpha=0.18, ec="#1d5a36"))
rect(ax, -99.5, -13, -68.5, 29.5, "#c9b79a", "bateria de hoje\n31 x 42,5 x 8,5")
rect(ax, -85, 38, -62.3, 67.7, "#4a6fa5", "módulo\n(sob a placa)", alpha=0.45)
rect(ax, -66, 23, -59.6, 30, "#e8e0c8", "J202")
ax.plot([-72, -72, -66], [29.5, 32, 28], color="#c00000", lw=1.8)
knob(ax, -50.7, 48.06, "VOL", VOL_C)
knob(ax, -50.7, 16.02, "REG", REG_C)
ax.add_patch(Circle((-63.8, 56.06), 1.6, fc="#f2c200", ec="black"))
conns(ax)

ax = fig.add_subplot(gs[1])
ax.set_title("Lateral esquerda, vista de fora : só as duas molduras, fechadas por linguetas da bandeja", fontsize=11)
zl = lambda y: min(23.65, 16.65 + (y + 11) * 7.0 / 51.054)
ys = [-11 + i * 0.5 for i in range(164)]
ax.add_patch(Polygon([(-18.5, -0.4), (-18.5, 16.65)] + [(y, zl(y)) for y in ys] + [(70.6, 23.65), (70.6, -0.4)], closed=True, fc="#f3efe4", ec="black"))
ax.add_patch(Rectangle((55.3, 3.0), 9.4, 3.6, fc="#777777", ec="black"))
ax.add_patch(Circle((42, 10.5), 2.7, fc="#222222", ec="black"))
for x, top in ((55.3, 3.0), (64.7, 3.0), (39.3, 10.5), (44.7, 10.5)):
    ax.plot([x, x], [-0.4, top], color="black", ls=":", lw=1)
ax.text(60, 8, "USB-C (atrás)", ha="center", fontsize=8)
ax.text(42, 14.5, "fone (mais perto de você)", ha="center", fontsize=8)
ax.set_xlim(76, -24)
ax.set_ylim(-3, 27)
ax.set_aspect("equal")
ax.set_xlabel("y (mm): atrás à esquerda do desenho, jogador à direita")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "k2_conceito.png"), dpi=130)
print("ok")
