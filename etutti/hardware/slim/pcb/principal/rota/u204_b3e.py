"""B3e: BB_L2 via out of U204 pad 2 (KiCad python).  u204_b3e.py <src> <dst>
A redundant GND via and its three short tracks right of pins 2/3 leave; the BB_L2 via moves 0.7 mm out of the pad, to (152.0, 37.9)."""
import math
import shutil
import sys

import pcbnew

M, mm = pcbnew.FromMM, pcbnew.ToMM
src, dst = sys.argv[1], sys.argv[2]
b = pcbnew.LoadBoard(src)
GONE_T = [((151.95, 38.25), (151.95, 37.85)), ((151.75, 38.45), (151.95, 38.25)), ((151.95, 37.85), (152.1, 37.7))]
old, new = (151.3, 38.0), (152.0, 37.9)
grave, n = [], 0
for t in list(b.GetTracks()):
    s, e = (mm(t.GetStart().x), mm(t.GetStart().y)), (mm(t.GetEnd().x), mm(t.GetEnd().y))
    via = t.Type() == pcbnew.PCB_VIA_T
    gnd = t.GetNetname() == "GND" and ((via and math.dist(s, (152.1, 37.7)) < 0.01) or (not via and any(math.dist(s, a) + math.dist(e, c) < 0.02 for a, c in GONE_T)))
    if gnd or (via and t.GetNetname() == "BB_L2" and math.dist(s, old) < 0.01):
        if not gnd:
            via_old = t
        b.Remove(t)
        grave.append(t)
        n += 1
print("removed", n)
v = pcbnew.PCB_VIA(b)
v.SetPosition(pcbnew.VECTOR2I(M(new[0]), M(new[1])))
v.SetViaType(pcbnew.VIATYPE_THROUGH)
v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
v.SetWidth(M(0.45))
v.SetDrill(M(0.2))
v.SetNet(b.FindNet("BB_L2"))
b.Add(v)
for layer, a, c, w in ((pcbnew.B_Cu, (151.4, 38.0), (151.9, 38.0), 0.2), (pcbnew.B_Cu, (151.9, 38.0), new, 0.2), (pcbnew.In1_Cu, new, (151.9, 38.0), 0.2),
                       (pcbnew.In1_Cu, (151.9, 38.0), old, 0.2)):
    t = pcbnew.PCB_TRACK(b)
    t.SetStart(pcbnew.VECTOR2I(M(a[0]), M(a[1])))
    t.SetEnd(pcbnew.VECTOR2I(M(c[0]), M(c[1])))
    t.SetWidth(M(w))
    t.SetLayer(layer)
    t.SetNet(b.FindNet("BB_L2"))
    b.Add(t)
    grave.append(t)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(dst, b)
for e in (".kicad_pro", ".kicad_dru"):
    shutil.copy2(src.replace(".kicad_pcb", e), dst.replace(".kicad_pcb", e))
