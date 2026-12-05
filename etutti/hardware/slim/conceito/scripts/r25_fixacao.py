"""eTutti Slim — how the case is held together after the A13 (Chat, R25SL study).  Schematic only.

    python etutti/hardware/slim/conceito/scripts/r25_fixacao.py

Today (A13 model):
  * main board -> base: thread-forming M2 from ABOVE, through the board into D6 posts of the base (POSTS + NEW_POSTS in case.py);
  * ruler + grade -> base: M2 x 6 from ABOVE through grade, spacer and ruler into a hex nut in the base's guide (2 per row, 8);
  * lid -> base: NOTHING (no post, screw or clip in the model) -> open point;
  * nothing clamps board, base and lid together.
Proposal drawn dashed: M2 from BELOW through the base floor into bosses of the lid (keyboard end), and at the back-left corner,
where the board fills the corner, one screw from below through base post + board into the lid (the only point that clamps all three).

Writes conceito/img/r25_fixacao_{planta,cortes}.png.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SLIM = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(SLIM, "case"))
import case as C  # noqa: E402

OUT = os.path.join(SLIM, "conceito", "img")
GLB = os.path.join(SLIM, "case", "montagem", "conjunto.glb")
ENV = json.load(open(os.path.join(SLIM, "case", "envelope_regua.json"), encoding="utf-8"))
ENVP = json.load(open(os.path.join(SLIM, "case", "envelope_principal.json"), encoding="utf-8"))
BOARD_POSTS = C.POSTS + C.NEW_POSTS
RULER_M2 = [(f["x_left"] + u, f["y"], f["z_bottom"], f["row"]) for f in ENV["fileiras"] for u in f["m2_u"]]
LID_SCREWS = [(-62.0, -14.0, "baixo"), (60.0, -14.0, "baixo"), (145.0, -14.0, "baixo"), (145.0, 65.0, "baixo"), (60.0, 64.0, "baixo"),
              (-98.0, 52.0, "atravessa")]   # last: through the base post H5 and the board, into the lid (clamps the three)
COL = {"mesh279": "#1f3b73", "mesh0": "#555555", "mesh9": "#2e7d32"}


def meshes():
    import pyvista as pv
    import trimesh
    sc = trimesh.load(GLB, file_type="gltf", force="scene")
    out = []
    for name in sc.graph.nodes_geometry:
        T, g = sc.graph[name]
        m = sc.geometry[g]
        v = trimesh.transform_points(m.vertices, T)
        v = np.column_stack([v[:, 2], v[:, 0], v[:, 1]])
        f = np.column_stack([np.full(len(m.faces), 3), m.faces]).ravel()
        out.append((name, pv.PolyData(v, f)))
    return out


def section(ax, ms, normal, origin, ix, iy):
    from matplotlib.collections import LineCollection
    for name, m in ms:
        s = m.slice(normal=normal, origin=origin)
        if s.n_points == 0 or not s.lines.size:
            continue
        ln = s.lines.reshape(-1, 3)[:, 1:]
        segs = [((s.points[a][ix], s.points[a][iy]), (s.points[b][ix], s.points[b][iy])) for a, b in ln]
        ax.add_collection(LineCollection(segs, colors=COL.get(name, "#9e9e9e"), linewidths=1.5 if name in COL else 0.7))


def screw(ax, x, z_head, z_tip, up, col, ls="-", label=None):
    """schematic M2: head D3.8 x 1.3 at z_head, shank D2 to z_tip; up=True: head at the bottom (screwed upwards)"""
    from matplotlib.patches import Rectangle
    h = 1.3
    if up:
        ax.add_patch(Rectangle((x - 1.9, z_head), 3.8, h, fc="none", ec=col, lw=1.4, ls=ls))
        ax.add_patch(Rectangle((x - 1.0, z_head + h), 2.0, z_tip - z_head - h, fc="none", ec=col, lw=1.4, ls=ls))
    else:
        ax.add_patch(Rectangle((x - 1.9, z_head), 3.8, h, fc="none", ec=col, lw=1.4, ls=ls))
        ax.add_patch(Rectangle((x - 1.0, z_tip), 2.0, z_head - z_tip, fc="none", ec=col, lw=1.4, ls=ls))
    if label:
        ax.annotate(label, (x, z_head + (0 if up else 1.3)), xytext=(x + 8, z_head + (27 if up else 6)), fontsize=8, color=col,
                    arrowprops=dict(arrowstyle="->", lw=0.6, color=col))


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, FancyBboxPatch, Polygon
    ms = meshes()
    # ---------------- plan
    fig, ax = plt.subplots(figsize=(18, 8))
    ax.add_patch(FancyBboxPatch((C.LEFT + C.CORNER_R, C.FRONT + C.CORNER_R), C.RIGHT - C.LEFT - 2 * C.CORNER_R, C.BACK - C.FRONT - 2 * C.CORNER_R,
                                boxstyle="round,pad=%.1f" % C.CORNER_R, fc="none", ec="k", lw=1.5))
    ax.add_patch(Polygon(ENVP["placa"]["contorno"], closed=True, fc="#2e7d32", alpha=0.12, ec="#2e7d32"))
    for f in ENV["fileiras"]:
        ax.add_patch(FancyBboxPatch((f["x_left"], f["y"] - 7.5), f["x_right"] - f["x_left"], 15, boxstyle="square,pad=0", fc="#c8a26b", alpha=0.2, ec="#8d6e63"))
    ax.add_patch(FancyBboxPatch((C.BAY[0], C.BAY[1]), C.BAY[2] - C.BAY[0], C.BAY[3] - C.BAY[1], boxstyle="square,pad=0", fc="none", ec="#1565c0", ls="-."))
    ax.text((C.BAY[0] + C.BAY[2]) / 2, 10, "bateria", ha="center", color="#1565c0", fontsize=8)
    for i, (x, y) in enumerate(BOARD_POSTS):
        ax.add_patch(Circle((x, y), 3.0, fc="#2e7d32", alpha=0.5, ec="k"))
        ax.text(x, y, "P", ha="center", va="center", fontsize=7, color="w")
    for x, y, z, r in RULER_M2:
        ax.add_patch(Circle((x, y), 3.0, fc="#8d6e63", ec="k"))
        ax.text(x, y, "R", ha="center", va="center", fontsize=7, color="w")
    for x, y, kind in LID_SCREWS:
        ax.add_patch(Circle((x, y), 3.0, fc="none", ec="#c0392b", lw=1.8, ls="--"))
        ax.text(x, y, "T" if kind == "baixo" else "T+P", ha="center", va="center", fontsize=7, color="#c0392b", fontweight="bold")
    leg = ["P  placa → base: M2 autoatarraxante, DE CIMA, no pilar Ø6 da base (%d)" % len(BOARD_POSTS),
           "R  régua + grade → base: M2 × 6 DE CIMA, porca sextavada no bolso da base (%d)" % len(RULER_M2),
           "T  tampo → base: HOJE NÃO HÁ NADA. Proposta: M2 DE BAIXO, pelo piso, numa torre do tampo (5)",
           "T+P  proposta: M2 DE BAIXO pelo pilar H5 e pela placa até o tampo: prende os três juntos (1)"]
    for i, t in enumerate(leg):
        ax.text(C.LEFT, C.FRONT - 5 - 3.6 * i, t, fontsize=9, color=["#2e7d32", "#8d6e63", "#c0392b", "#c0392b"][i])
    ax.set_xlim(C.LEFT - 4, C.RIGHT + 4)
    ax.set_ylim(C.FRONT - 21, C.BACK + 4)
    ax.set_aspect("equal")
    ax.set_title("Fixações do case (planta esquemática, mm): o que existe (cheio) e a proposta para o tampo (tracejado vermelho)", fontsize=11)
    ax.grid(alpha=0.15)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "r25_fixacao_planta.png"), dpi=110)
    plt.close(fig)
    # ---------------- sections
    fig, axs = plt.subplots(3, 1, figsize=(17, 15))
    # 1. through H7 (board screw) along x, left end
    ax = axs[0]
    yA = C.NEW_POSTS[1][1]
    section(ax, ms, (0, 1, 0), (0, yA, 0), 0, 2)
    xh = C.NEW_POSTS[1][0]
    screw(ax, xh, C.BOARD_BOT + C.BOARD_T, 3.0, False, "#2e7d32", label="placa → base: M2 autoatarraxante de cima (H7)")
    ax.annotate("tampo: apoiado na base em z 8,0,\nnada o prende", (-30, 8.0), xytext=(-40, 28), fontsize=8, color="#c0392b", arrowprops=dict(arrowstyle="->", color="#c0392b"))
    ax.set_xlim(C.LEFT - 3, -20)
    ax.set_ylim(-1, 36)
    ax.set_aspect("equal")
    ax.set_title("Corte 1 (hoje): y = %.2f, pelo pilar H7 e pelo knob do volume. Azul = tampo, cinza escuro = base, verde = placa" % yA, fontsize=10)
    ax.grid(alpha=0.15)
    # 2. through the left M2 of row 1 along y
    ax = axs[1]
    xr, yr, zr, r = RULER_M2[0]
    section(ax, ms, (1, 0, 0), (xr, 0, 0), 1, 2)
    ax.annotate("régua + grade → base: M2 × 6 de cima\n+ porca no bolso da guia da base", (yr, zr + 4), xytext=(yr + 10, zr + 18), fontsize=8, color="#8d6e63",
                arrowprops=dict(arrowstyle="->", color="#8d6e63"))
    ax.set_xlim(C.FRONT - 3, C.BACK + 3)
    ax.set_ylim(-1, 36)
    ax.set_aspect("equal")
    ax.set_title("Corte 2 (hoje): x = %.1f, pelo M2 esquerdo da régua da fileira 1 (a ferragem é a do modelo de montagem)" % xr, fontsize=10)
    ax.grid(alpha=0.15)
    # 3. proposal: lid screws from below (front-right corner) and the through-screw at H5
    ax = axs[2]
    yP = 52.0
    section(ax, ms, (0, 1, 0), (0, yP, 0), 0, 2)
    xs = -98.0
    screw(ax, xs, 0.0, 14.0, True, "#c0392b", ls="--", label="proposta T+P: M2 × 14 de baixo, pelo pilar H5 e pela placa,\naté uma torre do tampo (prende base, placa e tampo)")
    ax.add_patch(plt.Rectangle((xs - 2.5, C.BOARD_BOT + C.BOARD_T), 5, 7.0, fc="none", ec="#c0392b", ls="--", lw=1.2))
    ax.set_xlim(C.LEFT - 3, -20)
    ax.set_ylim(-1, 36)
    ax.set_aspect("equal")
    ax.set_title("Corte 3 (proposta): y = 52,0, pelo pilar H5 no canto traseiro esquerdo: torre do tampo (tracejada) sobre a placa", fontsize=10)
    ax.grid(alpha=0.15)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "r25_fixacao_cortes.png"), dpi=105)
    plt.close(fig)
    print("ok")


if __name__ == "__main__":
    main()
