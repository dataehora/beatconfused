"""B3e step 3 (R38SL item 4): moves ONE part at a time on a placed or routed board; no general placer. Copper on the part's pads, and copper of other nets now closer
than 0.127 to them, is removed (never a locked net) for the router to redo.  KiCad python.   move_b3e.py <board> REF dx dy   (mm)"""
import os
import sys

import pcbnew

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "principal", "rota"))
import confere_travados as CT  # noqa: E402

M, mm = pcbnew.FromMM, pcbnew.ToMM
path, ref, dx, dy = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
b = pcbnew.LoadBoard(path)
f = b.FindFootprintByReference(ref)
old = [(p.GetNetname(), p.GetBoundingBox()) for p in f.Pads()]
a = f.GetPosition()
f.SetPosition(pcbnew.VECTOR2I(a.x + M(dx), a.y + M(dy)))
gone = []
for t in list(b.GetTracks()):
    n = t.GetNetname()
    if n in CT.NETS:
        continue
    via = t.Type() == pcbnew.PCB_VIA_T
    pts = [t.GetPosition()] if via else [t.GetStart(), t.GetEnd()]
    hit = any(n == on and bb.Contains(q) for on, bb in old for q in pts)
    for p in f.Pads():
        if p.GetNetname() != n and (via or p.IsOnLayer(t.GetLayer())):
            sh = p.GetEffectiveShape(pcbnew.B_Cu)
            if sh.Collide(t.GetEffectiveShape(pcbnew.B_Cu if via else t.GetLayer()), M(0.127)):
                hit = True
    if hit:
        b.Remove(t)
        gone.append(t)
if gone:
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(path, b)
q = f.GetPosition()
print("%-5s (%.3f, %.3f) -> (%.3f, %.3f)  copper removed: %d" % (ref, mm(a.x), mm(a.y), mm(q.x), mm(q.y), len(gone)))
