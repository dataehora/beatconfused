"""eTutti Slim C9 step 6 (R55SL item 6): dimensioned drawings of the K2 instrument, from the one scene (cena_k2.py: fit-check positions). Matplotlib + PyVista (slices).

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/case/desenhos_c9.py
-> case/renders/c9_desenho_{planta,frontal,lateral_esquerda,corte_knobs,corte_modulo,corte_bateria_j202,corte_usbc,corte_fone}.png

Every number printed is measured on the meshes or read from the layout in this run; "tampo por baixo" distances are ray casts on the shell's mesh.
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import LineCollection
from matplotlib.patches import Circle, Polygon, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import case as C  # noqa: E402
import cena_k2 as S  # noqa: E402
import desenhos_k2 as D  # noqa: E402
import layout_slim as L  # noqa: E402
import verificacao as V  # noqa: E402

REN = os.path.join(HERE, "renders")
ITEMS = S.build()
BY = {i["nome"]: i for i in ITEMS}
RED = "#b03020"


def meshes(pred):
    return [(m, c) for i in ITEMS if pred(i) for m, c in i["partes"]]


def bnd(name):
    b = np.array([m.bounds for m, _ in BY[name]["partes"]])
    return np.array([b[:, 0].min(), b[:, 1].max(), b[:, 2].min(), b[:, 3].max(), b[:, 4].min(), b[:, 5].max()])


def first(prefix):
    return next(n for n in BY if n.startswith(prefix))


Z_TABLE = min(bnd(n)[4] for n in BY if n.startswith("Pe "))
SHELL = BY["Casca"]["partes"][0][0]
TRAY = BY["Bandeja"]["partes"][0][0]


def ceiling(x, y, z0):
    """z of the first face of the shell above (x, y, z0)"""
    p, _ = SHELL.ray_trace((x, y, z0), (x, y, z0 + 60))
    if not len(p):
        V.falha("sem tampo acima de (%.1f, %.1f)" % (x, y))
    return float(min(q[2] for q in p))


def floor_under(x, y, z0):
    p, _ = TRAY.ray_trace((x, y, z0), (x, y, z0 - 30))
    if not len(p):
        V.falha("sem piso abaixo de (%.1f, %.1f)" % (x, y))
    return float(max(q[2] for q in p))


def br(v):
    return ("%.2f" % v).rstrip("0").rstrip(".").replace(".", ",") if abs(v - round(v, 1)) > 0.004 else ("%.1f" % v).replace(".", ",")


def dim_h(ax, x0, x1, y, text=None, ext=(None, None), above=True, fs=8):
    """horizontal dimension between x0 and x1 at height y; ext = the feature's y at each end"""
    for x, e in ((x0, ext[0]), (x1, ext[1])):
        if e is not None:
            ax.plot([x, x], [e, y], color=RED, lw=0.5, zorder=20)
    ax.annotate("", (x0, y), (x1, y), arrowprops=dict(arrowstyle="<->", color=RED, lw=0.9, shrinkA=0, shrinkB=0), zorder=21)
    ax.annotate(text or br(abs(x1 - x0)), ((x0 + x1) / 2, y), xytext=(0, 2 if above else -2), textcoords="offset points", ha="center", va="bottom" if above else "top",
                fontsize=fs, color=RED, zorder=22, bbox=dict(boxstyle="square,pad=0.05", fc="white", ec="none", alpha=0.85))


def dim_v(ax, y0, y1, x, text=None, ext=(None, None), left=True, fs=8):
    for y, e in ((y0, ext[0]), (y1, ext[1])):
        if e is not None:
            ax.plot([e, x], [y, y], color=RED, lw=0.5, zorder=20)
    ax.annotate("", (x, y0), (x, y1), arrowprops=dict(arrowstyle="<->", color=RED, lw=0.9, shrinkA=0, shrinkB=0), zorder=21)
    ax.annotate(text or br(abs(y1 - y0)), (x, (y0 + y1) / 2), xytext=(-3 if left else 3, 0), textcoords="offset points", ha="right" if left else "left", va="center",
                fontsize=fs, color=RED, zorder=22, bbox=dict(boxstyle="square,pad=0.05", fc="white", ec="none", alpha=0.85))


def note(ax, xy, at, text, fs=8, ha="left"):
    ax.annotate(text, xy, at, fontsize=fs, ha=ha, va="center", zorder=25, arrowprops=dict(arrowstyle="-", lw=0.6, color="#333333"),
                bbox=dict(boxstyle="square,pad=0.15", fc="white", ec="#999999", lw=0.5))


FILL = {"casca": "#d8cfba", "bandeja": "#b7a67f", "placa": "#2e7d4f", "bateria": "#c7a46a", "plugue": "#c8b0a0", "modulo": "#4a6a99", "knob": "#555555", "pe": "#444444", "botao": "#e4ddc8"}


def section(ax, axis, value, skip=()):
    """cut every item by the plane axis = value and draw it (filled where the cut is a closed loop); horizontal = y for x cuts, x for y cuts, vertical = z"""
    normal, origin = [0, 0, 0], [0, 0, 0]
    normal[axis], origin[axis] = 1, value
    h = 1 if axis == 0 else 0
    for it in ITEMS:
        if it["grupo"] in skip:
            continue
        col = FILL.get(it["grupo"], "#8a8f99")
        if it["grupo"].startswith("cabo"):
            col = "#e8a020"
        for m, _ in it["partes"]:
            b = m.bounds
            if not (b[2 * axis] <= value <= b[2 * axis + 1]):
                continue
            s = m.slice(normal=normal, origin=origin)
            if not s.n_cells:
                continue
            s = s.strip(join=True, max_length=100000)
            lines, i = s.lines, 0
            pts = np.array(s.points)
            while i < len(lines):
                n = lines[i]
                p = pts[lines[i + 1:i + 1 + n]][:, [h, 2]]
                i += n + 1
                if len(p) > 3 and np.linalg.norm(p[0] - p[-1]) < 1e-3:
                    ax.add_patch(Polygon(p, closed=True, fc=matplotlib.colors.to_rgba(col, 0.6), ec="#1a1a1a", lw=0.7, zorder=3))
                else:
                    ax.add_collection(LineCollection([p], colors="#1a1a1a", linewidths=0.8, zorder=4))


def frame(ax, x0, x1, z0, z1, title, table=True):
    ax.set_xlim(x0, x1)
    ax.set_ylim(z0, z1)
    ax.set_aspect("equal")
    ax.set_title(title, fontsize=11)
    ax.tick_params(labelsize=7)
    if table:
        ax.axhline(Z_TABLE, color="#555555", lw=1.0)
        ax.text(x1 - 0.3, Z_TABLE - 0.2, "mesa z %s" % br(Z_TABLE), fontsize=7, ha="right", va="top")


def save(fig, name):
    fig.savefig(os.path.join(REN, "c9_desenho_%s.png" % name), bbox_inches="tight")
    plt.close(fig)
    print(name)


# ------------------------------------------------------------------ planta
def planta():
    fig, ax = plt.subplots(figsize=(20, 9.6), dpi=130)
    D.projected(ax, [(SHELL, "#f3efe6")], np.array([1.0, 0, 0]), np.array([0, 1.0, 0]), np.array([0, 0, 1.0]))
    env = D.ENV
    ax.add_patch(Polygon(env["placa"]["contorno"], closed=True, fc="none", ec="#1f6b4a", lw=1.2, ls="--", zorder=5))
    for nm, lab, col in (("Bateria LP803040", "bateria LP803040\n31,0 x 42,5 x 8,5", "#8a6a20"), (first("Modulo "), "módulo MicroMod\n22 x 22 (sob a placa)", "#2a4a80"),
                         (first("J202 "), "J202", "#333333"), (first("J201 "), "", "#333333"), (first("J301 "), "", "#333333"), (first("D401 "), "", "#8a6a00")):
        b = bnd(nm)
        ax.add_patch(Rectangle((b[0], b[2]), b[1] - b[0], b[3] - b[2], fc="none", ec=col, lw=1.1, ls="--", zorder=6))
        if lab:
            ax.text((b[0] + b[1]) / 2, (b[2] + b[3]) / 2 - (2.5 if "módulo" in lab else 0) + (11.0 if "bateria" in lab else 0), lab, ha="center", va="center", fontsize=7.5, color=col, zorder=7)
    D.keys(ax)
    for (cx, cy), lab in ((L.K2_VOL, "volume"), (L.K2_REG, "registros")):
        ax.add_patch(Circle((cx, cy), 8.0, fc=(0.15, 0.15, 0.15, 0.8), ec="#111111", zorder=8))
        ax.text(cx, cy, lab, color="white", ha="center", va="center", fontsize=7, zorder=9)
        ax.plot([cx - 10.5, cx + 10.5], [cy, cy], color=RED, lw=0.4, ls="-.", zorder=10)
        ax.plot([cx, cx], [cy - 10.5, cy + 10.5], color=RED, lw=0.4, ls="-.", zorder=10)
    b = SHELL.bounds
    x0, x1, y0, y1 = b[0], b[1], b[2], b[3]
    dim_h(ax, x0, x1, y0 - 9, ext=(y0, y0))
    dim_v(ax, y0, y1, x1 + 9, ext=(x1, x1), left=False)
    dim_h(ax, x0, L.K2_X, y1 + 4, ext=(y1, L.K2_VOL[1]))
    dim_h(ax, x0, C.X0, y1 + 10, text="interface plana %s" % br(C.X0 - x0), ext=(y1, y1))
    dim_v(ax, y0, L.K2_REG[1], x0 - 21, ext=(x0, L.K2_X))
    dim_v(ax, y0, L.K2_VOL[1], x0 - 28, ext=(x0, L.K2_X))
    for k, (yy, lab) in enumerate(((L.K2_JACK_Y, "fone"), (L.K2_USB_Y, "USB-C"), (L.K2_LED_Y, "LED"))):
        ax.plot([x0 - 6, x0 + 1], [yy, yy], color="#333333", lw=0.6)
        ax.text(x0 - 6.5, yy, "%s  y %s" % (lab, br(yy - y0)), fontsize=7.5, ha="right", va="center")
    bt = bnd("Bateria LP803040")
    dim_h(ax, bt[0], bt[1], bt[2] + 4.5)
    dim_v(ax, bt[2], bt[3], bt[1] - 3.0)
    k0, k1 = (L.ROW_X0[0] + L.P * (L.NKEYS - 2), L.ROW_Y[0]), (L.ROW_X0[0] + L.P * (L.NKEYS - 1), L.ROW_Y[0])
    dim_h(ax, k0[0], k1[0], y0 + 3.5, ext=(k0[1], k1[1]))
    xr = max(L.ROW_X0) + L.P * (L.NKEYS - 1) + 11
    dim_v(ax, L.ROW_Y[2], L.ROW_Y[3], xr, left=False, ext=(xr - 11, xr - 11))
    ax.text(x0, y0 - 16, "vista de cima; y medido da face da frente (lado do músico, embaixo); pontilhado = por dentro; cotas em mm", fontsize=8)
    ax.set_xlim(x0 - 36, x1 + 18)
    ax.set_ylim(y0 - 19, y1 + 17)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("eTutti Slim C9 / K2: planta cotada", fontsize=12)
    save(fig, "planta")


# ------------------------------------------------------------------ frontal
def frontal():
    fig, ax = plt.subplots(figsize=(20, 5.0), dpi=130)
    ms = meshes(lambda i: i["grupo"] in ("casca", "bandeja", "botao", "knob", "pe"))
    D.projected(ax, ms, np.array([1.0, 0, 0]), np.array([0, 0, 1.0]), np.array([0, -1.0, 0]))
    b = SHELL.bounds
    x0, x1 = b[0], b[1]
    zk = max(bnd(n)[5] for n in ("Knob volume", "Knob registros"))
    zb = max(bnd(n)[5] for n in BY if n.startswith("Cabeca"))
    zi = C.PLANE_Z1
    dim_h(ax, x0, x1, Z_TABLE - 4, ext=(0, 0), above=False)
    dim_v(ax, Z_TABLE, zi, x0 - 5, text="%s (interface)" % br(zi - Z_TABLE), ext=(x0, x0 + 3))
    dim_v(ax, Z_TABLE, zk, x0 - 24, text="%s (topo do knob)" % br(zk - Z_TABLE), ext=(x0, L.K2_X - 8))
    dim_v(ax, Z_TABLE, zb, x1 + 5, text="%s (topo do botão)" % br(zb - Z_TABLE), ext=(x1, x1 - 8), left=False)
    dim_h(ax, x0, C.X0, zk + 3.5, text="interface %s" % br(C.X0 - x0), ext=(zi, zi))
    ax.axhline(Z_TABLE, color="#555555", lw=1.0)
    ax.text(x1 + 2, Z_TABLE - 1.0, "mesa (z %s)" % br(Z_TABLE), fontsize=7.5, va="top")
    ax.set_xlim(x0 - 46, x1 + 36)
    ax.set_ylim(Z_TABLE - 9, zk + 9)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("eTutti Slim C9 / K2: vista frontal (do músico), com botões e knobs; cotas em mm", fontsize=12)
    save(fig, "frontal")


# ------------------------------------------------------------------ lateral esquerda
def lateral():
    fig, ax = plt.subplots(figsize=(18, 8.0), dpi=130)
    ms = meshes(lambda i: i["grupo"] in ("casca", "bandeja", "knob", "pe") or i["nome"].startswith(("J201 ", "J301 ", "D401 ")))
    D.projected(ax, ms, np.array([0, -1.0, 0]), np.array([0, 0, 1.0]), np.array([-1.0, 0, 0]))
    yf, yb = SHELL.bounds[2], SHELL.bounds[3]
    usb_z = (C.USB_Z0 + C.USB_Z1) / 2
    # plugs of catalogue size (dashed): USB-C overmould 10 x 5, jack collar D8
    ax.add_patch(Rectangle((-(L.K2_USB_Y + 5), usb_z - 2.5), 10, 5, fc="none", ec="#1f77b4", lw=1.0, ls="--", zorder=15))
    ax.add_patch(Circle((-L.K2_JACK_Y, C.JACK_AXIS_Z), 4.0, fc="none", ec="#1f77b4", lw=1.0, ls="--", zorder=15))
    for y in (L.K2_LED_Y, L.K2_USB_Y, L.K2_JACK_Y):
        ax.plot([-y, -y], [Z_TABLE, 16], color="#555555", lw=0.5, ls="-.", zorder=14)
    # positions from the front face (right side of this view)
    for k, y in enumerate((L.K2_JACK_Y, L.K2_USB_Y, L.K2_LED_Y)):
        dim_h(ax, -y, -yf, Z_TABLE - 2.2 - 2.6 * k, ext=(Z_TABLE, Z_TABLE), above=True)
    dim_h(ax, -yb, -yf, Z_TABLE - 10.6, ext=(0, 0), above=False)
    dim_v(ax, Z_TABLE, C.PLANE_Z1, -yf + 4, ext=(-yf, -yf), left=False)
    dim_v(ax, Z_TABLE, C.LED_AXIS_Z, -yb - 4, text="eixo LED / fone %s" % br(C.LED_AXIS_Z - Z_TABLE), ext=(-yb, -L.K2_LED_Y))
    dim_v(ax, Z_TABLE, usb_z, -yb - 1.5, text=br(usb_z - Z_TABLE), ext=(-yb, -L.K2_USB_Y))
    dim_v(ax, Z_TABLE, usb_z - 2.5, -L.K2_USB_Y - 3.0, text="capa %s" % br(usb_z - 2.5 - Z_TABLE), left=False)
    dim_v(ax, Z_TABLE, C.JACK_AXIS_Z - 4.0, -L.K2_JACK_Y + 2.0, text="colar %s" % br(C.JACK_AXIS_Z - 4.0 - Z_TABLE), left=False)
    jg = C.L.K2_FRAME_GAP
    note(ax, (-L.K2_LED_Y, C.LED_AXIS_Z + 1.7), (-L.K2_LED_Y - 4, 29.5), "LED D401\nfuro D%s (LED D%s, folga %s)" % (br(C.LED_HOLE_D), br(L.K2_LED_D), br(L.K2_LED_GAP)), ha="center")
    note(ax, (-L.K2_USB_Y, C.BOARD_BOT + jg), (-L.K2_USB_Y + 3, 34.5), "moldura USB-C\n%s x %s, R%s (folga %s)" % (br(C.USB_FRAME["y1"] - C.USB_FRAME["y0"]), br(C.USB_FRAME["z1"] - C.USB_FRAME["z0"]), br(C.USB_FRAME["r"]), br(jg)), ha="center")
    note(ax, (-L.K2_JACK_Y, C.JACK_AXIS_Z + 2.7), (-L.K2_JACK_Y + 9, 29.5), "moldura do fone\nD%s (bico D%s, folga %s)" % (br(C.JACK_D), br(L.K2_JACK_NOSE_D), br(jg)), ha="center")
    ax.axhline(Z_TABLE, color="#555555", lw=1.0)
    ax.text(12, Z_TABLE - 0.3, "mesa", fontsize=7.5, va="top")
    ax.set_xlim(-yb - 22, -yf + 14)
    ax.set_ylim(Z_TABLE - 14, 38)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("eTutti Slim C9 / K2: lateral esquerda, vista de fora (atrás à esquerda, músico à direita): LED, USB-C e fone; tracejado azul = plugues (capa 10 x 5, colar D8); cotas em mm", fontsize=10.5)
    save(fig, "lateral_esquerda")


# ------------------------------------------------------------------ cortes
def knobs():
    fig, ax = plt.subplots(figsize=(19, 8.6), dpi=130)
    x = L.K2_X
    section(ax, 0, x)
    kv, kr = bnd("Knob volume"), bnd("Knob registros")
    zlid = C.PLANE_Z1
    frame(ax, -30, 84, Z_TABLE - 4, 42, "corte x = %s (pelos eixos dos dois knobs, coluna única); frente à esquerda, atrás à direita" % br(x))
    zb, zt = C.BOARD_BOT, C.BOARD_BOT + C.BOARD_T
    dim_v(ax, zlid, kr[4], L.K2_REG[1] - 11, text="folga %s" % br(kr[4] - zlid), ext=(L.K2_REG[1] - 7, L.K2_REG[1] - 7))
    dim_v(ax, kr[4], kr[5], L.K2_REG[1] - 14, text="knob %s" % br(kr[5] - kr[4]), ext=(L.K2_REG[1] - 8, L.K2_REG[1] - 8))
    dim_v(ax, Z_TABLE, kv[5], 78, text="%s até o topo do knob" % br(kv[5] - Z_TABLE), ext=(kv[3], 71), left=True)
    dim_v(ax, Z_TABLE, zlid, -26, text="%s" % br(zlid - Z_TABLE), ext=(-19, -19), left=False)
    dim_v(ax, zt, zlid, -21, text="placa à face de cima %s" % br(zlid - zt), ext=(-19, -19), left=False)
    dim_h(ax, L.K2_REG[1], L.K2_VOL[1], 36.5, ext=(kr[5], kv[5]))
    dim_h(ax, SHELL.bounds[2], L.K2_REG[1], 39.0, ext=(zlid, 36.5))
    note(ax, (L.K2_REG[1], 14), (-2, 11.2), "SW401 (registros)\nbucha até z %s, eixo cortado em z %s" % (br(C.BUSH_TOP), br(C.SHAFT_TIP_Z)), ha="center")
    note(ax, (L.K2_VOL[1], 14), (65, 29.5), "RV401 (volume)\nbucha até z %s" % br(C.VOL_BUSH_TOP), ha="center")
    ax.text(10, zb + 0.4, "placa 1,6: z %s a %s" % (br(zb), br(zt)), fontsize=7.5, color="white", zorder=8)
    save(fig, "corte_knobs")


def modulo():
    fig, ax = plt.subplots(figsize=(17, 8.0), dpi=130)
    h = BY[first("H101")]["partes"][0][0].bounds
    x = (h[0] + h[1]) / 2
    section(ax, 0, x)
    y_h = (h[2] + h[3]) / 2
    scr, mod = bnd(first("SHCL")), bnd(first("Modulo "))
    frame(ax, 26, 80, Z_TABLE - 2.5, 27, "corte x = %s (pelo parafuso do módulo, o espaçador H101, o cartão e o J101); frente à esquerda" % br(x))
    fl = floor_under(x, y_h, scr[4])
    dim_v(ax, fl, scr[4], y_h - 5.0, text="folga %s" % br(scr[4] - fl), ext=(y_h - 2, y_h - 2))
    dim_v(ax, Z_TABLE, fl, y_h - 10.5, text="mesa ao piso do rebaixo %s" % br(fl - Z_TABLE), ext=(y_h - 6, y_h - 6))
    dim_v(ax, mod[4], C.BOARD_BOT, mod[3] + 7.5, text="placa ao ponto mais baixo\ndo cartão %s" % br(C.BOARD_BOT - mod[4]), ext=(mod[3], mod[3] + 3), left=False)
    zc = ceiling(x, y_h, C.BOARD_BOT + C.BOARD_T + 0.6)
    dim_v(ax, C.BOARD_BOT + C.BOARD_T, zc, mod[3] - 8, text="placa ao tampo %s" % br(zc - C.BOARD_BOT - C.BOARD_T), ext=(mod[3] - 12, mod[3] - 12), left=False)
    note(ax, (y_h, C.BOARD_BOT - 1.2), (34, 18.0), "H101 (espaçador 2,5)", ha="center")
    note(ax, (y_h + 1.5, scr[4] + 0.3), (32, 12.0), "parafuso M2,5 x 3", ha="center")
    note(ax, (mod[3] - 3, mod[4] + 2.2), (70, 18.0), "cartão MicroMod + J101", ha="center")
    save(fig, "corte_modulo")


def bateria():
    fig, axs = plt.subplots(2, 1, figsize=(17, 13.0), dpi=130)
    bt, pl = bnd("Bateria LP803040"), bnd("Plugue JST PHR-2")
    zi = C.FLOOR_TOP - C.RECESS[4]
    ax = axs[0]
    y = (pl[2] + pl[3]) / 2
    section(ax, 1, y)
    frame(ax, -108, -44, Z_TABLE - 3, 28, "corte y = %s (bateria à esquerda, J202 + plugue PHR-2 na faixa da placa); olhando da frente" % br(y))
    xm = -86.0
    zc = ceiling(xm, y, bt[5] + 0.05)
    dim_v(ax, bt[4], bt[5], -92, text="bateria %s" % br(bt[5] - bt[4]))
    dim_v(ax, bt[5], zc, -82, text="folga ao tampo %s" % br(zc - bt[5]), left=False)
    dim_v(ax, Z_TABLE, bt[4], -74, text="mesa ao piso do rebaixo %s" % br(bt[4] - Z_TABLE))
    xp = (pl[0] + pl[1]) / 2
    zp = ceiling(xp, y, pl[5] + 0.05)
    dim_v(ax, pl[5], zp, xp + 1.5, text="plugue ao tampo %s" % br(zp - pl[5]), left=False)
    dim_h(ax, bt[0], bt[1], Z_TABLE - 1.0, ext=(bt[4], bt[4]), above=False)
    dim_h(ax, bt[1], pl[0], 12.5, text="%s" % br(pl[0] - bt[1]), ext=(bt[5], pl[4] + 2))
    note(ax, (xp, pl[5] - 1), (-52, 12.6), "J202 (JST PH) com o plugue", ha="center")
    ax = axs[1]
    x = -77.0
    section(ax, 0, x)
    frame(ax, -24, 44, Z_TABLE - 3, 28, "corte x = %s (comprimento da bateria e saída dos fios, que são desenhados, não modelo); frente à esquerda" % br(x))
    dim_h(ax, bt[2], bt[3], Z_TABLE - 1.0, ext=(bt[4], bt[4]), above=False)
    zc = ceiling(x, 8.0, bt[5] + 0.05)
    dim_v(ax, bt[5], zc, 8.0, text="folga ao tampo %s" % br(zc - bt[5]), left=False)
    dim_v(ax, zi, bt[5], -18, text="topo z %s" % br(bt[5]), ext=(bt[2], bt[2]))
    note(ax, (bt[3] + 1.5, 10.0), (38, 18.0), "fios para o J202\n(rabicho PH emendado)", ha="center")
    save(fig, "corte_bateria_j202")


def conector(name, ref, y, z_axis, title, fname, xz_extra, front_w):
    fig, axs = plt.subplots(1, 2, figsize=(18, 7.4), dpi=130, gridspec_kw={"width_ratios": [1.25, 1]})
    b = bnd(first(ref + " "))
    xo = SHELL.bounds[0]
    ax = axs[0]
    section(ax, 1, y)
    frame(ax, xo - 7.5, xo + 22, Z_TABLE - 2.5, 26, "%s: corte y = %s (fora à esquerda)" % (title, br(y)))
    dim_h(ax, xo, b[0], 17.5, text="boca %s atrás da face" % br(b[0] - xo), ext=(z_axis, z_axis))
    xc = max(b[0] + 3, xo + 5)
    top, what = (b[5], "ao tampo") if ref == "J301" else (C.BOARD_BOT + C.BOARD_T, "placa ao tampo")
    zc = ceiling(xc, y, top + 0.05)
    dim_v(ax, top, zc, xc + 2.0, text="%s %s" % (what, br(zc - top)), left=False)
    dim_v(ax, Z_TABLE, z_axis, xo - 2.0, text="eixo %s" % br(z_axis - Z_TABLE), ext=(xo, xo))
    xz_extra(ax, xo, y)
    ax = axs[1]
    xs = xo + 0.9
    section(ax, 0, xs)
    frame(ax, y - 11, y + 11, Z_TABLE - 2.5, 26, "corte x = %s (moldura na casca; a lingueta da bandeja a fecha)" % br(xs))
    front_w(ax, y)
    save(fig, fname)


def usbc():
    z = (C.USB_Z0 + C.USB_Z1) / 2
    f = C.USB_FRAME

    def side(ax, xo, y):
        ax.add_patch(Rectangle((xo - 5, z - 2.5), 5, 5, fc="none", ec="#1f77b4", lw=1.0, ls="--"))
        ax.text(xo - 3.6, z, "capa\n10 x 5", fontsize=7, ha="center", va="center", color="#1f77b4")
        dim_v(ax, Z_TABLE, z - 2.5, xo - 5.3, text="%s" % br(z - 2.5 - Z_TABLE))

    def front(ax, y):
        dim_h(ax, f["y0"], f["y1"], 11.0, ext=(f["z1"], f["z1"]))
        dim_v(ax, f["z0"], f["z1"], f["y1"] + 2.0, ext=(y + 3, y + 3), left=False)
        ax.text(y, 17.0, "folga %s em volta da blindagem %s x %s\nraio %s" % (br(L.K2_FRAME_GAP), br(L.K2_USB_W), br(L.K2_USB_H), br(f["r"])), fontsize=8, ha="center")

    conector("J201", "J201", L.K2_USB_Y, z, "USB-C J201 (face de baixo da placa)", "corte_usbc", side, front)


def fone():
    z = C.JACK_AXIS_Z

    def side(ax, xo, y):
        ax.add_patch(Rectangle((xo - 5, z - 4), 5, 8, fc="none", ec="#1f77b4", lw=1.0, ls="--"))
        ax.text(xo - 3.6, z, "colar\nD8", fontsize=7, ha="center", va="center", color="#1f77b4")
        dim_v(ax, Z_TABLE, z - 4, xo - 5.3, text="%s" % br(z - 4 - Z_TABLE))

    def front(ax, y):
        dim_h(ax, y - C.JACK_D / 2, y + C.JACK_D / 2, 16.0, text="D%s" % br(C.JACK_D), ext=(z, z))
        ax.text(y, 19.5, "bico do PJ-320A D%s x %s, folga %s" % (br(L.K2_JACK_NOSE_D), br(L.K2_JACK_NOSE_L), br(L.K2_FRAME_GAP)), fontsize=8, ha="center")

    conector("J301", "J301", L.K2_JACK_Y, z, "fone J301 (face de cima da placa)", "corte_fone", side, front)


def main():
    T0 = V.inicio()
    planta()
    frontal()
    lateral()
    knobs()
    modulo()
    bateria()
    usbc()
    fone()
    V.exige([os.path.join(REN, "c9_desenho_%s.png" % n) for n in ("planta", "frontal", "lateral_esquerda", "corte_knobs", "corte_modulo", "corte_bateria_j202", "corte_usbc", "corte_fone")], T0, "desenhos_c9")


if __name__ == "__main__":
    main()
