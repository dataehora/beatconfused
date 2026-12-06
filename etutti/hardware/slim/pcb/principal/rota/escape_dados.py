"""Session B2 (SPEC R29SL 8.14), step 2a: reads the routing base (rota/kicad/base/, written by prepara_b1.py) and dumps what the escape plan needs.
KiCad python, never writes the board.

    python etutti/hardware/slim/rodar_verificado.py --arquivos etutti/hardware/slim/pcb/principal/rota/build/escape_dados.json -- \
        "C:/Program Files/KiCad/10.0/bin/python.exe" etutti/hardware/slim/pcb/principal/rota/escape_dados.py

Writes rota/build/escape_dados.json: the 196 balls of U101 (position, net), where each net goes (pads of the other parts), the free gap
between the BGA body and the nearest pad / courtyard on each side, the outline segments and the strip edges around the BGA.
"""
import json
import math
import os
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
SLIM = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, SLIM)
import verificacao as V  # noqa: E402

T0 = V.inicio()
V.forcar("escape_dados")
BOARD = os.path.join(HERE, "kicad", "base", "slim_principal.kicad_pcb")
OUT = os.path.join(HERE, "build", "escape_dados.json")
mm = pcbnew.ToMM

b = pcbnew.LoadBoard(BOARD)
u = [f for f in b.GetFootprints() if f.GetReference() == "U101"][0]
c = u.GetPosition()
cx, cy = mm(c.x), mm(c.y)
balls = {}
for p in u.Pads():
    q = p.GetPosition()
    sz = p.GetSize()
    balls[p.GetNumber()] = {"x": mm(q.x), "y": mm(q.y), "net": p.GetNetname(), "pad": mm(sz.x)}
xs = [v["x"] for v in balls.values()]
ys = [v["y"] for v in balls.values()]
body = [min(xs) - 0.8, min(ys) - 0.8, max(xs) + 0.8, max(ys) + 0.8]    # 12 x 12 mm body: the outermost balls sit 0.8 mm inside it

nets = {}
pads = []
cys = []
for f in b.GetFootprints():
    r = f.GetReference()
    if r == "U101":
        continue
    for p in f.Pads():
        q = p.GetPosition()
        bb = p.GetBoundingBox()
        pads.append([r, p.GetNumber(), mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())])
        n = p.GetNetname()
        if n and not n.startswith("unconnected"):
            nets.setdefault(n, []).append([r, p.GetNumber(), mm(q.x), mm(q.y)])
    cyd = f.GetCourtyard(f.GetLayer())
    if cyd.OutlineCount():
        bb = cyd.BBox()
        cys.append([r, mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())])


def gaps(boxes):
    """free distance from the BGA body to the nearest box on each side (only boxes that overlap the body's span +- 1 mm)"""
    x0, y0, x1, y1 = body
    res = {"esq": None, "dir": None, "cima": None, "baixo": None}
    who = {}
    for r, l, t, rr, bt in boxes:
        cand = []
        if bt > y0 - 1 and t < y1 + 1:
            if rr <= x0:
                cand.append(("esq", x0 - rr))
            if l >= x1:
                cand.append(("dir", l - x1))
        if rr > x0 - 1 and l < x1 + 1:
            if bt <= y0:
                cand.append(("cima", y0 - bt))
            if t >= y1:
                cand.append(("baixo", t - y1))
        for k, d in cand:
            if res[k] is None or d < res[k]:
                res[k] = d
                who[k] = r
    return res, who


gp, gpw = gaps([[a[0], a[2], a[3], a[4], a[5]] for a in pads])
gc, gcw = gaps(cys)

edge = []
for dr in b.GetDrawings():
    if dr.GetLayer() == pcbnew.Edge_Cuts:
        s, e = dr.GetStart(), dr.GetEnd()
        edge.append([mm(s.x), mm(s.y), mm(e.x), mm(e.y)])

# nearest outline segment to each side of the body (vertical segments for left/right, horizontal for top/bottom) overlapping the body's span
x0, y0, x1, y1 = body
bordas = {"esq": None, "dir": None, "cima": None, "baixo": None}
for sx, sy, ex, ey in edge:
    if abs(sx - ex) < 1e-6:        # vertical
        lo, hi = sorted((sy, ey))
        if hi > y0 and lo < y1:
            if sx <= x0 and (bordas["esq"] is None or x0 - sx < bordas["esq"]):
                bordas["esq"] = x0 - sx
            if sx >= x1 and (bordas["dir"] is None or sx - x1 < bordas["dir"]):
                bordas["dir"] = sx - x1
    if abs(sy - ey) < 1e-6:        # horizontal
        lo, hi = sorted((sx, ex))
        if hi > x0 and lo < x1:
            if sy <= y0 and (bordas["cima"] is None or y0 - sy < bordas["cima"]):
                bordas["cima"] = y0 - sy
            if sy >= y1 and (bordas["baixo"] is None or sy - y1 < bordas["baixo"]):
                bordas["baixo"] = sy - y1

json.dump({"placa": os.path.relpath(BOARD, SLIM), "centro": [cx, cy], "corpo": body, "bolas": balls, "redes": nets,
           "folga_pad": gp, "folga_pad_peca": gpw, "folga_patio": gc, "folga_patio_peca": gcw, "borda_da_placa": bordas, "contorno": edge},
          open(OUT, "w"), indent=1)
V.exige([OUT], T0, "escape_dados")
print("centro", round(cx, 3), round(cy, 3), "corpo", [round(v, 2) for v in body])
print("folga ao pad mais proximo:", {k: round(v, 2) for k, v in gp.items()}, gpw)
print("folga ao patio mais proximo:", {k: round(v, 2) for k, v in gc.items()}, gcw)
print("borda da placa:", {k: (round(v, 2) if v is not None else None) for k, v in bordas.items()})
sys.exit(0)
