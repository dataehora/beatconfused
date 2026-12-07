"""C4 (KiCad python): checks every pad of posicao_principal.json against the ROUTED board (position by number) and fixes the numbers that went stale (C3 renumbered SW401's
terminals 6..10 on the board but not in this JSON, so the 3D scene squashed the switch into a flat plate). Nothing else changes."""
import json
import os
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..")))
import verificacao as V  # noqa: E402

JS = os.path.join(HERE, "posicao_principal.json")
b = pcbnew.LoadBoard(os.path.join(HERE, "..", "kicad_principal", "slim_principal.kicad_pcb"))
mm = pcbnew.ToMM
T0 = V.inicio()
P = json.load(open(JS, encoding="utf-8"))
brd = [(f.GetReference(), p.GetNumber(), mm(p.GetPosition().x), mm(p.GetPosition().y)) for f in b.GetFootprints() for p in f.Pads() if p.GetNumber()]
# frame of the JSON: x_json = x_board + dx, y_json = dy - y_board; found from the pads of a part that never changed (J601)
ref = next(r for r in brd if r[0] == "J601" and r[1] == "1")
j = next(p for p in P["pads"] if p["ref"] == "J601" and p["n"] == "1")
dx, dy = j["x"] - ref[2], j["y"] + ref[3]
fixed, bad = [], []
for p in P["pads"]:
    if p["n"] in ("", "MP"):
        continue
    near = [r for r in brd if r[0] == p["ref"] and abs(r[2] + dx - p["x"]) < 0.03 and abs(dy - r[3] - p["y"]) < 0.03]
    if not near:
        bad.append((p["ref"], p["n"], p["x"], p["y"]))
    elif all(r[1] != p["n"] for r in near):
        fixed.append((p["ref"], p["n"], near[0][1]))
        p["n"] = near[0][1]
print("deslocamento JSON x placa: %.3f %.3f | pads sem par: %d %s" % (dx, dy, len(bad), bad[:8]))
print("numeros corrigidos:", fixed)
if bad:
    V.falha("o JSON nao bate com a placa")
V.forcar("sync_posicao_c4")
json.dump(P, open(JS, "w", encoding="utf-8"), indent=1)
V.exige([JS], T0, "sync_posicao_c4")
