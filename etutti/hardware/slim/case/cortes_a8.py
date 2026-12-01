"""eTutti Slim (R17SL / A8): dimensioned sections of the knob pair (volume RK09L, registers SRBV170501) and the plan of the pair's foot.  matplotlib, CadQuery venv python.

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/case/cortes_a8.py
    -> case/renders/a8_corte_volume.png, a8_corte_registros.png, a8_planta_pe.png, a8_eixos_corte.png

Every number is read from the model (case.py: S(y), REG, VOL, KNOB_*, SHAFT_TIP_Z; knob.py; posicao_principal.json), none is typed here.
Sections are the plane x = axis, seen from -x (y to the right = towards the back; z up).
"""
import json
import math
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle, Polygon, Rectangle, Wedge  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..")))
import case as C  # noqa: E402
import knob as K  # noqa: E402
import verificacao as V  # noqa: E402

REN = os.path.join(HERE, "renders")
POS = json.load(open(os.path.join(HERE, "..", "pcb", "principal", "posicao_principal.json"), encoding="utf-8"))
BT = C.BOARD_BOT + C.BOARD_T                     # board top 8.0
INK = "#222222"


def dim_v(ax, x, z0, z1, text, dx=0.0, color="#b00020", fs=9, side="r"):
    ax.annotate("", xy=(x, z0), xytext=(x, z1), arrowprops=dict(arrowstyle="<->", color=color, lw=1.0))
    ax.text(x + (0.4 if side == "r" else -0.4) + dx, (z0 + z1) / 2, text, color=color, fontsize=fs, va="center", ha="left" if side == "r" else "right")


def dim_h(ax, y, x0, x1, text, dy=0.0, color="#b00020", fs=9):
    ax.annotate("", xy=(x0, y), xytext=(x1, y), arrowprops=dict(arrowstyle="<->", color=color, lw=1.0))
    ax.text((x0 + x1) / 2, y + dy, text, color=color, fontsize=fs, ha="center", va="bottom")


def lid_poly(y0, y1, hole, extra_gaps=()):
    """lid (top S, underside S - 1.5) between y0 and y1 minus the bushing hole and the ring slot gaps, as a list of polygons"""
    cuts = sorted([hole] + list(extra_gaps))
    segs = []
    a = y0
    for g0, g1 in cuts:
        if g0 > a:
            segs.append((a, g0))
        a = max(a, g1)
    if a < y1:
        segs.append((a, y1))
    polys = []
    for s0, s1 in segs:
        n = max(2, int((s1 - s0) / 0.5))
        ys = [s0 + (s1 - s0) * i / n for i in range(n + 1)]
        polys.append([(y, C.S(y)) for y in ys] + [(y, C.S(y) - C.SKIN) for y in reversed(ys)])
    return polys


def section(name, axis, part, title, pins_side, ring=False):
    ax_x, ax_y = axis
    fig, ax = plt.subplots(figsize=(15, 9.5))
    y0, y1 = ax_y - 21.0, ax_y + 15.0
    # board
    ax.add_patch(Rectangle((y0, C.BOARD_BOT), min(y1, 68.1) - y0, C.BOARD_T, fc="#2e7d57", ec=INK, lw=0.8))
    ax.text(y0 + 0.5, C.BOARD_BOT - 0.9, "placa z 6,8..8,0", fontsize=9)
    # part body
    if part == "SRBV":
        b0, b1, bz = ax_y - 8.0, ax_y + 10.5, 15.5                # footprint body y -8.0..+10.5 from the axis (Alps 16.2 x 18.5; electronics' placement)
        bush_top = C.BUSH_TOP
        lab = "SRBV170501: corpo 18,5 (y) x 7,5 alto, z 8,0..15,5"
        tipfull = 35.5
    else:
        b0, b1, bz = ax_y - 6.05, ax_y + 6.05, 15.45
        bush_top = C.BUSH_TOP - 0.05
        lab = "RK09L1140A2U: corpo 12,1 (y) x 7,45 alto, z 8,0..15,45"
        tipfull = 35.45
    ax.add_patch(Rectangle((b0, BT), b1 - b0, bz - BT, fc="#8d8d8d", ec=INK, lw=0.9))
    ax.text((b0 + b1) / 2, (BT + bz) / 2, lab, fontsize=8, ha="center", va="center", color="white")
    # bushing, shaft (cut) and the part of the uncut shaft (dashed)
    ax.add_patch(Rectangle((ax_y - C.BUSH_D / 2, bz), C.BUSH_D, bush_top - bz, fc="#a9a9a9", ec=INK, lw=0.9, hatch="////"))
    flat0 = 23.5 if part == "SRBV" else 23.45
    sh_pts = [(ax_y - 3.0, bush_top), (ax_y - 3.0, flat0), (ax_y - 1.5, flat0), (ax_y - 1.5, C.SHAFT_TIP_Z), (ax_y + 3.0, C.SHAFT_TIP_Z), (ax_y + 3.0, bush_top)]
    ax.add_patch(Polygon(sh_pts, fc="#cfcfcf", ec=INK, lw=0.9))
    ax.plot([ax_y - 1.5, ax_y - 1.5, ax_y + 3.0, ax_y + 3.0], [C.SHAFT_TIP_Z, min(tipfull, 33.0), min(tipfull, 33.0), C.SHAFT_TIP_Z], ls=":", color="#777", lw=0.8)
    ax.text(ax_y + 3.4, 33.6, "eixo L = 20 inteiro: ponta z %.2f (cortado %.2f mm)" % (tipfull, tipfull - C.SHAFT_TIP_Z), fontsize=8, color="#555", va="center")
    ax.plot([ax_y, ax_y], [BT, 34.5], color="#999", lw=0.6, ls="-.")
    # lid with hole and the ring slot
    ring_gaps = []
    if ring:
        r0, r1 = C.RING_ID / 2, C.RING_OD / 2
        ring_gaps = [(ax_y - r1, ax_y - r0), (ax_y + r0, ax_y + r1)]
    for p in lid_poly(y0, y1, (ax_y - C.REG_HOLE_D / 2, ax_y + C.REG_HOLE_D / 2), ring_gaps):
        ax.add_patch(Polygon(p, fc="#e8dcc0", ec=INK, lw=0.8))
    if ring:
        for g0, g1 in ring_gaps:
            ys = [g0 + (g1 - g0) * i / 4 for i in range(5)]
            ax.add_patch(Polygon([(y, C.S(y)) for y in ys] + [(y, C.S(y) - C.RING_H) for y in reversed(ys)], fc="#fff7a8", ec="#c9a400", lw=0.8))
        ax.text(ax_y + C.RING_R, C.S(ax_y) + 0.7, "anel LED\n(r 10,4..11,6)", fontsize=8, ha="center", color="#8a6d00")
    ax.text(y0 + 0.5, C.S(y0) + 0.6, "tampo (pele 1,5)", fontsize=9)
    # knob section: outer profile with the fillet/chamfer approximated; hole: round D6.3 x 0.8, then the D hole (flat on -y at 1.55 from the axis)
    zk, zt = C.KNOB_Z, C.KNOB_Z + C.KNOB_H
    R = C.KNOB_D / 2
    prof = [(ax_y - R + 0.4, zk), (ax_y - R, zk + 0.4), (ax_y - R, zt - 1.0), (ax_y - R + 0.3, zt - 0.3), (ax_y - R + 1.0, zt), (ax_y + R - 1.0, zt), (ax_y + R - 0.3, zt - 0.3), (ax_y + R, zt - 1.0), (ax_y + R, zk + 0.4), (ax_y + R - 0.4, zk)]
    ax.add_patch(Polygon(prof, fc="#1a1a1a", ec="black", lw=1.0))
    hole = [(ax_y - K.SKIRT_RECESS[0] / 2, zk), (ax_y - K.SKIRT_RECESS[0] / 2, zk + K.SKIRT_RECESS[1]), (ax_y - K.HOLE_FLAT, zk + K.SKIRT_RECESS[1]), (ax_y - K.HOLE_FLAT, zk + K.HOLE_TOP),
            (ax_y + K.HOLE_D / 2, zk + K.HOLE_TOP), (ax_y + K.HOLE_D / 2, zk + K.SKIRT_RECESS[1]), (ax_y + K.SKIRT_RECESS[0] / 2, zk + K.SKIRT_RECESS[1]), (ax_y + K.SKIRT_RECESS[0] / 2, zk)]
    ax.add_patch(Polygon(hole, fc="white", ec="#888", lw=0.7))
    # shaft inside the knob, redrawn on top of the hole (grey) so that the grip is visible
    ax.add_patch(Polygon([(ax_y - 3.0, zk), (ax_y - 3.0, flat0), (ax_y - 1.5, flat0), (ax_y - 1.5, C.SHAFT_TIP_Z), (ax_y + 3.0, C.SHAFT_TIP_Z), (ax_y + 3.0, zk)], fc="#cfcfcf", ec=INK, lw=0.9))
    ax.text(ax_y + R + 0.4, (zk + zt) / 2, "knob D15 x 7,5\n(corpo preto, linha branca)", fontsize=9, va="center")
    # ---- dimensions (all computed)
    s_ax = C.S(ax_y)
    s_hi = max(C.S(ax_y + d) for d in [i * 0.25 for i in range(-30, 31)])       # highest lid point under the knob (rim)
    xr = ax_y + R + 5.5
    dim_v(ax, xr, zk, zt, "7,5  knob: z %.1f..%.1f" % (zk, zt))
    ax.plot([ax_y + R, xr + 0.3], [zt, zt], color="#b00020", lw=0.5)
    ax.plot([ax_y + R, xr + 0.3], [zk, zk], color="#b00020", lw=0.5)
    ax.annotate("topo do knob z %.1f (botao mais alto z 31,0: folga 0,5)" % zt, xy=(ax_y + R, zt), xytext=(ax_y + R - 9.0, zt + 3.4), fontsize=9, color="#b00020", arrowprops=dict(arrowstyle="->", color="#b00020"))
    # knob to lid gap at the highest rim point
    ypk = ax_y + [d for d in [i * 0.25 for i in range(-30, 31)] if abs(C.S(ax_y + d) - s_hi) < 1e-9][-1]
    dim_v(ax, ypk, s_hi, zk, "folga knob-tampo %.2f (no ponto mais alto do tampo)" % (zk - s_hi), side="r")
    # bushing top over the lid top
    dim_v(ax, ax_y - C.BUSH_D / 2 - 0.9, s_ax, bush_top, "bucha %.2f acima do tampo" % (bush_top - s_ax), side="l")
    # knob bottom over the bushing top
    dim_v(ax, ax_y - 4.0, bush_top, zk, "0,5", side="l")
    # underside of the lid over the body
    ub = s_ax - C.SKIN
    dim_v(ax, b1 + 1.5 if part == "SRBV" else b1 + 1.0, bz, ub, "sob o tampo: %.2f" % (ub - bz), side="r")
    # lid hole
    dim_h(ax, ub - 0.7, ax_y - C.REG_HOLE_D / 2, ax_y + C.REG_HOLE_D / 2, "furo do tampo D%.1f (bucha D%.1f: folga radial %.2f)" % (C.REG_HOLE_D, C.BUSH_D, (C.REG_HOLE_D - C.BUSH_D) / 2), dy=-1.2)
    # shaft: cut tip, flat
    ax.annotate("ponta cortada z %.1f\nchato de z %.1f a %.1f = %.1f mm\n(encaixado no knob: %.1f mm)" % (C.SHAFT_TIP_Z, flat0, C.SHAFT_TIP_Z, C.SHAFT_TIP_Z - flat0, C.SHAFT_TIP_Z - (zk + K.SKIRT_RECESS[1])),
                 xy=(ax_y - 1.5, 26.3), xytext=(ax_y - 17.0, 27.5), fontsize=9, color="#b00020", arrowprops=dict(arrowstyle="->", color="#b00020"))
    ax.annotate("furo do knob: teto 1,2 (z %.1f); ponta 0,2 abaixo do fundo" % (zk + K.HOLE_TOP), xy=(ax_y + 1.0, zk + K.HOLE_TOP), xytext=(ax_y - 17.0, 31.5), fontsize=9, color="#b00020", arrowprops=dict(arrowstyle="->", color="#b00020"))
    ax.set_xlim(y0, y1 + 12)
    ax.set_ylim(4.0, 34.0)
    ax.set_aspect("equal")
    ax.set_xlabel("y do instrumento (mm; para tras ->)")
    ax.set_ylabel("z (mm do fundo da base)")
    ax.set_title(title, fontsize=12)
    ax.grid(alpha=0.2)
    path = os.path.join(REN, name + ".png")
    fig.savefig(path, dpi=140, bbox_inches="tight")
    plt.close(fig)
    return path


def plan():
    fig, ax = plt.subplots(figsize=(16, 7.5))
    poly = POS["placa"]["contorno"]
    ax.add_patch(Polygon(poly, fc="#d9efe2", ec="#2e7d57", lw=1.2))
    # posts (D6) including the two new ones
    for (px, py) in C.POSTS + C.NEW_POSTS:
        new = (px, py) in [tuple(p) for p in C.NEW_POSTS]
        ax.add_patch(Circle((px, py), 3.0, fc="#f6d7a7" if new else "#d9c3a3", ec="#8a5a00" if new else "#6b4f2a", lw=1.0, ls="--" if new else "-"))
        ax.add_patch(Circle((px, py), 1.1, fc="white", ec="#444", lw=0.5))
        if -98 < px < -36 and 40 < py < 72:
            ax.text(px, py + 3.6, "(%.1f; %.1f)" % (px, py), fontsize=7, ha="center", color="#6b4f2a")
    # bottom parts' courtyards (grey) - those under the foot
    for ref, q in POS["pecas"].items():
        if q.get("lado") == "baixo" and q.get("patio") and q["patio"][0] < -52 and q["patio"][3] > 44:
            x0, y0, x1, y1 = q["patio"]
            ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc="none", ec="#999", lw=0.7, ls=":"))
            ax.text((x0 + x1) / 2, (y0 + y1) / 2, ref, fontsize=6, ha="center", color="#777")
    # the two parts
    sw = POS["pecas"]["SW401"]
    rv = POS["pecas"]["RV401"]
    kb = POS["knobs_passantes"]
    for key, col in (("SW401", "#8d8d8d"), ("RV401", "#8d8d8d")):
        x0, y0, x1, y1 = kb[key]["corpo"]
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc=col, ec=INK, lw=1.0, alpha=0.55))
        px0, py0, px1, py1 = kb[key]["patio"]
        ax.add_patch(Rectangle((px0, py0), px1 - px0, py1 - py0, fc="none", ec="#cc6600", lw=0.8, ls="--"))
    # USB-C legs (through, top face)
    legs = [p for p in POS["pads"] if p["ref"] == "J201" and p["n"] == "SH"]
    for p in legs:
        ax.add_patch(Rectangle((p["x"] - p["w"] / 2, p["y"] - p["h"] / 2), p["w"], p["h"], fc="#d4a017", ec=INK, lw=0.8))
    # holes in the lid (D10.4), bushings (D9), knobs (D15 dashed)
    for nm, (cx, cy) in (("registros", C.REG), ("volume", C.VOL)):
        ax.add_patch(Circle((cx, cy), C.REG_HOLE_D / 2, fc="none", ec="#0057b8", lw=1.2))
        ax.add_patch(Circle((cx, cy), C.BUSH_D / 2, fc="#bbbbbb", ec=INK, lw=0.8))
        ax.add_patch(Circle((cx, cy), C.KNOB_D / 2, fc="none", ec="black", lw=1.0, ls="--"))
        ax.plot([cx], [cy], "+", color="red")
        ax.text(cx, cy - 8.6, nm + " (%.2f; %.2f)" % (cx, cy), fontsize=8, ha="center")
    # LED ring (C-shaped), LED, light pipe
    cx, cy = C.VOL
    ax.add_patch(Wedge((cx, cy), C.RING_OD / 2, -(180 - C.BRIDGE_DEG / 2), 180 - C.BRIDGE_DEG / 2, width=(C.RING_OD - C.RING_ID) / 2, fc="#fff3a0", ec="#c9a400", lw=0.9))
    ax.add_patch(Rectangle((C.LED_RING[0] - 1.0, C.LED_RING[1] - 0.625), 2.0, 1.25, fc="#2a9d2a", ec=INK, lw=0.8))
    ax.add_patch(Circle(C.LED_RING, 1.4, fc="none", ec="#8a6d00", lw=0.8, ls=":"))
    ax.text(C.LED_RING[0], 41.0, "anel LED: arco de 300 graus, ponte de 60 graus a -x;\nD401 em (%.1f; %.1f), a 11,0 do eixo; tubo de luz D2,8" % C.LED_RING, fontsize=8, ha="center", color="#8a6d00")
    # gap between the RK09L can and the USB-C leg
    leg = legs[0]
    x0, y0, x1, y1 = kb["RV401"]["corpo"]
    can_top = POS["pecas"]["RV401"]["y"] + 6.05
    leg_bot = leg["y"] - leg["h"] / 2
    xm = leg["x"]
    ax.annotate("", xy=(xm, can_top), xytext=(xm, leg_bot), arrowprops=dict(arrowstyle="<->", color="#b00020", lw=1.0))
    ax.text(xm + 1.0, (can_top + leg_bot) / 2, "%.2f mm (lata do pot ate a aba da USB-C)\npatio: %.2f" % (leg_bot - can_top, leg_bot - kb["RV401"]["patio"][3]), fontsize=9, color="#b00020", va="center")
    # distance between the knobs
    d = math.hypot(C.REG[0] - C.VOL[0], C.REG[1] - C.VOL[1])
    ax.annotate("", xy=C.VOL, xytext=C.REG, arrowprops=dict(arrowstyle="<->", color="#b00020", lw=1.0))
    ax.text((C.REG[0] + C.VOL[0]) / 2, C.REG[1] + 5.0, "%.2f entre eixos; borda a borda dos knobs %.2f" % (d, d - C.KNOB_D), fontsize=9, ha="center", color="#b00020")
    ax.set_xlim(-98, -36)
    ax.set_ylim(40, 72)
    ax.set_aspect("equal")
    ax.set_title("A8: planta do pe da placa (vista de cima): pot e SRBV (cinza), patio (laranja tracejado), pilares D6 (marrom; novos tracejados), buchas D9, furos do tampo D10,4 (azul), knobs D15 (tracejado)", fontsize=10)
    ax.grid(alpha=0.2)
    path = os.path.join(REN, "a8_planta_pe.png")
    fig.savefig(path, dpi=140, bbox_inches="tight")
    plt.close(fig)
    return path


def main():
    T0 = V.inicio()
    V.forcar("cortes_a8")
    out = [section("a8_corte_volume", C.VOL, "RK09L", "A8 corte do VOLUME (RK09L1140A2U) em x = %.1f, visto de -x: z em mm do fundo da base" % C.VOL[0], "+x", ring=True),
           section("a8_corte_registros", C.REG, "SRBV", "A8 corte dos REGISTROS (SRBV170501) em x = %.1f, visto de -x: z em mm do fundo da base" % C.REG[0], "+x"),
           plan()]
    V.exige(out, T0, "cortes_a8")


if __name__ == "__main__":
    main()
