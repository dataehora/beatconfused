"""eTutti Slim (SPEC R28SL item 4, session A16 resumed): the mandatory schematic drawings of the OFFICIAL model (shell + tray), read from the model, nothing typed.

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/rodar_verificado.py -- "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/case/desenhos_a18.py
    -> case/renders/a18_desenho_{planta_cima,planta_baixo,frontal,traseira,corte_TP,corte_T,corte_fone,corte_usb,corte_bandeja,bandeja_flecha}.png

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
ES = json.load(open(os.path.join(OUT, "estudo_conectores_a16.json"), encoding="utf-8"))   # numbers of the A16 connector study (USB / jack)
COLK = dict(D.COLK, parafuso="#8e24aa", pe="#37474f", j202="#00838f", plugue="#6d4c41", fio_p="#d50000", fio_n="#111111")
BATT_KINDS = ("j202", "plugue", "fio_p", "fio_n")                      # C6: the battery link drawn on top, in its own colours


def scene():
    meshes = D.scene()
    for (sx, sy), ln in [(q, 8.0) for q in C.T_SCREWS] + [(C.TP, 14.0)]:      # M2 x 8 under the T, M2 x 14 under the T+P
        shank = pv.Cylinder(center=(sx, sy, C.SEAT_Z + ln / 2), direction=(0, 0, 1), radius=1.0, height=ln, resolution=24)   # C4: SIK head face on the printed seat
        head = pv.Cone(center=(sx, sy, C.SEAT_Z + 0.47), direction=(0, 0, 1), height=0.93, radius=1.9, resolution=24, capping=True)
        meshes += [(shank, "parafuso"), (head, "parafuso")]
    meshes.append((pv.read(os.path.join(OUT, "pes.stl")), "pe"))
    meshes.append((D.CP.ph_mesh(D.CP.PH_HEADER, "ph_b2b", 0.0), "j202"))
    for m, col, op, nm in D.CP.wires():
        meshes.append((m, "plugue" if nm == "plugue_bateria" or nm.startswith("termo") else ("fio_p" if col == "#c0392b" else "fio_n")))
    return meshes


def draw_section(ax, meshes, normal, origin, ix, iy):
    from matplotlib.collections import LineCollection
    for kind in ("base", "placa", "peca", "tampo", "led", "knob", "botao", "parafuso", "pe") + BATT_KINDS:
        segs = []
        for m, k in meshes:
            if k == kind:
                segs += [((a[ix], a[iy]), (b[ix], b[iy])) for a, b in D.segments(m, normal, origin)]
        if segs:
            ax.add_collection(LineCollection(segs, colors=COLK[kind], linewidths=1.7 if kind in ("tampo", "knob", "botao", "parafuso") else 0.9,
                                             label={"base": "bandeja", "tampo": "casca", "placa": "placa e pe\u00e7as", "peca": "r\u00e9guas, grades, switches", "botao": "bot\u00f5es", "knob": "knobs",
                                                    "led": "luz do LED", "parafuso": "parafusos M2", "pe": "p\u00e9s", "j202": "conector J202", "plugue": "plugue PHR-2 e emendas", "fio_p": "fio + da bateria", "fio_n": "fio \u2212 da bateria"}[kind]))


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
        q = POS["pecas"]["J202"]["patio"]
        ax.add_patch(Rectangle((q[0], q[1]), q[2] - q[0], q[3] - q[1], fc="#00838f55", ec="#00838f", lw=1.2, zorder=6))
        ax.annotate("J202 (conector da bateria) e plugue PHR-2", (q[0], q[3]), xytext=(q[0] - 22, C.BACK + 2.0), fontsize=7.5, color="#00838f", arrowprops=dict(arrowstyle="->", lw=0.6))
        import fios_a12 as F
        for name, net, path in F.PATHS:
            ax.plot([p[0] for p in path], [p[1] for p in path], color="#d50000" if net == "VBAT" else "#111111", lw=1.8, zorder=7)
        for name, path in F.SPLICES:
            ax.plot([p[0] for p in path], [p[1] for p in path], color="#6d4c41", lw=4.5, alpha=0.6, zorder=6)
    for c in C.crossbeams():
        ax.add_patch(Rectangle((c["x"] - c["largura_x"] / 2, c["y0"]), c["largura_x"], c["y1"] - c["y0"], fc="#c6282855", ec="#c62828", lw=0.5, ls="--" if bottom else "-", zorder=4))
    for (sx, sy) in C.T_SCREWS:
        ax.add_patch(Circle((sx, sy), C.TOWER_D / 2, fc="#8e24aa33", ec="#8e24aa", lw=1.2))
        ax.add_patch(Circle((sx, sy), 1.1, fc="#8e24aa", ec="#8e24aa"))
        ax.text(sx, sy + 3.6, "T (%.1f; %.1f)" % (sx, sy), ha="center", fontsize=7, color="#8e24aa")
    ax.add_patch(Circle(C.TP, C.TOWER_D / 2, fc="#c6280033", ec="#c62800", lw=1.2))
    ax.add_patch(Circle(C.TP, 1.1, fc="#c62800", ec="#c62800"))
    ax.text(C.TP[0], C.TP[1] + 3.6, "T+P H5 (%.1f; %.1f)" % C.TP, ha="center", fontsize=7, color="#c62800")
    if bottom:
        for (sx, sy) in C.FEET:
            ax.add_patch(Circle((sx, sy), C.TUNE_FOOT_D / 2, fc="#37474f55", ec="#37474f", lw=1.0))
            ax.add_patch(Circle((sx, sy), C.FOOT_RECESS[0] / 2, fc="none", ec="#37474f", lw=0.5, ls=":"))
        ax.text((C.LEFT + C.RIGHT) / 2, C.FRONT - 5, "17 p\u00e9s \u00d8%.0f \u00d7 %.1f (cada um num rebaixo \u00d8%.1f \u00d7 %.1f: sai 1,5 mm abaixo do fundo, z -0,4);\n28 travessas (vermelho tracejado, por dentro); furo \u00d8%.1f com escareado \u00d84,2 sob cada T; parede m\u00ednima entre rebaixos %.2f mm" % (C.TUNE_FOOT_D, C.TUNE_FOOT_H, C.FOOT_RECESS[0], C.FOOT_RECESS[1], C.SCREW_D, C.FOOT_WALL), ha="center", fontsize=8)
        ax.invert_xaxis()
    ax.set_xlim((C.RIGHT + 8, C.LEFT - 4) if bottom else (C.LEFT - 4, C.RIGHT + 8))
    ax.set_ylim(C.FRONT - 7, C.BACK + 5)
    ax.set_aspect("equal")
    ax.set_title("modelo C8 / R55SL \u2014 planta vista %s (esquem\u00e1tica, mm, lida do modelo)%s" % ("de BAIXO (espelhada em x)" if bottom else "de CIMA", "" if bottom else ": casca, bandeja, placa, travessas, torres T"), fontsize=11)
    ax.grid(alpha=0.15)
    f = os.path.join(REN, "a18_desenho_planta_%s.png" % ("baixo" if bottom else "cima"))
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
    lims = (C.LEFT - 3, C.RIGHT + 3, -3.5, 36)
    for m, k in meshes:
        if k in ("tampo", "pe"):
            D.silhouette(ax, m, 0, 2, COLK[k], 1.4, lims)
    _round_patch(ax, C.USB[0], C.USB[1], C.USB[2], C.USB[3], C.USB_R, fc="#ffffff", ec="#c62800", lw=1.4)
    ax.set_xlim(lims[0], lims[1])
    ax.set_ylim(lims[2], lims[3])
    ax.invert_xaxis()
    ax.set_aspect("equal")
    ax.set_title("modelo C8 / R55SL \u2014 vista de TR\u00c1S (esquem\u00e1tica): casca, p\u00e9s e a abertura da USB-C (x %.1f)" % C.USB[0], fontsize=10)
    ax = axs[1]
    _round_patch(ax, C.USB[0], C.USB[1], C.USB[2], C.USB[3], C.USB_R, fc="#fff3e0", ec="#c62800", lw=1.6)
    for (w, h, r, col, nm) in ((10.0, 5.0, 1.0, "#1b5e20", "capa 10 \u00d7 5 R1,0 (m\u00e1ximo do J)"),):
        _round_patch(ax, C.USB[0], C.USB[1], w, h, r, fc="none", ec=col, lw=1.2, ls="--")
        ax.plot([], [], color=col, ls="--", label=nm)
    ax.add_patch(plt.Rectangle((C.USB[0] - 4.47, C.BOARD_BOT - 3.25), 8.94, 3.25, fc="#2e7d3255", ec="#2e7d32"))
    ax.plot([], [], color="#2e7d32", label="boca do conector (8,94 \u00d7 3,25, sob a placa)")
    ax.axhspan(C.BOARD_BOT, C.BOARD_BOT + C.BOARD_T, xmin=0.0, xmax=1.0, color="#2e7d3222")
    ax.axhline(L_FLOOR, color="#555555", lw=1.0)
    ax.text(C.USB[0] - 7.4, L_FLOOR - 0.5, ("piso da bandeja z %.1f" % L_FLOOR).replace(".", ","), fontsize=7, color="#555555")
    ax.set_xlim(C.USB[0] - 8.5, C.USB[0] + 8.5)
    ax.set_ylim(0, 11)
    ax.invert_xaxis()
    ax.set_aspect("equal")
    ax.legend(loc="upper left", fontsize=6.5)
    ax.set_title("Abertura %.1f \u00d7 %.1f, R%.1f (zoom, de tr\u00e1s)" % (C.USB[2], C.USB[3], C.USB_R), fontsize=9)
    f = os.path.join(REN, "a18_desenho_traseira.png")
    fig.tight_layout()
    fig.savefig(f, dpi=105)
    plt.close(fig)
    return f


L_FLOOR = C.FLOOR_TOP


def _plug_usb(ax):
    from matplotlib.patches import Rectangle
    ym = C.USB_MOUTH_Y
    ax.add_patch(Rectangle((ym - 6.65, C.USB[1] - 1.28), 6.65, 2.56, fc="#e0b000", alpha=0.85, ec="#a07800"))        # metal shell inside the receptacle
    ax.add_patch(Rectangle((ym, C.USB[1] - 2.5), 14.0, 5.0, fc="#e0b00055", ec="#a07800", ls="--"))              # cover 10 x 5 (section: 5 high), from the mouth outwards
    ax.text(ym + 0.3, C.USB[1] + 3.7, "capa 10 \u00d7 5 at\u00e9 a boca (entra 2,3 mm); casca met\u00e1lica de 6,65 mm dentro do conector", fontsize=7.5)


def _plug_fone(ax):
    from matplotlib.patches import Rectangle
    xo, xm = C.LEFT, C.LEFT + C.P2_MOUTH
    zc = C.P2[1]
    ax.add_patch(Rectangle((xm - 14.0, zc - 4.0), 14.0, 8.0, fc="#e0b00055", ec="#a07800", ls="--"))          # collar D8 x 14 (the J's plug), ends at the jack's mouth
    ax.add_patch(Rectangle((xm, zc - 1.75), 14.0, 3.5, fc="#e0b000", alpha=0.85, ec="#a07800"))              # barrel D3.5 x 14 into the jack (typical value)
    ax.add_patch(Rectangle((xm, zc - 2.5), 14.2, 5.0, fc="#1565c022", ec="#1565c0", lw=0.8))                # A18: the PJ-320A body on the board top (z 8.0..13.0), axis z 10.5
    ax.text(xo - 14, zc + 4.6, "colar \u00d88 \u00d7 14 at\u00e9 a boca (2,4 dentro do furo, 11,6 fora); barril \u00d83,5 \u00d7 14 na tomada. Furo \u00d88,6 em z 6,2 a 14,8, FECHADO por baixo (parede sob o furo)", fontsize=7.5)


def corte_usb(meshes):
    import matplotlib.pyplot as plt
    f = section(meshes, "a18_desenho_corte_usb.png", (1, 0, 0), (C.USB[0], 0, 0), 1, 2, (C.BACK - 26, C.BACK + 16), (-3, 17),
                "Corte pela USB-C com o plugue: x = %.1f. Boca %.2f mm atr\u00e1s da face de dentro; abertura %.1f \u00d7 %.1f; placa termina em y %.2f; entalhe do aro %.1f a %.1f; casca desce na vertical" % (
                    C.USB[0], C.USB_MOUTH_BEHIND, C.USB[2], C.USB[3], 68.25, C.USB[0] - C.USB[2] / 2 - 0.4, C.USB[0] + C.USB[2] / 2 + 0.4), size=(15, 6.6), extra=_plug_usb)
    return f


def corte_fone(meshes):
    return section(meshes, "a18_desenho_corte_fone.png", (0, 1, 0), (0, 42.0, 0), 0, 2, (C.LEFT - 16, C.LEFT + 24), (-3, 17),
                   "Corte pelo fone com o plugue: y = 42,0. Furo \u00d8%.1f at\u00e9 a boca (%.1f mm), centro z %.1f, fechado por baixo; sem recorte do piso nem do aro; fone soldado por cima da placa; colar \u00d88 \u00d7 14" % (C.P2[2], C.P2_MOUTH, C.P2[1]), size=(15, 6.6), extra=_plug_fone)


def bandeja_figs(meshes):
    """(1) section across y through a ruler and a CROSSBEAM (plane x of row 2's crossbeam between keys 4 and 5); (2) deflection maps with the 32 keys at 3 N: on the table (17 feet) and in the lap (perimeter)"""
    import matplotlib.pyplot as plt
    from matplotlib.collections import LineCollection
    from matplotlib.patches import Rectangle
    import bandeja_a16 as B
    cb = [c for c in C.crossbeams() if c["fileira"] == 2][3]
    xs_ = cb["x"]
    fig, ax = plt.subplots(figsize=(19, 5.6))
    for m, k in meshes:
        if k in ("base", "peca", "tampo", "botao", "placa"):
            segs = [((a[1], a[2]), (b[1], b[2])) for a, b in D.segments(m, (1, 0, 0), (xs_, 0, 0))]
            ax.add_collection(LineCollection(segs, colors={"base": "#1565c0", "peca": "#ef6c00", "tampo": "#222222", "botao": "#8e24aa", "placa": "#2e7d32"}[k], linewidths=1.3 if k in ("base", "peca") else 0.8))
    ax.add_patch(Rectangle((cb["y0"], C.FLOOR_TOP), cb["y1"] - cb["y0"], cb["altura"], fc="#c6282833", ec="#c62828", lw=1.2))
    ax.annotate("travessa %.1f mm de altura, 0,1 mm sob a r\u00e9gua (laranja)" % cb["altura"], (cb["y0"] + 6, C.FLOOR_TOP + cb["altura"] / 2), xytext=(cb["y0"] - 12, 14), fontsize=8, arrowprops=dict(arrowstyle="->", lw=0.6))
    ax.set_xlim(C.FRONT - 3, C.BACK + 3)
    ax.set_ylim(-3, 26)
    ax.set_aspect("equal")
    ax.grid(alpha=0.15)
    ax.set_title("C8 \u2014 corte transversal da bandeja por uma r\u00e9gua e uma travessa (x = %.1f, fileira 2, entre as teclas 4 e 5): piso 1,6 (topo z 1,2), trilhos, travessa (vermelho), r\u00e9gua (laranja)" % xs_, fontsize=10)
    f1 = os.path.join(REN, "a18_desenho_corte_bandeja.png")
    fig.tight_layout()
    fig.savefig(f1, dpi=105)
    plt.close(fig)
    cfg = B.Cfg("modelo aplicado (PA12 1,6, 17 pes, 28 travessas)", cb=C.crossbeams())
    M = B.build(cfg)
    keys = [(x, y, r) for r, k, x, y in C.key_xy()]
    fig, axs = plt.subplots(2, 1, figsize=(19, 7.6))
    for ax, (modo, sup) in zip(axs, (("MESA: 17 p\u00e9s (150 N/mm)", [(B.node(M, p), B.K_FOOT) for p in C.FEET]), ("COLO: apoio no per\u00edmetro (s\u00f3 registro)", [(s_, B.K_EDGE) for s_ in B.perimeter_nodes(M)]))):
        sol = B.solver(M, sup)
        f, nodes = B.key_loads(M, keys)
        w, *_r = sol(f)
        W = -w.reshape(len(M["ys"]), M["nx"])
        im = ax.pcolormesh(M["xs"], M["ys"], W, shading="auto", cmap="viridis_r")
        fig.colorbar(im, ax=ax, label="flecha (mm)", fraction=0.025)
        if "MESA" in modo:
            for p in C.FEET:
                ax.plot(p[0], p[1], "wo", mec="k")
        ax.set_aspect("equal")
        ax.set_title("%s: as 32 teclas a 3 N, flecha m\u00e1x %.2f mm" % (modo, float(W.max())), fontsize=9)
    f2 = os.path.join(REN, "a18_desenho_bandeja_flecha.png")
    fig.tight_layout()
    fig.savefig(f2, dpi=100)
    plt.close(fig)
    return [f1, f2]


def left_view(meshes):
    """view from the LEFT (the jack side): the shell's silhouette, the D8.6 hole open at the bottom, the plug's collar D8"""
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle
    fig, axs = plt.subplots(1, 2, figsize=(19, 6.0), gridspec_kw={"width_ratios": [3.2, 1]})
    ax = axs[0]
    lims = (C.FRONT - 3, C.BACK + 3, -3, 36)
    for m, k in meshes:
        if k in ("tampo", "pe"):
            D.silhouette(ax, m, 1, 2, COLK[k], 1.4, lims)
    ax.add_patch(Circle((C.P2[0], C.P2[1]), C.P2[2] / 2, fc="#ffffff", ec="#c62800", lw=1.4))
    ax.set_xlim(lims[0], lims[1])
    ax.set_ylim(lims[2], lims[3])
    ax.set_aspect("equal")
    ax.set_title("modelo C8 / R55SL \u2014 vista da ESQUERDA (esquem\u00e1tica): casca, p\u00e9s e o furo do fone \u00d8%.1f em y %.1f, z %.1f" % (C.P2[2], C.P2[0], C.P2[1]), fontsize=10)
    ax = axs[1]
    ax.add_patch(Circle((C.P2[0], C.P2[1]), C.P2[2] / 2, fc="#fff3e0", ec="#c62800", lw=1.6))
    ax.add_patch(Circle((C.P2[0], C.P2[1]), 4.0, fc="none", ec="#1b5e20", lw=1.2, ls="--", label="colar \u00d88,0"))
    ax.axhline(C.Z_BOT, color="#555555", lw=1.0)
    ax.text(C.P2[0] - 6.5, 0.3, "borda de baixo da casca (z -0,4); furo do fone fechado por baixo", fontsize=7, color="#555555")
    ax.set_xlim(C.P2[0] - 8, C.P2[0] + 8)
    ax.set_ylim(-2, 11)
    ax.set_aspect("equal")
    ax.legend(loc="upper left", fontsize=7)
    ax.set_title("Furo \u00d88,6 (zoom)", fontsize=9)
    f = os.path.join(REN, "a18_desenho_esquerda.png")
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
        elif k in BATT_KINDS:
            D.silhouette(ax, m, 0, 2, COLK[k], 0.9, lims)
    jq = POS["pecas"]["J202"]["patio"]
    ax.annotate("J202, plugue e fios da bateria (por dentro)", ((jq[0] + jq[2]) / 2, 15.0), xytext=(-60, 33.5), fontsize=8, color="#00838f", arrowprops=dict(arrowstyle="->", lw=0.6))
    ax.set_xlim(lims[0], lims[1] + 46)
    ax.set_ylim(lims[2], lims[3])
    ax.set_aspect("equal")
    ax.set_title("modelo C8 / R55SL \u2014 vista frontal (contornos lidos do modelo): casca at\u00e9 z -0,4 com aresta R1,5, 17 p\u00e9s abaixo, 32 cabe\u00e7as de bot\u00e3o e os knobs", fontsize=11)
    f = os.path.join(REN, "a18_desenho_frontal.png")
    fig.tight_layout()
    fig.savefig(f, dpi=105)
    plt.close(fig)
    files.append(f)
    tp, t1 = C.TP, C.T_SCREWS[1]
    files.append(section(meshes, "a18_desenho_corte_TP.png", (1, 0, 0), (tp[0], 0, 0), 1, 2, (C.FRONT - 3, C.BACK + 3), (-3, 30),
                         "Corte pelo T+P: x = %.1f, ao longo de y. M2\u00d714 de baixo (p\u00e9 \u00d88\u00d72,0), pelo piso, pelo pilar H5 e pela placa, na torre da casca" % tp[0]))
    files.append(section(meshes, "a18_desenho_corte_T.png", (1, 0, 0), (t1[0], 0, 0), 1, 2, (C.FRONT - 3, C.BACK + 3), (-3, 30),
                         "Corte por um T: x = %.1f (o T da frente e o de tr\u00e1s est\u00e3o neste plano)" % t1[0]))
    jq = POS["pecas"]["J202"]
    files.append(section(meshes, "c8_desenho_corte_bateria_x.png", (1, 0, 0), (jq["x"] - 1.0, 0, 0), 1, 2, (C.FRONT - 3, C.BACK + 3), (-3, 30),
                         "C8 \u2014 corte pelo conector J202: x = %.1f, ao longo de y (fio da bateria, emendas, plugue PHR-2 e J202)" % (jq["x"] - 1.0)))
    files.append(section(meshes, "c8_desenho_corte_bateria_y.png", (0, 1, 0), (0, jq["y"], 0), 0, 2, (C.LEFT - 4, -35), (-3, 34),
                         "C8 \u2014 corte pelo conector J202: y = %.1f, ao longo de x (volume, J202 com o plugue e os fios, registros)" % jq["y"], size=(15, 8)))
    files.append(rear(meshes))
    files.append(left_view(meshes))
    files.append(corte_usb(meshes))
    files.append(corte_fone(meshes))
    files += bandeja_figs(meshes)
    V.forcar("desenhos_a16")
    for f in files:
        print("gravado", f)
    V.exige(files, T0, "desenhos_a16")


if __name__ == "__main__":
    main()
