"""eTutti Slim — R23SL concept, round 2 (Chat), with J's decisions of 5 Dec 2026:
  1. thin frame: the rim round the keyboard is only BEAD above the tread of each row (stepped like the treads), and the
     top of the case behind row 4 is HORIZONTAL again;
  2. the interface plane is continuous with the frame: it starts level with the front frame (row 1 tread + BEAD), rises in a
     straight line to the row-4 tread + BEAD at the row-4 riser and is horizontal from there to the back, like the frame;
  3. steps kept as they are (2 / 2 / 3 mm);
  4. knobs on the row-4 axis (y 48.06), the pair centred on the interface area (x from the case's left face to the frame).

    python etutti/hardware/slim/conceito/scripts/r23_tampo_degraus_b.py

Writes conceito/img/r23b_{iso,iso_sem,perto,topo,lado,corte}.png and r23b.json.  Concept only (case/, pcb/, SPEC untouched).
"""
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import r23_tampo_degraus as D  # noqa: E402

C, L, MB, cq = D.C, D.L, D.MB, D.cq
OUT = D.OUT
BEAD = 0.6
TREAD = D.TREAD
RISER_Y = D.RISER_Y
WELL = D.WELL
FRAME_W = 3.0
X_SPLIT = WELL[0] - FRAME_W                                  # -22.0: interface plane to the left, stepped frame to the right
Y_UP0, Y_UP1 = WELL[1], RISER_Y[2]                           # the interface plane rises between these y
KNOB_SPACING = 26.0
X_IF = ((C.LEFT + X_SPLIT) / 2)                              # centre of the interface area (-60.0)
Y4 = L.ROW_Y[3]
VOL = (X_IF - KNOB_SPACING / 2, Y4)
REG = (X_IF + KNOB_SPACING / 2, Y4)
LED = (REG[0] + 13.0, Y4)


def _edges(z, y):
    if y < C.FRONT + 4:
        t = (C.FRONT + 4 - y) / 4
        z -= 1.2 * (1 - math.sqrt(max(0, 1 - t * t)))
    if y > C.BACK - 6:
        t = (y - (C.BACK - 6)) / 6
        z -= 2.0 * (1 - math.sqrt(max(0, 1 - t * t)))
    return z


def P(y):
    """interface plane"""
    a, b = TREAD[0] + BEAD, TREAD[3] + BEAD
    t = min(1.0, max(0.0, (y - Y_UP0) / (Y_UP1 - Y_UP0)))
    return _edges(a + (b - a) * t, y)


def tread_of(y):
    return TREAD[sum(y > ry for ry in RISER_Y)]


def Q(y):
    """stepped frame (right of X_SPLIT): bead over the tread of the band"""
    return _edges(tread_of(y) + BEAD, y)


def profile_steps(fn, z_min, inset):
    """like case.profile_solid but with exact vertical risers"""
    y0, y1 = C.FRONT + inset, C.BACK - inset
    ys = sorted(set([y0 + (y1 - y0) * i / 300 for i in range(301)] + [ry - 0.001 for ry in RISER_Y] + [ry + 0.001 for ry in RISER_Y]))
    pts = [(y, fn(y)) for y in ys] + [(y1, z_min), (y0, z_min)]
    prof = cq.Workplane("YZ").workplane(offset=C.LEFT - 1).polyline(pts).close().extrude(C.RIGHT - C.LEFT + 2)
    return prof.intersect(C.plan(inset, z_min - 1, 60))


def half(solid, left):
    return solid.intersect(C.box(-300 if left else X_SPLIT, -100, -10, X_SPLIT if left else 400, 200, 100))


def build_lid():
    C.VOL, C.REG, C.LED_RING = VOL, REG, LED
    sk = D.SKIN
    outer = half(profile_steps(P, C.SPLIT, 0), True).union(half(profile_steps(Q, C.SPLIT, 0), False))
    inner = half(profile_steps(lambda y: P(y) - sk, C.SPLIT, C.WALL), True).union(half(profile_steps(lambda y: Q(y) - sk, C.SPLIT, C.WALL), False))
    lid = outer.cut(inner).cut(C.plan(0, -1, C.SPLIT + 1))
    # walls under the step between the interface plane and the stepped frame (x = X_SPLIT)
    wall = C.box(X_SPLIT - sk, C.FRONT + C.WALL, C.SPLIT, X_SPLIT, C.BACK - C.WALL, 60).intersect(outer)
    wall = wall.cut(profile_steps(lambda y: min(P(y), Q(y)) - sk, 0.0, 0))
    lid = lid.union(wall)
    bands = D.bands()
    for r, (ya, yb) in enumerate(bands):
        lid = lid.cut(D.well_rect(0, TREAD[r], 60).intersect(C.box(-200, ya, 0, 300, yb, 80)))
    for r, (ya, yb) in enumerate(bands):
        band = C.box(-200, ya, 0, 300, yb, 80)
        lid = lid.union(D.well_rect(0, TREAD[r] - sk, TREAD[r]).intersect(band))
        ring = D.well_rect(sk, TREAD[r] - sk, TREAD[r] + BEAD + 5).cut(D.well_rect(0, TREAD[r] - sk - 1, 61))
        lid = lid.union(ring.intersect(band).intersect(outer))
    for r in range(3):
        lid = lid.union(D.well_rect(0, TREAD[r] - sk, TREAD[r + 1]).intersect(C.box(-200, RISER_Y[r] - sk, 0, 300, RISER_Y[r], 80)))
    for r, k, x, y in C.key_xy():
        lid = lid.union(C.cyl(x, y, L.HOUSING_TOP[r] + 0.3, TREAD[r] - sk + 0.05, 20.0))
    for r, k, x, y in C.key_xy():
        lid = lid.cut(C.cyl(x, y, L.HOUSING_TOP[r] - 1.0, TREAD[r] + 3, C.KEY_HOLE_D))
    for c, d in ((REG, C.REG_HOLE_D), (VOL, C.VOL_HOLE_D), (LED, C.LED_HOLE_D)):
        lid = lid.cut(C.cyl(c[0], c[1], C.SPLIT - 0.5, P(c[1]) + 5, d))
    for (tx0, ty0, tx1, ty1, tw, ang) in C.marks():
        zt = P((ty0 + ty1) / 2)
        ln = ((tx1 - tx0) ** 2 + (ty1 - ty0) ** 2) ** 0.5
        tk = C.box(-ln / 2, -tw / 2, zt - C.MARK_DEPTH, ln / 2, tw / 2, zt + 1.0).rotate((0, 0, 0), (0, 0, 1), ang).translate(((tx0 + tx1) / 2, (ty0 + ty1) / 2, 0))
        lid = lid.cut(tk)
    return lid


def scene(lid_m, dark_m, pipe_m, with_buttons=True):
    import trimesh
    sc = trimesh.load(MB.GLB, file_type="gltf", force="scene")
    old = {"vol": (-80.0, 55.5), "reg": (-51.5, 55.5), "led": (-38.5, 55.5)}
    new = {"vol": VOL, "reg": REG, "led": LED}
    groups = {"vol": ["mesh283", "mesh284", "mesh122"], "reg": ["mesh281", "mesh282", "mesh123", "mesh138"], "led": ["mesh57"]}
    shift = {n: (new[k][0] - old[k][0], new[k][1] - old[k][1], 0.0) for k, ns in groups.items() for n in ns}
    out = [(lid_m, (0.86, 0.84, 0.80)), (dark_m, D.RISER_COL), (pipe_m, (0.95, 0.85, 0.40))]
    for name in sc.graph.nodes_geometry:
        if name in ("mesh279", "mesh280"):
            continue
        T, gname = sc.graph[name]
        g = sc.geometry[gname].copy()
        g.apply_transform(T)
        v = np.asarray(g.vertices)
        g.vertices = np.column_stack([v[:, 2], v[:, 0], v[:, 1]]) + np.array(shift.get(name, (0, 0, 0)))
        try:
            c = np.asarray(g.visual.material.baseColorFactor[:3], dtype=float)
            col = tuple(c / 255.0 if c.max() > 1.0 else c)
        except Exception:  # noqa: BLE001
            col = (0.8, 0.8, 0.8)
        out.append((MB.to_pv(g), col))
    return out + (MB.buttons() if with_buttons else [])


def corte(path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    bot = json.load(open(os.path.join(D.SLIM, "estudos", "botao", "botao.json"), encoding="utf-8"))
    zb = {f["fileira"]: f["base_da_cabeca_repouso_z"] for f in bot["por_fileira"]}
    ys = np.linspace(C.FRONT, C.BACK, 1200)
    fig, ax = plt.subplots(figsize=(15, 5.2))
    ax.plot(ys, [C.H(y) + C.OFF for y in ys], color="#999", lw=1.2, ls="--", label="tampo A11 (rampa lisa)")
    ax.plot(ys, [P(y) for y in ys], color="#1565c0", lw=1.5, label="plano da interface (x < %.0f)" % X_SPLIT)
    ax.plot(ys, [Q(y) for y in ys], color="#5d4037", lw=1.5, label="friso / borda em degraus (lado direito e atrás)")
    ax.plot(ys, [tread_of(y) if WELL[1] <= y <= WELL[3] else np.nan for y in ys], color="#1b1b1b", lw=2.2, label="piso das fileiras")
    for r in range(4):
        y, z0 = L.ROW_Y[r], zb[r + 1]
        ax.add_patch(plt.Rectangle((y - 5, TREAD[r]), 10, z0 - TREAD[r], fc="#ddd", ec="#777"))
        ax.add_patch(plt.Rectangle((y - 7.5, z0), 15, 3.8, fc="#f6f3ec", ec="k"))
        ax.text(y, z0 + 4.4, "fileira %d: piso %.2f" % (r + 1, TREAD[r]), ha="center", fontsize=8)
    ax.add_patch(plt.Rectangle((Y4 - 8, C.KNOB_Z), 16, 7.5, fc="#333", ec="k", alpha=0.35))
    ax.text(Y4 + 10, C.KNOB_Z + 3, "knobs na linha\nda fileira 4", fontsize=8)
    ax.axhline(C.SPLIT, color="#bbb", lw=0.8)
    ax.set_xlim(C.FRONT - 2, C.BACK + 2)
    ax.set_ylim(6, 38)
    ax.set_aspect("equal")
    ax.set_xlabel("y (mm, para trás)")
    ax.set_ylabel("z (mm)")
    ax.legend(loc="upper left", fontsize=8)
    ax.set_title("R23SL rodada 2: friso fino (%.1f mm sobre o piso), plano da interface contínuo, traseira horizontal depois da fileira 4" % BEAD, fontsize=10)
    ax.grid(alpha=0.2)
    fig.tight_layout()
    fig.savefig(path, dpi=120)


def main():
    t0 = time.time()
    lid = build_lid()
    ok = lid.val().isValid()
    n = len(lid.val().Solids())
    lid_m = D.tomesh(lid, "lidb")
    dark_m = D.tomesh(D.risers_dark(), "darkb")
    pipe_m = D.tomesh(C.cyl(LED[0], LED[1], C.BOARD_BOT + C.BOARD_T + 1.0, P(LED[1]) - 0.05, 2.9), "pipeb")
    iso = [(-175, -150, 165), (30, 28, 8), (0, 0, 1)]
    m = scene(lid_m, dark_m, pipe_m)
    lab = "R23SL rodada 2: friso fino, plano continuo, knobs na fileira 4"
    files = []
    for tag, cam, kw in (("iso", iso, {}), ("topo", [(25, 26, 300), (25, 26, 0), (0, 1, 0)], {"parallel": 70}),
                         ("perto", [(-20, -95, 70), (10, 25, 15), (0, 0, 1)], {}),
                         ("lado", [(400, 26, 18), (25, 26, 18), (0, 0, 1)], {"parallel": 40})):
        f = os.path.join(OUT, "r23b_%s.png" % tag)
        D.shot(m, f, cam, label=lab, **kw)
        files.append(f)
    f = os.path.join(OUT, "r23b_iso_sem.png")
    D.shot(scene(lid_m, dark_m, pipe_m, with_buttons=False), f, iso, label=lab + " (sem botoes)")
    files.append(f)
    f = os.path.join(OUT, "r23b_corte.png")
    corte(f)
    files.append(f)
    nums = {"friso_mm": BEAD, "piso_z": TREAD, "plano_interface": {"z_frente": TREAD[0] + BEAD, "z_tras": TREAD[3] + BEAD, "sobe_de_y": Y_UP0, "ate_y": Y_UP1,
            "inclinacao_graus": round(math.degrees(math.atan((TREAD[3] - TREAD[0]) / (Y_UP1 - Y_UP0))), 2)},
            "degrau_maximo_plano_vs_friso_mm": round(max(P(y) - Q(y) for y in np.linspace(WELL[1], WELL[3], 2000)), 2),
            "tampo_max_z": round(max(max(P(y), Q(y)) for y in np.linspace(C.FRONT, C.BACK, 2000)), 2), "A11_max_z": 22.0,
            "area_interface_x": [C.LEFT, X_SPLIT], "centro_interface_x": X_IF, "volume": VOL, "registros": REG, "led": LED,
            "plano_z_knobs": round(P(Y4), 2), "bucha_SRBV_topo": C.BUSH_TOP, "bucha_RK117_topo": C.VOL_BUSH_TOP, "knob_z": [C.KNOB_Z, C.KNOB_Z + 7.5],
            "tampo_valido": ok, "tampo_solidos": n}
    json.dump(nums, open(os.path.join(OUT, "r23b.json"), "w"), indent=1)
    print(json.dumps(nums))
    for f in files:
        print("gravado", f, os.path.getmtime(f) >= t0)
    return 0 if ok and n == 1 else 2


if __name__ == "__main__":
    sys.exit(main())
