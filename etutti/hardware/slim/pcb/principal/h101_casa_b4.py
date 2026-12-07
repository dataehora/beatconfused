"""B4 step 3 (R41SL): marks the H101 footprint as home-soldered (fields as in the schematic, excluded from position files). Nothing moves. KiCad python."""
import os
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
SL = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, SL)
sys.path.insert(0, os.path.join(SL, "pcb"))
import sexpr as S  # noqa: E402
import verificacao as V  # noqa: E402

PCB = os.path.join(SL, "pcb", "kicad_principal", "slim_principal.kicad_pcb")
T0 = V.inicio()
net = S.parse(open(os.path.join(SL, "pcb", "build", "slim_netlist.net"), encoding="utf-8").read())
comp = next(c for c in S.find(S.first(net, "components"), "comp") if S.first(c, "ref")[1] == "H101")
fields = {S.first(f, "name")[1]: f[-1] for f in S.find(S.first(comp, "fields"), "field")}
b = pcbnew.LoadBoard(PCB)
f = b.FindFootprintByReference("H101")
pos = (f.GetPosition().x, f.GetPosition().y)
for name in ("Montagem", "Description"):
    if f.HasField(name) and name in fields:
        f.GetField(name).SetText(str(fields[name]))
f.SetExcludedFromPosFiles(True)
assert (f.GetPosition().x, f.GetPosition().y) == pos
keep = open(PCB[:-len(".kicad_pcb")] + ".kicad_pro", "rb").read()
pcbnew.SaveBoard(PCB, b)
open(PCB[:-len(".kicad_pcb")] + ".kicad_pro", "wb").write(keep)
V.exige([PCB], T0, "h101_casa_b4")
