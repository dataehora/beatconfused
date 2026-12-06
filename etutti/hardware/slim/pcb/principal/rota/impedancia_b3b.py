"""Session B3b: differential impedance of the USB pair on this board's stack-up (B.Cu over the In2 GND plane, prepreg 0.2104), by the Viaggio's 2D solver.

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" etutti/hardware/slim/pcb/principal/rota/impedancia_b3b.py

Writes build/impedancia_b3b.json: the wide section (0.24 / gap 0.15), the neck inside the BGA shadow (0.127, centres 0.8 apart = gap 0.673) and a few neighbours.
"""
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SLIM = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
sp = importlib.util.spec_from_file_location("imp", os.path.join(SLIM, "..", "viaggio", "pcb", "impedance.py"))
m = importlib.util.module_from_spec(sp)
sp.loader.exec_module(m)
res = {"empilhamento": "JLC04121H-7628, B.Cu sobre In2 (prepreg 0,2104, Dk 4,4), mascara 15 um Dk 3,8; solver 2D do Viaggio (diferencas finitas, Richardson)", "casos": []}
for nome, w, s in (("largo (fora da sombra)", 0.24, 0.15), ("pescoco (dentro da sombra)", 0.127, 0.673), ("vizinho 0,22/0,15", 0.22, 0.15), ("vizinho 0,26/0,15", 0.26, 0.15), ("vizinho 0,24/0,127", 0.24, 0.127)):
    zo, ee = m.z(w, s)
    res["casos"].append({"nome": nome, "largura": w, "vao": s, "zdiff_ohm": round(2 * zo, 1), "ipc2141_ohm": round(m.ipc2141(w, s), 1)})
    print(nome, w, s, round(2 * zo, 1))
json.dump(res, open(os.path.join(HERE, "build", "impedancia_b3b.json"), "w"), indent=1, ensure_ascii=False)
