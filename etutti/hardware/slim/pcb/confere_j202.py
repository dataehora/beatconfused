"""C9 etapa 1 (KiCad python): polarity of J202 against the Adafruit / PKCell convention. Reads the netlist and the main board, changes nothing.

    "C:/Program Files/KiCad/10.0/bin/python.exe" -X utf8 etutti/hardware/slim/pcb/confere_j202.py

Convention (ELETRONICA.md, Sessao C9): in Adafruit's Eagle files (package JSTPH2 = S2B-PH-SM4-TB) the battery (+) lands on JST circuit No. 1.
The PHR-2 plug mates any PH header by circuit number, so on the Slim's B2B-PH-K-S pin 1 must be VBAT and pin 2 GND; silk "+" by pin 1, "-" by pin 2.
Writes pcb/principal/confere_j202.json; exit != 0 on any mismatch.  SLIM_J202_BOARD points at another board (used after the re-placement).
"""
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..")))
import pcbnew  # noqa: E402

import verificacao as V  # noqa: E402

t0 = V.inicio()
BOARD = os.environ.get("SLIM_J202_BOARD", os.path.join(HERE, "kicad_principal", "slim_principal.kicad_pcb"))
NET = os.path.join(HERE, "build", "slim_netlist.net")
OUT = os.path.join(HERE, "principal", "confere_j202.json")
errors = []
WANT = {"1": "VBAT", "2": "GND"}

text = open(NET, encoding="utf-8").read()
netlist = {}
for block in re.split(r"\(net\s+\(code", text)[1:]:
    name = re.search(r'\(name\s+"([^"]*)"', block).group(1)
    for m in re.finditer(r'\(node\s+\(ref\s+"J202"\)\s+\(pin\s+"(\d+)"\)', block):
        netlist[m.group(1)] = name.lstrip("/")
if netlist != WANT:
    errors.append("netlist: J202 %s, esperado %s" % (netlist, WANT))

board = pcbnew.LoadBoard(BOARD)
j = board.FindFootprintByReference("J202")
xy = lambda p: (pcbnew.ToMM(p.x), pcbnew.ToMM(p.y))
pads = {p.GetNumber(): (p.GetNetname().lstrip("/"), xy(p.GetPosition())) for p in j.Pads()}
if {k: v[0] for k, v in pads.items()} != WANT:
    errors.append("placa: J202 %s, esperado %s" % ({k: v[0] for k, v in pads.items()}, WANT))

marks = {}
for d in list(board.GetDrawings()) + list(j.GraphicalItems()):
    if d.GetLayer() == pcbnew.F_SilkS and hasattr(d, "GetText") and d.GetText().strip() in ("+", "-"):
        at = xy(d.GetBoundingBox().Centre())
        if math.dist(at, pads["1"][1]) < 10:
            marks[d.GetText().strip()] = at
for sign, pin, other in (("+", "1", "2"), ("-", "2", "1")):
    if sign not in marks:
        errors.append("serigrafia F: falta o %s junto ao J202" % sign)
    elif math.dist(marks[sign], pads[pin][1]) >= math.dist(marks[sign], pads[other][1]):
        errors.append("serigrafia F: %s mais perto do pino %s que do pino %s" % (sign, other, pin))

rep = {"placa": os.path.relpath(BOARD, HERE).replace("\\", "/"), "netlist": netlist, "footprint": j.GetFPIDAsString(),
       "face": "baixo" if j.IsFlipped() else "cima", "giro": j.GetOrientationDegrees(),
       "pads": {k: {"rede": v[0], "xy_kicad": [round(c, 3) for c in v[1]]} for k, v in pads.items()},
       "serigrafia_F": {k: [round(c, 2) for c in v] for k, v in marks.items()}, "erros": errors}
json.dump(rep, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(json.dumps(rep, indent=1, ensure_ascii=False))
if errors:
    V.falha("; ".join(errors))
V.exige([OUT], t0, "confere_j202")
