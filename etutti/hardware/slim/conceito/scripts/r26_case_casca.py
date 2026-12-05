"""eTutti Slim — R26SL concept (Chat): the upper case becomes a SHELL whose walls go down to the bottom; the lower case becomes a TRAY
that sits inside the shell's walls and is screwed from below.  All outer edges rounded.  Lid screws as approved by J (5 T + 1 T+P).

    python etutti/hardware/slim/conceito/scripts/r26_case_casca.py

  * shell (tampo): the A13 lid (case.build_lid) + a skirt from z 0 to the old split, wall 2.0; jack and USB-C holes move to the shell;
    every outer edge rounded: vertical corners R6 (as before), top edges R1.5 at the two ends (front/back keep their profile), bottom
    perimeter R1.5 -> done by intersecting with a filleted envelope;
  * tray (base): case.build_base() without its outer walls (plan inset WALL + 0.15), bottom flush with the shell's bottom (z 0),
    plus a 1.2 mm rim, 4.0 high, against the inside of the shell's wall (stiffness + location);
  * fixing: 5 x M2 from below (T) through the tray into towers of the shell, 1 x M2 (T+P) from below through post H5 and the board into a
    tower of the shell; heads countersunk in the tray (hidden by the feet where they fall);
  * the seam is on the BOTTOM face only: 0.15 mm gap between the tray's edge and the shell's wall, 0.4 x 45 deg chamfer on the tray's edge.
Writes conceito/img/r26_{iso,iso_baixo,interface}.png and r26_desenho_{planta,frontal,cortes}.png.  Concept only.
"""
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SLIM = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(SLIM, "conceito", "img")
sys.path.insert(0, os.path.join(SLIM, "case"))
sys.path.insert(0, HERE)
import case as C  # noqa: E402
import montado_botoes as MB  # noqa: E402

cq = C.cq
R_TOP, R_BOT = 1.5, 1.5
GAP = 0.15
RIM_T, RIM_H = 1.2, 4.0
TOWER_D, PILOT = 5.0, 1.75
T_SCREWS = [(-62.0, -14.0), (60.0, -14.0), (145.0, -14.0), (145.0, 65.0), (60.0, 64.0)]
TP = (-98.0, 52.0)


def envelope():
    env = C.profile_solid(lambda y: C.S(y) + 0.02, 0.0, n=60)     # n=60: OCC fillets the end edges only with a coarser profile
    bb = env.val().BoundingBox()
    for xs in (bb.xmin, bb.xmax):
        try:
            env = env.edges(cq.selectors.BoxSelector((xs - 0.6, bb.ymin + 3, 10.0), (xs + 0.6, bb.ymax - 3, 40.0))).fillet(R_TOP)
        except Exception as e:  # noqa: BLE001
            print("fillet de cima falhou em x %.1f:" % xs, e)
    try:
        env = env.edges(cq.selectors.BoxSelector((bb.xmin - 1, bb.ymin - 1, -0.1), (bb.xmax + 1, bb.ymax + 1, 0.1))).fillet(R_BOT)
    except Exception as e:  # noqa: BLE001
        print("fillet de baixo falhou:", e)
    print("envelope valido", env.val().isValid())
    return env


def build_shell():
    """case.build_lid() built from the filleted envelope and with the split at z 0 (walls down to the bottom)"""
    env = envelope()
    orig_ps, orig_split = C.profile_solid, C.SPLIT

    def ps(fn, z_min=0.0, inset=0.0, n=260):
        if fn is C.S and z_min == 0.0 and inset == 0.0:
            return env
        return orig_ps(fn, z_min, inset, n)
    C.profile_solid, C.SPLIT = ps, 0.0
    try:
        shell, _ = C.build_lid()
    finally:
        C.profile_solid, C.SPLIT = orig_ps, orig_split
    floor_top = 1.6
    for x, y in T_SCREWS:                      # towers from the lid's underside down to the tray's floor
        shell = shell.union(C.cyl(x, y, floor_top + 0.05, C.S(y) - 1.0, TOWER_D))
        shell = shell.cut(C.cyl(x, y, floor_top - 0.1, floor_top + 8.0, PILOT))
    x, y = TP
    shell = shell.union(C.cyl(x, y, C.BOARD_BOT + C.BOARD_T + 0.05, C.S(y) - 1.0, TOWER_D)).cut(C.cyl(x, y, 7.0, 16.0, PILOT))
    # jack (left wall) and USB-C (back wall) now go through the shell
    shell = shell.cut(cq.Workplane("YZ").workplane(offset=C.LEFT - 1).center(C.P2[0], C.P2[1]).circle(C.P2[2] / 2).extrude(C.WALL + 2))
    shell = shell.cut(C.box(C.USB[0] - C.USB[2] / 2, C.BACK - C.WALL - 1, C.USB[1] - C.USB[3] / 2, C.USB[0] + C.USB[2] / 2, C.BACK + 1, C.USB[1] + C.USB[3] / 2))
    return shell


def build_tray():
    base = C.build_base()
    inner = C.plan(C.WALL + GAP, -1, 40)
    tray = base.intersect(inner)
    rim = C.plan(C.WALL + GAP, 0.0, RIM_H).cut(C.plan(C.WALL + GAP + RIM_T, -1, RIM_H + 2))
    tray = tray.union(rim)
    try:
        bb = tray.val().BoundingBox()
        tray = tray.edges(cq.selectors.BoxSelector((bb.xmin - 0.5, bb.ymin - 0.5, -0.1), (bb.xmax + 0.5, bb.ymax + 0.5, 0.1))).chamfer(0.4)
    except Exception as e:  # noqa: BLE001
        print("chanfro da bandeja falhou:", e)
    for x, y in T_SCREWS + [TP]:               # countersunk holes from below
        tray = tray.cut(C.cyl(x, y, -1, 20 if (x, y) == TP else 2.0, 2.2))
        tray = tray.cut(cq.Workplane("XY").workplane(offset=-0.01).center(x, y).circle(2.1).workplane(offset=1.2).circle(1.1).loft())
    return tray


def tomesh(wp, tag):
    import trimesh
    f = "/tmp/r26_%s.stl" % tag
    cq.exporters.export(wp, f, tolerance=0.04, angularTolerance=0.1)
    return MB.to_pv(trimesh.load(f))


def glb_rest():
    """everything of the A13 assembly except its base and lid (found by their bounds)"""
    import trimesh
    sc = trimesh.load(MB.GLB, file_type="gltf", force="scene")
    out = []
    for name in sc.graph.nodes_geometry:
        T, g = sc.graph[name]
        m = sc.geometry[g].copy()
        m.apply_transform(T)
        v = np.asarray(m.vertices)
        m.vertices = np.column_stack([v[:, 2], v[:, 0], v[:, 1]])
        lo, hi = m.vertices.min(0), m.vertices.max(0)
        if hi[0] - lo[0] > 240:                 # base and lid
            continue
        try:
            c = np.asarray(m.visual.material.baseColorFactor[:3], dtype=float)
            col = tuple(c / 255.0 if c.max() > 1.0 else c)
        except Exception:  # noqa: BLE001
            col = (0.8, 0.8, 0.8)
        kind = "placa" if (hi[0] - lo[0] > 60 and hi[2] - lo[2] < 1.6 and lo[2] > 6.5) else "peca"
        out.append((MB.to_pv(m), col, kind))
    return out


def shot(meshes, path, cam, label, size=(1800, 1000)):
    import pyvista as pv
    pl = pv.Plotter(off_screen=True, window_size=size)
    pl.set_background("white")
    for m, c, k in meshes:
        pl.add_mesh(m, color=c, smooth_shading=False)
    pl.camera_position = cam
    pl.add_text(label, position="upper_left", font_size=12, color="black")
    pl.show(screenshot=path)
    pl.close()


COLK = {"tampo": "#1f3b73", "base": "#555555", "placa": "#2e7d32", "peca": "#9e9e9e", "botao": "#b26a00"}


def section(ax, meshes, normal, origin, ix, iy):
    from matplotlib.collections import LineCollection
    for kind in ("peca", "placa", "base", "tampo", "botao"):
        segs = []
        for m, c, k in meshes:
            if k != kind:
                continue
            s = m.slice(normal=normal, origin=origin)
            if s.n_points == 0 or not s.lines.size:
                continue
            ln = s.lines.reshape(-1, 3)[:, 1:]
            segs += [((s.points[a][ix], s.points[a][iy]), (s.points[b][ix], s.points[b][iy])) for a, b in ln]
        if segs:
            ax.add_collection(LineCollection(segs, colors=COLK[kind], linewidths=1.6 if kind in ("tampo", "base") else 0.8,
                                             label={"tampo": "case superior (casca)", "base": "case inferior (bandeja)", "placa": "placa", "peca": "peças", "botao": "botões"}[kind]))


def silhouette(ax, mesh, ix, iy, color, lw, lims, res=8.0):
    from PIL import Image, ImageDraw
    pts = mesh.points[:, [ix, iy]]
    x0, x1, y0, y1 = lims
    W, H = int((x1 - x0) * res) + 1, int((y1 - y0) * res) + 1
    img = Image.new("L", (W, H), 0)
    dr = ImageDraw.Draw(img)
    tri = mesh.triangulate().faces.reshape(-1, 4)[:, 1:]
    q = np.column_stack([(pts[:, 0] - x0) * res, (y1 - pts[:, 1]) * res])
    for t in tri:
        dr.polygon([tuple(q[i]) for i in t], fill=255)
    a = np.asarray(img) > 0
    ax.contour(np.linspace(x0, x1, W), np.linspace(y1, y0, H), a.astype(float), levels=[0.5], colors=color, linewidths=lw)


def drawings(meshes):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, FancyBboxPatch
    files = []
    # plan seen from BELOW (where the screws are) + outline from above
    fig, axs = plt.subplots(2, 1, figsize=(18, 15))
    for ax, below in zip(axs, (False, True)):
        ax.add_patch(FancyBboxPatch((C.LEFT + C.CORNER_R, C.FRONT + C.CORNER_R), C.RIGHT - C.LEFT - 2 * C.CORNER_R, C.BACK - C.FRONT - 2 * C.CORNER_R,
                                    boxstyle="round,pad=%.1f" % C.CORNER_R, fc="none", ec="#1f3b73", lw=1.8))
        g = C.WALL + GAP
        ax.add_patch(FancyBboxPatch((C.LEFT + C.CORNER_R, C.FRONT + C.CORNER_R), C.RIGHT - C.LEFT - 2 * C.CORNER_R, C.BACK - C.FRONT - 2 * C.CORNER_R,
                                    boxstyle="round,pad=%.1f" % (C.CORNER_R - g), fc="none", ec="#555555", lw=1.2, ls="-" if below else ":"))
        for x, y in T_SCREWS:
            ax.add_patch(Circle((x, y), 2.1, fc="#c0392b" if below else "none", ec="#c0392b"))
            ax.text(x, y + 3.2, "T", ha="center", fontsize=8, color="#c0392b")
        ax.add_patch(Circle(TP, 2.1, fc="#c0392b" if below else "none", ec="#c0392b"))
        ax.text(TP[0], TP[1] + 3.2, "T+P", ha="center", fontsize=8, color="#c0392b")
        if not below:
            for r, k, x, y in C.key_xy():
                ax.add_patch(Circle((x, y), 3.5, fc="none", ec="k", lw=0.5))
            for c in (C.VOL, C.REG):
                ax.add_patch(Circle(c, 8, fc="none", ec="k"))
            ax.set_title("Planta vista de CIMA: casca (azul) cobre tudo; a bandeja (cinza pontilhado) fica dentro das paredes", fontsize=10)
        else:
            ax.text((C.LEFT + C.RIGHT) / 2, C.FRONT - 3.5, "emenda só no fundo: fresta de %.2f + chanfro 0,4 na borda da bandeja; parede da casca %.1f com raio %.1f na aresta de baixo" % (GAP, C.WALL, R_BOT),
                    ha="center", fontsize=9)
            ax.set_title("Planta vista de BAIXO (espelhada não: x continua para a direita): 6 parafusos escareados na bandeja", fontsize=10)
        ax.set_xlim(C.LEFT - 4, C.RIGHT + 4)
        ax.set_ylim(C.FRONT - 6, C.BACK + 4)
        ax.set_aspect("equal")
        ax.grid(alpha=0.15)
    fig.tight_layout()
    f = os.path.join(OUT, "r26_desenho_planta.png")
    fig.savefig(f, dpi=105)
    plt.close(fig)
    files.append(f)
    # front view
    fig, ax = plt.subplots(figsize=(18, 4))
    lims = (C.LEFT - 3, C.RIGHT + 3, -2, 36)
    for m, c, k in meshes:
        if k in ("tampo", "botao") or (k == "peca" and m.bounds[4] > 23.5 and m.bounds[1] < -30):
            silhouette(ax, m, 0, 2, COLK.get(k, "k") if k != "peca" else "k", 1.3, lims)
    ax.axhline(0, color="#bbb", lw=0.5)
    ax.text(C.RIGHT + 3.5, 0.3, "fundo z 0: só a casca aparece de frente\n(sem emenda visível)", fontsize=7)
    ax.set_xlim(lims[0], lims[1] + 40)
    ax.set_ylim(lims[2], lims[3])
    ax.set_aspect("equal")
    ax.set_title("Vista frontal (esquemática): a casca desce até o fundo; arestas arredondadas", fontsize=10)
    f = os.path.join(OUT, "r26_desenho_frontal.png")
    fig.tight_layout()
    fig.savefig(f, dpi=110)
    plt.close(fig)
    files.append(f)
    # sections
    fig, axs = plt.subplots(3, 1, figsize=(17, 15.5))
    ax = axs[0]
    section(ax, meshes, (0, 1, 0), (0, TP[1], 0), 0, 2)
    ax.annotate("T+P: M2 de baixo pelo pilar H5 e pela placa\naté a torre da casca (prende os três)", (TP[0], 1.0), xytext=(TP[0] + 12, 28), fontsize=8, color="#c0392b",
                arrowprops=dict(arrowstyle="->", color="#c0392b"))
    ax.set_xlim(C.LEFT - 3, -20)
    ax.set_ylim(-1.5, 36)
    ax.set_aspect("equal")
    ax.legend(loc="upper right", fontsize=8)
    ax.set_title("Corte 1: y = %.1f (canto traseiro esquerdo, T+P): parede da casca até o fundo, bandeja dentro" % TP[1], fontsize=10)
    ax.grid(alpha=0.15)
    ax = axs[1]
    xs = T_SCREWS[2][0]
    section(ax, meshes, (1, 0, 0), (xs, 0, 0), 1, 2)
    ax.set_xlim(C.FRONT - 3, C.BACK + 3)
    ax.set_ylim(-1.5, 36)
    ax.set_aspect("equal")
    ax.set_title("Corte 2: x = %.1f (ponta direita): dois T (frente e trás) da bandeja para a torre da casca; arestas R%.1f" % (xs, R_BOT), fontsize=10)
    ax.grid(alpha=0.15)
    ax = axs[2]
    section(ax, meshes, (1, 0, 0), (-80.0, 0, 0), 1, 2)
    ax.set_xlim(C.FRONT - 3, C.BACK + 3)
    ax.set_ylim(-1.5, 36)
    ax.set_aspect("equal")
    ax.set_title("Corte 3: x = -80 (pela tomada, pela bateria e pelo volume): furo da tomada agora na casca", fontsize=10)
    ax.grid(alpha=0.15)
    fig.tight_layout()
    f = os.path.join(OUT, "r26_desenho_cortes.png")
    fig.savefig(f, dpi=105)
    plt.close(fig)
    files.append(f)
    return files


def main():
    t0 = time.time()
    shell = build_shell()
    tray = build_tray()
    print("casca válida", shell.val().isValid(), len(shell.val().Solids()), "| bandeja válida", tray.val().isValid(), len(tray.val().Solids()))
    sm, tm = tomesh(shell, "shell"), tomesh(tray, "tray")
    rest = glb_rest()
    butt = [(m, c, "botao") for m, c in MB.buttons()]
    meshes = [(sm, (0.12, 0.12, 0.13), "tampo"), (tm, (0.35, 0.35, 0.37), "base")] + rest + butt
    files = []
    lab = "R26SL conceito: casca ate o fundo + bandeja por dentro; arestas arredondadas"
    for nm, ms, cam in (("iso", meshes, [(-180, -150, 165), (28, 28, 8), (0, 0, 1)]),
                        ("iso_baixo", [x for x in meshes if x[2] != "botao"], [(-160, -170, -120), (28, 28, 5), (0, 0, 1)]),
                        ("interface", meshes, [(-60, -40, 140), (-55, 40, 20), (0, 0, 1)])):
        f = os.path.join(OUT, "r26_%s.png" % nm)
        shot([(m, c if k != "tampo" else (0.86, 0.84, 0.80), k) for m, c, k in ms] if nm != "iso_baixo" else ms, f, cam, lab)
        files.append(f)
    files += drawings(meshes)
    for f in files:
        print("gravado", f, os.path.getmtime(f) >= t0)


if __name__ == "__main__":
    main()
