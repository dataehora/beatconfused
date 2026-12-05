"""eTutti Slim (SPEC R24SL, session A13 resumed): the three schematic drawings of the OFFICIAL model (plan, front view, sections), read from the model, nothing typed.

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/rodar_verificado.py -- "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/case/desenhos_a13.py
    -> case/renders/a13_desenho_{planta,frontal,cortes}.png

Run first: case.py, envelope_principal.py, pcb/posiciona_principal.py (case/out/*.stl, pcb/principal/posicao_principal.json).
Scene = cena_principal.build() (case, rulers, grades, switches, main board with its parts, battery, knobs, light pipe) + the 32 button heads (estudos/botao/botao.stl).
Section A-A: the plane x = volume axis, along y.  Section B-B: the plane y = the knobs' line (row-4 axis), along x (left part).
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
import cena_principal as CP  # noqa: E402
import layout_slim as L  # noqa: E402
import verificacao as V  # noqa: E402

REN = os.path.join(HERE, "renders")
POS = json.load(open(os.path.join(HW, "pcb", "principal", "posicao_principal.json"), encoding="utf-8"))
Y4 = L.ROW_Y[3]
KIND = {"base": "base", "tampo": "tampo", "placa": "placa", "bateria": "peca", "luz_led": "led", "knob_registros": "knob", "knob_volume": "knob", "eixo": "knob"}
COLK = {"tampo": "#1f3b73", "base": "#555555", "placa": "#2e7d32", "knob": "#000000", "botao": "#b26a00", "peca": "#9e9e9e", "led": "#d4a000"}


def gap(a, b):
    dx = max(a[0] - b[2], b[0] - a[2], 0.0)
    dy = max(a[1] - b[3], b[1] - a[3], 0.0)
    return (dx * dx + dy * dy) ** 0.5


def scene():
    meshes = []
    for m, col, op, nm in CP.build():
        if nm in ("ferragem", "ks33d") or nm.startswith(("regua", "grade")) or (nm[0] in "UCJ" and nm[1:].isdigit() and len(nm) <= 3):
            kind = "peca"
        else:
            kind = KIND.get(nm, "placa" if nm in POS["pecas"] else "peca")
        meshes.append((m, kind))
    btn = pv.read(os.path.join(HW, "estudos", "botao", "botao.stl"))
    env = json.load(open(os.path.join(HERE, "envelope_regua.json"), encoding="utf-8"))
    for r, row in enumerate(env["fileiras"]):
        for k in row["keys"]:
            meshes.append((btn.translate((k["x"], k["y"], L.BTN_BASE[r]), inplace=False), "botao"))
    return meshes


def segments(mesh, normal, origin):
    s = mesh.slice(normal=normal, origin=origin)
    if s.n_points == 0 or not s.lines.size:
        return []
    ln = s.lines.reshape(-1, 3)[:, 1:]
    return [(s.points[a], s.points[b]) for a, b in ln]


def draw_section(ax, meshes, normal, origin, ix, iy):
    from matplotlib.collections import LineCollection
    for kind in ("base", "placa", "peca", "tampo", "led", "knob", "botao"):
        segs = []
        for m, k in meshes:
            if k == kind:
                segs += [((a[ix], a[iy]), (b[ix], b[iy])) for a, b in segments(m, normal, origin)]
        if segs:
            ax.add_collection(LineCollection(segs, colors=COLK[kind], linewidths=1.7 if kind in ("tampo", "knob", "botao") else 0.9, label=kind))


def silhouette(ax, mesh, ix, iy, color, lw, lims, res=8.0):
    from PIL import Image, ImageDraw
    pts = mesh.points[:, [ix, iy]]
    x0, x1, y0, y1 = lims
    W, H = int((x1 - x0) * res) + 1, int((y1 - y0) * res) + 1
    img = Image.new("L", (W, H), 0)
    dr = ImageDraw.Draw(img)
    tri = mesh.triangulate()
    f = tri.faces.reshape(-1, 4)[:, 1:]
    q = np.column_stack([(pts[:, 0] - x0) * res, (y1 - pts[:, 1]) * res])
    for t in f:
        dr.polygon([tuple(q[i]) for i in t], fill=255)
    a = np.asarray(img) > 0
    ax.contour(np.linspace(x0, x1, W), np.linspace(y1, y0, H), a.astype(float), levels=[0.5], colors=color, linewidths=lw)


def main():
    T0 = V.inicio()
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, FancyBboxPatch, Rectangle
    meshes = scene()
    vol, reg, led = C.VOL, C.REG, C.LED_RING
    pe = POS["pecas"]
    kn = POS["knobs_passantes"]
    esc = POS["escape_bga"]["retangulo"]
    ax_x0 = C.LEFT
    files = []
    # ------------------------------------------------ plan
    fig, ax = plt.subplots(figsize=(19, 8.6))
    ax.add_patch(FancyBboxPatch((C.LEFT + C.CORNER_R, C.FRONT + C.CORNER_R), C.RIGHT - C.LEFT - 2 * C.CORNER_R, C.BACK - C.FRONT - 2 * C.CORNER_R,
                                boxstyle="round,pad=%.1f" % C.CORNER_R, fc="none", ec="k", lw=1.6))
    x0, y0, x1, y1 = C.AREA
    ax.add_patch(FancyBboxPatch((x0 + C.AREA_R, y0 + C.AREA_R), x1 - x0 - 2 * C.AREA_R, y1 - y0 - 2 * C.AREA_R, boxstyle="round,pad=%.1f" % C.AREA_R, fc="none", ec="#c0392b", lw=1.3))
    for ry in C.RISER_Y:
        ax.plot([x0, x1], [ry, ry], color="#c0392b", lw=0.8, ls="--")
    for r, k, x, y in C.key_xy():
        ax.add_patch(Circle((x, y), C.KEY_HOLE_D / 2, fc="none", ec="k", lw=0.6))
    poly = POS["placa"]["contorno"]
    ax.add_patch(plt.Polygon(poly, closed=True, fc="#2e7d3218", ec="#2e7d32", lw=1.2))
    ax.text(-70, -4, "placa principal", color="#2e7d32", fontsize=8)
    ax.add_patch(Rectangle((esc[0], esc[1]), esc[2] - esc[0], esc[3] - esc[1], fc="#ff8f0022", ec="#ef6c00", lw=1, ls="--"))
    ax.text((esc[0] + esc[2]) / 2, (esc[1] + esc[3]) / 2, "zona de escape\ndo RT1062", ha="center", fontsize=7, color="#ef6c00")
    for nm in ("U101", "J201", "J301", "J202", "J604", "D401"):
        r_ = pe[nm]["patio"]
        ax.add_patch(Rectangle((r_[0], r_[1]), r_[2] - r_[0], r_[3] - r_[1], fc="none", ec="#6d4c41", lw=0.9))
        ax.text((r_[0] + r_[2]) / 2, r_[3] + 0.5, nm, ha="center", fontsize=7, color="#6d4c41")
    for nm, c in (("SW401", kn["SW401"]), ("RV401", kn["RV401"])):
        b = c["corpo"]
        ax.add_patch(Rectangle((b[0], b[1]), b[2] - b[0], b[3] - b[1], fc="none", ec="#8d6e63", lw=1.0, ls=":"))
    for px, py in C.POSTS:
        ax.add_patch(Circle((px, py), 3.0, fc="#8d6e6355", ec="#5d4037", lw=0.8))
    for i, (px, py) in enumerate(C.NEW_POSTS):
        ax.add_patch(Circle((px, py), 3.0, fc="none", ec="#d84315", lw=1.2, ls="--"))
        ax.text(px, py - 4.6, "H%d" % (6 + i), ha="center", fontsize=7, color="#d84315")
    ax.add_patch(Rectangle((C.BAY[0], C.BAY[1]), C.BAY[2] - C.BAY[0], C.BAY[3] - C.BAY[1], fc="none", ec="#1565c0", lw=0.9, ls="-."))
    ax.text((C.BAY[0] + C.BAY[2]) / 2, 10, "baia da bateria", ha="center", fontsize=8, color="#1565c0")
    ax.plot([C.TIE[0]], [C.TIE[1]], "s", color="#1565c0", ms=5)
    ax.text(C.TIE[0] + 2, C.TIE[1] - 2.2, "amarração", ha="center", fontsize=7, color="#1565c0")
    for c, nm, hd in ((vol, "volume RK117", C.VOL_HOLE_D), (reg, "registros SRBV", C.REG_HOLE_D)):
        ax.add_patch(Circle(c, C.KNOB_D / 2, fc="none", ec="k", lw=1.3))
        ax.add_patch(Circle(c, hd / 2, fc="none", ec="k", lw=0.6, ls="--"))
        ax.text(c[0], c[1] - 18.5, "%s\n(%.1f; %.2f)" % (nm, c[0], c[1]), ha="center", fontsize=8)
    ax.add_patch(Circle(vol, C.VOL_RECESS[0] / 2, fc="none", ec="#1565c0", lw=1.2, ls="-."))
    ax.text(vol[0] - 10.6, vol[1] + 10.4, "rebaixo Ø%.0f × %.1f" % C.VOL_RECESS, color="#1565c0", fontsize=8, ha="right")
    for (tx0, ty0, tx1, ty1, tw, ang) in C.marks():
        ax.plot([tx0, tx1], [ty0, ty1], color="#333", lw=1)
    ax.add_patch(Circle(led, C.LED_HOLE_D / 2, fc="#f4c20d", ec="k"))
    ax.text(led[0], led[1] + 2.4, "LED (%.1f; %.2f)" % tuple(led), ha="center", fontsize=8)
    ax.axhline(Y4, color="#d84315", lw=0.6, ls="-.")
    ax.text(C.RIGHT - 1, Y4 + 0.6, "linha dos knobs  y %.2f" % Y4, color="#d84315", fontsize=7, ha="right")
    ax.annotate("", (vol[0], Y4 - 12.5), (reg[0], Y4 - 12.5), arrowprops=dict(arrowstyle="<->", lw=0.8))
    ax.text((vol[0] + reg[0]) / 2, Y4 - 12.0, "%.1f entre eixos" % (reg[0] - vol[0]), ha="center", fontsize=8)
    ax.annotate("", (C.LEFT, C.FRONT - 4), (C.RIGHT, C.FRONT - 4), arrowprops=dict(arrowstyle="<->", lw=0.8))
    ax.text((C.LEFT + C.RIGHT) / 2, C.FRONT - 3.4, "x %.1f a %.1f: %.1f × %.1f" % (C.LEFT, C.RIGHT, C.RIGHT - C.LEFT, C.BACK - C.FRONT), ha="center", fontsize=9)
    ax.plot([vol[0]] * 2, [C.FRONT - 1, C.BACK + 1], color="#6a1b9a", lw=0.8, ls=(0, (6, 3)))
    ax.text(vol[0] + 0.5, C.BACK + 1.2, "corte A-A", color="#6a1b9a", fontsize=8)
    ax.plot([C.LEFT - 1, C.RIGHT + 1], [Y4 - 0.01] * 2, color="#6a1b9a", lw=0.8, ls=(0, (6, 3)))
    ax.text(C.RIGHT + 1.5, Y4 - 1.5, "corte\nB-B", color="#6a1b9a", fontsize=8)
    ax.set_xlim(C.LEFT - 4, C.RIGHT + 8)
    ax.set_ylim(C.FRONT - 7, C.BACK + 5)
    ax.set_aspect("equal")
    ax.set_title("A13 / R24SL — planta (esquemática, mm, lida do modelo): case, placa, knobs, LED, pilares (H6-H8 tracejados), baia, zona de escape", fontsize=11)
    ax.grid(alpha=0.15)
    f = os.path.join(REN, "a13_desenho_planta.png")
    fig.tight_layout()
    fig.savefig(f, dpi=105)
    plt.close(fig)
    files.append(f)
    # ------------------------------------------------ front view
    fig, ax = plt.subplots(figsize=(19, 4.4))
    lims = (C.LEFT - 3, C.RIGHT + 3, -2, 36)
    for m, k in meshes:
        if k in ("tampo", "base", "knob", "botao"):
            silhouette(ax, m, 0, 2, COLK[k], 1.0 if k == "botao" else 1.4, lims)
    knob_top = C.KNOB_Z + C.KNOB_H
    for z, lab in ((C.SPLIT, "junta base/tampo z %.1f" % C.SPLIT), (C.S(C.FRONT + 0.5), "borda da frente z %.2f" % C.S(C.FRONT + 0.5)), (C.S(Y4), "plano superior z %.2f" % C.S(Y4)),
                   (knob_top, "topo dos knobs z %.2f" % knob_top), (L.BTN_BASE[3] + 3.8, "topo dos botões (fileira 4) z %.2f" % (L.BTN_BASE[3] + 3.8))):
        ax.axhline(z, color="#bbb", lw=0.5, ls=":")
        ax.text(C.RIGHT + 3.5, z + (0.9 if "botões" in lab else -0.5 if "knobs" in lab else 0), lab, fontsize=7, va="center")
    ax.set_xlim(lims[0], lims[1] + 46)
    ax.set_ylim(lims[2], lims[3])
    ax.set_aspect("equal")
    ax.set_title("A13 / R24SL — vista frontal (esquemática, contornos lidos do modelo; o jogador olha daqui)", fontsize=11)
    f = os.path.join(REN, "a13_desenho_frontal.png")
    fig.tight_layout()
    fig.savefig(f, dpi=105)
    plt.close(fig)
    files.append(f)
    # ------------------------------------------------ sections
    fig, axs = plt.subplots(2, 1, figsize=(19, 11), gridspec_kw={"height_ratios": [1, 1]})
    ax = axs[0]
    draw_section(ax, meshes, (1, 0, 0), (vol[0], 0, 0), 1, 2)
    ax.set_xlim(C.FRONT - 3, C.BACK + 3)
    ax.set_ylim(-1, 36)
    ax.set_aspect("equal")
    ax.legend(loc="upper left", fontsize=8)
    z = C.S(vol[1])
    ax.annotate("rebaixo Ø%.0f × %.1f (tampo %.1f ali)\nknob: base %.2f, folga ao fundo %.2f;\napertado (-0,5): %.2f" % (C.VOL_RECESS[0], C.VOL_RECESS[1], C.SKIN - C.VOL_RECESS[1], C.KNOB_Z, C.KNOB_Z - (z - C.VOL_RECESS[1]),
                C.KNOB_Z - 0.5 - (z - C.VOL_RECESS[1])), (vol[1] + 9.5, z - 0.3), xytext=(vol[1] + 13, z + 7), fontsize=8, arrowprops=dict(arrowstyle="->", lw=0.6))
    ax.set_title("Corte A-A: x = %.1f (eixo do volume), ao longo de y" % vol[0], fontsize=10)
    ax.grid(alpha=0.15)
    ax = axs[1]
    draw_section(ax, meshes, (0, 1, 0), (0, Y4, 0), 0, 2)
    ax.set_xlim(C.LEFT - 3, 40)
    ax.set_ylim(-1, 36)
    ax.set_aspect("equal")
    ax.set_title("Corte B-B: y = %.2f (linha dos knobs = eixo da fileira 4), ao longo de x (a ponta esquerda)" % Y4, fontsize=10)
    ax.grid(alpha=0.15)
    f = os.path.join(REN, "a13_desenho_cortes.png")
    fig.tight_layout()
    fig.savefig(f, dpi=105)
    plt.close(fig)
    files.append(f)
    V.forcar("desenhos_a13")
    for f in files:
        print("gravado", f)
    V.exige(files, T0, "desenhos_a13")


if __name__ == "__main__":
    main()
