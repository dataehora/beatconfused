"""eTutti Slim (R21SL / A12): the battery's two wires, from the bay's back-wall slot to the pads J202, and every clearance on the way.  numpy + stdlib (CadQuery venv python).

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/case/fios_a12.py    -> case/out/fios_a12.json  (exit != 0 if a clearance is below the minimum)

Wires: AWG26 UL1007, ~1.3 mm over the insulation (radius 0.65).  They leave the battery's PCM end (y 28.75) at x -79.0 (GND, black, runs at y 45.6, turns north at x -55.2) and x -77.0 (VBAT, red, runs at y 43.6, turns north at x -52.9: it passes south of the GND wire's turn, so they never cross), cross the slot (case.WIRE_SLOT, z >= 3.0),
run east in the open notch between the bay and the board's foot (z 4.3: 2.7 above the floor, 1.85 under the board's bottom face at 6.8 and 0.55 under the tallest part, the BGA's 1.6 mm), turn
north under the strip and rise to the two pads (-54.0; 50.0) GND and (-54.0; 54.0) VBAT.  The wires are tied to a boss on the floor (case.TIE) with a cable tie.
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..")))
import case as C  # noqa: E402
import verificacao as V  # noqa: E402

R_WIRE = 0.65
Z_RUN = 4.3
BOARD_BOT = C.BOARD_BOT
MIN_CLEAR = 0.5                                              # mm, to a post, a part, the floor, a wall
POS = json.load(open(os.path.join(HERE, "..", "pcb", "principal", "posicao_principal.json"), encoding="utf-8"))
PADS = {p["n"]: (p["x"], p["y"]) for p in POS["pads"] if p["ref"] == "J202"}      # 1 = VBAT, 2 = GND
Y_END = C.BAY[1] + 0.75 + C.BATT[1]                          # the battery's wire end (y 28.75)

# (name, net, waypoints x, y, z)
PATHS = [
    # R24SL / A13: the bay moved 5 mm to the left (slot x -87..-79) and J202 is now at x -72 (VBAT) / -68 (GND) on the board's foot (y 55.5): the VBAT pad is the WEST one, so VBAT leaves the slot on the west side
    # (x -84) and runs at y 45.6 to x -72, GND leaves at x -82 and runs at y 43.6 (south of VBAT's turn) to x -68: the two never cross
    ("fio_GND", "GND", [(-82.0, Y_END, 5.0), (-82.0, C.BAY[3] + 1.7, Z_RUN), (-82.0, 43.6, Z_RUN), (-68.0, 43.6, Z_RUN), (-68.0, PADS["2"][1], Z_RUN), (-68.0, PADS["2"][1], BOARD_BOT - 0.05)]),
    ("fio_VBAT", "VBAT", [(-84.0, Y_END, 5.0), (-84.0, C.BAY[3] + 1.7, Z_RUN), (-84.0, 45.6, Z_RUN), (-72.0, 45.6, Z_RUN), (-72.0, PADS["1"][1], Z_RUN), (-72.0, PADS["1"][1], BOARD_BOT - 0.05)]),
]


def seg_dist(p, a, b):
    p, a, b = np.array(p, float), np.array(a, float), np.array(b, float)
    t = np.clip(np.dot(p - a, b - a) / max(np.dot(b - a, b - a), 1e-12), 0, 1)
    return float(np.linalg.norm(p - (a + t * (b - a))))


def sample(path, step=0.25):
    pts = []
    for a, b in zip(path[:-1], path[1:]):
        n = max(int(np.linalg.norm(np.array(b) - np.array(a)) / step), 1)
        for i in range(n):
            pts.append(tuple(np.array(a) + (np.array(b) - np.array(a)) * i / n))
    pts.append(tuple(path[-1]))
    return pts


def box_dist(p, x0, y0, z0, x1, y1, z1):
    d = np.array([max(x0 - p[0], 0, p[0] - x1), max(y0 - p[1], 0, p[1] - y1), max(z0 - p[2], 0, p[2] - z1)])
    return float(np.linalg.norm(d))


def analyse():
    out = {"fios": {}, "minimos": {}}
    worst = {"H7": 1e9, "outros_pilares": 1e9, "pecas_de_baixo": 1e9, "piso": 1e9, "placa_abaixo": 1e9, "parede_da_baia": 1e9, "amarracao": 1e9, "J301": 1e9, "entre_fios": 1e9}
    who = {}
    posts = [tuple(p) for p in C.POSTS] + [tuple(p) for p in C.NEW_POSTS]
    bottom = [(ref, q["patio"], q["altura_mm"]) for ref, q in POS["pecas"].items() if q["lado"] == "baixo" and q["altura_mm"] not in ("", None) and ref not in ("J202",)]
    ends = {}
    for name, net, path in PATHS:
        pts = sample(path)
        L = sum(float(np.linalg.norm(np.array(b) - np.array(a))) for a, b in zip(path[:-1], path[1:]))
        out["fios"][name] = {"net": net, "caminho": [list(map(float, w)) for w in path], "comprimento_mm": round(L, 1)}
        ends[name] = pts
        for p in pts:
            for (px, py) in posts:
                if p[2] < BOARD_BOT - 0.01:                         # a post is a D6 cylinder from the floor to the board's bottom face
                    d = math.hypot(p[0] - px, p[1] - py) - 3.0 - R_WIRE
                    key = "H7" if (px, py) == tuple(C.NEW_POSTS[1]) else "outros_pilares"
                    if d < worst[key]:
                        worst[key], who[key] = d, (name, (px, py))
            for ref, pat, h in bottom:
                d = box_dist(p, pat[0], pat[1], BOARD_BOT - float(h), pat[2], pat[3], BOARD_BOT) - R_WIRE
                if p[2] > BOARD_BOT - 0.2:
                    continue                                          # the risers end ON the pads' copper (the board's bottom face)
                if ref == "J301":
                    if d < worst["J301"]:
                        worst["J301"] = d
                elif d < worst["pecas_de_baixo"]:
                    worst["pecas_de_baixo"], who["pecas_de_baixo"] = d, (name, ref)
            fl = (C.L.FLOOR_T - C.RECESS[4]) if (C.RECESS[0] <= p[0] <= C.RECESS[2] and C.RECESS[1] <= p[1] <= C.RECESS[3]) else C.L.FLOOR_T
            worst["piso"] = min(worst["piso"], p[2] - R_WIRE - fl)
            if p[2] <= Z_RUN + 0.01 and C.BAY[3] + 1.7 < p[1]:
                worst["placa_abaixo"] = min(worst["placa_abaixo"], BOARD_BOT - (p[2] + R_WIRE))
            # the bay's back wall (y BAY[3]..BAY[3]+1.2, up to z 7.0): the wires pass through the slot (case.WIRE_SLOT, z >= 3.0)
            if C.BAY[3] - 0.2 <= p[1] <= C.BAY[3] + 1.4:
                dx = min(p[0] - C.WIRE_SLOT[0], C.WIRE_SLOT[1] - p[0]) - R_WIRE
                dz = p[2] - C.WIRE_SLOT[2] - R_WIRE
                worst["parede_da_baia"] = min(worst["parede_da_baia"], dx, dz)
            tx, ty, td, tz = C.TIE
            d = math.hypot(p[0] - tx, p[1] - ty) - td / 2 - R_WIRE
            if p[2] < tz + R_WIRE:
                worst["amarracao"] = min(worst["amarracao"], d)
    a, b = ends["fio_GND"], ends["fio_VBAT"]
    for p in a[::4]:
        for q in b[::4]:
            worst["entre_fios"] = min(worst["entre_fios"], math.dist(p, q) - 2 * R_WIRE)
    out["minimos"] = {k: round(v, 2) for k, v in worst.items()}
    out["quem"] = {k: str(v) for k, v in who.items()}
    out["amarracao_nota"] = "boss D%.1f em (%.1f; %.1f) até z %.1f, fenda 2,7 x 1,4 mm passante em y para a abraçadeira de 2,5 x 1,2 mm; os fios passam a %.2f mm da borda do boss" % (C.TIE[2], C.TIE[0], C.TIE[1], C.TIE[3], worst["amarracao"])
    out["bateria"] = {"topo_z": round(C.L.FLOOR_T - C.RECESS[4] + C.BATT[2], 2), "tampo_por_baixo_min_z": round(min(C.S(y) - C.SKIN for y in [C.BAY[1] + i * 0.25 for i in range(int((C.BAY[3] - C.BAY[1]) / 0.25) + 1)]), 2)}
    out["bateria"]["folga_ao_tampo_mm"] = round(out["bateria"]["tampo_por_baixo_min_z"] - out["bateria"]["topo_z"], 2)
    out["bateria"]["piso_restante_mm"] = round(C.L.FLOOR_T - C.RECESS[4], 2)
    return out


def main():
    T0 = V.inicio()
    out = analyse()
    V.forcar("fios_a12")
    json.dump(out, open(os.path.join(HERE, "out", "fios_a12.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(json.dumps(out, indent=1, ensure_ascii=False))
    V.exige([os.path.join(HERE, "out", "fios_a12.json")], T0, "fios_a12")
    bad = {k: v for k, v in out["minimos"].items() if v < MIN_CLEAR and k not in ("amarracao",)}
    if bad:
        V.falha("folga abaixo de %.1f mm: %s" % (MIN_CLEAR, bad))


if __name__ == "__main__":
    main()
