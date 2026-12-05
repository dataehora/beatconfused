"""eTutti Slim — R23SL concept (Chat): accordion-style upper case.  Knobs stay where A11 put them (y 55.5).

    python etutti/hardware/slim/conceito/scripts/r23_tampo_degraus.py

Keyboard area: a WELL framed by a rim; inside, one flat TREAD per row with a vertical RISER half-way between rows
(steps 2 / 2 / 3 mm, the switch housings' own steps), like the fingerboard of a bayan.  Tread top = housing top + 3.16 (the
A11 lid over the row centre: rows 14.01 / 16.01 / 18.01 / 21.01), skin 1.5, per-key ceiling discs and D11 holes as in case.py.
Rim + interface: ONE inclined plane, z = Z_RIM0 + SLOPE * y (1.5 above the tread at rows 1 and 4, slope 8.3 deg), that frames the
well and continues to the left as the interface surface (knobs, LED, marks).  Rounded front/back edges as the A11 lid.
Everything else (base, board, rulers, switches, knobs) comes from case/montagem/conjunto.glb; the knobs are lifted to clear the plane.
Writes conceito/img/r23_degraus_{iso,iso_sem,topo,corte}.png and conceito/img/r23_degraus.json.  Concept only.
"""
import json
import math
import os
import sys
import time

import numpy as np
import pyvista as pv
import trimesh

HERE = os.path.dirname(os.path.abspath(__file__))
SLIM = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(SLIM, "conceito", "img")
sys.path.insert(0, os.path.join(SLIM, "case"))
sys.path.insert(0, HERE)
import case as C  # noqa: E402
import layout_slim as L  # noqa: E402
import montado_botoes as MB  # noqa: E402

cq = C.cq
TREAD = [h + 3.16 for h in L.HOUSING_TOP]                   # 14.01 16.01 18.01 21.01
RISER_Y = [(L.ROW_Y[r] + L.ROW_Y[r + 1]) / 2 for r in range(3)]
SKIN = 1.5
RIM_ABOVE = 1.5
SLOPE = (TREAD[3] - TREAD[0]) / L.ROW_Y[3]
Z_RIM0 = TREAD[0] + RIM_ABOVE
WELL = (-19.0, -11.0, 142.0, 59.0)                          # x0 y0 x1 y1: key heads +- ~3.5 mm
WELL_R = 4.0
RISER_COL = (0.22, 0.21, 0.20)


def R(y):
    z = Z_RIM0 + SLOPE * y
    if y < C.FRONT + 4:
        t = (C.FRONT + 4 - y) / 4
        z -= 1.2 * (1 - math.sqrt(max(0, 1 - t * t)))
    if y > C.BACK - 6:
        t = (y - (C.BACK - 6)) / 6
        z -= 2.0 * (1 - math.sqrt(max(0, 1 - t * t)))
    return z


def well_rect(grow, z0, z1):
    x0, y0, x1, y1 = WELL
    return (cq.Workplane("XY").workplane(offset=z0).center((x0 + x1) / 2, (y0 + y1) / 2)
            .rect(x1 - x0 + 2 * grow, y1 - y0 + 2 * grow).extrude(z1 - z0).edges("|Z").fillet(WELL_R + grow))


def bands():
    ys = [WELL[1] - 5] + RISER_Y + [WELL[3] + 5]
    return [(ys[r], ys[r + 1]) for r in range(4)]


def build_lid():
    C.S = R                                                   # interface cuts and marks follow the rim plane
    lid = C.profile_solid(R, C.SPLIT).cut(C.profile_solid(lambda y: R(y) - SKIN, C.SPLIT, inset=C.WALL))
    lid = lid.cut(C.plan(0, -1, C.SPLIT + 1))
    under = C.profile_solid(R, 0.0)                           # nothing above the rim plane
    for r, (ya, yb) in enumerate(bands()):
        lid = lid.cut(well_rect(0, TREAD[r], 60).intersect(C.box(-200, ya, 0, 300, yb, 80)))
    for r, (ya, yb) in enumerate(bands()):
        band = C.box(-200, ya, 0, 300, yb, 80)
        lid = lid.union(well_rect(0, TREAD[r] - SKIN, TREAD[r]).intersect(band))                           # tread
        ring = well_rect(SKIN, TREAD[r] - SKIN, 60).cut(well_rect(0, TREAD[r] - SKIN - 1, 61))
        lid = lid.union(ring.intersect(band).intersect(under))                                               # well wall
    for r in range(3):                                                                                       # risers
        lid = lid.union(well_rect(0, TREAD[r] - SKIN, TREAD[r + 1]).intersect(C.box(-200, RISER_Y[r] - SKIN, 0, 300, RISER_Y[r], 80)))
    for r, k, x, y in C.key_xy():
        lid = lid.union(C.cyl(x, y, L.HOUSING_TOP[r] + 0.3, TREAD[r] - SKIN + 0.05, 20.0))
    for r, k, x, y in C.key_xy():
        lid = lid.cut(C.cyl(x, y, L.HOUSING_TOP[r] - 1.0, TREAD[r] + 3, C.KEY_HOLE_D))
    lid = lid.cut(C.cyl(C.REG[0], C.REG[1], C.SPLIT - 0.5, R(C.REG[1]) + 5, C.REG_HOLE_D))
    lid = lid.cut(C.cyl(C.VOL[0], C.VOL[1], C.SPLIT - 0.5, R(C.VOL[1]) + 5, C.VOL_HOLE_D))
    lid = lid.cut(C.cyl(C.LED_RING[0], C.LED_RING[1], C.SPLIT - 0.5, R(C.LED_RING[1]) + 5, C.LED_HOLE_D))
    for (tx0, ty0, tx1, ty1, tw, ang) in C.marks():
        zt = R((ty0 + ty1) / 2)
        ln = ((tx1 - tx0) ** 2 + (ty1 - ty0) ** 2) ** 0.5
        tk = C.box(-ln / 2, -tw / 2, zt - C.MARK_DEPTH, ln / 2, tw / 2, zt + 1.0).rotate((0, 0, 0), (0, 0, 1), ang).translate(((tx0 + tx1) / 2, (ty0 + ty1) / 2, 0))
        lid = lid.cut(tk)
    return lid


def risers_dark():
    out = None
    for r in range(3):
        b = well_rect(-0.05, TREAD[r], TREAD[r + 1]).intersect(C.box(-200, RISER_Y[r] - 0.12, 0, 300, RISER_Y[r] + 0.02, 80))
        out = b if out is None else out.union(b)
    return out


def tomesh(wp, tag):
    f = "/tmp/r23d_%s.stl" % tag
    cq.exporters.export(wp, f, tolerance=0.04, angularTolerance=0.1)
    return MB.to_pv(trimesh.load(f))


def scene(lid_m, dark_m, pipe_m, lift, with_buttons=True):
    sc = trimesh.load(MB.GLB, file_type="gltf", force="scene")
    knob_nodes = {"mesh281", "mesh282", "mesh283", "mesh284", "mesh138"}
    out = [(lid_m, (0.86, 0.84, 0.80)), (dark_m, RISER_COL), (pipe_m, (0.95, 0.85, 0.40))]
    for name in sc.graph.nodes_geometry:
        if name in ("mesh279", "mesh280"):
            continue
        T, gname = sc.graph[name]
        g = sc.geometry[gname].copy()
        g.apply_transform(T)
        v = np.asarray(g.vertices)
        g.vertices = np.column_stack([v[:, 2], v[:, 0], v[:, 1]]) + (np.array((0, 0, lift)) if name in knob_nodes else 0)
        try:
            c = np.asarray(g.visual.material.baseColorFactor[:3], dtype=float)
            col = tuple(c / 255.0 if c.max() > 1.0 else c)
        except Exception:  # noqa: BLE001
            col = (0.8, 0.8, 0.8)
        out.append((MB.to_pv(g), col))
    return out + (MB.buttons() if with_buttons else [])


def shot(meshes, path, cam, size=(1800, 1000), parallel=None, label=None):
    pl = pv.Plotter(off_screen=True, window_size=size)
    pl.set_background("white")
    for m, c in meshes:
        pl.add_mesh(m, color=c, smooth_shading=False)
    pl.camera_position = cam
    if parallel:
        pl.enable_parallel_projection()
        pl.camera.parallel_scale = parallel
    if label:
        pl.add_text(label, position="upper_left", font_size=12, color="black")
    pl.show(screenshot=path)
    pl.close()


def corte(path, knob_bottom):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    bot = json.load(open(os.path.join(SLIM, "estudos", "botao", "botao.json"), encoding="utf-8"))
    zb = {f["fileira"]: f["base_da_cabeca_repouso_z"] for f in bot["por_fileira"]}
    ys = np.linspace(C.FRONT, C.BACK, 900)
    fig, ax = plt.subplots(figsize=(15, 5.2))
    a11 = [C.H(y) + C.OFF for y in ys]
    ax.plot(ys, a11, color="#999", lw=1.2, ls="--", label="tampo A11 (rampa lisa)")
    rim = [R(y) for y in ys]
    ax.plot(ys, rim, color="#5d4037", lw=1.5, label="borda + plano da interface (fora do poço)")
    tr = []
    for y in ys:
        if WELL[1] <= y <= WELL[3]:
            r = sum(y > ry for ry in RISER_Y)
            tr.append(TREAD[r])
        else:
            tr.append(np.nan)
    ax.plot(ys, tr, color="#1b1b1b", lw=2.2, label="degraus do teclado (dentro do poço)")
    for r in range(4):
        y = L.ROW_Y[r]
        z0 = zb[r + 1]
        ax.add_patch(plt.Rectangle((y - 5, TREAD[r]), 10, z0 - TREAD[r], fc="#ddd", ec="#777"))
        ax.add_patch(plt.Rectangle((y - 7.5, z0), 15, 3.8, fc="#f6f3ec", ec="k"))
        ax.text(y, z0 + 4.6, "fileira %d\npiso %.2f, topo %.1f" % (r + 1, TREAD[r], z0 + 3.8), ha="center", fontsize=8)
    for r, ry in enumerate(RISER_Y):
        ax.annotate("%.0f mm" % (TREAD[r + 1] - TREAD[r]), (ry, (TREAD[r] + TREAD[r + 1]) / 2), xytext=(ry - 6, TREAD[r + 1] + 1.6), fontsize=8, arrowprops=dict(arrowstyle="-", lw=0.6))
    y = 55.5
    ax.add_patch(plt.Rectangle((y - 8, knob_bottom), 16, 7.5, fc="#333", ec="k", alpha=0.8))
    ax.text(y, knob_bottom + 9, "knob (no plano da interface,\nlinha y 55,5, x -80 / -51,5)", ha="center", fontsize=8)
    ax.axhline(C.SPLIT, color="#bbb", lw=0.8)
    ax.text(C.FRONT + 1, C.SPLIT + 0.3, "junta base/tampo z 8,0", fontsize=7, color="#888")
    ax.set_xlim(C.FRONT - 2, C.BACK + 2)
    ax.set_ylim(6, 38)
    ax.set_aspect("equal")
    ax.set_xlabel("y (mm, para trás)")
    ax.set_ylabel("z (mm)")
    ax.legend(loc="upper left", fontsize=8)
    ax.set_title("R23SL: corte em y do tampo em degraus (perfil no meio do teclado; a interface fica fora do poço, à esquerda)", fontsize=10)
    ax.grid(alpha=0.2)
    fig.tight_layout()
    fig.savefig(path, dpi=120)


def main():
    t0 = time.time()
    lid = build_lid()
    ok = lid.val().isValid()
    lid_m = tomesh(lid, "lid")
    dark_m = tomesh(risers_dark(), "dark")
    pipe = C.cyl(C.LED_RING[0], C.LED_RING[1], C.BOARD_BOT + C.BOARD_T + 1.0, R(C.LED_RING[1]) - 0.05, 2.9)
    pipe_m = tomesh(pipe, "pipe")
    zk = max(R(C.REG[1]), R(C.VOL[1])) + 0.5
    lift = max(0.0, zk - C.KNOB_Z)
    iso = [(-175, -150, 165), (30, 28, 8), (0, 0, 1)]
    files = []
    m = scene(lid_m, dark_m, pipe_m, lift)
    for tag, cam, kw in (("iso", iso, {}), ("topo", [(25, 26, 300), (25, 26, 0), (0, 1, 0)], {"parallel": 70}),
                         ("perto", [(30, -95, 70), (40, 25, 15), (0, 0, 1)], {})):
        f = os.path.join(OUT, "r23_degraus_%s.png" % tag)
        shot(m, f, cam, label="R23SL conceito: tampo em degraus (bayan) + plano da interface", **kw)
        files.append(f)
    f = os.path.join(OUT, "r23_degraus_iso_sem.png")
    shot(scene(lid_m, dark_m, pipe_m, lift, with_buttons=False), f, iso, label="R23SL conceito: sem botoes")
    files.append(f)
    f = os.path.join(OUT, "r23_degraus_corte.png")
    corte(f, C.KNOB_Z + lift)
    files.append(f)
    nums = {"degraus_piso_z": TREAD, "degraus_altura": [TREAD[r + 1] - TREAD[r] for r in range(3)], "espelhos_y": RISER_Y,
            "poco_xy": WELL, "borda_z_y0": Z_RIM0, "inclinacao_graus": math.degrees(math.atan(SLOPE)),
            "borda_acima_do_piso": {"fileira%d" % (r + 1): round(R(L.ROW_Y[r]) - TREAD[r], 2) for r in range(4)},
            "plano_z_knobs_y55_5": round(R(55.5), 2), "tampo_A11_z_y55_5": round(C.H(55.5) + C.OFF, 2),
            "borda_tras_max_z": round(max(R(C.FRONT + i * 0.2) for i in range(int((C.BACK - C.FRONT) / 0.2))), 2),
            "A11_tras_max_z": 22.0, "knobs_sobem_mm": round(lift, 2), "knob_topo_z": round(C.KNOB_Z + lift + 7.5, 2),
            "tampo_valido": ok, "tampo_solidos": len(lid.val().Solids())}
    json.dump(nums, open(os.path.join(OUT, "r23_degraus.json"), "w"), indent=1)
    print(json.dumps(nums, indent=1))
    for f in files:
        print("gravado", f, time.strftime("%H:%M:%S", time.localtime(os.path.getmtime(f))), os.path.getmtime(f) >= t0)
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main())
