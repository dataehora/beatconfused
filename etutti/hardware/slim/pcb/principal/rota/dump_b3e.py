"""B3e images, step 1 (KiCad python): board -> JSON (tracks, vias, pads, filled zones, outline, DRC open items).   dump_b3e.py <board> <out.json> [drc.json]"""
import json
import sys

import pcbnew

mm = pcbnew.ToMM
b = pcbnew.LoadBoard(sys.argv[1])
o = {"tr": [], "pads": [], "zones": [], "fp": [], "outline": [], "open": []}
for t in b.GetTracks():
    v = t.Type() == pcbnew.PCB_VIA_T
    a = t.GetPosition() if v else t.GetStart()
    c = a if v else t.GetEnd()
    o["tr"].append([t.GetNetname(), "via" if v else b.GetLayerName(t.GetLayer()), mm(a.x), mm(a.y), mm(c.x), mm(c.y), mm(t.GetWidth(pcbnew.F_Cu) if v else t.GetWidth())])
for f in b.GetFootprints():
    o["fp"].append([f.GetReference(), mm(f.GetPosition().x), mm(f.GetPosition().y), f.IsFlipped()])
    for p in f.Pads():
        bb = p.GetBoundingBox()
        o["pads"].append([f.GetReference(), p.GetNumber(), p.GetNetname(), mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom()),
                          p.IsOnLayer(pcbnew.F_Cu), p.IsOnLayer(pcbnew.B_Cu), p.HasHole()])


def chain(c):
    return [[mm(c.CPoint(k).x), mm(c.CPoint(k).y)] for k in range(c.PointCount())]


for z in b.Zones():
    if z.GetIsRuleArea():
        continue
    for lay in z.GetLayerSet().Seq():
        s = z.GetFilledPolysList(lay)
        o["zones"] += [[b.GetLayerName(lay), z.GetNetname(), chain(s.Outline(i))] for i in range(s.OutlineCount())]
ol = pcbnew.SHAPE_POLY_SET()
b.GetBoardPolygonOutlines(ol, True)
o["outline"] = [chain(ol.Outline(i)) for i in range(ol.OutlineCount())]
if len(sys.argv) > 3:
    for u in json.load(open(sys.argv[3]))["unconnected_items"]:
        o["open"].append([u["items"][0]["description"].split("[")[1].split("]")[0]] + [[i["pos"]["x"], i["pos"]["y"]] for i in u["items"]])
json.dump(o, open(sys.argv[2], "w"))
