"""Chat study (13 Dec 2026): low relief on the flat interface top (z 23.65) for looks and a left-hand grip.
Geometry from case/case.py (outer left x -103, front y -18.5, back y 70.6, plan corner R6, flat top to x -36.3, SKIN 1.5,
volume recess D19 x 0.6) and the K2 knobs (x -50.7; y 16.02 / 48.06). Four options, plan + section. Study drawing, not a model."""
import math
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, FancyBboxPatch, Polygon, Rectangle

OUT = os.path.dirname(os.path.abspath(__file__))
XL, XR, YF, YB = -103.0, -36.3, -18.5, 70.6     # flat interface region (outer left wall .. start of the 45 deg face)
KX, KY = -50.7, (16.02, 48.06)
REC_D, SKIN = 19.0, 1.5
ZONE = (-97.5, -63.0, -12.5, 64.5)              # relief zone: 5.5 from the outer wall, 3 from the knob recesses, 6 from front/back
LID = "#e9e1cc"
REL = "#a8997a"


def base(ax, title):
    ax.add_patch(FancyBboxPatch((XL, YF), XR - XL + 30, YB - YF, boxstyle="round,pad=0,rounding_size=6", fc=LID, ec="black", lw=1.0))
    ax.add_patch(Polygon([(XR, YF), (XR + 7, YF), (XR + 7 + 40, YB), (XR, YB)], closed=True, fc="#d8cfb6", ec="none"))
    ax.plot([XR, XR], [YF, YB], color="#888", lw=0.6, ls="--")
    ax.text(XR + 1.0, YB - 3, "face 45°", fontsize=6, color="#666", va="bottom")
    for y in KY:
        ax.add_patch(Circle((KX, y), REC_D / 2, fc="#ddd3b8", ec="#777", lw=0.6, ls="--"))
        ax.add_patch(Circle((KX, y), 8.0, fc="#2b2b2b", ec="black"))
    ax.text(KX, KY[1], "VOL", color="white", ha="center", va="center", fontsize=6)
    ax.text(KX, KY[0], "REG", color="white", ha="center", va="center", fontsize=6)
    for y, lab in ((59.5, "LED"), (49.5, "USB-C"), (40.5, "fone")):
        ax.plot([XL - 1.5, XL], [y, y], color="#c00000", lw=2)
        ax.text(XL - 2, y, lab, fontsize=5.5, ha="right", va="center", color="#c00000")
    ax.set_title(title, fontsize=9)
    ax.set_xlim(XL - 14, XR + 10)
    ax.set_ylim(YF - 7, YB + 4)      # y towards the player = down the page (player at the bottom)

    ax.set_aspect("equal")
    ax.tick_params(labelsize=6)
    ax.text(-70, YF - 4.0, "músico (frente)", fontsize=6.5, ha="center", va="center", color="#555")


def opt_a(ax):
    x0, x1, y0, y1 = ZONE
    n, w = 9, 1.6
    pitch = (x1 - x0 - w) / (n - 1)
    for i in range(n):
        x = x0 + i * pitch
        ax.add_patch(FancyBboxPatch((x, y0), w, y1 - y0, boxstyle="round,pad=0,rounding_size=0.8", fc=REL, ec="#6d6048", lw=0.4))
    return "A · Ranhuras", "9 ranhuras 1,6 × 0,8 mm, passo %.1f\npega de ferramenta; simples de imprimir" % pitch, ("ranhura", w, 0.8, pitch)


def opt_b(ax):
    x0, x1, y0, y1 = ZONE
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    for k, d in enumerate((1.0, 0.8, 0.6, 0.4, 0.2)):
        ax.add_patch(Ellipse((cx, cy), (x1 - x0) * d, (y1 - y0) * d, fc=REL if k == 0 else "none", ec="#6d6048", lw=0.4, alpha=1.0 if k == 0 else 0.7))
    return "B · Concha", "concavidade lisa %.0f × %.0f mm, 1,2 no centro\napoio da palma e do polegar" % (x1 - x0, y1 - y0), ("concha", x1 - x0, 1.2, 0)


def opt_c(ax):
    x0, x1, y0, y1 = ZONE
    ax.add_patch(FancyBboxPatch((x0, y0), x1 - x0, y1 - y0, boxstyle="round,pad=0,rounding_size=6", fc="none", ec="#6d6048", lw=0.5, ls=":"))
    p, d = 3.2, 1.4
    row = 0
    y = y0 + 2
    while y < y1 - 1.5:
        x = x0 + 2 + (p / 2 if row % 2 else 0)
        while x < x1 - 1.5:
            ax.add_patch(Circle((x, y), d / 2, fc=REL, ec="#6d6048", lw=0.3))
            x += p
        y += p * math.sqrt(3) / 2
        row += 1
    return "C · Pontos", "pontos Ø1,4 × 0,5 mm, passo 3,2 (hexágono)\necoa as covinhas do Dó e do Fá", ("pontos", d, 0.5, p)


def opt_d(ax):
    x0, x1, y0, y1 = ZONE
    n = 8
    pitch = (y1 - y0 - 6) / (n - 1)
    amp = 7.0
    for i in range(n):
        y = y0 + 3 + i * pitch
        pts = [(x1, y - amp), ((x0 + x1) / 2 + 4, y), (x1, y + amp)]
        pts = [(x0 + 2, y - amp), ((x0 + x1) / 2 + 6, y), (x0 + 2, y + amp)]
        ax.plot(*zip(*pts), color="#6d6048", lw=3.2, solid_capstyle="round")
        ax.plot(*zip(*pts), color=REL, lw=2.2, solid_capstyle="round")
    return "D · Fole", "8 vincos em V (dobras de fole), 1,6 × 0,8 mm\nreferência ao acordeão", ("fole", 1.6, 0.8, pitch)


def section(ax, kind, w, depth, pitch):
    """section across the relief zone, scaled 4x in z"""
    s = 4.0
    x0, x1 = ZONE[0], ZONE[1]
    xs, zs = [XL + 1.5], [0]
    if kind in ("ranhura", "fole", "pontos"):
        x = x0
        while x <= x1 + 1e-6:
            xs += [x, x + 0.2, x + w - 0.2, x + w]
            zs += [0, -depth, -depth, 0]
            x += pitch
    else:
        n = 40
        for i in range(n + 1):
            t = i / n
            xs.append(x0 + t * (x1 - x0))
            zs.append(-depth * math.sin(math.pi * t))
    xs += [XR]
    zs += [0]
    top = [(x, z * s) for x, z in zip(xs, zs)]
    ax.fill(*zip(*(top + [(XR, -SKIN * s), (XL + 1.5, -SKIN * s)])), color=LID, ec="black", lw=0.6)
    ax.plot([XL + 1.5, XR], [-SKIN * s, -SKIN * s], color="#555", lw=0.5)
    ax.text(XR + 1, -SKIN * s / 2, "tampo 1,5\n(escala z ×4)", fontsize=5.5, va="center")
    ax.text((x0 + x1) / 2, 1.2, "prof. %.1f mm" % depth, fontsize=6, ha="center")
    if depth > 0.6:
        ax.text((x0 + x1) / 2, -SKIN * s - 2.2, "> 0,6: engrossar o tampo por dentro (há ar sob o plano)", fontsize=5.5, ha="center", color="#a00000")
    ax.set_xlim(XL - 14, XR + 10)
    ax.set_ylim(-SKIN * s - 4, 4)
    ax.axis("off")


fig = plt.figure(figsize=(17, 8.6))
gs = fig.add_gridspec(2, 4, height_ratios=[1, 0.22], hspace=0.08, wspace=0.12)
for j, fn in enumerate((opt_a, opt_b, opt_c, opt_d)):
    ax = fig.add_subplot(gs[0, j])
    base(ax, "")
    title, note, sec = fn(ax)
    ax.set_title(title + "\n" + note, fontsize=8.5)
    sx = fig.add_subplot(gs[1, j])
    section(sx, *sec)
fig.suptitle("Baixo relevo na face plana da interface (vista de cima, músico embaixo) — zona x %.1f…%.1f, y %.1f…%.1f; corte transversal embaixo (z ×4)" % ZONE, fontsize=11)
fig.savefig(os.path.join(OUT, "relevo_interface_opcoes.png"), dpi=110, bbox_inches="tight")
print("ok")
