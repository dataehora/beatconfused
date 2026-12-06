"""B3e: records the one-at-a-time moves (move_b3e.py) in posicao_principal.json (instrument frame: x as KiCad, y mirrored). posiciona_principal.py does not know
them: if the general placer is ever run again, repeat the move_b3e.py calls listed in MOVES.  Plain python, run once."""
import json
import os

MOVES = {"R301": (0.7, 0.0), "R302": (0.0, 0.6), "C306": (0.0, 0.4), "C207": (0.3, 0.0), "C209": (0.5, 0.0)}     # KiCad dx, dy (mm)
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "principal", "posicao_principal.json")
d = json.load(open(P, encoding="utf-8"))
if d.get("moves_b3e"):
    raise SystemExit("already applied")
for r, (dx, dy) in MOVES.items():
    c = d["pecas"][r]
    c["x"], c["y"] = round(c["x"] + dx, 3), round(c["y"] - dy, 3)
    c["patio"] = [round(c["patio"][0] + dx, 3), round(c["patio"][1] - dy, 3), round(c["patio"][2] + dx, 3), round(c["patio"][3] - dy, 3)]
    for v in d["pads"]:
        if v["ref"] == r:
            v["x"], v["y"] = round(v["x"] + dx, 3), round(v["y"] - dy, 3)
d["moves_b3e"] = MOVES
json.dump(d, open(P, "w", encoding="utf-8"), indent=1)
