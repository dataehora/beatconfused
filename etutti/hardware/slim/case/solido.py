"""eTutti Slim (R54SL): the closed-solid rule for every PRINTED part. A print file (STEP and STL) is exported only if it is ONE closed, valid solid:
0 open edges, 0 non-manifold edges, positive volume, one body. Otherwise the export STOPS (non-zero exit) and the file is deleted.

    import solido
    rep = solido.exporta(wp, "out/tampo", "tampo")        # writes out/tampo.step and out/tampo.stl, returns the report (dict)

    python solido.py a.stl b.step ...                     # checks existing files and prints the report; exit 1 if any fails
"""
import os
import sys
from collections import Counter

import cadquery as cq
import numpy as np

TOL_STL, ANG_STL = 0.05, 0.1


def _stl_report(path):
    """reads the STL file itself (binary or ASCII, via vtk) and counts the edges of the welded mesh"""
    import pyvista as pv
    m = pv.read(path).clean(tolerance=1e-7, absolute=True)
    faces = m.faces.reshape(-1, 4)[:, 1:]
    edges = Counter()
    for a, b, c in faces:
        for e in ((a, b), (b, c), (c, a)):
            edges[(e[0], e[1]) if e[0] < e[1] else (e[1], e[0])] += 1
    abertas = sum(1 for n in edges.values() if n == 1)
    nao_manifold = sum(1 for n in edges.values() if n > 2)
    lab = m.connectivity()
    corpos = len(np.unique(lab.cell_data["RegionId"]))
    return {"arestas_abertas": abertas, "nao_manifold": nao_manifold, "corpos": corpos, "volume_cm3": round(float(m.volume) / 1000, 3), "triangulos": int(len(faces))}


def _step_report(path):
    from OCP.BRep import BRep_Tool
    from OCP.TopAbs import TopAbs_EDGE, TopAbs_FACE
    from OCP.TopExp import TopExp
    from OCP.TopoDS import TopoDS
    from OCP.TopTools import TopTools_IndexedDataMapOfShapeListOfShape
    sols = cq.importers.importStep(path).solids().vals()
    abertas = nao_manifold = 0
    tol = 0.0
    for s in sols:
        m = TopTools_IndexedDataMapOfShapeListOfShape()
        TopExp.MapShapesAndAncestors_s(s.wrapped, TopAbs_EDGE, TopAbs_FACE, m)
        for i in range(1, m.Size() + 1):
            e = TopoDS.Edge_s(m.FindKey(i))
            if BRep_Tool.Degenerated_s(e):
                continue
            tol = max(tol, BRep_Tool.Tolerance_s(e))
            n = m.FindFromIndex(i).Size()
            if n == 1:
                # a seam edge of a periodic face is listed once but used twice by that face: not open
                f = TopoDS.Face_s(m.FindFromIndex(i).First())
                if not BRep_Tool.IsClosed_s(e, f):
                    abertas += 1
            elif n > 2:
                nao_manifold += 1
    return {"arestas_abertas": abertas, "nao_manifold": nao_manifold, "corpos": len(sols), "valido": all(s.isValid() for s in sols),
            "volume_cm3": round(sum(s.Volume() for s in sols) / 1000, 3), "tolerancia_max_mm": round(tol, 4)}


def problemas(rep):
    out = []
    for tipo in ("step", "stl"):
        r = rep.get(tipo)
        if not r:
            continue
        if r["arestas_abertas"] or r["nao_manifold"]:
            out.append("%s: %d arestas abertas, %d nao-manifold" % (tipo, r["arestas_abertas"], r["nao_manifold"]))
        if r["corpos"] != 1:
            out.append("%s: %d corpos" % (tipo, r["corpos"]))
        if r["volume_cm3"] <= 0:
            out.append("%s: volume %.3f" % (tipo, r["volume_cm3"]))
        if tipo == "step" and not r["valido"]:
            out.append("step: solido invalido")
    return out


def confere(step=None, stl=None):
    rep = {}
    if step:
        rep["step"] = _step_report(step)
    if stl:
        rep["stl"] = _stl_report(stl)
    return rep


def exporta(wp, base, nome, tolerance=TOL_STL, angular=ANG_STL):
    """wp: a CadQuery Workplane or Shape; base: path without extension"""
    step, stl = base + ".step", base + ".stl"
    for p in (step, stl):
        if os.path.exists(p):
            os.remove(p)
    cq.exporters.export(wp, step)
    cq.exporters.export(wp, stl, tolerance=tolerance, angularTolerance=angular)
    rep = confere(step, stl)
    ruim = problemas(rep)
    if ruim:
        for p in (step, stl):
            os.remove(p)
        print("SOLIDO REPROVADO %s: %s" % (nome, "; ".join(ruim)), flush=True)
        sys.exit(1)
    s = rep["stl"]
    print("solido %s: fechado (0 abertas, 0 nao-manifold, 1 corpo), %.3f cm3 (STEP %.3f, tol max %.4f)" % (nome, s["volume_cm3"], rep["step"]["volume_cm3"], rep["step"]["tolerancia_max_mm"]), flush=True)
    return rep


if __name__ == "__main__":
    falhou = False
    for p in sys.argv[1:]:
        rep = confere(step=p) if p.lower().endswith(".step") else confere(stl=p)
        r = problemas(rep)
        falhou |= bool(r)
        print(p, rep, "REPROVADO: " + "; ".join(r) if r else "OK")
    sys.exit(1 if falhou else 0)
