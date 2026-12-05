"""eTutti Slim — R23SL concept (Chat): the knob line aligned with ROW 4 (y = 48.06, the row-4 key centres).

    python etutti/hardware/slim/conceito/scripts/r23_knobs_fileira4.py

Option A (order kept): volume RK117 (-71.5; 48.06), registers SRBV (-51.5; 48.06), LED (-38.5; 48.06).
Option B (swapped):    registers SRBV (-71.0; 48.06), volume RK117 (-50.5; 48.06), LED (-38.0; 48.06).  Rebuilds the lid with case/case.py's own
build_lid()/build_ring() and these centres (CadQuery), takes everything else from case/montagem/conjunto.glb, moves the knobs, their
parts and the LED, adds the 32 buttons (as montado_botoes.py) and writes:
  conceito/img/r23_iso_atual.png, r23_iso_proposta.png  (same camera as montado_com_botoes_iso)
  conceito/img/r23_topo_atual_proposta.png              (top view of the left end, current vs proposal)
  conceito/img/r23_planta_pe.png                        (plan of the board's foot with the parts' footprints and the conflicts)
Concept only: nothing in case/, pcb/ or the SPEC's contracts is changed.  pip: cadquery, trimesh, pyvista, matplotlib.
"""
import json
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
import montado_botoes as MB  # noqa: E402

Y4 = 48.064409910036346
OLD = {"vol": (-80.0, 55.5), "reg": (-51.5, 55.5), "led": (-38.5, 55.5)}
OPT_A = {"vol": (-71.5, Y4), "reg": (-51.5, Y4), "led": (-38.5, Y4)}     # order kept (volume left)
OPT_B = {"vol": (-50.5, Y4), "reg": (-71.0, Y4), "led": (-38.0, Y4)}     # swapped (registers left, volume next to the LED)
NEW = OPT_A
# glb nodes (identified by their bounds in conjunto.glb): knob + its marker, the part, the cut shaft
GROUPS = {"vol": ["mesh283", "mesh284", "mesh122"], "reg": ["mesh281", "mesh282", "mesh123", "mesh138"], "led": ["mesh57"]}
LID, PIPE = "mesh279", "mesh280"
LID_COL, PIPE_COL = (0.86, 0.84, 0.80), (0.95, 0.85, 0.40)


def cq_mesh(wp):
    tmp = os.path.join("/tmp", "r23_%d.stl" % id(wp))
    C.cq.exporters.export(wp, tmp, tolerance=0.05, angularTolerance=0.1)
    return MB.to_pv(trimesh.load(tmp))


def lid_for(pos):
    C.VOL, C.REG, C.LED_RING = pos["vol"], pos["reg"], pos["led"]
    lid, _ = C.build_lid()
    return cq_mesh(lid), cq_mesh(C.build_ring())


def scene(pos):
    sc = trimesh.load(MB.GLB, file_type="gltf", force="scene")
    lid, pipe = lid_for(pos)
    out = [(lid, LID_COL), (pipe, PIPE_COL)]
    shift = {}
    for k, names in GROUPS.items():
        d = (pos[k][0] - OLD[k][0], pos[k][1] - OLD[k][1], 0.0)
        for n in names:
            shift[n] = d
    for name in sc.graph.nodes_geometry:
        if name in (LID, PIPE):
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
    return out + MB.buttons()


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


def planta(path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, Polygon, Rectangle
    env = json.load(open(os.path.join(SLIM, "case", "envelope_principal.json"), encoding="utf-8"))
    pos = json.load(open(os.path.join(SLIM, "pcb", "principal", "posicao_principal.json"), encoding="utf-8"))["pecas"]
    keys = json.load(open(os.path.join(SLIM, "case", "envelope_regua.json"), encoding="utf-8"))["fileiras"]
    fig, axs = plt.subplots(1, 3, figsize=(24, 8.2))
    pads = json.load(open(os.path.join(SLIM, "pcb", "principal", "posicao_principal.json"), encoding="utf-8"))
    esc = pads["escape_bga"]["retangulo"]
    for ax, (tit, P) in zip(axs, (("ATUAL (A11): knobs em y 55,5", OLD), ("OPÇÃO A (ordem mantida): y 48,06", OPT_A), ("OPÇÃO B (registros à esquerda): y 48,06", OPT_B))):
        ax.add_patch(Rectangle((esc[0], esc[1]), esc[2] - esc[0], esc[3] - esc[1], fc="none", ec="#6a1b9a", ls="--", lw=1.2))
        ax.text(esc[0] + 0.3, esc[1] + 0.5, "zona de escape do BGA", fontsize=7, color="#6a1b9a")
        ax.add_patch(Rectangle((C.LEFT, C.FRONT), C.RIGHT - C.LEFT, C.BACK - C.FRONT, fill=False, lw=2, ec="#444"))
        ax.add_patch(Polygon(env["placa"]["contorno"], closed=True, fc="#2e7d32", alpha=0.15, ec="#1b5e20", lw=1.5))
        if P is not OLD:   # where the foot of the board must grow (proposal)
            ax.add_patch(Rectangle((-80.2, 41.3), 80.2 - 58.5, 47.0 - 41.3, fc="none", ec="#1b5e20", lw=1.5, ls="--"))
            ax.text(-69.3, 42.2, "pé da placa cresce até y ~41,3", ha="center", fontsize=8, color="#1b5e20")
        ax.add_patch(Rectangle((C.BAY[0], C.BAY[1]), C.BAY[2] - C.BAY[0], C.BAY[3] - C.BAY[1], fc="#c7b9a5", alpha=0.35, ec="#8a7a60", ls=":"))
        ax.text(-78, 20, "baia da bateria\n(até y 36,2)", ha="center", fontsize=8)
        for ref, col, lab in (("J301", "#2b2b2b", "tomada P2"), ("J201", "#777", "USB-C"), ("U101", "#6a1b9a", "RT1062 (BGA)")):
            if ref in pos:
                p = pos[ref]["patio"]
                ax.add_patch(Rectangle((p[0], p[1]), p[2] - p[0], p[3] - p[1], fc=col, alpha=0.3, ec=col))
                ax.text((p[0] + p[2]) / 2, (p[1] + p[3]) / 2, lab, ha="center", va="center", fontsize=8)
        for k, ref, lab, d in (("vol", "RV401", "volume RK117", 15.0), ("reg", "SW401", "registros SRBV", 15.0), ("led", "D401", "LED", 3.0)):
            p0 = pos[ref]
            pa = p0["patio"]
            dx, dy = P[k][0] - p0["x"], P[k][1] - p0["y"]
            ax.add_patch(Rectangle((pa[0] + dx, pa[1] + dy), pa[2] - pa[0], pa[3] - pa[1], fc="none", ec="#555", ls="--"))
            for q in pads["pads"]:
                if q["ref"] == ref and q["furo"] > 0:
                    ax.add_patch(Circle((q["x"] + dx, q["y"] + dy), max(q["w"], q["h"]) / 2, fc="#b8860b", ec="k", lw=0.5))
            ax.add_patch(Circle(P[k], d / 2, fc="#bbb" if k != "led" else "#f4c20d", alpha=0.6, ec="k"))
            if k != "led":
                ax.add_patch(Circle(P[k], C.KNOB_SKIRT_D / 2, fc="none", ec="k", ls=":"))
            ax.text(P[k][0], P[k][1] + (9.5 if k != "led" else 2.5), "%s\n(%.1f; %.2f)" % (lab, P[k][0], P[k][1]), ha="center", fontsize=8)
        C.VOL, C.REG = P["vol"], P["reg"]
        for (tx0, ty0, tx1, ty1, tw, ang) in C.marks():
            ax.plot([tx0, tx1], [ty0, ty1], color="#333", lw=1)
        posts = C.POSTS + (C.NEW_POSTS if P is OLD else [])
        for (x, y) in posts:
            ax.add_patch(Circle((x, y), 3.0, fc="#c0392b", alpha=0.3, ec="#c0392b"))
        ax.add_patch(Circle(C.TIE[:2], C.TIE[2] / 2, fc="#1565c0", alpha=0.3, ec="#1565c0"))
        for r, row in enumerate(keys):
            for kk in row["keys"]:
                if kk["x"] < 30:
                    ax.add_patch(Circle((kk["x"], kk["y"]), 7.5, fc="#1b1b1b" if "#" in kk["note"] else "#f6f3ec", ec="k"))
                    ax.text(kk["x"], kk["y"], kk["note"], ha="center", va="center", fontsize=7, color="w" if "#" in kk["note"] else "k")
        ax.axhline(Y4, color="#d84315", lw=1, ls="-.")
        ax.text(25, Y4 + 0.6, "eixo da fileira 4  y 48,06", color="#d84315", fontsize=8, ha="right")
        if P is OLD:
            ax.axhline(55.5, color="#555", lw=1, ls=":")
        ax.set_xlim(-100, 30)
        ax.set_ylim(-20, 72)
        ax.set_aspect("equal")
        ax.set_title(tit, fontsize=11)
        ax.grid(alpha=0.2)
    fig.suptitle("eTutti Slim R23SL: plantas do pé da placa (mm; x direita, y para trás). Tracejado = pátio da peça; pontilhado = saia D18,4 do knob", fontsize=11)
    fig.tight_layout()
    fig.savefig(path, dpi=110)


def main():
    t0 = time.time()
    iso = [(-175, -150, 165), (30, 28, 8), (0, 0, 1)]
    top = [(-55, 25, 300), (-55, 25, 0), (0, 1, 0)]
    files = []
    labs = {"atual": "ATUAL (A11): knobs em y 55,5", "opcao_a": "R23SL OPCAO A: knobs na linha da fileira 4 (y 48,06), ordem mantida",
            "opcao_b": "R23SL OPCAO B: knobs na linha da fileira 4 (y 48,06), registros a esquerda"}
    for tag, P in (("atual", OLD), ("opcao_a", OPT_A), ("opcao_b", OPT_B)):
        m = scene(P)
        f = os.path.join(OUT, "r23_iso_%s.png" % tag)
        shot(m, f, iso, label=labs[tag])
        files.append(f)
        f = os.path.join(OUT, "r23_topo_%s.png" % tag)
        shot(m, f, top, size=(1400, 1000), parallel=52, label=labs[tag].split(":")[0])
        files.append(f)
    f = os.path.join(OUT, "r23_planta_pe.png")
    planta(f)
    files.append(f)
    bad = [f for f in files if not os.path.isfile(f) or os.path.getmtime(f) < t0]
    for f in files:
        print("gravado", f, time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(os.path.getmtime(f))))
    print("tampo z (topo) no eixo: atual %.2f, proposta %.2f" % (C.S(55.5), C.S(Y4)))
    return 2 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
