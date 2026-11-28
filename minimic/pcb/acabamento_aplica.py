"""Liebling V1, D6: copia a placa posicionada e aplica a arte de uma opcao de acabamento (A, B, C, D) SO para renderizar.
As copias build/liebling_v1_arte<X>.kicad_pcb NAO sao para fabricar. NAO altera kicad/liebling_v1.kicad_pcb.

    "C:/Program Files/KiCad/10.0/bin/python.exe" minimic/pcb/acabamento_aplica.py [A B C D]
Le ../design/arte_d6_<X>.json (gerado por design/acabamento_d6.py). Nas opcoes B, C e D troca o contorno (Edge.Cuts) pelo de chanfros de 4 lados.
"""
import json
import os
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "kicad", "liebling_v1.kicad_pcb")
mm = pcbnew.FromMM


def V(x, y):
    return pcbnew.VECTOR2I(mm(x), mm(y))


def seg(bd, layers, a, b, w):
    for ly in layers:
        s = pcbnew.PCB_SHAPE(bd)
        s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(V(*a)); s.SetEnd(V(*b)); s.SetWidth(mm(w)); s.SetLayer(ly)
        bd.Add(s)


def polyline(bd, layers, pts, w):
    for a, b in zip(pts[:-1], pts[1:]):
        seg(bd, layers, a, b, w)


def polygon(bd, layers, outer, holes=()):
    for ly in layers:
        ps = pcbnew.SHAPE_POLY_SET()
        ps.NewOutline()
        for x, y in outer:
            ps.Append(mm(x), mm(y))
        for h in holes:
            i = ps.NewHole()
            for x, y in h:
                ps.Append(mm(x), mm(y), 0, i)
        s = pcbnew.PCB_SHAPE(bd)
        s.SetShape(pcbnew.SHAPE_T_POLY)
        s.SetPolyShape(ps); s.SetFilled(True); s.SetWidth(0); s.SetLayer(ly)
        bd.Add(s)


def circle(bd, layers, c, r, w):
    for ly in layers:
        s = pcbnew.PCB_SHAPE(bd)
        s.SetShape(pcbnew.SHAPE_T_CIRCLE)
        s.SetCenter(V(*c)); s.SetEnd(V(c[0] + r, c[1])); s.SetWidth(mm(w)); s.SetFilled(False); s.SetLayer(ly)
        bd.Add(s)


def aplica(x):
    art = json.load(open(os.path.join(HERE, "..", "design", "arte_d6_%s.json" % x), encoding="utf-8"))
    out = os.path.join(HERE, "build", "liebling_v1_arte%s.kicad_pcb" % x)
    bd = pcbnew.LoadBoard(SRC)
    if x != "A":
        old = [d for d in bd.GetDrawings() if d.GetLayer() == pcbnew.Edge_Cuts]
        for d in old:
            bd.Remove(d)
        pts = art["outline"]
        for a, b in zip(pts, pts[1:] + pts[:1]):
            seg(bd, [pcbnew.Edge_Cuts], a, b, 0.1)
    gold = [pcbnew.F_Cu, pcbnew.F_Mask]
    ex = art["layers"]["F.Cu.exposed"]
    for p in ex["polygons"]:
        polygon(bd, gold, p["outer"], p.get("holes") or [])
    for l in ex["lines"]:
        polyline(bd, gold, l["pts"], l["w"])
    for c in ex["circles"]:
        circle(bd, gold, (c["cx"], c["cy"]), c["radius_center"], c["width"])
    polyline(bd, gold, art["gold_contour"], art["gold_contour_width"])
    sl = art["layers"]["F.Silkscreen"]
    for st in sl["strokes"].values():
        for pl in st["polylines"]:
            polyline(bd, [pcbnew.F_SilkS], pl, sl["stroke_width"])
    for l in sl["lines"]:
        polyline(bd, [pcbnew.F_SilkS], l["pts"], l["w"])
    pcbnew.SaveBoard(out, bd)
    print(out)


if __name__ == "__main__":
    for x in (sys.argv[1:] or ["A", "B", "C", "D"]):
        aplica(x)
