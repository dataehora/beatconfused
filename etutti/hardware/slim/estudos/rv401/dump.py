"""KiCad python: dumps the board's foot around RV401 (courtyards, pads, holes) to estudos/rv401/pe.json. Read-only on the board."""
import json, os, sys
import pcbnew
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..")))
import verificacao as V
t0 = V.inicio()
mm = pcbnew.ToMM
b = pcbnew.LoadBoard(os.path.join(HERE, "..", "..", "pcb", "kicad_principal", "slim_principal.kicad_pcb"))
out = {"pecas": {}}
for f in b.GetFootprints():
    x, y = mm(f.GetPosition().x), mm(f.GetPosition().y)
    if not (95 < x < 165 and 35 < y < 75):
        continue
    bb = f.GetCourtyard(pcbnew.B_CrtYd if f.IsFlipped() else pcbnew.F_CrtYd).BBox()
    pads = []
    for p in f.Pads():
        q = p.GetBoundingBox()
        pads.append([mm(q.GetLeft()), mm(q.GetTop()), mm(q.GetRight()), mm(q.GetBottom()), p.GetNumber()])
    out["pecas"][f.GetReference()] = {"x": x, "y": y, "baixo": f.IsFlipped(), "patio": [mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())], "pads": pads}
p = os.path.join(HERE, "pe.json")
json.dump(out, open(p, "w"), indent=0)
V.exige([p], t0, "dump")
