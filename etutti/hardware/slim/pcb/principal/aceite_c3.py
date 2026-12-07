"""C3 step 3 acceptance on the official board (KiCad python): dangling ends, copper islands (from the DRC report) and vias in pads."""
import json
import os
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "rota_b4"))
from comum import V  # noqa: E402
from fim import vias_em_pad  # noqa: E402

PCB = os.path.join(HERE, "..", "kicad_principal", "slim_principal.kicad_pcb")
r = json.load(open(os.path.join(HERE, "build", "drc_principal_raw.json"), encoding="utf-8"))
tipos = [v["type"] for v in r.get("violations", [])]
rep = {"placa_gravada": os.path.getmtime(PCB), "violacoes": len(tipos), "abertas": len(r.get("unconnected_items", [])), "paridade": len(r.get("schematic_parity", [])),
       "pontas_soltas": sum(t.endswith("dangling") for t in tipos), "ilhas": tipos.count("isolated_copper"), "vias_em_pad": vias_em_pad(pcbnew.LoadBoard(PCB))}
print(rep)
T0 = V.inicio()
out = os.path.join(HERE, "build", "aceite_c3.json")
json.dump(rep, open(out, "w", encoding="utf-8"), indent=1)
V.exige([out], T0, "aceite_c3")
