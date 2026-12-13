"""C9 / R55SL (K2): export every part of the assembled instrument, at its fit-check position (cena_k2.py), for the Blender model.  CadQuery venv python.
    python etutti/hardware/slim/case/blender_export_c9.py   -> case/blender/build/{malhas.npz, partes.json}
The item numbers and the exploded offsets are case/explodida.py's (same numbers as COMPRAS.md).  Then: blender -b --python case/blender/monta.py."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SL = os.path.dirname(HERE)
sys.path[:0] = [HERE, SL]
import verificacao as V  # noqa: E402
T0 = V.inicio()
import cena_k2 as S  # noqa: E402
import explodida as E  # noqa: E402

OUT = os.path.join(HERE, "blender", "build")
os.makedirs(OUT, exist_ok=True)
items = S.build()
arrays, meta = {}, []
for i, it in enumerate(items):
    base, pts, tri, mat, cols = 0, [], [], [], []
    for m, col in it["partes"]:
        t = m.extract_surface(algorithm="dataset_surface").triangulate()
        p = np.asarray(t.points, dtype=np.float64)
        f = np.asarray(t.faces, dtype=np.int64).reshape(-1, 4)[:, 1:]
        if col not in cols:
            cols.append(col)
        pts.append(p)
        tri.append(f + base)
        mat.append(np.full(len(f), cols.index(col), dtype=np.int32))
        base += len(p)
    arrays["v%d" % i], arrays["f%d" % i], arrays["m%d" % i] = np.vstack(pts), np.vstack(tri), np.concatenate(mat)
    n = it["item"]
    meta.append({"i": i, "nome": it["nome"], "colecao": it["colecao"], "tipo": it["tipo"], "item": n,
                 "desl": [float(E.XY.get(n, (0, 0))[0]), float(E.XY.get(n, (0, 0))[1]), E.ITEMS[n][2] * 1.25], "cores": cols})
got = {}
for p in meta:
    got[p["item"]] = got.get(p["item"], 0) + 1
if sorted(got) != sorted(E.ITEMS):
    V.falha("itens da cena diferentes dos da vista explodida: %s x %s" % (sorted(got), sorted(E.ITEMS)))
labels = [{"p": [float(v) for v in p], "n": n} for p, n in S.labels()]
np.savez_compressed(os.path.join(OUT, "malhas.npz"), **arrays)
json.dump({"objetos": meta, "itens": {str(k): {"legenda": v[0], "qtd": v[1], "objetos": got[k]} for k, v in E.ITEMS.items()}, "notas": labels},
          open(os.path.join(OUT, "partes.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("objetos %d" % len(meta))
V.exige([os.path.join(OUT, "malhas.npz"), os.path.join(OUT, "partes.json")], T0, "blender_export_c9")
