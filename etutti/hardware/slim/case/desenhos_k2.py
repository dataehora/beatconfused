"""eTutti Slim (C9 step 2 / K2): drawings of the envelope from the real solids (case/out/{tampo,base}.stl). Matplotlib + PyVista (slices).

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/case/desenhos_k2.py
-> case/renders/k2e_{planta,vistas,transicao,molduras,led}.png
"""
import json
import math
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pyvista as pv
from matplotlib.collections import LineCollection, PolyCollection
from matplotlib.patches import Circle, Polygon, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import case as C  # noqa: E402
import layout_slim as L  # noqa: E402
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..")))
import verificacao as V  # noqa: E402

REN = os.path.join(HERE, "renders")
ENV = json.load(open(os.path.join(HERE, "envelope_principal.json"), encoding="utf-8"))
SHELL = pv.read(os.path.join(C.OUT, "tampo.stl")).triangulate()
TRAY = pv.read(os.path.join(C.OUT, "base.stl")).triangulate()
CASE_C, TRAY_C = "#ece6da", "#c9b99a"


def projected(ax, meshes, ex, ey, view):
    """painter's drawing: triangles projected on (ex, ey), sorted along `view` (towards the eye), flat shaded, with the sharp edges on top"""
    tris, cols, depth = [], [], []
    light = np.array(view, float) + 0.45 * np.array(ey, float) - 0.25 * np.array(ex, float)
    light /= np.linalg.norm(light)
    for mesh, colour in meshes:
        p = np.array(mesh.points)
        f = mesh.faces.reshape(-1, 4)[:, 1:]
        t = p[f]
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
        front = n @ view > 1e-4
        base = np.array(matplotlib.colors.to_rgb(colour))
        shade = 0.62 + 0.38 * np.clip(n[front] @ light, 0, 1)
        tris.append(np.stack([t[front] @ ex, t[front] @ ey], axis=2))
        cols.append(np.clip(base[None, :] * shade[:, None], 0, 1))
        depth.append((t[front] @ view).mean(axis=1))
    tris, cols, depth = np.concatenate(tris), np.concatenate(cols), np.concatenate(depth)
    o = np.argsort(depth)
    ax.add_collection(PolyCollection(tris[o], facecolors=cols[o], edgecolors=cols[o], linewidths=0.25))


def keys(ax, names=True):
    for r in range(4):
        for k in range(L.NKEYS):
            x, y = L.ROW_X0[r] + L.P * k, L.ROW_Y[r]
            n = L.NOTES[r][k]
            black = "#" in n
            ax.add_patch(Circle((x, y), 7.5, fc="#333333" if black else "#ffffff", ec="#222222", lw=0.6, zorder=6))
            if n[0] in "CF" and not black:
                ax.add_patch(Circle((x, y), 5.4, fc="none", ec="#777777", lw=0.5, hatch="////", zorder=6))
            if names:
                ax.text(x, y, n, ha="center", va="center", fontsize=6.5, color="#ffffff" if black else "#111111", zorder=7,
                        bbox=None if black or n[0] not in "CF" else dict(boxstyle="round,pad=0.1", fc="white", ec="none"))


def rect(ax, x0, y0, x1, y1, fc, ec="#333333", text=None, fs=6.5, **kw):
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc=fc, ec=ec, lw=0.8, **kw))
    if text:
        ax.text((x0 + x1) / 2, (y0 + y1) / 2, text, ha="center", va="center", fontsize=fs, zorder=kw.get("zorder", 1) + 1)


def plan():
    fig, ax = plt.subplots(figsize=(19, 8.4), dpi=130)
    projected(ax, [(SHELL, "#f3efe6")], np.array([1.0, 0, 0]), np.array([0, 1.0, 0]), np.array([0, 0, 1.0]))
    ax.add_patch(Polygon(ENV["placa"]["contorno"], closed=True, fc=(0.25, 0.6, 0.35, 0.18), ec="#1f6b4a", lw=1.4, zorder=2))
    keys(ax)
    mod = ENV["modulo"]
    rect(ax, mod["cartao"][0], mod["cartao"][1], mod["cartao"][2], mod["cartao"][3], (0.3, 0.45, 0.65, 0.35), text="modulo MicroMod\n(sob a placa)", zorder=3)
    rect(ax, mod["patio_j101"][0], mod["patio_j101"][1], mod["patio_j101"][2], mod["patio_j101"][3], "none", ls=":", zorder=3, text="J101", fs=6)
    b = ENV["bateria"]
    rect(ax, b["x"][0], b["y"][0], b["x"][1], b["y"][1], (0.75, 0.6, 0.35, 0.45), text="bateria\n31 x 42,5 x 8,5", zorder=3)
    j = ENV["conectores"]["p2"]["corpo"]
    rect(ax, j["x"][0], j["y"][0], j["x"][1], j["y"][1], "#555555", zorder=4)
    rect(ax, C.MOUTH_X, L.K2_JACK_Y - 2.5, j["x"][0], L.K2_JACK_Y + 2.5, "#888888", zorder=4)
    ax.text(-94, L.K2_JACK_Y, "fone J301", color="white", ha="center", va="center", fontsize=7, zorder=5)
    u = ENV["conectores"]["usb_c"]["corpo"]
    rect(ax, u["x"][0], u["y"][0], u["x"][1], u["y"][1], "#b8b8b8", text="USB-C\nJ201", zorder=4)
    led = ENV["conectores"]["led_lateral"]
    lb, ly = led["corpo"], led["y"]
    rect(ax, lb["x"][0], ly - lb["d"] / 2, lb["x"][1], ly + lb["d"] / 2, "#ffcc00", zorder=4)
    rect(ax, lb["x"][1] - 1.0, ly - lb["aba_d"] / 2, lb["x"][1], ly + lb["aba_d"] / 2, "#ffcc00", zorder=4)
    ax.text(lb["x"][1] + 4.0, ly, "LED D401", fontsize=6.5, va="center", zorder=9)
    jp = ENV["conectores"]["bateria_j202"]["patio"]
    rect(ax, jp[0], jp[1], jp[2], jp[3], "#e9dfc0", text="J202", zorder=4)
    for f in ENV["ffc"]:
        y = f["origem_footprint"][1]
        rect(ax, f["boca_x"], y - 2.25, f["boca_j1_regua_x"], y + 2.25, (0.85, 0.1, 0.1, 0.25), ec="#aa1111", zorder=4)       # cable lane (seen from above)
        rect(ax, f["boca_x"] - 2.9, y - 3.0, f["boca_x"], y + 3.0, "#e8d9a8", zorder=5, text=f["ref"], fs=5.5)
    for nm, k in (("RV401 volume", "volume"), ("SW401 registros", "registros")):
        kn = ENV["knobs"][k]
        c = kn["corpo"]
        rect(ax, c[0], c[1], c[2], c[3], "none", ec="#555555", ls="--", zorder=8)
        ax.add_patch(Circle(kn["eixo"], 8.0, fc=(0.15, 0.15, 0.15, 0.55), ec="#111111", zorder=8))
        ax.text(kn["eixo"][0], kn["eixo"][1], nm.replace(" ", "\n"), color="white", ha="center", va="center", fontsize=6.5, zorder=9)
    from confere_k2 import pads
    for ref, x, y, hx, hy in pads():
        rect(ax, x - hx, y - hy, x + hx, y + hy, "#c9a04a", ec="#7a5a10", zorder=9)
    D = {(p[0], p[1]): p[2] for p in ENV["pilares"]["d_por_ponto"]}
    sup = [tuple(p) for p in ENV["pilares"]["so_apoio"]]
    for (x, y), d in D.items():
        tp = (x, y) == tuple(ENV["pilares"]["tp"])
        col = "#d62728" if tp else ("#1f77b4" if (x, y) in sup else "#2ca02c")
        ax.add_patch(Circle((x, y), d / 2, fc="none", ec=col, lw=1.8, zorder=10))
    for x, y in C.FEET:
        ax.add_patch(Circle((x, y), 4.0, fc="none", ec="#8c564b", lw=0.9, ls=":", zorder=10))
    for x, y in C.T_SCREWS:
        ax.plot(x, y, "x", color="#d62728", ms=8, zorder=11)
    ax.axvline(C.X0, color="#aa3333", lw=0.8, ls="-.")
    ax.text(C.X0, 73.0, "fim do plano 23,65 (x -36,3)", fontsize=7, color="#aa3333", ha="center")
    ax.annotate("", (-103, -22.5), (149, -22.5), arrowprops=dict(arrowstyle="<->", lw=0.8))
    ax.text(23, -25, "252,0", ha="center", fontsize=8)
    ax.annotate("", (153, -18.5), (153, 70.6), arrowprops=dict(arrowstyle="<->", lw=0.8))
    ax.text(156, 26, "89,1", rotation=90, va="center", fontsize=8)
    ax.text(-103, -30, "pilares: verde = parafuso de cima, vermelho = T+P, azul = so apoio | x vermelho = parafuso T (casca) | pontilhado marrom = pe | dourado = pad passante | atras = +y, musico = -y",
            fontsize=7.5)
    ax.set_xlim(-106, 160)
    ax.set_ylim(-32, 76)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("eTutti Slim C9 / K2: envelope (planta; casca, placa, pecas fixas, pilares e pes)", fontsize=11)
    fig.savefig(os.path.join(REN, "k2e_planta.png"), bbox_inches="tight")
    plt.close(fig)


def views():
    fig, axs = plt.subplots(2, 1, figsize=(17, 8.4), dpi=130, gridspec_kw={"height_ratios": [1, 1.15]})
    ax = axs[0]
    projected(ax, [(SHELL, CASE_C), (TRAY, TRAY_C)], np.array([1.0, 0, 0]), np.array([0, 0, 1.0]), np.array([0, -1.0, 0]))
    ax.set_xlim(-108, 154)
    ax.set_ylim(-4, 34)
    for x, y, t in ((-103, 26.0, "x -103"), (C.X0, 26.0, "x -36,3"), (-29.3, 14.0, "x -29,3")):
        ax.plot([x, x], [y - 1.2, y], color="#aa3333", lw=0.8)
        ax.text(x, y + 0.3, t, fontsize=7, ha="center", color="#aa3333")
    ax.text(-70, 25.0, "interface plana z 23,65", fontsize=8, ha="center")
    ax.text(50, 25.0, "teclado: degraus e plano inclinado de hoje (botoes nao desenhados)", fontsize=8, ha="center")
    ax.set_title("Vista frontal (do musico)", fontsize=10)
    ax.set_aspect("equal")
    ax.axis("off")
    ax = axs[1]
    projected(ax, [(SHELL, CASE_C), (TRAY, TRAY_C)], np.array([0, -1.0, 0]), np.array([0, 0, 1.0]), np.array([-1.0, 0, 0]))
    # what shows inside the two frames
    f = C.USB_FRAME
    ax.add_patch(matplotlib.patches.FancyBboxPatch((-(L.K2_USB_Y + L.K2_USB_W / 2) + 1.25, C.USB_Z0 + 1.25), L.K2_USB_W - 2.5, 3.2 - 2.5, boxstyle="round,pad=1.25", fc="#9a9a9a", ec="#333333"))
    ax.add_patch(Circle((-L.K2_JACK_Y, C.JACK_AXIS_Z), 2.5, fc="#222222", ec="#000000"))
    ax.add_patch(Circle((-L.K2_JACK_Y, C.JACK_AXIS_Z), 1.75, fc="#777777", ec="none"))
    ax.add_patch(Circle((-L.K2_JACK_Y, C.JACK_AXIS_Z), 4.0, fc="none", ec="#1f77b4", lw=1.0, ls="--"))
    ax.add_patch(Rectangle((-(L.K2_USB_Y + 5), (C.USB_Z0 + C.USB_Z1) / 2 - 2.5), 10, 5, fc="none", ec="#1f77b4", lw=1.0, ls="--"))
    ly = L.K2_LED_Y
    ax.add_patch(Circle((-ly, C.LED_AXIS_Z), L.K2_LED_D / 2, fc="#e8c547", ec="#333333"))
    ax.text(-ly, 13.4, "LED D401: furo D3,4\n(y %.1f; z 10,5)" % L.K2_LED_Y, fontsize=7, ha="center", color="#8a6a00")
    ax.text(-L.K2_JACK_Y + 3, 17.0, "fone: moldura D5,4 (y %.1f; z 10,5)\ncolar D8 tracejado" % L.K2_JACK_Y, fontsize=7, ha="left")
    ax.text(-L.K2_USB_Y - 1, 17.0, "USB-C: moldura 9,34 x 3,65 (y %.1f)\ncapa 10 x 5 tracejada" % L.K2_USB_Y, fontsize=7, ha="right")
    ax.axhline(-1.9, color="#555555", lw=1.0)
    ax.text(12, -1.6, "mesa z -1,9", fontsize=7)
    ax.plot([-59.8, -59.8], [-0.4, 2.8], color="none")
    ax.set_xlim(-74, 22)
    ax.set_ylim(-3.5, 27)
    ax.set_title("Lateral esquerda, vista de fora (atras a esquerda, musico a direita; eixo = -y)", fontsize=10)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.savefig(os.path.join(REN, "k2e_vistas.png"), bbox_inches="tight")
    plt.close(fig)


def cut(ax, mesh, normal, origin, ix, iy, colour, lw=1.1):
    s = mesh.slice(normal=normal, origin=origin)
    if s.n_points == 0:
        return
    p = np.array(s.points)
    lines = s.lines.reshape(-1, 3)[:, 1:]
    ax.add_collection(LineCollection([[(p[a, ix], p[a, iy]), (p[b, ix], p[b, iy])] for a, b in lines], colors=colour, linewidths=lw))


def transition():
    fig = plt.figure(figsize=(17, 9), dpi=130)
    for i, y in enumerate((-16.5, -8.0, 16.02, 45.0)):
        ax = fig.add_subplot(2, 4, i + 1)
        cut(ax, SHELL, (0, 1, 0), (0, y, 0), 0, 2, "#222222")
        cut(ax, TRAY, (0, 1, 0), (0, y, 0), 0, 2, "#9a7b3a")
        ax.plot([-62, -18], [8.0, 8.0], color="#1f6b4a", lw=0.6, ls=":")
        ax.set_xlim(-62, -18)
        ax.set_ylim(-3, 34)
        ax.set_aspect("equal")
        ax.set_title("corte y = %.1f (olhando do musico)" % y, fontsize=9)
        if y == 16.02:
            ax.add_patch(Rectangle((C.REG[0] - 8, C.KNOB_Z), 16, C.KNOB_H, fc="#333333"))
        if y == 45.0:
            ax.add_patch(Rectangle((C.VOL[0] - 8, C.KNOB_Z), 16, C.KNOB_H, fc="#333333"))
        ax.text(-50, 31.0, "z interface 23,65", fontsize=7)
        ax.text(-34, 26.0, "45 graus" if y < 40 else "sem degrau", fontsize=7, color="#aa3333")
    ax = fig.add_subplot(2, 1, 2)
    view = np.array([0.35, -0.55, 0.75])
    view /= np.linalg.norm(view)
    ex = np.cross([0, 0, 1.0], view)
    ex /= np.linalg.norm(ex)
    ey = np.cross(view, ex)
    projected(ax, [(SHELL, CASE_C), (TRAY, TRAY_C)], ex, ey, view)
    ax.autoscale()
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("casca + bandeja: plano da interface, face de 45 graus e o teclado (vista isometrica)", fontsize=9)
    fig.savefig(os.path.join(REN, "k2e_transicao.png"), bbox_inches="tight")
    plt.close(fig)


def frames():
    fig, axs = plt.subplots(2, 3, figsize=(17, 9), dpi=130)
    u = ENV["conectores"]["usb_c"]
    # USB: XZ section through the connector, YZ section through the wall
    ax = axs[0, 0]
    cut(ax, SHELL, (0, 1, 0), (0, L.K2_USB_Y, 0), 0, 2, "#222222")
    cut(ax, TRAY, (0, 1, 0), (0, L.K2_USB_Y, 0), 0, 2, "#9a7b3a")
    rect(ax, C.USB_TAB_END, C.BOARD_BOT, -96, C.BOARD_BOT + C.BOARD_T, "#2e7d4f", text="placa", fs=7)
    rect(ax, u["corpo"]["x"][0], u["corpo"]["z"][0], u["corpo"]["x"][1], u["corpo"]["z"][1], "#bbbbbb", text="J201", fs=7)
    ax.set_title("USB-C: corte y %.1f (fora <- x)" % L.K2_USB_Y, fontsize=9)
    ax.set_xlim(-106, -96)
    ax.set_ylim(-2.5, 12)
    ax.text(-105.9, 10.8, "labio 1,2\nboca 0,1 atras da face\nplaca 0,2 atras do labio", fontsize=7)
    ax = axs[0, 1]
    cut(ax, SHELL, (1, 0, 0), (-102.4, 0, 0), 1, 2, "#222222")
    cut(ax, TRAY, (1, 0, 0), (-102.4, 0, 0), 1, 2, "#9a7b3a")
    ax.add_patch(matplotlib.patches.FancyBboxPatch((L.K2_USB_Y - L.K2_USB_W / 2 + 1.25, C.USB_Z0 + 1.25), L.K2_USB_W - 2.5, 3.2 - 2.5, boxstyle="round,pad=1.25", fc="#bbbbbb", ec="#333333"))
    ax.set_title("USB-C: corte x -102,4 (moldura na casca + lingueta)", fontsize=9)
    ax.set_xlim(L.K2_USB_Y + 10, L.K2_USB_Y - 10)
    ax.set_ylim(-2.5, 12)
    ax = axs[0, 2]
    cut(ax, SHELL, (1, 0, 0), (-101.4, 0, 0), 1, 2, "#222222")
    cut(ax, TRAY, (1, 0, 0), (-101.4, 0, 0), 1, 2, "#9a7b3a")
    rect(ax, u["aba_da_placa"]["y"][0], C.BOARD_BOT, u["aba_da_placa"]["y"][1], C.BOARD_BOT + C.BOARD_T, "#2e7d4f", text="aba da placa", fs=7)
    ax.set_title("USB-C: corte x -101,4 (alivio interno da aba)", fontsize=9)
    ax.set_xlim(L.K2_USB_Y + 10, L.K2_USB_Y - 10)
    ax.set_ylim(-2.5, 12)
    ax = axs[1, 0]
    cut(ax, SHELL, (0, 1, 0), (0, L.K2_JACK_Y, 0), 0, 2, "#222222")
    cut(ax, TRAY, (0, 1, 0), (0, L.K2_JACK_Y, 0), 0, 2, "#9a7b3a")
    j = ENV["conectores"]["p2"]["corpo"]
    rect(ax, -100.8, C.BOARD_BOT, -90, C.BOARD_BOT + C.BOARD_T, "#2e7d4f", text="placa", fs=7)
    rect(ax, j["x"][0], j["z"][0], -90, j["z"][1], "#555555", text="J301", fs=7)
    rect(ax, C.MOUTH_X, C.JACK_AXIS_Z - 2.5, j["x"][0], C.JACK_AXIS_Z + 2.5, "#888888")
    ax.set_title("fone: corte y %.1f (bico D5 x 2,0 dentro da parede de 2,0)" % L.K2_JACK_Y, fontsize=9)
    ax.set_xlim(-106, -90)
    ax.set_ylim(-2.5, 20)
    ax = axs[1, 1]
    cut(ax, SHELL, (1, 0, 0), (-102.0, 0, 0), 1, 2, "#222222")
    cut(ax, TRAY, (1, 0, 0), (-102.0, 0, 0), 1, 2, "#9a7b3a")
    ax.add_patch(Circle((L.K2_JACK_Y, C.JACK_AXIS_Z), 2.5, fc="#888888", ec="#333333"))
    ax.set_title("fone: corte x -102 (furo D5,4 aberto para baixo + lingueta)", fontsize=9)
    ax.set_xlim(L.K2_JACK_Y + 10, L.K2_JACK_Y - 10)
    ax.set_ylim(-2.5, 20)
    ax = axs[1, 2]
    cut(ax, SHELL, (0, 0, 1), (0, 0, 4.0), 0, 1, "#222222")
    cut(ax, TRAY, (0, 0, 1), (0, 0, 4.0), 0, 1, "#9a7b3a")
    ax.add_patch(Polygon(ENV["placa"]["contorno"], closed=True, fc="none", ec="#1f6b4a", lw=1.0, ls="--"))
    ax.set_title("planta em z 4,0 (parede esquerda; contorno da placa tracejado)", fontsize=9)
    ax.set_xlim(-106, -80)
    ax.set_ylim(30, 72)
    for a in axs.flat:
        a.set_aspect("equal")
    fig.tight_layout()
    fig.savefig(os.path.join(REN, "k2e_molduras.png"), bbox_inches="tight")
    plt.close(fig)


def side_led():
    fig, axs = plt.subplots(1, 3, figsize=(17, 6), dpi=130)
    y, z = L.K2_LED_Y, C.LED_AXIS_Z
    fx = C.MOUTH_X + L.K2_LED_LEN
    px = fx + L.K2_LED_BEND
    zt = C.BOARD_BOT + C.BOARD_T
    ax = axs[0]
    cut(ax, SHELL, (0, 1, 0), (0, y, 0), 0, 2, "#222222")
    cut(ax, TRAY, (0, 1, 0), (0, y, 0), 0, 2, "#9a7b3a")
    rect(ax, -100.8, C.BOARD_BOT, -90, zt, "#2e7d4f", text="placa", fs=7)
    yl = "#e8c547"
    r = L.K2_LED_D / 2
    ax.add_patch(Circle((C.MOUTH_X + r, z), r, fc=yl, ec="none"))
    rect(ax, C.MOUTH_X + r, z - r, fx - L.K2_LED_FLANGE_T, z + r, yl, ec=yl)
    rect(ax, fx - L.K2_LED_FLANGE_T, z - L.K2_LED_FLANGE_D / 2, fx, z + L.K2_LED_FLANGE_D / 2, yl)
    ax.plot([fx, px, px], [z, z, C.BOARD_BOT - 1.0], color="#777777", lw=2)
    ax.set_title("corte y %.1f (LED pelas cotas da folha, nao e modelo 3D)" % y, fontsize=9)
    ax.set_xlim(-106, -90)
    ax.set_ylim(-2.5, 20)
    ax = axs[1]
    cut(ax, SHELL, (1, 0, 0), (-102.0, 0, 0), 1, 2, "#222222")
    cut(ax, TRAY, (1, 0, 0), (-102.0, 0, 0), 1, 2, "#9a7b3a")
    ax.add_patch(Circle((y, z), r, fc=yl, ec="#333333"))
    ax.set_title("corte x -102 (furo D3,4 aberto para baixo + lingueta)", fontsize=9)
    ax.set_xlim(y + 10, y - 10)
    ax.set_ylim(-2.5, 20)
    ax = axs[2]
    cut(ax, SHELL, (0, 0, 1), (0, 0, z), 0, 1, "#222222")
    cut(ax, TRAY, (0, 0, 1), (0, 0, z), 0, 1, "#9a7b3a")
    rect(ax, C.MOUTH_X, y - r, fx, y + r, yl)
    for k, t in ((-1, "1 verde"), (0, "3 anodo +3V3"), (1, "2 vermelho")):
        ax.add_patch(Circle((px, y + k * L.K2_LED_PITCH), 0.45, fc="#555555"))
        ax.text(px + 1.0, y + k * L.K2_LED_PITCH, t, fontsize=7, va="center")
    ax.set_title("planta em z %.1f (furos do footprint em x %.1f)" % (z, px), fontsize=9)
    ax.set_xlim(-106, -88)
    ax.set_ylim(50, 68)
    for a in axs:
        a.set_aspect("equal")
    fig.tight_layout()
    fig.savefig(os.path.join(REN, "k2e_led.png"), bbox_inches="tight")
    plt.close(fig)


def main():
    T0 = V.inicio()
    side_led()
    plan()
    views()
    transition()
    frames()
    V.exige([os.path.join(REN, "k2e_%s.png" % n) for n in ("planta", "vistas", "transicao", "molduras", "led")], T0, "desenhos_k2")


if __name__ == "__main__":
    main()
