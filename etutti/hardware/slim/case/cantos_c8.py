"""eTutti Slim (SPEC §8.38 item 1, session C8): the shell's front corners and step corners, C7 (main) against C8, with the open / non-manifold edges of each mesh drawn in red.

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/case/cantos_c8.py
    -> case/renders/c8_cantos_frente.png, c8_cantos_degraus.png, case/out/cantos_c8.json

Both meshes come from the assembly GLB (the file the Chat inspected): C7 = the one committed on main before this session, C8 = case/montagem/conjunto.glb.
"""
import json
import os
import subprocess
import sys
import tempfile

import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..")))
import verificacao as V  # noqa: E402

REN = os.path.join(HERE, "renders")
OLD_COMMIT = "0e362fc"                       # main when session C8 started (the C7 model)
GLB = "etutti/hardware/slim/case/montagem/conjunto.glb"


def blocks(b):
    if isinstance(b, pv.MultiBlock):
        for x in b:
            if x is not None:
                yield from blocks(x)
    else:
        yield b


def shell(path):
    """the shell's mesh from the GLB, back in the instrument's frame (the export writes (y, z, x))"""
    for m in blocks(pv.read(path)):
        b = m.bounds
        if b[5] - b[4] > 240 and b[3] - b[2] > 20:
            m = m.extract_surface(algorithm="dataset_surface")
            p = np.array(m.points)
            m.points = p[:, [2, 0, 1]]
            return m.clean(tolerance=1e-6, absolute=True)
    V.falha("casca nao encontrada em %s" % path)


def bad_edges(m):
    o = m.extract_feature_edges(boundary_edges=True, non_manifold_edges=False, feature_edges=False, manifold_edges=False)
    n = m.extract_feature_edges(boundary_edges=False, non_manifold_edges=True, feature_edges=False, manifold_edges=False)
    length = float(o.compute_cell_sizes()["Length"].sum()) if o.n_cells else 0.0
    return o, n, {"arestas_abertas": int(o.n_cells), "comprimento_abertas_mm": round(length, 2), "nao_manifold": int(n.n_cells)}


def shot(m, o, n, focal, direction, scale, size=(900, 700)):
    pl = pv.Plotter(off_screen=True, window_size=size)
    pl.set_background("white")
    pl.add_mesh(m, color="#efe6d2", smooth_shading=False, show_edges=False)
    fe = m.extract_feature_edges(feature_angle=20, boundary_edges=False, non_manifold_edges=False, manifold_edges=False)
    if fe.n_cells:
        pl.add_mesh(fe, color="#8a8270", line_width=1)
    for e in (o, n):
        if e.n_cells:
            pl.add_mesh(e, color="#e00000", line_width=7, render_lines_as_tubes=True)
    d = np.array(direction, float)
    d /= np.linalg.norm(d)
    pl.camera_position = [tuple(np.array(focal) + 120 * d), tuple(focal), (0, 0, 1)]
    pl.camera.parallel_projection = True
    pl.camera.parallel_scale = scale
    img = pl.screenshot(return_img=True)
    pl.close()
    return Image.fromarray(img)


def sheet(path, rows, titles, heading):
    w, h = rows[0][0].size
    out = Image.new("RGB", (w * len(rows[0]), h * len(rows) + 60), "white")
    d = ImageDraw.Draw(out)
    f = ImageFont.truetype("arialbd.ttf", 26)
    d.text((20, 14), heading, fill="black", font=f)
    for j, row in enumerate(rows):
        for i, im in enumerate(row):
            out.paste(im, (i * w, 60 + j * h))
            d.text((i * w + 14, 60 + j * h + 10), titles[j][i], fill="black", font=f)
    out.save(path)


def main():
    T0 = V.inicio()
    root = subprocess.check_output(["git", "rev-parse", "--show-toplevel"], cwd=HERE, text=True).strip()
    with tempfile.TemporaryDirectory() as tmp:
        old = os.path.join(tmp, "c7.glb")
        with open(old, "wb") as f:
            f.write(subprocess.check_output(["git", "show", "%s:%s" % (OLD_COMMIT, GLB)], cwd=root))
        meshes = {"C7": shell(old), "C8": shell(os.path.join(HERE, "montagem", "conjunto.glb"))}
    edges, rep = {}, {}
    for k, m in meshes.items():
        o, n, r = bad_edges(m)
        edges[k], rep[k] = (o, n), r
    views = {"frente": [("canto da frente, esquerda", (-100, -15.5, 15.0), (-1, -1, 0.9), 6.0), ("canto da frente, direita", (146, -15.5, 15.0), (1, -1, 0.9), 6.0)],
             "degraus": [("degraus, parede esquerda (x -19)", (-19, 24.0, 18.0), (1, -0.9, 1.0), 6.0), ("degraus, parede direita (x 142)", (142, 24.0, 18.0), (-1, -0.9, 1.0), 6.0)]}
    files = []
    for name, vs in views.items():
        rows, titles = [], []
        for k in ("C7", "C8"):
            rows.append([shot(meshes[k], *edges[k], f, d, s) for _, f, d, s in vs])
            titles.append(["%s: %s" % (k, t) for t, *_ in vs])
        p = os.path.join(REN, "c8_cantos_%s.png" % name)
        sheet(p, rows, titles, "Casca: %s (vermelho = aresta aberta ou não-manifold). C7: %d abertas + %d não-manifold; C8: %d + %d" % (
            "cantos de cima da frente" if name == "frente" else "quinas dos degraus", rep["C7"]["arestas_abertas"], rep["C7"]["nao_manifold"], rep["C8"]["arestas_abertas"], rep["C8"]["nao_manifold"]))
        files.append(p)
    js = os.path.join(HERE, "out", "cantos_c8.json")
    json.dump(rep, open(js, "w", encoding="utf-8"), indent=1)
    print(json.dumps(rep))
    V.exige(files + [js], T0, "cantos_c8")


if __name__ == "__main__":
    main()
