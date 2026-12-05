"""eTutti Slim — R24SL concept (Chat): case 5 mm wider to the LEFT, knobs on the row-4 axis with room between them, volume recess.

Why: the volume (RK117) is held by the headphone jack J301 (0.51 mm) and the registers (SRBV) by the row-4 FFC connector J604
(x <= -50.7): with the A11 width the knob centres are only 21.2 mm apart and the scales cross.  If the case grows DX to the left,
the jack, the battery bay and everything at the left wall move with it, so the volume can move DX to the left as well.

  case x -98 - DX .. 149;  volume RK117 (-71.9 - DX; 48.06);  registers SRBV (-50.7; 48.06);  LED (mid-point of the knobs' upper
  tangent);  recess D19 x 0.6 in the upper plane under the volume knob (the RK117's 0.5 mm push needs it);  lid as R23SL.

    python etutti/hardware/slim/conceito/scripts/r24_largura.py [DX]

Writes conceito/img/r24_{iso,iso_sem,interface}.png (renders) and r24_desenho_{planta,frontal,cortes}.png (schematic drawings:
plan, front view, section A-A through the volume axis along y, section B-B along the knob line y 48.06), r24.json.
Concept only: the base, board and parts come from case/montagem/conjunto.glb, split at x -57 and moved DX to the left.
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
import r23_tampo_degraus_b as B  # noqa: E402
import r23_tampo_degraus_c as RC  # noqa: E402
import r23_tampo_degraus_d as DD  # noqa: E402

C, L, MB, cq = D.C, D.L, D.MB, D.cq
OUT = D.OUT
DX = float(sys.argv[1]) if len(sys.argv) > 1 else 5.0
Y4 = L.ROW_Y[3]
CUT_X = -57.0
LEFT0 = C.LEFT
C.LEFT = LEFT0 - DX
VOL = (-71.9 - DX, Y4)
REG = (-50.7, Y4)
KNOB_R = 8.0
LED = ((VOL[0] + REG[0]) / 2, Y4 + KNOB_R)
RECESS_D, RECESS_H = 19.0, 0.6
X_IF = (C.LEFT + B.X_SPLIT) / 2


def P(y):
    """upper plane; the slope continues in front of y -11 (A13 item 3, accepted by J)"""
    a, b = D.TREAD[0] + B.BEAD, D.TREAD[3] + B.BEAD
    t = min(1.0, (y - B.Y_UP0) / (B.Y_UP1 - B.Y_UP0))
    return B._edges(a + (b - a) * t, y)


B.P = DD.P = P
USB_NODE_XMIN = -71.5


def build_lid():
    lid = DD.build_lid(VOL, REG, LED)
    z = P(VOL[1])
    return lid.cut(C.cyl(VOL[0], VOL[1], z - RECESS_H, z + 5, RECESS_D))


def split_shift(m):
    """mesh at the left of CUT_X moves DX to the left; the gap is filled with a copy of the 5 mm slab right of CUT_X"""
    left = m.clip(normal=(1, 0, 0), origin=(CUT_X, 0, 0), invert=True)
    right = m.clip(normal=(-1, 0, 0), origin=(CUT_X, 0, 0), invert=True)
    slab = right.clip(normal=(1, 0, 0), origin=(CUT_X + DX, 0, 0), invert=True)
    parts = [right]
    if left.n_points:
        parts.append(left.translate((-DX, 0, 0), inplace=False))
    if slab.n_points:
        parts.append(slab.translate((-DX, 0, 0), inplace=False))
    out = parts[0]
    for p in parts[1:]:
        out = out.merge(p)
    return out.extract_surface()


def scene(lid_m, pipe_m, lift, with_buttons=True):
    import trimesh
    sc = trimesh.load(MB.GLB, file_type="gltf", force="scene")
    old = {"vol": (-80.0, 55.5), "reg": (-51.5, 55.5), "led": (-38.5, 55.5)}
    new = {"vol": VOL, "reg": REG, "led": LED}
    groups = {"vol": ["mesh283", "mesh284", "mesh122"], "reg": ["mesh281", "mesh282", "mesh123", "mesh138"], "led": ["mesh57"]}
    lifted = {"mesh281", "mesh282", "mesh283", "mesh284", "mesh138"}
    shift = {n: (new[k][0] - old[k][0], new[k][1] - old[k][1], lift if n in lifted else 0.0) for k, ns in groups.items() for n in ns}
    out = [(lid_m, "rgb", "tampo"), (pipe_m, (0.95, 0.85, 0.40), "led")]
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
        m = MB.to_pv(g)
        b = m.bounds
        kind = "peca"
        if name == "mesh0":
            kind = "base"
        elif name == "mesh9":
            kind = "placa"
        elif name in shift:
            kind = "knob" if name in ("mesh281", "mesh283") else ("pot" if name in ("mesh122", "mesh123") else "peca")
        if name in ("mesh0", "mesh9"):
            m = split_shift(m)
        elif name not in shift and b[1] < CUT_X and b[0] < USB_NODE_XMIN:
            m = m.translate((-DX, 0, 0), inplace=False)       # jack, battery, wires... move with the left wall (not the USB-C)
        out.append((m, col, kind))
    if with_buttons:
        out += [(m, c, "botao") for m, c in DD.buttons()]
    return out


def shot(meshes, path, cam, label, size=(1800, 1000)):
    RC.shot([(m, c) for m, c, k in meshes], path, cam, label, size)


# ------------------------------------------------------------------ schematic drawings
COLK = {"tampo": "#1f3b73", "base": "#555555", "placa": "#2e7d32", "knob": "#000000", "pot": "#8d6e63", "botao": "#b26a00", "peca": "#9e9e9e", "led": "#d4a000"}


def _segments(mesh, normal, origin):
    s = mesh.slice(normal=normal, origin=origin)
    if s.n_points == 0:
        return []
    lines = s.lines.reshape(-1, 3)[:, 1:] if s.lines.size else np.zeros((0, 2), int)
    return [(s.points[a], s.points[b]) for a, b in lines]


def _draw_section(ax, meshes, normal, origin, ix, iy):
    from matplotlib.collections import LineCollection
    for kind in ("base", "placa", "peca", "pot", "tampo", "led", "knob", "botao"):
        segs = []
        for m, c, k in meshes:
            if k == kind:
                segs += [((a[ix], a[iy]), (b[ix], b[iy])) for a, b in _segments(m, normal, origin)]
        if segs:
            ax.add_collection(LineCollection(segs, colors=COLK[kind], linewidths=1.6 if kind in ("tampo", "knob", "botao") else 0.9, label=kind))


def _silhouette(ax, mesh, ix, iy, color, lw, res=8.0, lims=None):
    """outline of a mesh projected on (ix, iy), by rasterising its triangles"""
    from PIL import Image, ImageDraw
    pts = mesh.points[:, [ix, iy]]
    x0, x1, y0, y1 = lims
    W, H = int((x1 - x0) * res) + 1, int((y1 - y0) * res) + 1
    img = Image.new("L", (W, H), 0)
    dr = ImageDraw.Draw(img)
    f = mesh.faces.reshape(-1, 4)[:, 1:] if mesh.is_all_triangles else mesh.triangulate().faces.reshape(-1, 4)[:, 1:]
    q = np.column_stack([(pts[:, 0] - x0) * res, (y1 - pts[:, 1]) * res])
    for tri in f:
        dr.polygon([tuple(q[i]) for i in tri], fill=255)
    a = np.asarray(img) > 0
    xs = np.linspace(x0, x1, W)
    ys = np.linspace(y1, y0, H)
    ax.contour(xs, ys, a.astype(float), levels=[0.5], colors=color, linewidths=lw)


def drawings(meshes, nums):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, FancyBboxPatch, Rectangle
    files = []
    # ---- plan
    fig, ax = plt.subplots(figsize=(18, 8))
    ax.add_patch(FancyBboxPatch((C.LEFT + C.CORNER_R, C.FRONT + C.CORNER_R), C.RIGHT - C.LEFT - 2 * C.CORNER_R, C.BACK - C.FRONT - 2 * C.CORNER_R,
                                boxstyle="round,pad=%.1f" % C.CORNER_R, fc="none", ec="k", lw=1.6))
    ax.add_patch(Rectangle((LEFT0, C.FRONT), 0.01, C.BACK - C.FRONT, ec="#d84315", ls="--", lw=1))
    ax.text(LEFT0 + 0.5, C.BACK - 3, "parede esquerda\nda A11 (x %.0f)" % LEFT0, color="#d84315", fontsize=7)
    x0, y0, x1, y1 = D.WELL
    ax.add_patch(FancyBboxPatch((x0 + D.WELL_R, y0 + D.WELL_R), x1 - x0 - 2 * D.WELL_R, y1 - y0 - 2 * D.WELL_R, boxstyle="round,pad=%.1f" % D.WELL_R, fc="none", ec="#c0392b", lw=1.4))
    for ry in D.RISER_Y:
        ax.plot([x0, x1], [ry, ry], color="#c0392b", lw=0.8, ls="--")
    for r, k, x, y in C.key_xy():
        ax.add_patch(Circle((x, y), DD.HOLE / 2, fc="none", ec="k", lw=0.6))
        ax.add_patch(Circle((x, y), 7.5, fc="none", ec="#b26a00", lw=0.5, ls=":"))
    for c, nm in ((VOL, "volume RK117"), (REG, "registros SRBV")):
        ax.add_patch(Circle(c, KNOB_R, fc="none", ec="k", lw=1.2))
        ax.add_patch(Circle(c, (C.VOL_HOLE_D if c is VOL else C.REG_HOLE_D) / 2, fc="none", ec="k", lw=0.6, ls="--"))
        ax.text(c[0], c[1] - 14.5, "%s\n(%.1f; %.2f)" % (nm, c[0], c[1]), ha="center", fontsize=8)
    ax.add_patch(Circle(VOL, RECESS_D / 2, fc="none", ec="#1565c0", lw=1.2, ls="-."))
    ax.text(VOL[0] - 10.5, VOL[1] + 10.5, "rebaixo Ø%.0f × %.1f" % (RECESS_D, RECESS_H), color="#1565c0", fontsize=8, ha="right")
    C.VOL, C.REG = VOL, REG
    for (tx0, ty0, tx1, ty1, tw, ang) in C.marks():
        ax.plot([tx0, tx1], [ty0, ty1], color="#333", lw=1)
    ax.add_patch(Circle(LED, C.LED_HOLE_D / 2, fc="#f4c20d", ec="k"))
    ax.text(LED[0], LED[1] + 2.5, "LED (%.1f; %.2f)" % LED, ha="center", fontsize=8)
    ax.plot([VOL[0], REG[0]], [Y4 + KNOB_R] * 2, color="#888", lw=0.6, ls=":")
    ax.axhline(Y4, color="#d84315", lw=0.6, ls="-.")
    ax.text(C.RIGHT - 1, Y4 + 0.6, "eixo da fileira 4  y %.2f" % Y4, color="#d84315", fontsize=7, ha="right")
    ax.annotate("", (VOL[0], Y4 - 10), (REG[0], Y4 - 10), arrowprops=dict(arrowstyle="<->", lw=0.8))
    ax.text((VOL[0] + REG[0]) / 2, Y4 - 9.3, "%.1f entre eixos" % (REG[0] - VOL[0]), ha="center", fontsize=8)
    ax.axvline(X_IF, color="#1565c0", lw=0.6, ls=":")
    ax.text(X_IF, C.FRONT + 1, "centro da interface x %.1f" % X_IF, color="#1565c0", fontsize=7, ha="center")
    ax.annotate("", (C.LEFT, C.FRONT - 4), (C.RIGHT, C.FRONT - 4), arrowprops=dict(arrowstyle="<->", lw=0.8))
    ax.text((C.LEFT + C.RIGHT) / 2, C.FRONT - 3.4, "%.1f (A11: %.1f)" % (C.RIGHT - C.LEFT, C.RIGHT - LEFT0), ha="center", fontsize=9)
    for xa, lab in ((VOL[0], "A"),):
        ax.plot([xa, xa], [C.FRONT - 1, C.BACK + 1], color="#6a1b9a", lw=0.8, ls=(0, (6, 3)))
        ax.text(xa + 0.5, C.BACK + 1.2, "corte %s-%s" % (lab, lab), color="#6a1b9a", fontsize=8)
    ax.plot([C.LEFT - 1, C.RIGHT + 1], [Y4 - 0.01] * 2, color="#6a1b9a", lw=0.8, ls=(0, (6, 3)))
    ax.text(C.RIGHT + 1.5, Y4 - 1.5, "corte\nB-B", color="#6a1b9a", fontsize=8)
    ax.set_xlim(C.LEFT - 4, C.RIGHT + 8)
    ax.set_ylim(C.FRONT - 7, C.BACK + 5)
    ax.set_aspect("equal")
    ax.set_title("R24SL — planta (esquemática, mm): case %.0f mm mais largo à esquerda, knobs na fileira 4, rebaixo sob o volume" % DX, fontsize=11)
    ax.grid(alpha=0.15)
    f = os.path.join(OUT, "r24_desenho_planta.png")
    fig.tight_layout()
    fig.savefig(f, dpi=110)
    plt.close(fig)
    files.append(f)
    # ---- front view (looking from the player, -y), outlines
    fig, ax = plt.subplots(figsize=(18, 4.2))
    lims = (C.LEFT - 3, C.RIGHT + 3, -2, 36)
    for m, c, k in meshes:
        if k in ("tampo", "base", "knob", "botao"):
            _silhouette(ax, m, 0, 2, COLK[k], 1.0 if k == "botao" else 1.4, lims=lims)
    for z, lab in ((C.SPLIT, "junta base/tampo z %.1f" % C.SPLIT), (nums["frente_tampo_z"], "borda da frente z %.2f" % nums["frente_tampo_z"]),
                   (P(Y4), "plano superior z %.2f" % P(Y4)), (nums["knob_topo"], "topo dos knobs z %.2f" % nums["knob_topo"]),
                   (DD.HEAD_BASE[3] + 3.8, "topo dos botões (fileira 4) z %.2f" % (DD.HEAD_BASE[3] + 3.8))):
        ax.axhline(z, color="#bbb", lw=0.5, ls=":")
        ax.text(C.RIGHT + 3.5, z - (1.3 if "knobs" in lab else 0.0) + (0.6 if "botões" in lab else 0.0), lab, fontsize=7, va="center")
    ax.set_xlim(lims[0], lims[1] + 45)
    ax.set_ylim(lims[2], lims[3])
    ax.set_aspect("equal")
    ax.set_title("R24SL — vista frontal (esquemática, contornos; o jogador olha daqui)", fontsize=11)
    f = os.path.join(OUT, "r24_desenho_frontal.png")
    fig.tight_layout()
    fig.savefig(f, dpi=110)
    plt.close(fig)
    files.append(f)
    # ---- sections
    fig, axs = plt.subplots(2, 1, figsize=(18, 10.5), gridspec_kw={"height_ratios": [1, 1]})
    ax = axs[0]
    _draw_section(ax, meshes, (1, 0, 0), (VOL[0], 0, 0), 1, 2)
    ax.set_xlim(C.FRONT - 3, C.BACK + 3)
    ax.set_ylim(-1, 36)
    ax.set_aspect("equal")
    ax.legend(loc="upper left", fontsize=8)
    z = P(VOL[1])
    ax.annotate("rebaixo Ø%.0f × %.1f\nknob: base %.2f, folga %.2f;\napertado (−0,5): folga %.2f" % (RECESS_D, RECESS_H, nums["knob_base"], nums["knob_base"] - (z - RECESS_H),
                nums["knob_base"] - 0.5 - (z - RECESS_H)), (VOL[1] + 9.5, z - 0.3), xytext=(VOL[1] + 13, z + 7), fontsize=8, arrowprops=dict(arrowstyle="->", lw=0.6))
    ax.set_title("Corte A-A: x = %.1f (eixo do volume), ao longo de y. A placa ainda está como na A11: o pé dela cresce até ~y 37,5 na A13 (Code)" % VOL[0], fontsize=10)
    ax.grid(alpha=0.15)
    ax = axs[1]
    _draw_section(ax, meshes, (0, 1, 0), (0, Y4, 0), 0, 2)
    ax.set_xlim(C.LEFT - 3, 40)
    ax.set_ylim(-1, 36)
    ax.set_aspect("equal")
    ax.set_title("Corte B-B: y = %.2f (linha dos knobs = eixo da fileira 4), ao longo de x (só a ponta esquerda)" % Y4, fontsize=10)
    ax.grid(alpha=0.15)
    f = os.path.join(OUT, "r24_desenho_cortes.png")
    fig.tight_layout()
    fig.savefig(f, dpi=110)
    plt.close(fig)
    files.append(f)
    return files


def main():
    t0 = time.time()
    lid = build_lid()
    ok, n = lid.val().isValid(), len(lid.val().Solids())
    lid_m = RC.coloured(D.tomesh(lid, "lid24"))
    pipe_m = D.tomesh(C.cyl(LED[0], LED[1], C.BOARD_BOT + C.BOARD_T + 1.0, P(LED[1]) - 0.05, 2.9), "pipe24")
    lift = P(Y4) + 0.5 - C.KNOB_Z
    meshes = scene(lid_m, pipe_m, lift)
    iso = [(-180, -150, 165), (28, 28, 8), (0, 0, 1)]
    lab = "R24SL: case +%.0f mm a esquerda, knobs na fileira 4 (%.1f entre eixos), rebaixo sob o volume" % (DX, REG[0] - VOL[0])
    files = []
    for nm, wb, cam in (("iso", True, iso), ("iso_sem", False, iso), ("interface", True, [(-60, -40, 140), (-55, 40, 20), (0, 0, 1)])):
        f = os.path.join(OUT, "r24_%s.png" % nm)
        shot(meshes if wb else [x for x in meshes if x[2] != "botao"], f, cam, lab)
        files.append(f)
    d = math.hypot(LED[0] - VOL[0], LED[1] - VOL[1])
    nums = {"DX": DX, "case": [C.LEFT, C.RIGHT, round(C.RIGHT - C.LEFT, 1)], "volume": VOL, "registros": REG, "led": LED,
            "entre_eixos": round(REG[0] - VOL[0], 2), "vao_entre_knobs": round(REG[0] - VOL[0] - 2 * KNOB_R, 2),
            "folga_entre_escalas": round(REG[0] - VOL[0] - 10.5 - 11.0, 2), "led_x_escalas": [round(d - 11.3 - 1.5, 2), round(d - 11.0 - 1.5, 2)],
            "centro_interface": X_IF, "centro_par": (VOL[0] + REG[0]) / 2, "plano_z_knobs": round(P(Y4), 2), "rebaixo": [RECESS_D, RECESS_H],
            "knob_base": round(C.KNOB_Z + lift, 2), "knob_topo": round(C.KNOB_Z + lift + C.KNOB_H, 2), "frente_tampo_z": round(P(C.FRONT), 2),
            "tampo_valido": ok, "tampo_solidos": n}
    files += drawings(meshes, nums)
    json.dump(nums, open(os.path.join(OUT, "r24.json"), "w"), indent=1)
    print(json.dumps(nums))
    for f in files:
        print("gravado", f, os.path.getmtime(f) >= t0)
    return 0 if ok and n == 1 else 2


if __name__ == "__main__":
    sys.exit(main())
