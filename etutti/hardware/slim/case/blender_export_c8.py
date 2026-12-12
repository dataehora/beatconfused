"""C8 / R55SL: export every part of the assembled instrument, at its fit-check position, for the Blender model.  CadQuery venv python.
    python etutti/hardware/slim/case/blender_export_c8.py   -> case/blender/build/{malhas.npz, partes.json}
The parts and their positions are the ones of case/montagem.py (the scene the fit check and the assembly pictures use); the item numbers and the exploded offsets are
case/explodida.py's (same numbers as COMPRAS.md).  Then: blender -b --python case/blender/monta.py."""
import json
import os
import sys

import numpy as np
import pyvista as pv

HERE = os.path.dirname(os.path.abspath(__file__))
SL = os.path.dirname(HERE)
sys.path[:0] = [HERE, SL]
import verificacao as V  # noqa: E402
T0 = V.inicio()
import montagem as M  # noqa: E402
import explodida as E  # noqa: E402
import case as C  # noqa: E402

OUT = os.path.join(HERE, "blender", "build")
os.makedirs(OUT, exist_ok=True)
ENV, CP, CR, S = M.ENV, M.CP, M.CR, M.CP.S
VALUE = {S.first(c, "ref")[1]: S.first(c, "value")[1] for c in S.find(S.first(CP._t, "components"), "comp")}
NAMED = {"J101": "Soquete M.2 (MicroMod)", "J201": "USB-C TYPE-C-31-M-12", "J202": "Conector da bateria JST B2B-PH-K", "J301": "PJ-320A", "D401": "LED bicolor",
         "RV401": "Volume PRS11R-415F-S", "SW401": "Chave de registros SRBV170501", "U102": "MKL02Z32VFG4"}
NOTE = {}                                             # (row, note) -> position in the row
for r, ri in enumerate(ENV["fileiras"]):
    for i, k in enumerate(sorted(ri["keys"], key=lambda k: k["x"])):
        NOTE[(r, k["note"])] = i + 1
count = {}


def nxt(k):
    count[k] = count.get(k, 0) + 1
    return count[k]


def nearest_key(m):
    cx, cy = (m.bounds[0] + m.bounds[1]) / 2, (m.bounds[2] + m.bounds[3]) / 2
    return min(((abs(k["x"] - cx) + abs(k["y"] - cy), r, k) for r, ri in enumerate(ENV["fileiras"]) for k in ri["keys"]), key=lambda t: t[0])[1:]


def row_of(m):
    cy = (m.bounds[2] + m.bounds[3]) / 2
    return min(range(4), key=lambda r: abs(ENV["fileiras"][r]["y"] - cy))


def name_of(item, m, nm):
    """-> (object name, collection, material kind).  Meshes that get the same object name are joined into one object."""
    if item == 13:
        return "Bandeja", "Case", "case"
    if item == 12:
        return "Casca", "Case", "case"
    if item == 25:
        return "Guia de luz VCC LFB050CTP", "Case", "luz"
    if item == 22:
        return "Porca M2 R%d #%d" % (row_of(m) + 1, nxt(("porca", row_of(m)))), "Fixacoes", "metal"
    if item in (14, 21):
        r = row_of(m)
        base = "Espacador" if item == 14 else "SPP-M2-6"
        return "%s R%d #%d" % (base, r + 1, nxt((base, r))), "Fixacoes", "plastico" if item == 14 else "metal"
    if item == 18:
        return "SIK-M2-8 #%d" % nxt("sik8"), "Fixacoes", "metal"
    if item == 19:
        return "SIK-M2-14 #1", "Fixacoes", "metal"
    if item == 20:
        return "SPP-M2-5 #%d" % nxt("spp5"), "Fixacoes", "metal"
    if item == 17:
        return "SHCL-M2.5-3 (parafuso do modulo)", "Fixacoes", "metal"
    if item == 4:
        return "H101 espacador Wurth 9774025151R", "Fixacoes", "metal"
    if item == 9:
        return "Modulo MicroMod Teensy DEV-16402", "Placa principal", "peca"
    if item == 1:
        if nm == "placa":
            return "Placa principal (PCB 1,6 mm)", "Placa principal", "pcb"
        return "%s %s" % (nm, NAMED.get(nm, VALUE.get(nm, ""))), "Placa principal", "peca"
    if item in (5, 6, 7, 8, 26):
        ref = {5: "SW401", 6: "J301", 7: "D401", 8: "RV401", 26: "J202"}[item]
        return "%s %s" % (ref, NAMED[ref]), "Placa principal", "peca"
    if item == 2:
        if nm.startswith("regua"):
            return "Regua %d" % (int(nm[5:]) + 1), "Reguas", "pcb"
        ref, r = nm.rsplit("_r", 1)
        kind = {"U9": "74HC595", "J1": "FFC 8 vias"}.get(ref, "TMAG5253" if ref.startswith("U") else "capacitor")
        return "Regua %d - %s %s" % (int(r) + 1, ref, kind), "Reguas", "peca"
    if item == 3:
        return "Grade %d" % (int(nm[5:]) + 1), "Reguas", "pcb"
    if item in (11, 15):
        r, k = nearest_key(m)
        return "%s R%d-%02d (%s)" % ("Switch KS-33D" if item == 11 else "Cabeca de botao", r + 1, NOTE[(r, k["note"])], k["note"]), "Teclado", "plastico"
    if item == 16:
        return ("Knob registros" if nm == "knob_registros" else "Knob volume"), "Knobs", "plastico"
    if item == 24:
        return "Cabo FFC 20 mm fileira %d" % (int(nm[4:]) + 1), "Cabos FFC", "cabo"
    if item == 10:
        return "Bateria LP803040", "Bateria e fios", "plastico"
    if item == 27:
        if nm == "plugue_bateria":
            return "Plugue JST PHR-2", "Bateria e fios", "plastico"
        if nm.startswith("termo"):
            return "Termo-retratil #%d" % nxt("termo"), "Bateria e fios", "plastico"
        return "Fio %d da bateria (%s)" % (nxt("fio"), "+" if "p" in nm.lower().split("_")[-1] or "vbat" in nm.lower() else "-"), "Bateria e fios", "plastico"
    if item == 23:
        return "Pe de silicone #%d" % nxt("pe"), "Case", "borracha"
    V.falha("peca sem nome: item %s %s" % (item, nm))


parts = E.parts(names=True)
flat = []
for item, m, col, nm in parts:
    if item == 23:                                    # the 17 feet are one mesh: split
        bodies = m.connectivity().split_bodies()
        flat += [(item, b.extract_surface(), col, nm) for b in sorted(bodies, key=lambda b: (round(b.center[1]), round(b.center[0])))]
    else:
        flat.append((item, m, col, nm))

objs = {}
for item, m, col, nm in flat:
    name, coll, kind = name_of(item, m, nm)
    if item == 27 and name.startswith("Fio"):
        name = name.replace("(-)", "(+)" if col == "#c0392b" else "(-)").replace("(+)", "(+)" if col == "#c0392b" else "(-)")
    o = objs.setdefault(name, {"colecao": coll, "tipo": kind, "item": item, "desl": [float(E.XY.get(item, (0, 0))[0]), float(E.XY.get(item, (0, 0))[1]), E.ITEMS[item][2] * 1.25], "trechos": []})
    if o["item"] != item and not (item == 5):
        V.falha("nome repetido em itens diferentes: %s (%s, %s)" % (name, o["item"], item))
    t = m.extract_surface().triangulate()
    pts = np.asarray(t.points, dtype=np.float64)
    tri = np.asarray(t.faces, dtype=np.int64).reshape(-1, 4)[:, 1:]
    o["trechos"].append((pts, tri, col))

arrays, meta = {}, []
for i, (name, o) in enumerate(objs.items()):
    base, pts, tri, mat, cols = 0, [], [], [], []
    for p, f, col in o["trechos"]:
        if col not in cols:
            cols.append(col)
        pts.append(p)
        tri.append(f + base)
        mat.append(np.full(len(f), cols.index(col), dtype=np.int32))
        base += len(p)
    pts, tri, mat = np.vstack(pts), np.vstack(tri), np.concatenate(mat)
    arrays["v%d" % i], arrays["f%d" % i], arrays["m%d" % i] = pts, tri, mat
    meta.append({"i": i, "nome": name, "colecao": o["colecao"], "tipo": o["tipo"], "item": o["item"], "desl": o["desl"], "cores": cols})

want = {k: v[1] for k, v in E.ITEMS.items()}          # quantities of the exploded view / shopping list
got = {}
for p in meta:
    got[p["item"]] = got.get(p["item"], 0) + 1
UNIT = (3, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24)       # one object per unit (the other items are assemblies of several objects)
bad = {n: (got.get(n, 0), want[n]) for n in UNIT if got.get(n, 0) != want[n]}
bad.update({2: (len([p for p in meta if p["nome"] in ("Regua %d" % r for r in range(1, 5))]), want[2])} if len([p for p in meta if p["nome"] in ("Regua %d" % r for r in range(1, 5))]) != want[2] else {})
print("objetos %d | por item: %s" % (len(meta), sorted(got.items())))
if bad:
    V.falha("quantidades diferentes da vista explodida (item: tem, esperado): %s" % bad)
np.savez_compressed(os.path.join(OUT, "malhas.npz"), **arrays)
json.dump({"objetos": meta, "itens": {str(k): {"legenda": v[0], "qtd": v[1], "objetos": got.get(k, 0)} for k, v in E.ITEMS.items()}},
          open(os.path.join(OUT, "partes.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
V.exige([os.path.join(OUT, "malhas.npz"), os.path.join(OUT, "partes.json")], T0, "blender_export_c8")
