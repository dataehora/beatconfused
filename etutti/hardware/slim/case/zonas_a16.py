"""eTutti Slim (SPEC R27SL item 1, session A16 stage 1): map of what is FREE on the tray: (a) under the rulers (between the keys, where the ruler's underside has no parts), (b) in the strips between/around the rows
(where a pillar could go up to the shell's roof).  Read from the model's numbers (layout_slim, case.py, pcb/regua/posicao_regua.json), nothing typed.

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/rodar_verificado.py --arquivos etutti/hardware/slim/case/out/zonas_a16.json,etutti/hardware/slim/case/renders/a16_zonas_livres.png -- "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/case/zonas_a16.py

Rules used (all in mm):
  * ruler underside: the TMAG5253 + caps (v 3.55..5.05, u key-3 .. key+1.5), the switch post D5.2 and the two pegs D1.7 at u +-5.08 (+0.85) hang below the ruler; BETWEEN two keys the underside is bare for
    u_key + 5.93 .. u_next - 5.93 (6.64 mm wide), all across v (the rails are at |v| 6.0..7.5);
  * a crossbeam is a rib of the tray along y, v -6.0 .. +6.0 (between the rails, joined to both), CB_W wide in x, from the floor up to the ruler's bottom face minus CB_GAP;
  * a pillar needs a D5 column from the floor top (1.6) up to the underside of the shell's roof: outside every ruler (+0.4), outside the main board / battery zone (x < -20) and the FFC cables, 2.5 mm clear of the
    rim and of the T towers (D5 + 2).
"""
import json
import os
import sys

import numpy as np
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
HW = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, HW)
import case as C  # noqa: E402
import layout_slim as L  # noqa: E402
import verificacao as V  # noqa: E402

OUT = os.path.join(HERE, "out")
REN = os.path.join(HERE, "renders")
CB_W, CB_GAP, CB_V = 4.0, 0.1, 6.0            # crossbeam: width along x, clearance to the ruler, half-length across (rail inner face)
PILLAR_D = 5.0
X0, X1 = C.LEFT + C.WALL + C.GAP, C.RIGHT - C.WALL - C.GAP
Y0, Y1 = C.FRONT + C.WALL + C.GAP, C.BACK - C.WALL - C.GAP
STEP = 0.25


def crossbeams():
    out = []
    for r in range(4):
        x0r = L.ROW_X0[r] - L.U_KEY1
        h = L.RULER_BOT[r] - CB_GAP - L.FLOOR_T
        for k in range(L.NKEYS - 1):
            u = L.U_KEY1 + L.P * k + L.P / 2
            out.append({"fileira": r + 1, "entre_teclas": [k + 1, k + 2], "x": round(x0r + u, 3), "y0": round(L.ROW_Y[r] - CB_V, 3), "y1": round(L.ROW_Y[r] + CB_V, 3), "largura_x": CB_W, "altura": round(h, 2)})
    return out


def roof_z(x, y):
    """underside of the shell's roof over (x, y): the keyboard well's slab (TREAD - 1.5) inside C.AREA, the inclined skin outside it"""
    ax0, ay0, ax1, ay1 = C.AREA
    if ax0 <= x <= ax1 and ay0 <= y <= ay1:
        return C.tread_of(y) - C.SKIN
    return C.S(y) - C.SKIN


def free_raster():
    xs = np.arange(X0, X1 + STEP, STEP)
    ys = np.arange(Y0, Y1 + STEP, STEP)
    XX, YY = np.meshgrid(xs, ys)
    free = np.ones_like(XX, dtype=bool)
    free &= (XX > X0 + 2.5) & (XX < X1 - 2.5) & (YY > Y0 + 2.5) & (YY < Y1 - 2.5)          # 1.2 rim + 1.3
    free &= XX > -20.0                                                                    # main board, battery, FFC cables, knobs
    for r in range(4):                                                                    # the rulers (and their rails, guides, M2)
        x0r = L.ROW_X0[r] - L.U_KEY1
        free &= ~((XX > x0r - 0.4) & (XX < x0r + L.RULER_L + 0.4) & (np.abs(YY - L.ROW_Y[r]) < L.RULER_W / 2 + 0.4))
    for (tx, ty) in C.T_SCREWS:                                                           # towers D5 + boss D6 + 2
        free &= ((XX - tx) ** 2 + (YY - ty) ** 2) > (C.BOSS_D / 2 + PILLAR_D / 2 + 1.5) ** 2
    return xs, ys, free


def pick_sites(xs, ys, free, rmin=PILLAR_D / 2 + 0.4):
    """greedy: the free point with the biggest clearance (>= rmin), then others at least 22 mm from the chosen ones"""
    edt = ndimage.distance_transform_edt(free) * STEP
    cand = np.argwhere(edt >= rmin)
    order = np.argsort(-edt[cand[:, 0], cand[:, 1]])
    chosen = []
    for k in order:
        j, i = cand[k]
        p = (xs[i], ys[j])
        if all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 > 22.0 ** 2 for q in chosen):
            chosen.append(p)
    return edt, chosen


def main():
    T0 = V.inicio()
    xs, ys, free = free_raster()
    edt, sites = pick_sites(xs, ys, free)
    lab, n = ndimage.label(free)
    zonas = []
    for i in range(1, n + 1):
        jj, ii = np.where(lab == i)
        area = len(jj) * STEP * STEP
        if area < 20.0:
            continue
        zonas.append({"x": [round(float(xs[ii].min()), 1), round(float(xs[ii].max()), 1)], "y": [round(float(ys[jj].min()), 1), round(float(ys[jj].max()), 1)], "area_mm2": round(area, 0),
                      "maior_disco_livre_d": round(float(edt[jj, ii].max()) * 2, 1)})
    # the gap between two rulers (in y): 1.0 mm
    gap = L.D - L.RULER_W
    cbs = crossbeams()
    sit = [{"x": round(float(x), 1), "y": round(float(y), 1), "d_livre": round(float(edt[int(np.argmin(abs(ys - y))), int(np.argmin(abs(xs - x)))] * 2), 1), "teto_z": round(roof_z(x, y), 2), "altura_do_pilar": round(roof_z(x, y) - L.FLOOR_T, 2)} for x, y in sites]
    res = {"vao_entre_reguas_y_mm": round(gap, 3), "travessas": {"n": len(cbs), "lista": cbs, "largura_x": CB_W, "folga_a_regua": CB_GAP,
                                                              "vao_livre_entre_teclas_u": round(L.P - 2 * (L.PEG_DX + 0.85), 2)},
           "zonas_livres_para_pilar": zonas, "pilares_possiveis": sit}
    V.forcar("zonas_a16")
    json.dump(res, open(os.path.join(OUT, "zonas_a16.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    desenho(xs, ys, free, cbs, sit)
    print(json.dumps({k: v for k, v in res.items() if k != "travessas"}, indent=1, ensure_ascii=False))
    print("travessas:", len(cbs), "de", CB_W, "mm; vao entre reguas", round(gap, 2), "mm")
    V.exige([os.path.join(OUT, "zonas_a16.json"), os.path.join(REN, "a16_zonas_livres.png")], T0, "zonas_a16")


def desenho(xs, ys, free, cbs, sit):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, Rectangle
    fig, ax = plt.subplots(figsize=(19, 8.2))
    ax.add_patch(Rectangle((X0, Y0), X1 - X0, Y1 - Y0, fc="#fafafa", ec="#1565c0", lw=1.0, ls="--"))
    ax.imshow(np.where(free, 1.0, np.nan), extent=(xs[0] - STEP / 2, xs[-1] + STEP / 2, ys[0] - STEP / 2, ys[-1] + STEP / 2), origin="lower", cmap="Greens", vmin=0, vmax=2, alpha=0.5, zorder=1)
    for r in range(4):
        x0r = L.ROW_X0[r] - L.U_KEY1
        ax.add_patch(Rectangle((x0r, L.ROW_Y[r] - L.RULER_W / 2), L.RULER_L, L.RULER_W, fc="#fff3e0", ec="#ef6c00", lw=0.9, zorder=2))
        for sgn in (-1, 1):
            ya = L.ROW_Y[r] + sgn * 6.0 if sgn > 0 else L.ROW_Y[r] - 7.5
            ax.add_patch(Rectangle((x0r + L.M2_ENDS[0], ya), L.M2_ENDS[1] - L.M2_ENDS[0], 1.5, fc="#8d6e63", ec="none", zorder=3))
        ax.text(x0r + 2, L.ROW_Y[r] + 8.0, "r\u00e9gua %d (base z %.1f)" % (r + 1, L.RULER_BOT[r]), fontsize=7, color="#bf360c")
        for k in range(L.NKEYS):
            ax.add_patch(Circle((L.ROW_X0[r] + L.P * k, L.ROW_Y[r]), 2.6, fc="none", ec="#6d4c41", lw=0.6, zorder=3))
    for c in cbs:
        ax.add_patch(Rectangle((c["x"] - c["largura_x"] / 2, c["y0"]), c["largura_x"], c["y1"] - c["y0"], fc="#c62828", ec="#b71c1c", lw=0.5, zorder=4))
    for (tx, ty) in C.T_SCREWS:
        ax.add_patch(Circle((tx, ty), C.TOWER_D / 2, fc="#8e24aa55", ec="#8e24aa", zorder=4))
    ax.add_patch(Circle(C.TP, C.TOWER_D / 2, fc="#c6280055", ec="#c62800", zorder=4))
    ax.add_patch(Rectangle((X0, Y0), -20 - X0, Y1 - Y0, fc="#2e7d3222", ec="#2e7d32", lw=0.8, zorder=2))
    ax.text(-98, 30, "placa principal, bateria, cabos FFC\n(fora dos mapas de pilar)", fontsize=8, color="#2e7d32")
    for s in sit:
        ax.add_patch(Circle((s["x"], s["y"]), PILLAR_D / 2, fc="#1b5e20", ec="k", zorder=5))
        ax.text(s["x"] + 3.2, s["y"] + 0.5, "P (%.0f;%.0f) h%.1f" % (s["x"], s["y"], s["altura_do_pilar"]), fontsize=7, color="#1b5e20", zorder=6)
    ax.set_xlim(C.LEFT - 3, C.RIGHT + 3)
    ax.set_ylim(C.FRONT - 3, C.BACK + 3)
    ax.set_aspect("equal")
    ax.set_title("A16 \u2013 zonas livres da bandeja (planta de cima): verde = livre para pilar; vermelho = travessas entre as teclas (%d); marrom = trilhos; c\u00edrculos = eixos das teclas; "
                 "v\u00e3o entre r\u00e9guas = %.1f mm" % (len(cbs), L.D - L.RULER_W), fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(REN, "a16_zonas_livres.png"), dpi=105)
    plt.close(fig)


if __name__ == "__main__":
    main()
