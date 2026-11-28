"""Liebling (E4c): the clearances D5 asked about, on the placed V1 board (real KiCad pads).

    "C:/Program Files/KiCad/10.0/bin/python.exe" minimic/pcb/check_folgas_v1.py

Prints and writes build/folgas_v1.json: (1) bottom parts against the foam sleeves (x 13.3 and 58.7); (2) the flash against the flexion strip
(x 22-50, y 0-12); (3) the distance of every bottom IC and SOT-23 to the plug's corners of maximum stress (the pad zone's lower corners,
(31.3; 3.5) and (40.7; 3.5)); (4) the real TS-1187A pads against the sleeves, the silkscreen texts (arte_d5.json) and the brand in ENIG; (5) every top
pad against every inked box.
"""
import json
import math
import os

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
MM = pcbnew.ToMM
b = pcbnew.LoadBoard(os.path.join(HERE, "kicad", "liebling_v1.kicad_pcb"))
art = json.load(open(os.path.join(HERE, "..", "design", "arte_d5.json"), encoding="utf-8"))
fps = {f.GetReference(): f for f in b.GetFootprints()}
SL, SR = 13.3, 58.7


def pads_box(fp):
    xs0, ys0, xs1, ys1 = [], [], [], []
    for p in fp.Pads():
        bb = p.GetBoundingBox()
        xs0.append(MM(bb.GetLeft()))
        ys0.append(MM(bb.GetTop()))
        xs1.append(MM(bb.GetRight()))
        ys1.append(MM(bb.GetBottom()))
    return min(xs0), min(ys0), max(xs1), max(ys1)


def court_box(fp):
    bb = fp.GetBoundingBox(False)
    return MM(bb.GetLeft()), MM(bb.GetTop()), MM(bb.GetRight()), MM(bb.GetBottom())


def gap(a, c):
    dx = max(c[0] - a[2], a[0] - c[2], 0.0)
    dy = max(c[1] - a[3], a[1] - c[3], 0.0)
    return math.hypot(dx, dy)


out = {}
# (1) bottom parts against the sleeves (pads + body of each part)
side = []
for r, fp in fps.items():
    if not fp.IsFlipped() or r.startswith("TP"):
        continue
    bx = court_box(fp)
    side.append((round(min(bx[0] - SL, SR - bx[2]), 2), r))
side.sort()
out["luva_baixo_mais_proximas_mm"] = side[:8]
print("peças de baixo mais perto da luva (13,3 / 58,7), pátio:", side[:8])
# (2) flash against FLEX
fx = court_box(fps["U2"])
flex = (22.0, 0.0, 50.0, 12.0)
inter = fx[0] < flex[2] and flex[0] < fx[2] and fx[1] < flex[3] and flex[1] < fx[3]
out["U2"] = {"patio": [round(v, 2) for v in fx], "dentro_da_flexao": inter}
print("U2 pátio", [round(v, 2) for v in fx], "dentro da flexão (x 22-50, y 0-12):", inter)
# (3) plug corners of maximum stress
corners = [(31.3, 3.5), (40.7, 3.5)]
d3 = {}
for r in ("U1", "U2", "U3", "U4", "U5", "U6", "Y1", "L1"):
    c = fps[r].GetPosition()
    cx, cy = MM(c.x), MM(c.y)
    d3[r] = round(min(math.hypot(cx - x, cy - y) for x, y in corners), 1)
out["distancia_ao_canto_do_plugue_mm"] = d3
print("distância do centro ao canto de tensão do plugue (31,3; 3,5)/(40,7; 3,5):", d3)
# (4) real TS-1187A pads
d4 = {}
for r in ("SW1", "SW2"):
    pb = pads_box(fps[r])
    d4[r] = {"pads_xy": [round(v, 2) for v in pb], "folga_a_luva_mm": round(min(pb[0] - SL, SR - pb[2]), 2)}
out["botoes"] = d4
print("pads reais dos botões:", d4)
# (5) top pads against inked boxes
ink = art["inked_bboxes"]
worst = []
for r, fp in fps.items():
    if fp.IsFlipped():
        continue
    for p in fp.Pads():
        bb = p.GetBoundingBox()
        pb = (MM(bb.GetLeft()), MM(bb.GetTop()), MM(bb.GetRight()), MM(bb.GetBottom()))
        if pb[3] < 0:
            continue
        for k, v in ink.items():
            worst.append((round(gap(pb, tuple(v)), 3), r + "." + p.GetNumber(), k))
worst.sort()
out["serigrafia_e_marca_x_pads_cima"] = worst[:8]
brand = [w for w in worst if w[2].startswith("MARCA")]
print("pads de cima contra textos e marca (as 6 menores folgas):", worst[:6])
print("pad mais perto da marca ENIG:", brand[:2])
json.dump(out, open(os.path.join(HERE, "build", "folgas_v1.json"), "w", encoding="utf-8"), indent=1)
