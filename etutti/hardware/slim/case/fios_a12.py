"""eTutti Slim (R47SL / C5; file name kept from A12): the battery connection as a REAL pair: the battery's own AWG26 leads (plug SYR-02T cut off) spliced to a ready
made JST PH pigtail (Adafruit 261, AWG26, PHR-2 plug) that plugs into J202 from ABOVE (top face of the board), and every clearance on the way.  numpy + stdlib.

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/case/fios_a12.py    -> case/out/fios_a12.json  (exit != 0 if a clearance is below the minimum)

Wires: ~1.3 mm over the insulation (radius 0.65).  From the battery's PCM end (y 28.75) they rise inside the bay, run along it (the two splices with heat shrink are there,
staggered), cross OVER the bay's back wall (top z 7.0) and the board's foot edge (y 37.5), run north ON the board between the pot (x <= -69.1) and the switch, and rise
into the top of the plug.  The board is already screwed when the plug goes in; the shell comes last.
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
Z_BOARD = C.BOARD_BOT + C.BOARD_T                       # 8.0, the board's top face
Z_RUN = Z_BOARD + 0.75                                  # a wire resting on the board
BOARD_BOT = C.BOARD_BOT
MIN_CLEAR = 0.5                                              # mm, to a post, a part, the floor, a wall
POS = json.load(open(os.path.join(HERE, "..", "pcb", "principal", "posicao_principal.json"), encoding="utf-8"))
PADS = {p["n"]: (p["x"], p["y"]) for p in POS["pads"] if p["ref"] == "J202"}      # 1 = VBAT, 2 = GND
Y_END = C.BATT_Y0 + C.BATT[1]                          # the battery's wire end (y 28.75)

Z_PLUG_TOP = Z_BOARD + 8.0                              # JST PH mounting height, mated
PX = {n: PADS[n] for n in ("1", "2")}
# (name, net, waypoints x, y, z)
PATHS = [
    ("fio_VBAT", "VBAT", [(-84.0, Y_END, 5.0), (-83.0, 31.2, 8.0), (-81.0, 31.2, 10.4), (-71.0, 31.2, 10.4), (-67.5, 34.0, 10.4), (-67.5, 39.0, Z_RUN + 0.6), (-67.5, 41.0, Z_RUN),
                          (-67.5, 51.0, Z_RUN), (-67.5, 52.8, 11.5), (-67.8, 53.2, 17.2), (PX["1"][0], PX["1"][1], 18.0), (PX["1"][0], PX["1"][1], Z_PLUG_TOP - 0.3)]),
    ("fio_GND", "GND", [(-80.0, Y_END, 5.0), (-78.5, 33.8, 8.0), (-76.0, 33.8, 10.4), (-68.0, 33.0, 12.6), (-66.05, 35.0, 11.0), (-66.05, 39.0, Z_RUN + 0.6), (-66.05, 41.0, Z_RUN),
                        (-66.05, 51.0, Z_RUN), (-66.05, 52.8, 11.5), (-66.3, 53.4, 17.2), (PX["2"][0], PX["2"][1], 18.0), (PX["2"][0], PX["2"][1], Z_PLUG_TOP - 0.3)]),
]
SPLICES = [("termo_VBAT", [(-79.5, 31.2, 10.4), (-72.0, 31.2, 10.4)]), ("termo_GND", [(-75.0, 33.5, 10.4), (-69.5, 33.1, 12.1)])]
R_SPLICE = 1.1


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
    worst = {"pecas_de_cima": 1e9, "casca": 1e9, "parede_da_baia": 1e9, "placa": 1e9, "bateria": 1e9, "entre_fios": 1e9, "guia_de_luz": 1e9}
    who = {}
    top = [(ref, q["patio"], float(q["altura_mm"] or 6.8)) for ref, q in POS["pecas"].items() if q["lado"] == "cima" and ref != "J202" and not ref.startswith("H")]
    bx0, by0 = C.BATT_X0, C.BATT_Y0
    batt = (bx0, by0, C.FLOOR_TOP - C.RECESS[4], bx0 + C.BATT[0], by0 + C.BATT[1], C.FLOOR_TOP - C.RECESS[4] + C.BATT[2])
    led = POS["pecas"]["D401"]
    ends = {}
    for name, net, path in PATHS:
        pts = sample(path)
        L = sum(float(np.linalg.norm(np.array(b) - np.array(a))) for a, b in zip(path[:-1], path[1:]))
        out["fios"][name] = {"net": net, "caminho": [list(map(float, w)) for w in path], "comprimento_mm": round(L, 1)}
        ends[name] = pts
        for i, p in enumerate(pts):
            for ref, pat, h in top:
                d = box_dist(p, pat[0], pat[1], Z_BOARD, pat[2], pat[3], Z_BOARD + h) - R_WIRE
                if d < worst["pecas_de_cima"]:
                    worst["pecas_de_cima"], who["pecas_de_cima"] = d, (name, ref)
            worst["casca"] = min(worst["casca"], C.S(p[1]) - C.SKIN - p[2] - R_WIRE)
            worst["parede_da_baia"] = min(worst["parede_da_baia"], box_dist(p, C.BAY[0], C.BAY[3], C.FLOOR_TOP, C.BAY[2], C.BAY[3] + 1.2, 7.0) - R_WIRE,
                                          box_dist(p, C.BAY[2], C.BAY[1], C.FLOOR_TOP, C.BAY[2] + 1.2, C.BAY[3] + 1.2, 7.0) - R_WIRE)
            if p[1] >= 37.5 and p[0] >= -100.0:                 # over the board: it may rest on it, never enter it
                worst["placa"] = min(worst["placa"], p[2] - R_WIRE - Z_BOARD)
            if math.dist(p, path[0]) > 4.0:                     # the lead starts at the battery's PCM end
                worst["bateria"] = min(worst["bateria"], box_dist(p, *batt) - R_WIRE)
            worst["guia_de_luz"] = min(worst["guia_de_luz"], math.hypot(p[0] - led["x"], p[1] - led["y"]) - 1.45 - R_WIRE)
    for p in ends["fio_GND"]:
        for q in ends["fio_VBAT"][::2]:
            worst["entre_fios"] = min(worst["entre_fios"], math.dist(p, q) - 2 * R_WIRE)
    out["minimos"] = {k: round(v, 2) for k, v in worst.items()}
    out["quem"] = {k: str(v) for k, v in who.items()}
    j = POS["pecas"]["J202"]["patio"]
    out["plugue"] = {"topo_z": Z_PLUG_TOP, "fio_mais_alto_z": 18.65, "casca_por_baixo_z": round(C.S(57.7) - C.SKIN, 2),
                     "curso_para_tirar_mm": 6.0, "folga_para_puxar_sem_a_casca": "aberto por cima (nada acima)",
                     "folga_do_header_ao_patio_do_RV401_mm": round(j[1] - POS["pecas"]["RV401"]["patio"][3], 2),
                     "folga_do_header_ao_patio_do_D401_mm": round(POS["pecas"]["D401"]["patio"][0] - j[2], 2),
                     "pinos_abaixo_da_placa_mm": 2.4, "ponta_dos_pinos_ao_piso_mm": round(C.BOARD_BOT - 2.4 - C.FLOOR_TOP, 2)}
    out["bateria"] = {"topo_z": round(C.FLOOR_TOP - C.RECESS[4] + C.BATT[2], 2), "tampo_por_baixo_min_z": round(min(C.S(y) - C.SKIN for y in [C.BAY[1] + i * 0.25 for i in range(int((C.BAY[3] - C.BAY[1]) / 0.25) + 1)]), 2)}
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
    bad = {k: v for k, v in out["minimos"].items() if v < (0.0 if k in ("placa", "entre_fios") else 0.25 if k == "bateria" else MIN_CLEAR)}
    if bad:
        V.falha("folga abaixo de %.1f mm: %s" % (MIN_CLEAR, bad))


if __name__ == "__main__":
    main()
