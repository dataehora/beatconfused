"""B3e step 2 (R38SL item 2): puts the corrected J301 labels into placed / routed boards (pad names, name of the open net, Description). Copper does not change.  KiCad python.
    rotulos_j301.py <board.kicad_pcb> [...]"""
import os
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
import re

txt = open(os.path.join(HERE, "kicad", "slim_F.kicad_sch"), encoding="utf-8").read()
desc = re.search(r'"Description" "(A18/R36SL: XKB PJ-320A[^"]*)"', txt).group(1)
NAMES = {"2": "R2", "3": "R1", "4": "T", "5": "S"}
for path in sys.argv[1:]:
    b = pcbnew.LoadBoard(path)
    f = b.FindFootprintByReference("J301")
    [x for x in f.GetFields() if x.GetName() == "Description"][0].SetText(desc)
    for p in f.Pads():
        if p.GetNumber() in NAMES:
            p.SetPinFunction(NAMES[p.GetNumber()])
        if p.GetNumber() == "5":
            n = pcbnew.NETINFO_ITEM(b, "unconnected-(J301-S-Pad5)")
            b.Add(n)
            p.SetNet(n)
    pcbnew.SaveBoard(path, b)
    print("ok", path)
