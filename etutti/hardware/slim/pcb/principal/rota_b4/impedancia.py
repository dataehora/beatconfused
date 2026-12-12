"""B4, recalculated in C8 for the 1.6 mm board: differential impedance of the USB pair as routed (B.Cu over the In2 GND plane, JLC04161H-7628), by the Viaggio's 2D field solver.
    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/pcb/principal/rota_b4/impedancia.py  -> build/impedancia.json"""
import importlib.util
import json
import os

from comum import BUILD, SLIM, V

T0 = V.inicio()
sp = importlib.util.spec_from_file_location("imp", os.path.join(SLIM, "..", "viaggio", "pcb", "impedance.py"))
m = importlib.util.module_from_spec(sp)
sp.loader.exec_module(m)
res = {"empilhamento": "JLC04161H-7628: B.Cu sobre In2 (GND), prepreg 0,2104 mm, Dk 4,4; mascara 15 um Dk 3,8", "casos": []}
for w, s in ((0.22, 0.13),):
    zo, _ = m.z(w, s)
    res["casos"].append({"largura": w, "vao": s, "zdiff_ohm": round(2 * zo, 1), "ipc2141_ohm": round(m.ipc2141(w, s), 1)})
    print(res["casos"][-1])
p = os.path.join(BUILD, "impedancia.json")
json.dump(res, open(p, "w"), indent=1)
V.exige([p], T0, "impedancia")
