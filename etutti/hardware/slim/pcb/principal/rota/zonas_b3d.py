"""Session B3d: via/track count and the filled copper zones of a board (pieces and area per layer). KiCad python.

    "C:/Program Files/KiCad/10.0/bin/python.exe" zonas_b3d.py <board.kicad_pcb>
"""
import sys

import pcbnew

b = pcbnew.LoadBoard(sys.argv[1])
t = list(b.GetTracks())
v = [x for x in t if x.Type() == pcbnew.PCB_VIA_T]
print("vias", len(v), "trilhas", len(t) - len(v))
for z in b.Zones():
    if z.GetIsRuleArea():
        continue
    for lay in z.GetLayerSet().Seq():
        p = z.GetFilledPolysList(lay)
        print("zona", repr(z.GetZoneName()), z.GetNetname(), b.GetLayerName(lay), "pedacos", p.OutlineCount(), "area_mm2", round(p.Area() / 1e12, 1))
