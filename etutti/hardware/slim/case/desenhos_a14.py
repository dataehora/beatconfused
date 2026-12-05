"""eTutti Slim (SPEC R25SL item 8, session A14): the mandatory schematic drawings of the OFFICIAL model (shell + tray), read from the model, nothing typed.

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/rodar_verificado.py -- "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/case/desenhos_a14.py
    -> case/renders/a14_desenho_{planta_cima,planta_baixo,frontal,corte_TP,corte_T,corte_tomada,corte_usb}.png

Run first: case.py, envelope_principal.py, pcb/posiciona_principal.py.  Reuses desenhos_a13's scene (case, rulers, grades, switches, board and parts, battery, knobs, 32 button heads).
Sections: T+P = plane x of the T+P (along y); T = plane x = 60 (the front T and the back T are on it); jack = plane y = 42 (along x); USB-C = plane x = -66 (along y).
"""
import json
import os
import sys

import numpy as np
import pyvista as pv

HERE = os.path.dirname(os.path.abspath(__file__))
HW = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, HW)
import case as C  # noqa: E402
import layout_slim as L  # noqa: E402
import desenhos_a13 as D  # noqa: E402
import verificacao as V  # noqa: E402

REN = D.REN
OUT = os.path.join(HERE, "out")
POS = D.POS
COLK = dict(D.COLK, parafuso="#8e24aa", pe="#37474f")


def scene():
    meshes = D.scene()
    for (sx, sy), ln in [(q, 8.0) for q in C.T_SCREWS] + [(C.TP, 14.0)]:      # M2 x 8 under the T, M2 x 14 under the T+P
        shank = pv.Cylinder(center=(sx, sy, ln / 2), direction=(0, 0, 1), radius=1.0, height=ln, resolution=24)
        head = pv.Cone(center=(sx, sy, 0.5), direction=(0, 0, 1), height=1.0, radius=2.1, resolution=24, capping=True)
        meshes += [(shank, "parafuso"), (head, "parafuso")]
    meshes.append((pv.read(os.path.join(OUT, "pes.stl")), "pe"))
    return meshes


def draw_section(ax, meshes, normal, origin, ix, iy):
    from matplotlib.collections import LineCollection
    for kind in ("base", "placa", "peca", "tampo", "led", "knob", "botao", "parafuso", "pe"):
        segs = []
        for m, k in meshes:
            if k == kind:
                segs += [((a[ix], a[iy]), (b[ix], b[iy])) for a, b in D.segments(m, normal, origin)]
        if segs:
            ax.add_collection(LineCollection(segs, colors=COLK[kind], linewidths=1.7 if kind in ("tampo", "knob", "botao", "parafuso") else 0.9,
                                             label={"base": "bandeja", "tampo": "casca", "placa": "placa e pe\u00e7as", "peca": "r\u00e9guas, grades, switches", "botao": "bot\u00f5es", "knob": "knobs",
                                                    "led": "luz do LED", "parafuso": "parafusos M2", "pe": "p\u00e9s"}[kind]))


def section(meshes, fname, normal, origin, ix, iy, xlim, ylim, title, notes=(), size=(19, 6.2)):
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=size)
    draw_section(ax, meshes, normal, origin, ix, iy)
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect("equal")
    ax.legend(loc="upper left", fontsize=7, ncol=3)
    ax.grid(alpha=0.15)
    ax.set_title(title, fontsize=10)
    for (x, y, tx, ty, txt) in notes:
        ax.annotate(txt, (x, y), xytext=(tx, ty), fontsize=8, arrowprops=dict(arrowstyle="->", lw=0.6))
    f = os.path.join(REN, fname)
    fig.tight_layout()
    fig.savefig(f, dpi=105)
    plt.close(fig)
    return f


def plan(bottom):
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, FancyBboxPatch, Rectangle
    fig, ax = plt.subplots(figsize=(19, 8.4))
    ax.add_patch(FancyBboxPatch((C.LEFT + C.CORNER_R, C.FRONT + C.CORNER_R), C.RIGHT - C.LEFT - 2 * C.CORNER_R, C.BACK - C.FRONT - 2 * C.CORNER_R, boxstyle="round,pad=%.1f" % C.CORNER_R, fc="none", ec="k", lw=1.6))
    ins = C.WALL + C.GAP
    ax.add_patch(FancyBboxPatch((C.LEFT + ins + C.CORNER_R - C.WALL, C.FRONT + ins + C.CORNER_R - C.WALL), C.RIGHT - C.LEFT - 2 * (ins + C.CORNER_R - C.WALL), C.BACK - C.FRONT - 2 * (ins + C.CORNER_R - C.WALL),
                                boxstyle="round,pad=%.1f" % (C.CORNER_R - C.WALL), fc="none", ec="#1565c0", lw=1.0, ls="--"))
    ax.text(C.LEFT + 6, C.FRONT + 3.2, "bandeja (a 0,15 mm da parede interna; aro 1,2 \u00d7 4,0)", color="#1565c0", fontsize=8)
    for (a, b) in C.NOTCHES:
        ax.add_patch(Rectangle(a, b[0] - a[0], b[1] - a[1], fc="#ffe0b2", ec="#ef6c00", lw=0.8))
    if not bottom:
        for r, k, x, y in C.key_xy():
            ax.add_patch(Circle((x, y), C.KEY_HOLE_D / 2, fc="none", ec="k", lw=0.5))
        ax.add_patch(plt.Polygon(POS["placa"]["contorno"], closed=True, fc="#2e7d3218", ec="#2e7d32", lw=1.1))
        so = [tuple(p) for p in C.SUPPORT_ONLY]
        for px, py in C.POSTS + C.NEW_POSTS:
            sup = any(abs(px - q[0]) < 0.25 and abs(py - q[1]) < 0.25 for q in so)
            ax.add_patch(Circle((px, py), 3.0, fc="none" if sup else "#8d6e6355", ec="#5d4037", lw=1.0, ls="--" if sup else "-"))
            ax.text(px, py - 4.5, "s\u00f3 apoio" if sup else "parafuso", ha="center", fontsize=6.5, color="#5d4037")
        ax.add_patch(Rectangle((C.BAY[0], C.BAY[1]), C.BAY[2] - C.BAY[0], C.BAY[3] - C.BAY[1], fc="none", ec="#1565c0", lw=0.8, ls="-."))
        for c, hd in ((C.VOL, C.VOL_HOLE_D), (C.REG, C.REG_HOLE_D)):
            ax.add_patch(Circle(c, C.KNOB_D / 2, fc="none", ec="k", lw=1.0))
        ax.add_patch(Circle(C.LED_RING, C.LED_HOLE_D / 2, fc="#f4c20d", ec="k"))
    for (sx, sy) in C.T_SCREWS:
        ax.add_patch(Circle((sx, sy), C.TOWER_D / 2, fc="#8e24aa33", ec="#8e24aa", lw=1.2))
        ax.add_patch(Circle((sx, sy), 1.1, fc="#8e24aa", ec="#8e24aa"))
        ax.text(sx, sy + 3.6, "T (%.1f; %.1f)" % (sx, sy), ha="center", fontsize=7, color="#8e24aa")
    ax.add_patch(Circle(C.TP, C.TOWER_D / 2, fc="#c6280033", ec="#c62800", lw=1.2))
    ax.add_patch(Circle(C.TP, 1.1, fc="#c62800", ec="#c62800"))
    ax.text(C.TP[0], C.TP[1] + 3.6, "T+P H5 (%.1f; %.1f)" % C.TP, ha="center", fontsize=7, color="#c62800")
    if bottom:
        for (sx, sy) in list(C.T_SCREWS) + [(C.TP[0] + 1.5, C.TP[1])]:
            ax.add_patch(Circle((sx, sy), C.TUNE_FOOT_D / 2, fc="#37474f55", ec="#37474f", lw=1.0))
        ax.text(0, C.FRONT + 9, "6 p\u00e9s \u00d8%.0f \u00d7 %.1f sob as cabe\u00e7as dos parafusos (o do T+P a 1,5 mm para dentro); 6 furos \u00d8%.1f com escareado \u00d84,2 (90\u00b0) no piso da bandeja" % (C.TUNE_FOOT_D, C.TUNE_FOOT_H, C.SCREW_D), ha="center", fontsize=8)
        ax.invert_xaxis()
    ax.set_xlim((C.RIGHT + 8, C.LEFT - 4) if bottom else (C.LEFT - 4, C.RIGHT + 8))
    ax.set_ylim(C.FRONT - 7, C.BACK + 5)
    ax.set_aspect("equal")
    ax.set_title("A14 / R25SL \u2014 planta vista %s (esquem\u00e1tica, mm, lida do modelo)%s" % ("de BAIXO (espelhada em x)" if bottom else "de CIMA", "" if bottom else ": casca, bandeja, placa, pilares, torres T"), fontsize=11)
    ax.grid(alpha=0.15)
    f = os.path.join(REN, "a14_desenho_planta_%s.png" % ("baixo" if bottom else "cima"))
    fig.tight_layout()
    fig.savefig(f, dpi=105)
    plt.close(fig)
    return f


def main():
    T0 = V.inicio()
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    meshes = scene()
    files = [plan(False), plan(True)]
    # front view
    fig, ax = plt.subplots(figsize=(19, 4.4))
    lims = (C.LEFT - 3, C.RIGHT + 3, -3, 36)
    for m, k in meshes:
        if k in ("tampo", "base", "knob", "botao", "pe"):
            D.silhouette(ax, m, 0, 2, COLK[k], 1.0 if k in ("botao", "pe") else 1.4, lims)
    ax.set_xlim(lims[0], lims[1] + 46)
    ax.set_ylim(lims[2], lims[3])
    ax.set_aspect("equal")
    ax.set_title("A14 / R25SL \u2014 vista frontal (contornos lidos do modelo): casca at\u00e9 z 0 com aresta R1,5, 6 p\u00e9s abaixo, 32 cabe\u00e7as de bot\u00e3o e os knobs", fontsize=11)
    f = os.path.join(REN, "a14_desenho_frontal.png")
    fig.tight_layout()
    fig.savefig(f, dpi=105)
    plt.close(fig)
    files.append(f)
    tp, t1 = C.TP, C.T_SCREWS[1]
    files.append(section(meshes, "a14_desenho_corte_TP.png", (1, 0, 0), (tp[0], 0, 0), 1, 2, (C.FRONT - 3, C.BACK + 3), (-3, 30),
                         "Corte pelo T+P: x = %.1f, ao longo de y. M2×14 de baixo (p\u00e9 \u00d88\u00d71,5, escareado), pelo piso da bandeja, pelo pilar H5 e pela placa, na torre da casca" % tp[0],
                         notes=[(tp[1], 0.5, tp[1] - 22, 9, "T+P: o \u00fanico ponto que prende bandeja, placa e casca")]))
    files.append(section(meshes, "a14_desenho_corte_T.png", (1, 0, 0), (t1[0], 0, 0), 1, 2, (C.FRONT - 3, C.BACK + 3), (-3, 30),
                         "Corte por um T: x = %.1f (o T da frente e o T de tr\u00e1s est\u00e3o neste plano). Bandeja com disco \u00d86 \u00d7 1,0 sob a torre \u00d85 da casca" % t1[0]))
    files.append(section(meshes, "a14_desenho_corte_tomada.png", (0, 1, 0), (0, 42.0, 0), 0, 2, (C.LEFT - 3, -55), (-3, 26),
                         "Corte pela tomada de fone: y = 42,0, ao longo de x (ponta esquerda). A casca desce at\u00e9 z 0 com o furo \u00d8%.1f na parede; o aro da bandeja tem a entalhe de y 37,4 a 46,4" % C.P2[2], size=(15, 6.2)))
    files.append(section(meshes, "a14_desenho_corte_usb.png", (1, 0, 0), (C.USB[0], 0, 0), 1, 2, (28, C.BACK + 3), (-3, 26),
                         "Corte pela USB-C: x = %.1f, ao longo de y (fundo). Furo %.1f \u00d7 %.1f na parede de tr\u00e1s da casca; entalhe no aro da bandeja de x %.1f a %.1f" % (C.USB[0], C.USB[2], C.USB[3], C.USB[0] - 4.7, C.USB[0] + 4.7), size=(15, 6.2)))
    V.forcar("desenhos_a14")
    for f in files:
        print("gravado", f)
    V.exige(files, T0, "desenhos_a14")


if __name__ == "__main__":
    main()
