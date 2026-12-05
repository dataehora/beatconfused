"""eTutti Slim (SPEC R26SL item 5, session A15): the mandatory schematic drawings of the OFFICIAL model (shell + tray), read from the model, nothing typed.

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/rodar_verificado.py -- "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/case/desenhos_a15.py
    -> case/renders/a15_desenho_{planta_cima,planta_baixo,frontal,traseira,corte_TP,corte_T,corte_fone,corte_usb,corte_bandeja,bandeja_flecha}.png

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
ES = json.load(open(os.path.join(OUT, "estudo_conectores_a15.json"), encoding="utf-8"))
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


def section(meshes, fname, normal, origin, ix, iy, xlim, ylim, title, notes=(), size=(19, 6.2), extra=None):
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=size)
    draw_section(ax, meshes, normal, origin, ix, iy)
    if extra:
        extra(ax)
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
    ax.set_title("A15 / R26SL \u2014 planta vista %s (esquem\u00e1tica, mm, lida do modelo)%s" % ("de BAIXO (espelhada em x)" if bottom else "de CIMA", "" if bottom else ": casca, bandeja, placa, pilares, torres T"), fontsize=11)
    ax.grid(alpha=0.15)
    f = os.path.join(REN, "a15_desenho_planta_%s.png" % ("baixo" if bottom else "cima"))
    fig.tight_layout()
    fig.savefig(f, dpi=105)
    plt.close(fig)
    return f


def _round_patch(ax, cx, cz, w, h, r, **kw):
    from matplotlib.patches import FancyBboxPatch
    r = min(r, w / 2 - 1e-3, h / 2 - 1e-3)
    ax.add_patch(FancyBboxPatch((cx - w / 2 + r, cz - h / 2 + r), w - 2 * r, h - 2 * r, boxstyle="round,pad=%.3f" % r, **kw))


def rear(meshes):
    """view from the BACK (x to the left as the player sees it from behind): the shell's silhouette, the USB-C opening, the plug's over-mould limits, the board edge"""
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(1, 2, figsize=(19, 6.2), gridspec_kw={"width_ratios": [3.2, 1]})
    ax = axs[0]
    lims = (C.LEFT - 3, C.RIGHT + 3, -3, 36)
    for m, k in meshes:
        if k in ("tampo", "pe"):
            D.silhouette(ax, m, 0, 2, COLK[k], 1.4, lims)
    _round_patch(ax, C.USB[0], C.USB[1], C.USB[2], C.USB[3], C.USB_R, fc="#ffffff", ec="#c62800", lw=1.4)
    ax.set_xlim(lims[0], lims[1])
    ax.set_ylim(lims[2], lims[3])
    ax.invert_xaxis()
    ax.set_aspect("equal")
    ax.set_title("A15 / R26SL \u2014 vista de TR\u00c1S (esquem\u00e1tica): casca, p\u00e9s e a abertura da USB-C (x %.1f)" % C.USB[0], fontsize=10)
    ax = axs[1]
    _round_patch(ax, C.USB[0], C.USB[1], C.USB[2], C.USB[3], C.USB_R, fc="#fff3e0", ec="#c62800", lw=1.6)
    for (w, h, r, col, nm) in ((12.35, 6.5, 0.0, "#1b5e20", "capa 12,35 \u00d7 6,5 cantos vivos (pior caso da especifica\u00e7\u00e3o)"), (12.35, 6.5, 3.25, "#0d47a1", "capa oblonga 12,35 \u00d7 6,5")):
        _round_patch(ax, C.USB[0], C.USB[1], w, h, r, fc="none", ec=col, lw=1.2, ls="--")
        ax.plot([], [], color=col, ls="--", label=nm)
    ax.add_patch(plt.Rectangle((C.USB[0] - 4.47, 3.55), 8.94, 3.25, fc="#2e7d3255", ec="#2e7d32"))
    ax.plot([], [], color="#2e7d32", label="boca do conector (8,94 \u00d7 3,25, sob a placa)")
    ax.axhspan(6.8, 8.0, xmin=0.0, xmax=1.0, color="#2e7d3222")
    ax.axhline(L_FLOOR, color="#555555", lw=1.0)
    ax.text(C.USB[0] - 7.4, L_FLOOR - 0.5, "piso da bandeja z 1,6", fontsize=7, color="#555555")
    ax.set_xlim(C.USB[0] - 8.5, C.USB[0] + 8.5)
    ax.set_ylim(0, 11)
    ax.invert_xaxis()
    ax.set_aspect("equal")
    ax.legend(loc="upper left", fontsize=6.5)
    ax.set_title("Abertura %.1f \u00d7 %.1f, R%.1f (zoom, de tr\u00e1s)" % (C.USB[2], C.USB[3], C.USB_R), fontsize=9)
    f = os.path.join(REN, "a15_desenho_traseira.png")
    fig.tight_layout()
    fig.savefig(f, dpi=105)
    plt.close(fig)
    return f


L_FLOOR = C.L.FLOOR_T


def _plug_usb(ax):
    from matplotlib.patches import Rectangle
    ym = ES["parede_de_tras"]["boca_y"]
    ax.add_patch(Rectangle((ym - 6.65, C.USB[1] - 1.28), 6.65, 2.56, fc="#e0b000", alpha=0.85, ec="#a07800"))        # metal shell inside the receptacle
    ax.add_patch(Rectangle((ym, C.USB[1] - 3.25), 14.0, 6.5, fc="#e0b00055", ec="#a07800", ls="--"))              # over-mould 12.35 x 6.5 (section: 6.5 high), from the mouth outwards
    ax.text(ym + 0.3, C.USB[1] + 3.7, "capa do plugue (6,5 de altura) at\u00e9 a boca; casca met\u00e1lica de 6,65 mm dentro do conector", fontsize=7.5)


def _plug_fone(ax):
    from matplotlib.patches import Rectangle
    xo = C.LEFT
    ax.add_patch(Rectangle((xo - 12, C.P2[1] - 3.5), 12, 7.0, fc="#e0b00055", ec="#a07800", ls="--"))         # collar D7 (typical, hypothesis) stops on the outer face
    ax.add_patch(Rectangle((xo, C.P2[1] - 1.75), 14.0, 3.5, fc="#e0b000", alpha=0.85, ec="#a07800"))           # barrel D3.5 x 14
    ax.text(xo - 12, C.P2[1] + 4.0, "colar Ø7 (hipótese) para na face de fora; barril Ø3,5 × 14", fontsize=7.5)


def corte_usb(meshes):
    import matplotlib.pyplot as plt
    f = section(meshes, "a15_desenho_corte_usb.png", (1, 0, 0), (C.USB[0], 0, 0), 1, 2, (C.BACK - 26, C.BACK + 16), (-2, 17),
                "Corte pela USB-C com o plugue: x = %.1f. Boca %.2f mm atr\u00e1s da face de dentro; abertura %.1f \u00d7 %.1f; placa termina em y %.2f; entalhe do aro %.1f a %.1f; casca desce na vertical" % (
                    C.USB[0], ES["parede_de_tras"]["boca_atras_da_face_de_dentro_mm"], C.USB[2], C.USB[3], ES["parede_de_tras"]["borda_da_placa_y_na_boca"], C.USB[0] - C.USB[2] / 2 - 0.4, C.USB[0] + C.USB[2] / 2 + 0.4), size=(15, 6.6), extra=_plug_usb)
    return f


def corte_fone(meshes):
    return section(meshes, "a15_desenho_corte_fone.png", (0, 1, 0), (0, 42.0, 0), 0, 2, (C.LEFT - 16, C.LEFT + 24), (-2, 17),
                   "Corte pelo fone com o plugue: y = 42,0. Furo \u00d8%.1f; boca %.2f mm atr\u00e1s da face de fora (%.2f da de dentro); barril \u00d83,5 \u00d7 14: com colar maior que o furo para na face de fora e entram %.1f mm" % (
                       C.P2[2], ES["parede_esquerda"]["boca_atras_da_face_de_fora_mm"], ES["parede_esquerda"]["boca_atras_da_face_de_dentro_mm"], 14.0 - ES["parede_esquerda"]["boca_atras_da_face_de_fora_mm"]), size=(15, 6.6), extra=_plug_fone)


def bandeja_figs(meshes):
    """(1) section across y through the tray (x = 0): rails, rim, floor; the options drawn dashed; (2) maps of the deflection with all 32 keys pressed, for the real tray and for two options"""
    import matplotlib.pyplot as plt
    from matplotlib.collections import LineCollection
    from matplotlib.patches import Rectangle
    import bandeja_a15 as B
    fig, ax = plt.subplots(figsize=(19, 6.0))
    for m, k in meshes:
        if k == "base":
            segs = [((a[1], a[2]), (b[1], b[2])) for a, b in D.segments(m, (1, 0, 0), (0.0, 0, 0))]
            from matplotlib.collections import LineCollection
            ax.add_collection(LineCollection(segs, colors="#1565c0", linewidths=1.2))
        if k == "peca":
            segs = [((a[1], a[2]), (b[1], b[2])) for a, b in D.segments(m, (1, 0, 0), (0.0, 0, 0))]
            ax.add_collection(LineCollection(segs, colors="#888888", linewidths=0.8))
    y0, y1 = B.Y0, B.Y1
    for (a, b, h, col, lab) in ((y0, y0 + B.RIM_T, 10.0, "#c62800", "op\u00e7\u00e3o: aro alto 10 mm"), (y1 - B.RIM_T, y1, 10.0, "#c62800", "")):
        ax.add_patch(Rectangle((a, C.L.FLOOR_T), b - a, h, fc="#c6280022", ec="#c62800", ls="--", lw=1.0, label=lab or None))
    ax.add_patch(Rectangle((y0, 0), y1 - y0, 0.8, fc="none", ec="#c62800", ls=":", lw=1.0))
    ax.text(y0 + 2, 11.5, "aro alto (10 mm, 1,2 de espessura) na frente e atr\u00e1s; piso 2,4 / 4,0 PA12 ou FR-4/Al 1,6 s\u00e3o as op\u00e7\u00f5es", fontsize=8, color="#c62800")
    ax.set_xlim(C.FRONT - 3, C.BACK + 3)
    ax.set_ylim(-2, 26)
    ax.set_aspect("equal")
    ax.grid(alpha=0.15)
    ax.set_title("A15 \u2014 corte da bandeja (x = 0, ao longo de y): piso 1,6, trilhos sob as r\u00e9guas (azul); op\u00e7\u00f5es de nervura/aro tracejadas (N\u00c3O aplicadas: n\u00e3o fecham a meta, ver FIT_CHECK)", fontsize=10)
    f1 = os.path.join(REN, "a15_desenho_corte_bandeja.png")
    fig.tight_layout()
    fig.savefig(f1, dpi=105)
    plt.close(fig)
    R10 = {"frente": 10.0, "tras": 10.0, "tras_placa": 6.0, "esq": 6.0, "dir": 10.0}
    cfgs = [B.Cfg("tray as drawn (PA12 1,6, rim 4)", 1.6, "composta", True, False, {"frente": 4.0, "tras": 4.0, "esq": 4.0, "dir": 4.0}), B.Cfg("PA12 4,0 + aro alto", 4.0, "composta", True, False, R10),
            B.Cfg("Al 1,6 + aro alto", 1.6, "composta", True, False, R10, fE=70000.0, fnu=0.33)]
    fig, axs = plt.subplots(3, 1, figsize=(19, 10.5))
    keys = [(x, y, r) for r, k, x, y in C.key_xy()]
    for ax, c in zip(axs, cfgs):
        M = B.build(c)
        sol = B.solver(M, "colo")
        f, nodes = B.key_loads(M, keys)
        w, _R = sol(f)
        W = -w.reshape(len(M["ys"]), M["nx"])
        im = ax.pcolormesh(M["xs"], M["ys"], W, shading="auto", cmap="viridis_r")
        fig.colorbar(im, ax=ax, label="flecha (mm)", fraction=0.025)
        for (sx, sy) in B.SCREWS:
            ax.plot(sx, sy, "wo", mec="k")
        ax.set_aspect("equal")
        ax.set_title("%s: as 32 teclas a 3 N, apoios nos 6 parafusos (no colo), flecha m\u00e1x %.2f mm" % (c.nome, float(W.max())), fontsize=9)
    f2 = os.path.join(REN, "a15_desenho_bandeja_flecha.png")
    fig.tight_layout()
    fig.savefig(f2, dpi=100)
    plt.close(fig)
    return [f1, f2]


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
    ax.set_title("A15 / R26SL \u2014 vista frontal (contornos lidos do modelo): casca at\u00e9 z 0 com aresta R1,5, 6 p\u00e9s abaixo, 32 cabe\u00e7as de bot\u00e3o e os knobs", fontsize=11)
    f = os.path.join(REN, "a15_desenho_frontal.png")
    fig.tight_layout()
    fig.savefig(f, dpi=105)
    plt.close(fig)
    files.append(f)
    tp, t1 = C.TP, C.T_SCREWS[1]
    files.append(section(meshes, "a15_desenho_corte_TP.png", (1, 0, 0), (tp[0], 0, 0), 1, 2, (C.FRONT - 3, C.BACK + 3), (-3, 30),
                         "Corte pelo T+P: x = %.1f, ao longo de y. M2\u00d714 de baixo (p\u00e9 \u00d88\u00d71,5), pelo piso, pelo pilar H5 e pela placa, na torre da casca" % tp[0]))
    files.append(section(meshes, "a15_desenho_corte_T.png", (1, 0, 0), (t1[0], 0, 0), 1, 2, (C.FRONT - 3, C.BACK + 3), (-3, 30),
                         "Corte por um T: x = %.1f (o T da frente e o de tr\u00e1s est\u00e3o neste plano)" % t1[0]))
    files.append(rear(meshes))
    files.append(corte_usb(meshes))
    files.append(corte_fone(meshes))
    files += bandeja_figs(meshes)
    V.forcar("desenhos_a15")
    for f in files:
        print("gravado", f)
    V.exige(files, T0, "desenhos_a15")


if __name__ == "__main__":
    main()
