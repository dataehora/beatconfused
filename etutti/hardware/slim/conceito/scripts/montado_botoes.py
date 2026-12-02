"""eTutti Slim — instrument fully assembled WITH the 32 buttons (Chat image, evolution of case/renders/montagem_p8_iso.png).

    python etutti/hardware/slim/conceito/scripts/montado_botoes.py

Reads the assembly the Code exports (case/montagem/conjunto.glb: base, board, battery, rulers, switches, lid, LED, knobs),
adds one button per key from estudos/botao/botao.stl (origin = base of the head; textured version on C and F), at the rest
height of each row (estudos/botao/botao.json, base_da_cabeca_repouso_z) over the key centres of case/envelope_regua.json.
Colours: naturals white, sharps black, C and F white with the dotted texture.  Same camera as montagem_p8_iso.
Writes conceito/img/montado_com_botoes_iso.png.  pip: trimesh, pyvista.  Exits non-zero if the image is not written.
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
os.makedirs(OUT, exist_ok=True)

GLB = os.path.join(SLIM, "case", "montagem", "conjunto.glb")
ENV = json.load(open(os.path.join(SLIM, "case", "envelope_regua.json"), encoding="utf-8"))
BOT = json.load(open(os.path.join(SLIM, "estudos", "botao", "botao.json"), encoding="utf-8"))
WHITE, BLACK = "#f6f3ec", "#1b1b1b"


def to_pv(tm):
    f = np.hstack([np.full((len(tm.faces), 1), 3), tm.faces]).astype(np.int64)
    return pv.PolyData(np.asarray(tm.vertices, dtype=float), f.ravel())


def glb_meshes():
    """the exported glTF is Y-up: (gx, gy, gz) = (y, z, x) of the instrument (a cyclic permutation, same handedness)"""
    sc = trimesh.load(GLB, file_type="gltf", force="scene")
    out = []
    for name in sc.graph.nodes_geometry:
        T, gname = sc.graph[name]
        g = sc.geometry[gname].copy()
        g.apply_transform(T)
        v = np.asarray(g.vertices)
        g.vertices = np.column_stack([v[:, 2], v[:, 0], v[:, 1]])
        try:
            c = np.asarray(g.visual.material.baseColorFactor[:3], dtype=float)
            col = c / 255.0 if c.max() > 1.0 else c
        except Exception:  # noqa: BLE001
            col = (0.8, 0.8, 0.8)
        out.append((to_pv(g), tuple(col)))
    return out


def buttons():
    plain = trimesh.load(os.path.join(SLIM, "estudos", "botao", "botao.stl"))
    tex = trimesh.load(os.path.join(SLIM, "estudos", "botao", "botao_textura.stl"))
    zb = {f["fileira"]: f["base_da_cabeca_repouso_z"] for f in BOT["por_fileira"]}
    out = []
    for i, row in enumerate(ENV["fileiras"]):
        z0 = zb[i + 1]
        for k in row["keys"]:
            n = k["note"]
            m = (tex if n[0] in "CF" and "#" not in n else plain).copy()
            m.apply_translation((k["x"], k["y"], z0))        # key centres are absolute (same as montagem.py step 7)
            out.append((to_pv(m), BLACK if "#" in n else WHITE))
    return out


def main():
    t0 = time.time()
    meshes = glb_meshes() + buttons()
    pl = pv.Plotter(off_screen=True, window_size=(1800, 1000))
    pl.set_background("white")
    for m, c in meshes:
        pl.add_mesh(m, color=c, smooth_shading=False)
    pl.camera_position = [(-175, -150, 165), (30, 28, 8), (0, 0, 1)]
    f = os.path.join(OUT, "montado_com_botoes_iso.png")
    pl.show(screenshot=f)
    pl.close()
    if not os.path.isfile(f) or os.path.getmtime(f) < t0:
        print("FALHA: imagem nao gravada")
        return 2
    print("gravado", f, time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(os.path.getmtime(f))), "| botoes:", sum(len(r["keys"]) for r in ENV["fileiras"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
