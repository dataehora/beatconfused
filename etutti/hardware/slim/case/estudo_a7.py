"""eTutti Slim (R16SL, sessao A7): the low-profile pair under the lid, dimensioned sections, board sag at 10 N.  CadQuery venv python (matplotlib, numpy).

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/case/estudo_a7.py
    -> case/out/estudo_a7.json, case/renders/estudo_a7_cortes.png, estudo_a7_pe_planta.png

Numbers (all from drawings that were READ, see FIT_CHECK.md A7):
  Alps RK09L1140 (vertical, shaft up; catalogue p. 283 drawing no. 2): body 7.45 above the board face, M9 bushing up to 10, shaft L1 (12.5/15/20/25) beyond that, flat l1 = 7
  (L1 12.5 and 15) or 12 (L1 20 and 25) at the tip, pins 3.5 below the board; face view 12.1 (with lugs) x 11.35 (4.85 + 6.5 about the axis).
  Alps SRBV170701: body 7.5, bushing M9 x 7 (7.5..14.5), shaft L = 15 beyond the body (tip 22.5), flat 7 at the tip (catalogue p. 141).
The lid comes from case.S(y); board top z 8.0.  Board sag: grillage FE (same method as hardware/mechanics.py, no twisting stiffness: conservative) on the real outline.
"""
import itertools
import json
import math
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import Rectangle, Circle, Polygon  # noqa: E402
from matplotlib.path import Path  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..")))
import case as C  # noqa: E402
import estudo_a6 as A6  # noqa: E402
import verificacao as V  # noqa: E402

REN = os.path.join(HERE, "renders")
OUT = os.path.join(HERE, "out")
ENV = json.load(open(os.path.join(HERE, "envelope_principal.json"), encoding="utf-8"))
BT = 8.0                      # board top z
CLR = 0.3
SKIN = C.SKIN
KNOB_TOP_MAX = 31.0           # highest key head
H2_NEW = (-44.0, 14.25)
PILLARS = [(-55.5, -7.0), H2_NEW, (-40.0, 63.5), (-93.0, 52.0), (-75.0, 64.0)]
VOL = (-46.0, 48.064)         # volume axis kept from the design
REG = (-45.25, 1.5)           # registers axis (R15SL)

# RK09L vertical: face view, axis at the origin; dx = 12.1 with lugs (10.7 body), dy = -6.5 (pin side) .. +4.85
RK = {"corpo": 7.45, "bucha_topo": 10.0, "pinos_abaixo": 3.5, "flat_ini_L12.5": 22.5 - 7, "caixa_dx": 12.1, "caixa_dy": (-6.5, 4.85)}


def under(y, skin=SKIN):
    return C.S(y) - skin


def rk_cut():
    """Volume: RK09L1140 at the design's axis, three orientations of its 11.35 mm along y."""
    out = {}
    need = BT + RK["corpo"] + CLR
    for nome, (a, b) in (("pinos_para_frente(-y)", (-6.5, 4.85)), ("pinos_para_tras(+y)", (-4.85, 6.5))):
        y0, y1 = VOL[1] + a, VOL[1] + b
        ys = [y0 + (y1 - y0) * i / 20 for i in range(21)]
        low = min(under(y) for y in ys)
        out[nome] = {"corpo_y": [round(y0, 2), round(y1, 2)], "face_de_baixo_do_tampo_minima": round(low, 2), "topo_do_corpo_z": round(BT + RK["corpo"], 2),
                     "teto_necessario_z": round(need, 2), "sobra_mm": round(low - need, 2)}
    out["bucha_topo_z"] = BT + RK["bucha_topo"]
    out["tampo_face_de_cima_no_eixo"] = round(C.S(VOL[1]), 2)
    out["face_de_baixo_no_eixo"] = round(under(VOL[1]), 2)
    for L1, flat in ((12.5, 7), (15, 7), (20, 12)):
        tip = BT + RK["bucha_topo"] + L1
        out["L1=%s" % L1] = {"ponta_z": round(tip, 2), "chato_z": [round(tip - flat, 2), round(tip, 2)]}
    return out


def srbv_cut():
    r = A6.registros_options()
    return r["a_posicao_atual_pele1.0"]


def foot_search():
    """Can the SRBV (rot 0/90) and the RK09L both live in the board's foot (x -95.8..-36.3, y 47..68.1) with no plateau, clear of pillars, P2 and the edge?"""
    foot = [(-95.8, 47.0), (-36.3, 47.0), (-36.3, 68.1), (-92.8, 68.1), (-95.8, 65.3)]
    path = Path(foot)
    p2 = (-95.6, 55.1, -81.4, 63.7)
    mg = 0.8
    boxes_srbv, boxes_rk = boxes_s, boxes_r
    def ok_box(cx, cy, e):
        x0, x1, y0, y1 = cx + e[0], cx + e[1], cy + e[2], cy + e[3]
        for (x, y) in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
            if not path.contains_point((x, y), radius=-mg):
                return False
        for (px, py) in PILLARS:
            dx = max(x0 - px, 0, px - x1); dy = max(y0 - py, 0, py - y1)
            if math.hypot(dx, dy) < 3.0 + 0.5:
                return False
        if not (x1 < p2[0] - mg or x0 > p2[2] + mg or y1 < p2[1] - mg or y0 > p2[3] + mg):
            return False
        # lid underside at the body: needs 7.5/7.45 + CLR above the board
        lo = min(under(y0), under(y1))
        return lo - BT >= 7.5 + CLR
    xs = np.arange(-92.0, -38.0, 0.5)
    ys = np.arange(48.0, 68.0, 0.5)
    sols = []
    vs = {n: [(float(x), float(y)) for x in xs for y in ys if ok_box(x, y, e)] for n, e in boxes_srbv()}
    vr = {n: [(float(x), float(y)) for x in xs for y in ys if ok_box(x, y, e)] for n, e in boxes_rk()}
    es_all = dict(boxes_srbv()); er_all = dict(boxes_rk())
    for ns, ps in vs.items():
        for nr, pr in vr.items():
            es, er = es_all[ns], er_all[nr]
            for (sx, sy) in ps:
                a_ = (sx + es[0], sx + es[1], sy + es[2], sy + es[3])
                for (rx, ry) in pr:
                    b_ = (rx + er[0], rx + er[1], ry + er[2], ry + er[3])
                    gap = max(a_[0] - b_[1], b_[0] - a_[1], a_[2] - b_[3], b_[2] - a_[3])
                    if gap < 1.5:
                        continue
                    score = math.hypot(rx - VOL[0], ry - VOL[1]) + 0.1 * math.hypot(sx + 62, sy - 57)
                    sols.append((score, ns, (sx, sy), nr, (rx, ry), round(gap, 2)))
    sols.sort(key=lambda s: s[0])
    return sols[:1], len(sols)


def grillage(supports, loads, F=10.0, t=1.2, E=18000.0, h=2.0):
    """Sag (mm) at each load under F newtons alone: grillage on the real outline; supports are pinned points."""
    poly = [tuple(p) for p in ENV["placa"]["contorno"]]
    path = Path(poly)
    xs = np.arange(-96.0, -26.0 + 1e-6, h)
    ys = np.arange(-9.0, 68.1 + 1e-6, h)
    idx = {}
    for j, y in enumerate(ys):
        for i, x in enumerate(xs):
            if path.contains_point((x, y), radius=0.01) or path.contains_point((x, y), radius=-0.01):
                idx[(i, j)] = len(idx)
    N = len(idx)
    K = np.zeros((3 * N, 3 * N))

    def beam(a, b, L, EI, rot):
        k = EI / L ** 3 * np.array([[12, 6 * L, -12, 6 * L], [6 * L, 4 * L * L, -6 * L, 2 * L * L], [-12, -6 * L, 12, -6 * L], [6 * L, 2 * L * L, -6 * L, 4 * L * L]])
        d = [3 * a, 3 * a + rot, 3 * b, 3 * b + rot]
        K[np.ix_(d, d)] += k

    for (i, j), n in idx.items():
        if (i + 1, j) in idx:
            beam(n, idx[(i + 1, j)], h, E * h * t ** 3 / 12, 1)
        if (i, j + 1) in idx:
            beam(n, idx[(i, j + 1)], h, E * h * t ** 3 / 12, 2)

    def nearest(x, y):
        best, bd = None, 1e9
        for (i, j), n in idx.items():
            d = math.hypot(xs[i] - x, ys[j] - y)
            if d < bd:
                best, bd = n, d
        return best
    fixed = sorted({3 * nearest(x, y) for x, y in supports})
    free = np.setdiff1d(np.arange(3 * N), fixed)
    Kf = K[np.ix_(free, free)]
    pos = {d: n for n, d in enumerate(free)}
    res = []
    Finv = np.linalg.inv(Kf)
    for (x, y) in loads:
        d = 3 * nearest(x, y)
        res.append(float(Finv[pos[d], pos[d]] * F))
    return res


def best_extra(load, supports, others=()):
    """One extra pillar (D6 keeps 3 mm off the axis) on a 2 mm grid within 16 mm of the knob, inside the board: the spot that lowers the sag most."""
    path = Path([tuple(p) for p in ENV["placa"]["contorno"]])
    best = None
    for dx in range(-16, 17, 4):
        for dy in range(-16, 17, 4):
            if math.hypot(dx, dy) < 9.5 or math.hypot(dx, dy) > 16.5:
                continue
            p = (load[0] + dx, load[1] + dy)
            if not path.contains_point(p, radius=-3.5):
                continue
            if any(math.hypot(p[0] - q[0], p[1] - q[1]) < 8 for q in supports):
                continue
            f = grillage(list(supports) + [p], [load])[0]
            if best is None or f < best[0]:
                best = (f, p)
    return best


def figs(rk, sr, foot, sol):
    fig, axs = plt.subplots(1, 3, figsize=(19, 6.4), sharey=True)
    ys = [i * 0.25 for i in range(-80, 300)]
    for ax in axs:
        ax.fill_between(ys, [under(y) for y in ys], [C.S(y) for y in ys], color="#e8dcc0", alpha=0.7)
        ax.plot(ys, [C.S(y) for y in ys], color="#8a7a50", lw=1.2)
        ax.plot(ys, [under(y) for y in ys], color="#8a7a50", lw=1.2, ls="--")
        ax.add_patch(Rectangle((-20, 6.8), 100, 1.2, color="#1f6b4a", zorder=2))
        ax.set_aspect("equal"); ax.set_ylim(0, 38)
        ax.axhline(KNOB_TOP_MAX, color="#b00020", lw=0.8, ls=":")
        ax.text(0, KNOB_TOP_MAX + 0.3, "botao mais alto 31,0", fontsize=7, color="#b00020")
    # (1) volume RK09L at the design axis
    ax = axs[0]
    ay = VOL[1]
    ax.add_patch(Rectangle((ay - 6.5, BT), 11.35, RK["corpo"], fc="#9aa0a6", ec="k", zorder=4))
    ax.add_patch(Rectangle((ay - 4.5, BT + RK["corpo"]), 9, RK["bucha_topo"] - RK["corpo"], fc="#c8ccd0", ec="k", zorder=4))
    tip = BT + 10 + 12.5
    ax.add_patch(Rectangle((ay - 3, BT + 10), 6, 12.5, fc="#dcdcdc", ec="k", zorder=4))
    ax.add_patch(Rectangle((ay - 3, tip - 7), 6, 7, fc="none", ec="#d46a00", hatch="///", zorder=5))
    ax.add_patch(Rectangle((ay - 3.5, tip - 7), 7, 7, fc="#1a1a1a", ec="k", alpha=0.55, zorder=6))
    ax.text(ay + 5, tip - 4, "knob: base z %.1f, topo <= 31" % (tip - 7), fontsize=7)
    A6.dim(ax, ay + 8, BT, ay + 8, BT + RK["corpo"], "corpo 7,45")
    A6.dim(ax, ay + 12, BT, ay + 12, under(ay), "sob o tampo %.1f" % (under(ay) - BT))
    s = rk["pinos_para_frente(-y)"]
    ax.set_xlim(ay - 22, ay + 30)
    ax.set_title("Volume: RK09L1140 (eixo para cima), corte x = -46\nsobra %.2f mm sob o tampo (pior %.2f); nada muda por fora" % (s["sobra_mm"], min(rk["pinos_para_frente(-y)"]["sobra_mm"], rk["pinos_para_tras(+y)"]["sobra_mm"])), fontsize=9)
    # (2) registers where they are, SRBV, with the plateau
    ax = axs[1]
    ay = REG[1]
    ax.add_patch(Rectangle((ay - 9.35, BT), 19.85, 7.5, fc="#9aa0a6", ec="k", zorder=4))
    ax.add_patch(Rectangle((ay - 4.5, BT + 7.5), 9, 7, fc="#c8ccd0", ec="k", zorder=4))
    ax.add_patch(Rectangle((ay - 3, BT + 14.5), 6, 8, fc="#dcdcdc", ec="k", zorder=4))
    ax.add_patch(Rectangle((ay - 3, BT + 22.5 - 7), 6, 7, fc="none", ec="#d46a00", hatch="///", zorder=5))
    top = 15.8 + 1.0
    ax.add_patch(Rectangle((ay - 9.35 - 2.3, 10.5), 19.85 + 4.6, top - 10.5, fc="none", ec="#8a7a50", ls="--", zorder=3))
    ax.plot([ay - 12, ay + 12.8], [top, top], color="#8a7a50", lw=2)
    A6.dim(ax, ay + 14, C.S(ay), ay + 14, top, "plato +%.1f (EXTERNO)" % sr["altura_da_plataforma_sobre_o_tampo_frente_eixo_fundo"][1])
    A6.dim(ax, ay + 18, BT, ay + 18, BT + 7.5, "corpo 7,5")
    ax.set_xlim(ay - 22, ay + 30)
    ax.set_title("Registros: SRBV170701 onde esta (eixo y 1,5)\ntampo a %.1f mm do corpo; falta %.1f; plato +%.1f (EXTERNO)" % (under(ay) - BT, 15.8 - under(ay), sr["altura_da_plataforma_sobre_o_tampo_frente_eixo_fundo"][1]), fontsize=9)
    # (3) registers in the foot
    ax = axs[2]
    if sol:
        sc, ns, (sx, sy), nr, (rx, ry), gap = sol[0]
        ax.add_patch(Rectangle((sy - 9.35, BT), 19.85, 7.5, fc="#9aa0a6", ec="k", zorder=4))
        ax.add_patch(Rectangle((sy - 4.5, BT + 7.5), 9, 7, fc="#c8ccd0", ec="k", zorder=4))
        ax.add_patch(Rectangle((sy - 3, BT + 14.5), 6, 8, fc="#dcdcdc", ec="k", zorder=4))
        A6.dim(ax, sy + 14, BT, sy + 14, under(sy), "sob o tampo %.1f" % (under(sy) - BT))
    ax.set_xlim(34, 80)
    ax.set_title("Registros no pe da placa (y 48..67)\ntampo mais alto, sem plato", fontsize=9)
    for ax in axs:
        ax.set_xlabel("y (mm)")
    axs[0].set_ylabel("z (mm) do fundo da base")
    fig.tight_layout()
    p = os.path.join(REN, "estudo_a7_cortes.png")
    fig.savefig(p, dpi=120)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(12, 5.6))
    foot_poly = [tuple(q) for q in ENV["placa"]["contorno"]]
    ax.add_patch(Polygon(foot_poly, closed=True, fc="#dfeee5", ec="#1f6b4a", lw=1.5))
    ax.add_patch(Rectangle((-55.75, 24.5), 17, 17, fc="#f4d6d6", ec="#b00020", ls="--"))
    ax.text(-47, 33, "escape do BGA", ha="center", fontsize=8, color="#b00020")
    for (x, y), n in zip(PILLARS, ("H1", "H2", "H3", "H4", "H5")):
        ax.add_patch(Circle((x, y), 3.0, fc="#cfcfcf", ec="k")); ax.text(x + 3.3, y, n, fontsize=7)
    ax.add_patch(Rectangle((-95.6, 55.1), 14.2, 8.6, fc="#e0e0f5", ec="#334", alpha=0.8)); ax.text(-95, 56, "P2 (baixo)", fontsize=7)
    ax.add_patch(Circle((-46, 59.06), 1.0, fc="#e07000")); ax.text(-44.5, 59.5, "LED D401", fontsize=7)
    if sol:
        sc, ns, (sx, sy), nr, (rx, ry), gap = sol[0]
        for nm, (cx, cy), box, col in ((ns, (sx, sy), None, "#9aa0a6"), (nr, (rx, ry), None, "#d9c9a0")):
            pass
        es = dict(boxes_s())[ns]; er = dict(boxes_r())[nr]
        ax.add_patch(Rectangle((sx + es[0], sy + es[2]), es[1] - es[0], es[3] - es[2], fc="#9aa0a6", ec="k", alpha=0.85)); ax.text(sx, sy, "SRBV\n(%s)" % ns, ha="center", va="center", fontsize=8)
        ax.add_patch(Rectangle((rx + er[0], ry + er[2]), er[1] - er[0], er[3] - er[2], fc="#d9c9a0", ec="k", alpha=0.85)); ax.text(rx, ry, "RK09L\n(%s)" % nr, ha="center", va="center", fontsize=8)
    ax.set_xlim(-100, -30); ax.set_ylim(40, 74); ax.set_aspect("equal")
    ax.set_title("Pe da placa: o par (SRBV + RK09L) cabe em planta sem platô? (corpos; H3/H5 fixos; P2 e borda respeitados; sem o LED do anel)", fontsize=9)
    p2 = os.path.join(REN, "estudo_a7_pe_planta.png")
    fig.tight_layout(); fig.savefig(p2, dpi=120); plt.close(fig)
    return [p, p2]


def boxes_s():
    v = []
    for (a, b) in ((-9.35, 10.5), (-10.5, 9.35)):
        v.append(("rot0", (-8.1, 8.1, a, b))); v.append(("rot90", (a, b, -8.1, 8.1)))
    return v


def boxes_r():
    v = []
    for (a, b) in ((-6.5, 4.85), (-4.85, 6.5)):
        v.append(("rk_y", (-6.05, 6.05, a, b))); v.append(("rk_x", (a, b, -6.05, 6.05)))
    return v


def main():
    T0 = V.inicio()
    V.forcar("estudo_a7")
    rk = rk_cut()
    sr = srbv_cut()
    sol, nsol = foot_search()
    sup = PILLARS
    loads = [REG, VOL]
    if sol:
        loads += [sol[0][2], sol[0][4]]
    sag = grillage(sup, loads)
    sag_h2_old = grillage([(-55.5, -7.0), (-40.5, 8.5), (-40.0, 63.5), (-93.0, 52.0), (-75.0, 64.0)], [REG, VOL])
    ex_reg = best_extra(REG, sup)
    ex_vol = best_extra(VOL, sup)
    nums = {"pilar_extra_melhor": {"registros": [round(ex_reg[0], 3), [round(v, 2) for v in ex_reg[1]]] if ex_reg else None, "volume": [round(ex_vol[0], 3), [round(v, 2) for v in ex_vol[1]]] if ex_vol else None},
            "volume_RK09L": rk, "registros_SRBV_no_lugar_de_hoje": sr, "pe_da_placa": {"solucoes_sem_platô": nsol, "melhor": sol[0] if sol else None},
            "flecha_10N_mm": {"registros(-45,25;1,5)": round(sag[0], 3), "volume(-46;48,06)": round(sag[1], 3),
                              "registros_pe": round(sag[2], 3) if sol else None, "volume_pe": round(sag[3], 3) if sol else None},
            "flecha_10N_H2_antigo_mm": [round(x, 3) for x in sag_h2_old],
            "modelo_flecha": "grillage FE, malha 2 mm, E 18000 N/mm2, 1,2 mm, sem torcao, apoios pontuais nos 5 pilares, contorno real; as FFC nao seguram a placa"}
    json.dump(nums, open(os.path.join(OUT, "estudo_a7.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(json.dumps(nums, indent=1, ensure_ascii=False))
    fl = figs(rk, sr, None, sol)
    V.exige(fl + [os.path.join(OUT, "estudo_a7.json")], T0, "estudo_a7")


if __name__ == "__main__":
    main()
