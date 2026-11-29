"""Mapas 2D da face de cima (acabamento C) para o render realista: ouro (ENIG), serigrafia e altura.
Fonte: minimic/design/arte_d6_C.json + serigrafia dos footprints (camada F.SilkS do GLB da V1, em layers.json)."""
import json
import sys
from PIL import Image, ImageDraw, ImageFilter

ARTE = sys.argv[1]
LAYERS = sys.argv[2]
OUT = sys.argv[3]
S = 60              # px por mm
X0, Y0 = -1.0, -1.0
W, H = 74.0, 24.0   # mm cobertos (x -1..73, y -1..23)
PW, PH = int(W * S), int(H * S)

d = json.load(open(ARTE))
L = d["layers"]


def P(x, y):
    return ((x - X0) * S, (y - Y0) * S)


def stroke(dr, pts, w):
    pp = [P(*p) for p in pts]
    r = w * S / 2
    dr.line(pp, fill=255, width=max(1, int(round(w * S))), joint="curve")
    for x, y in pp:
        dr.ellipse([x - r, y - r, x + r, y + r], fill=255)


# ouro exposto
gold = Image.new("L", (PW, PH), 0)
g = ImageDraw.Draw(gold)
import os
ZONA = os.environ.get("ZONA", "0") == "1"
XZ = 13.0          # início da espuma (borda interna da zona do microfone)
for poly in L["F.Cu.exposed"]["polygons"]:
    xs = [q[0] for q in poly["outer"]]
    if ZONA and max(xs) - min(xs) > 9:      # anel antigo do microfone (sai na versão com cápsula)
        continue
    g.polygon([P(*p) for p in poly["outer"]], fill=255)
    for h in poly.get("holes", []):
        g.polygon([P(*p) for p in h], fill=0)
for ln in L["F.Cu.exposed"]["lines"]:
    stroke(g, ln["pts"], ln["w"])
for c in L["F.Cu.exposed"].get("circles", []):
    pass
stroke(g, d["gold_contour"], d["gold_contour_width"])
if ZONA:
    w0 = d["gold_contour_width"]
    c = XZ - 3.5
    for side in (0, 1):
        pts = [(c, 0.7), (XZ, 0.7 + 3.5), (XZ, 21.3 - 3.5), (c, 21.3)]
        if side:
            pts = [(72.0 - x, y) for x, y in pts]
        stroke(g, pts, w0)

# serigrafia
silk = Image.new("L", (PW, PH), 0)
s = ImageDraw.Draw(silk)
sw = L["F.Silkscreen"]["stroke_width"]
for t in L["F.Silkscreen"]["strokes"].values():
    for pl in t["polylines"]:
        stroke(s, pl, sw)
for ln in L["F.Silkscreen"]["lines"]:
    stroke(s, ln["pts"], ln["w"])
lay = json.load(open(LAYERS))
for tri in lay["=>[0:1:1:47]"]:
    cx = sum(p[0] for p in tri) / 3
    if ZONA and (cx < XZ - 0.3 or cx > 72 - XZ + 0.3):   # serigrafia do footprint do MEMS antigo
        continue
    s.polygon([P(p[0], p[1]) for p in tri], fill=255)

# contorno da placa (para o alfa)
outline = Image.new("L", (PW, PH), 0)
ImageDraw.Draw(outline).polygon([P(*p) for p in d["outline"]], fill=255)

# serigrafia não fica sobre o ouro (a JLCPCB recorta)
silk = Image.composite(Image.new("L", silk.size, 0), silk, gold)

# altura: máscara = 0,5 ; ouro = 0 (rebaixado na abertura) ; serigrafia = 1 (por cima da máscara)
hgt = Image.new("L", (PW, PH), 128)
hgt.paste(0, mask=gold)
hgt.paste(255, mask=silk)
hgt = hgt.filter(ImageFilter.GaussianBlur(1.2))

gold.save(OUT + "/gold.png")
silk.save(OUT + "/silk.png")
hgt.save(OUT + "/height.png")
outline.save(OUT + "/outline.png")
print("mapas", PW, PH)
