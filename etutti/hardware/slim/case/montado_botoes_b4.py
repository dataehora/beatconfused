"""B4: runs conceito/scripts/montado_botoes.py (the Chat's script, unchanged) on a machine without `trimesh`: the two things it takes from trimesh
(reading the GLB and the button STLs) are served by the repo's own GLB reader and by pyvista.  CadQuery venv python."""
import base64
import json
import os
import sys
import types

import numpy as np
import pyvista as pv

HERE = os.path.dirname(os.path.abspath(__file__))
SLIM = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(SLIM, "conceito", "scripts"))
sys.path.insert(0, os.path.join(SLIM, "..", "student_v01", "model3d"))
import glb  # noqa: E402


class Mesh:
    def __init__(self, v, f):
        self.vertices, self.faces = np.array(v, dtype=float), np.array(f)

    def copy(self):
        return Mesh(self.vertices, self.faces)

    def apply_translation(self, t):
        self.vertices = self.vertices + np.array(t, dtype=float)


def load_stl(path):
    m = pv.read(path).triangulate()
    return Mesh(m.points, m.faces.reshape(-1, 4)[:, 1:])


sys.modules["trimesh"] = types.SimpleNamespace(load=load_stl)
import montado_botoes as M  # noqa: E402


def glb_meshes():
    """pyvista's export_gltf writes TEXT glTF (base64 buffers) under the .glb name: same walk as glb.read, no unit or axis change"""
    doc = json.load(open(M.GLB, encoding="utf-8"))
    bufs = [base64.b64decode(x["uri"].split(",", 1)[1]) for x in doc["buffers"]]

    def acc(i):
        a = doc["accessors"][i]
        v = doc["bufferViews"][a["bufferView"]]
        n, dt = glb.NCOMP[a["type"]], np.dtype(glb.DTYPE[a["componentType"]])
        off = v.get("byteOffset", 0) + a.get("byteOffset", 0)
        stride = v.get("byteStride", 0) or dt.itemsize * n
        return np.array(np.ndarray((a["count"], n), dtype=dt, buffer=bufs[v["buffer"]], offset=off, strides=(stride, dt.itemsize)))
    out = []

    def visit(i, parent):
        node = doc["nodes"][i]
        m = parent @ glb._matrix(node)
        if "mesh" in node:
            for prim in doc["meshes"][node["mesh"]]["primitives"]:
                if prim.get("mode", 4) != 4:
                    continue
                p = acc(prim["attributes"]["POSITION"]).astype(float) @ m[:3, :3].T + m[:3, 3]
                f = (acc(prim["indices"]).reshape(-1, 3) if "indices" in prim else np.arange(len(p)).reshape(-1, 3)).astype(np.int64)
                mat = doc["materials"][prim["material"]] if "material" in prim else {}
                rgb = tuple(mat.get("pbrMetallicRoughness", {}).get("baseColorFactor", [0.8, 0.8, 0.8])[:3])
                v = np.column_stack([p[:, 2], p[:, 0], p[:, 1]])      # Y-up of the file -> instrument, as the original script does
                out.append((M.to_pv(Mesh(v, f)), rgb))
        for c in node.get("children", []):
            visit(c, m)
    for root in doc["scenes"][doc.get("scene", 0)]["nodes"]:
        visit(root, np.eye(4))
    return out


M.glb_meshes = glb_meshes
_show = pv.Plotter.show


def show_whole(self, *a, **k):          # C6: same camera, pulled back so no corner of the instrument is cut
    self.camera.zoom(0.86)
    self.camera.SetWindowCenter(-0.12, -0.14)
    return _show(self, *a, **k)


pv.Plotter.show = show_whole
sys.exit(M.main())
