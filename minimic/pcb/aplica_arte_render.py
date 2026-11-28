"""Liebling V1: copia a placa posicionada e aplica a arte do D5 (marca em ENIG, contorno dourado, anéis dos microfones, serigrafia)
SÓ para renderizar. A cópia (build/liebling_v1_arte.kicad_pcb) NÃO é para fabricar: a arte entra de verdade na E5.

    "C:/Program Files/KiCad/10.0/bin/python.exe" minimic/pcb/aplica_arte_render.py
"""
import json
import os

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "kicad", "liebling_v1.kicad_pcb")
OUT = os.path.join(HERE, "build", "liebling_v1_arte.kicad_pcb")
ARTE = os.path.join(HERE, "..", "design", "arte_d5.json")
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


def main():
    art = json.load(open(ARTE, encoding="utf-8"))
    bd = pcbnew.LoadBoard(SRC)
    gold = [pcbnew.F_Cu, pcbnew.F_Mask]
    silk = [pcbnew.F_SilkS]
    ex = art["layers"]["F.Cu.exposed"]
    for p in ex["liebling"]["polygons"]:
        polygon(bd, gold, p["outer"], p.get("holes") or [])
    for pl in ex["batschauer_audio"]["polylines"]:
        polyline(bd, gold, pl, ex["batschauer_audio"]["stroke_width"])
    for r in ex["mic_rings"]:
        circle(bd, gold, (r["cx"], r["cy"]), r["radius_center"], r["width"])
    polyline(bd, gold, art["gold_contour"], 0.22)
    sw = art["layers"]["F.Silkscreen"]["stroke_width"]
    for st in art["layers"]["F.Silkscreen"]["strokes"].values():
        for pl in st["polylines"]:
            polyline(bd, silk, pl, sw)
    pcbnew.SaveBoard(OUT, bd)
    print(OUT)


if __name__ == "__main__":
    main()
