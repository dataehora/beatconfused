"""eTutti Slim — R23SL concept, round 3 (Chat), J's rule of 5 Dec 2026 (12:01):
the boundary between the keyboard area and the rest of the case is the SAME on the left and on the right: the floor of each row
runs to the end of the keyboard area, and there a VERTICAL WALL rises to the upper plane of the case (the blue line P of round 2:
row-1 floor + 0.6 at the front, straight up to row-4 floor + 0.6 at the row-4 riser, horizontal behind).  Steps 2 / 2 / 3 kept.
Knobs on the row-4 axis, centred in the interface area (round 2).

    python etutti/hardware/slim/conceito/scripts/r23_tampo_degraus_c.py

Writes conceito/img/r23c_corte.png (coloured sections + plan with wall heights), r23c_iso.png, r23c_iso_sem.png, r23c_perto.png,
r23c.json.  Colours: blue = upper plane of the case, grey shades = row floors, red = vertical walls.  Concept only.
"""
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import r23_tampo_degraus as D  # noqa: E402
import r23_tampo_degraus_b as B  # noqa: E402

C, L, MB = D.C, D.L, D.MB
OUT = D.OUT
TREAD, RISER_Y, WELL, P = D.TREAD, D.RISER_Y, D.WELL, B.P
COL_PLANE, COL_WALL = "#4f7fbf", "#c0392b"
COL_TREAD = ["#e3e3e3", "#c8c8c8", "#adadad", "#929292"]


def tread_of(y):
    return TREAD[sum(y > ry for ry in RISER_Y)]


def build():
    D.R = P
    C.VOL, C.REG, C.LED_RING = B.VOL, B.REG, B.LED
    return D.build_lid()


def coloured(mesh):
    """colour each cell: floors (horizontal, inside the well) grey by row, vertical faces red, the rest blue"""
    mesh = mesh.compute_normals(cell_normals=True, point_normals=False)
    n = mesh.cell_data["Normals"]
    c = mesh.cell_centers().points
    rgb = np.zeros((mesh.n_cells, 3))
    hexrgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255.0  # noqa: E731
    x0, y0, x1, y1 = WELL
    for i in range(mesh.n_cells):
        x, y, z = c[i]
        inside = x0 - 0.01 <= x <= x1 + 0.01 and y0 - 0.01 <= y <= y1 + 0.01
        if abs(n[i][2]) < 0.3:
            rgb[i] = hexrgb(COL_WALL) if inside else hexrgb("#8a8577")
        elif inside and n[i][2] > 0.9 and abs(z - tread_of(y)) < 0.2:
            rgb[i] = hexrgb(COL_TREAD[TREAD.index(tread_of(y))])
        elif n[i][2] > 0:
            rgb[i] = hexrgb(COL_PLANE)
        else:
            rgb[i] = hexrgb("#8a8577")
    mesh.cell_data["rgb"] = rgb
    return mesh


def shot(meshes, path, cam, label, size=(1800, 1000)):
    import pyvista as pv
    pl = pv.Plotter(off_screen=True, window_size=size)
    pl.set_background("white")
    for m, col in meshes:
        if col == "rgb":
            pl.add_mesh(m, scalars="rgb", rgb=True, smooth_shading=False)
        else:
            pl.add_mesh(m, color=col, smooth_shading=False)
    pl.camera_position = cam
    pl.add_text(label, position="upper_left", font_size=12, color="black")
    pl.show(screenshot=path)
    pl.close()


def figure(path, zb=None, neck=10.0, title=None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, Rectangle
    bot = json.load(open(os.path.join(D.SLIM, "estudos", "botao", "botao.json"), encoding="utf-8"))
    if zb is None:
        zb = {f["fileira"]: f["base_da_cabeca_repouso_z"] for f in bot["por_fileira"]}
    fig = plt.figure(figsize=(17, 15))
    gs = fig.add_gridspec(3, 4, height_ratios=[1.15, 1.0, 1.25])
    # --- 1. longitudinal section on the side wall of the well (x = well edge, left or right: the same)
    ax = fig.add_subplot(gs[0, :])
    ys = np.linspace(C.FRONT, C.BACK, 1500)
    ax.plot(ys, [C.H(y) + C.OFF for y in ys], color="#999", lw=1, ls="--", label="tampo A11 (referência)")
    yw = np.linspace(WELL[1], WELL[3], 1500)
    ax.fill_between(yw, [tread_of(y) for y in yw], [P(y) for y in yw], color=COL_WALL, alpha=0.55, label="parede vertical da borda do teclado (esq. e dir.)")
    ax.plot(ys, [P(y) for y in ys], color=COL_PLANE, lw=2.2, label="plano superior do case (fora do teclado)")
    for r in range(4):
        ya = WELL[1] if r == 0 else RISER_Y[r - 1]
        yb = WELL[3] if r == 3 else RISER_Y[r]
        ax.add_patch(Rectangle((ya, TREAD[r] - 1.5), yb - ya, 1.5, fc=COL_TREAD[r], ec="#333"))
        y = L.ROW_Y[r]
        ax.add_patch(Rectangle((y - neck / 2, TREAD[r]), neck, zb[r + 1] - TREAD[r], fc="#eee", ec="#999", alpha=0.7))
        ax.add_patch(Rectangle((y - 7.5, zb[r + 1]), 15, 3.8, fc="#f6f3ec", ec="#888", alpha=0.7))
        ax.text((ya + yb) / 2, TREAD[r] - 2.6, "piso fileira %d  z %.2f" % (r + 1, TREAD[r]), ha="center", fontsize=8)
        for yy in (ya + 0.01, yb - 0.01):
            h = P(yy) - TREAD[r]
            ax.annotate("%.1f" % h, (yy, TREAD[r] + h / 2), fontsize=8, color=COL_WALL, ha="center", fontweight="bold",
                        bbox=dict(fc="white", ec="none", pad=0.5))
    ax.axvline(WELL[1], color="#333", lw=0.8, ls=":")
    ax.axvline(WELL[3], color="#333", lw=0.8, ls=":")
    ax.text(WELL[1], 31, "início da área\ndo teclado y %.0f" % WELL[1], fontsize=8, ha="center")
    ax.text(WELL[3], 31, "fim da área\ndo teclado y %.0f" % WELL[3], fontsize=8, ha="center")
    ax.set_xlim(C.FRONT - 2, C.BACK + 2)
    ax.set_ylim(8, 34)
    ax.set_aspect("equal")
    ax.set_xlabel("y (mm, para trás)")
    ax.set_ylabel("z (mm)")
    ax.legend(loc="upper left", fontsize=8)
    ax.set_title("1. Corte em y na borda lateral do teclado: altura da parede vertical (mm, em vermelho) no começo e no fim de cada piso", fontsize=10)
    ax.grid(alpha=0.2)
    # --- 2. transverse sections (x) through each row centre
    for r in range(4):
        ax = fig.add_subplot(gs[1, r])
        y = L.ROW_Y[r]
        pz, tz = P(y), TREAD[r]
        ax.fill_between([C.LEFT, WELL[0]], [C.SPLIT] * 2, [pz] * 2, color=COL_PLANE, alpha=0.25)
        ax.plot([C.LEFT, WELL[0]], [pz, pz], color=COL_PLANE, lw=2.2)
        ax.plot([WELL[2], C.RIGHT], [pz, pz], color=COL_PLANE, lw=2.2)
        ax.fill_between([WELL[2], C.RIGHT], [C.SPLIT] * 2, [pz] * 2, color=COL_PLANE, alpha=0.25)
        ax.plot([WELL[0], WELL[0]], [tz, pz], color=COL_WALL, lw=3)
        ax.plot([WELL[2], WELL[2]], [tz, pz], color=COL_WALL, lw=3)
        ax.plot([WELL[0], WELL[2]], [tz, tz], color="#333", lw=2)
        for kk in [k for rr, k, x, yy in C.key_xy() if rr == r]:
            x = L.ROW_X0[r] + L.P * kk
            ax.add_patch(Rectangle((x - neck / 2, tz), neck, zb[r + 1] - tz, fc="#eee", ec="#999"))
            ax.add_patch(Rectangle((x - 7.5, zb[r + 1]), 15, 3.8, fc="#f6f3ec", ec="#888"))
        if r == 3:
            for c in (B.VOL, B.REG):
                ax.add_patch(Rectangle((c[0] - 8, C.KNOB_Z), 16, 7.5, fc="#333", ec="k"))
        ax.text(WELL[0] - 2, (tz + pz) / 2, "%.1f" % (pz - tz), color=COL_WALL, ha="right", fontsize=9, fontweight="bold")
        ax.set_xlim(C.LEFT - 2, C.RIGHT + 2)
        ax.set_ylim(7, 34)
        ax.set_title("2.%d Corte em x no eixo da fileira %d (y %.1f): plano %.2f, piso %.2f" % (r + 1, r + 1, y, pz, tz), fontsize=8)
        ax.set_aspect(2.5)
        ax.tick_params(labelsize=7)
        ax.grid(alpha=0.2)
    # --- 3. plan
    ax = fig.add_subplot(gs[2, :])
    ax.add_patch(Rectangle((C.LEFT, C.FRONT), C.RIGHT - C.LEFT, C.BACK - C.FRONT, fc=COL_PLANE, alpha=0.35, ec="#333", lw=1.5))
    bands = [(WELL[1], RISER_Y[0]), (RISER_Y[0], RISER_Y[1]), (RISER_Y[1], RISER_Y[2]), (RISER_Y[2], WELL[3])]
    for r, (ya, yb) in enumerate(bands):
        ax.add_patch(Rectangle((WELL[0], ya), WELL[2] - WELL[0], yb - ya, fc=COL_TREAD[r], ec="#333"))
        ax.text(WELL[2] - 2, (ya + yb) / 2, "piso %d  z %.2f" % (r + 1, TREAD[r]), ha="right", va="center", fontsize=8)
    ax.add_patch(Rectangle((WELL[0], WELL[1]), WELL[2] - WELL[0], WELL[3] - WELL[1], fc="none", ec=COL_WALL, lw=3))
    for r, k, x, y in C.key_xy():
        ax.add_patch(Circle((x, y), 7.5, fc="#f6f3ec", ec="#777", lw=0.6))
    for c, t in ((B.VOL, "volume"), (B.REG, "registros")):
        ax.add_patch(Circle(c, 8, fc="#333", ec="k"))
        ax.text(c[0], c[1] - 11, "%s (%.0f; %.2f)" % (t, c[0], c[1]), ha="center", fontsize=8)
    ax.add_patch(Circle(B.LED, 1.5, fc="#f4c20d", ec="k"))
    ax.axhline(L.ROW_Y[3], color="#d84315", lw=0.8, ls="-.")
    ax.text(C.LEFT + 2, C.FRONT + 3, "plano superior do case (azul): z %.2f na frente, sobe até z %.2f em y %.1f, horizontal atrás" % (P(WELL[1]), P(RISER_Y[2]), RISER_Y[2]), fontsize=8)
    ax.text((C.LEFT + B.X_SPLIT) / 2, 64, "área de interface (centro x %.0f)" % B.X_IF, ha="center", fontsize=8)
    ax.set_xlim(C.LEFT - 3, C.RIGHT + 3)
    ax.set_ylim(C.FRONT - 3, C.BACK + 3)
    ax.set_aspect("equal")
    ax.set_title("3. Planta: área do teclado (pisos em cinza, parede vertical em vermelho) dentro do plano superior (azul)", fontsize=10)
    ax.tick_params(labelsize=7)
    fig.suptitle(title or "eTutti Slim R23SL rodada 3: a borda do teclado é igual à esquerda e à direita; pisos até o fim da área do teclado, parede vertical até o plano superior", fontsize=12)
    fig.tight_layout()
    fig.savefig(path, dpi=110)


def main():
    t0 = time.time()
    lid = build()
    ok, n = lid.val().isValid(), len(lid.val().Solids())
    lid_m = coloured(D.tomesh(lid, "lidc"))
    dark_m = D.tomesh(D.risers_dark(), "darkc")
    pipe_m = D.tomesh(C.cyl(B.LED[0], B.LED[1], C.BOARD_BOT + C.BOARD_T + 1.0, P(B.LED[1]) - 0.05, 2.9), "pipec")
    base = B.scene(lid_m, dark_m, pipe_m)
    base[0] = (lid_m, "rgb")
    base_nb = B.scene(lid_m, dark_m, pipe_m, with_buttons=False)
    base_nb[0] = (lid_m, "rgb")
    iso = [(-175, -150, 165), (30, 28, 8), (0, 0, 1)]
    lab = "R23SL rodada 3: azul = plano superior, cinza = pisos, vermelho = paredes"
    files = []
    for tag, m, cam in (("iso", base, iso), ("iso_sem", base_nb, iso), ("perto", base_nb, [(-20, -95, 70), (10, 25, 15), (0, 0, 1)]),
                        ("perto_dir", base_nb, [(175, -80, 70), (110, 25, 15), (0, 0, 1)])):
        f = os.path.join(OUT, "r23c_%s.png" % tag)
        shot(m, f, cam, lab)
        files.append(f)
    f = os.path.join(OUT, "r23c_corte.png")
    figure(f)
    files.append(f)
    walls = {}
    for r in range(4):
        ya = WELL[1] if r == 0 else RISER_Y[r - 1]
        yb = WELL[3] if r == 3 else RISER_Y[r]
        walls["fileira%d" % (r + 1)] = [round(P(ya + 0.01) - TREAD[r], 2), round(P(yb - 0.01) - TREAD[r], 2)]
    nums = {"parede_lateral_mm_inicio_fim_de_cada_piso": walls, "parede_frente_mm": round(P(WELL[1]) - TREAD[0], 2), "parede_tras_mm": round(P(WELL[3]) - TREAD[3], 2),
            "plano": {"z_frente": round(P(WELL[1]), 2), "z_horizontal": round(P(WELL[3]), 2), "sobe_ate_y": RISER_Y[2]}, "tampo_valido": ok, "tampo_solidos": n}
    json.dump(nums, open(os.path.join(OUT, "r23c.json"), "w"), indent=1)
    print(json.dumps(nums))
    for f in files:
        print("gravado", f, os.path.getmtime(f) >= t0)
    return 0 if ok and n == 1 else 2


if __name__ == "__main__":
    sys.exit(main())
