#!/usr/bin/env python3
"""Liebling (Batschauer), R3MIC, D4 (SPEC §10 itens 18 a 24): novo layout da face de cima, marca toda em ENIG, variantes V1 e V2.

    C:/Users/julia/.venvs/cadquery/Scripts/python.exe minimic/design/gerar_d4.py

NÃO ROTEIA nem posiciona trilhas. Escreve:
  pcb_envelope.json       versão 3 (guarda a 2.1 em pcb_envelope_v2_1.json): contorno, zonas, posições fixas, textos, marca, variantes V1 e V2
  arte_d4.json            geometria da arte (marca em polígonos, contorno dourado, anéis, serigrafia em polilinhas) para V1 e V2
  d4_resultados.json      áreas, D2 e conferências
  img/layout_v1.svg/.png, img/layout_v2.svg/.png (+ _tssop), img/layout_v2_area.png
Marca: "Liebling" = STIX General Bold Italic (SIL OFL 1.1, já no matplotlib); "BATSCHAUER.AUDIO" = letras desenhadas por script
(fonte de traços grossa, sem serifa, sem licença de terceiros), convertida em polígonos (cápsulas sobrepostas, mesma rede).
Quadro: origem no canto superior esquerdo, y para baixo (KiCad), face de cima = F.Cu."""
import json
import math
import os
import shutil
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Polygon as MPoly, Rectangle, Circle  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import proto_r3 as P  # noqa: E402
import gerar_arte_d3 as d3  # noqa: E402

W, D1, T = 72.0, 22.0, 1.0
CX = 36.0
SLEEVE = 13.3                      # borda da luva (fenda 13,0 + 0,3)
LUVA_Y = 23.2                      # a luva de 24 mm cobre y -1 a 23
CONT_OFF = 0.55                    # contorno dourado a 0,55 da borda
PLUG_KO = (30.5, 41.5, 0.0, 3.5)
FLEX = (22.0, 50.0, 0.0, 12.0)
HERE_IMG = os.path.join(HERE, "img")

# ------------------------------------------------------------------ posições da face de cima (y das fileiras)
Y = {"gain_led": 7.0, "gain_label": 4.7, "gain_nums": 10.0, "glyph": 2.4, "liebling_base": 13.2, "batsch": 15.2, "meter_led": 17.2, "meter_nums": 18.7, "level": 20.2,
     "mic": 11.0}
BTN_X = (17.1, 54.9)
BTN_Y = 7.0
GAIN_X = [22.0 + 2.0 * i for i in range(15)]          # pitch 2,0 (antes 2,07), 22 a 50
METER_X = [CX - 5.5 * 3.65 + 3.65 * i for i in range(12)]   # centrado: 15,925 a 56,075
STROKE_THIN = 0.16
H_THIN = 1.0
BOLD_H, BOLD_STROKE = 1.8, 0.34

# glifos extras para a marca (além dos de gerar_arte_d3)
G = dict(d3.GLYPHS)
G["D"] = (0.72, [[(0, 0), (0, 1), (.5, 1), (.95, .75), (.95, .25), (.5, 0), (0, 0)]])
G["O"] = (0.8, [[(.3, 0), (.7, 0), (1, .2), (1, .8), (.7, 1), (.3, 1), (0, .8), (0, .2), (.3, 0)]])
G["."] = (0.1, [[(.5, 0.02), (.5, 0.03)]])


def strokes_for(txt, x, yc, h, anchor, gap, stroke, table=G):
    adv = [(table[c][0] + gap) * h for c in txt]
    total = sum(adv) - gap * h
    x0 = x - total / 2 if anchor == "center" else x
    polys, cur = [], x0
    for c, a in zip(txt, adv):
        gw, lines = table[c]
        for ln in lines:
            polys.append([(round(cur + px * gw * h, 3), round(yc + (0.5 - py) * h, 3)) for px, py in ln])
        cur += a
    pts = [p for pl in polys for p in pl]
    hw = stroke / 2
    bb = (min(p[0] for p in pts) - hw, min(p[1] for p in pts) - hw, max(p[0] for p in pts) + hw, max(p[1] for p in pts) + hw)
    return polys, bb


def capsule(p, q, r, n=8):
    ang = math.atan2(q[1] - p[1], q[0] - p[0])
    pts = []
    for k in range(n + 1):
        a = ang + math.pi / 2 + math.pi * k / n
        pts.append((q[0] + r * math.cos(a - math.pi), q[1] + r * math.sin(a - math.pi)))
    for k in range(n + 1):
        a = ang - math.pi / 2 + math.pi * k / n
        pts.append((p[0] + r * math.cos(a - math.pi), p[1] + r * math.sin(a - math.pi)))
    return [[round(a, 3), round(b, 3)] for a, b in pts]


def stroke_polygons(polylines, w):
    out = []
    r = w / 2
    for pl in polylines:
        if len(pl) == 2 and abs(pl[0][0] - pl[1][0]) < 1e-3 and abs(pl[0][1] - pl[1][1]) < 0.05:
            out.append([[round(pl[0][0] + r * math.cos(t * math.pi / 8), 3), round(pl[0][1] + r * math.sin(t * math.pi / 8), 3)] for t in range(16)])
            continue
        for a, b in zip(pl[:-1], pl[1:]):
            out.append(capsule(a, b, r))
    return out


# ------------------------------------------------------------------ texto da face de cima
def texts_top():
    t = []
    t.append(("T_GAIN", "GAIN dB", CX, Y["gain_label"], H_THIN, "center"))
    for i, x in enumerate(GAIN_X):
        lab = {0: "0", 4: "+12", 8: "+24", 12: "+36", 14: "+42"}.get(i)
        if lab:
            t.append(("T_G%d" % (i + 1), lab, x, Y["gain_nums"], H_THIN, "center"))
    t.append(("T_SW_DN", "-", BTN_X[0], Y["glyph"], 1.4, "center"))
    t.append(("T_SW_UP", "+", BTN_X[1], Y["glyph"], 1.4, "center"))
    labels = ["-42", "-36", "-30", "-24", "-20", "-16", "-12", "-9", "-6", "-3", "0", "SAT"]
    for i, (x, lab) in enumerate(zip(METER_X, labels)):
        t.append(("T_M%d" % (i + 1), lab, x, Y["meter_nums"], H_THIN, "center"))
    t.append(("T_LEVEL", "LEVEL dBFS", CX, Y["level"], H_THIN, "center"))
    t.append(("T_L", "L", P.MIC_X[0], 19.4, H_THIN, "center"))
    t.append(("T_R", "R", P.MIC_X[1], 19.4, H_THIN, "center"))
    return t


def build_art():
    texts = texts_top()
    strokes, boxes = {}, {}
    for tid, s, x, y, h, a in texts:
        pl, bb = strokes_for(s, x, y, h, a, 0.3, STROKE_THIN)
        strokes[tid] = {"text": s, "x": x, "y_center": y, "height": h, "anchor": a, "polylines": pl}
        boxes[tid] = bb
    # marca: Liebling (STIX Bold Italic) e BATSCHAUER.AUDIO (traços grossos)
    lb, lb_bbox, lb_polys = d3.brand_polygons(0.0, Y["liebling_base"], 3.5)
    width = lb_bbox[2] - lb_bbox[0]
    lb, lb_bbox, lb_polys = d3.brand_polygons(CX - width / 2, Y["liebling_base"], 3.5)
    boxes["MARCA_LIEBLING"] = lb_bbox
    pl, bb = strokes_for("BATSCHAUER.AUDIO", CX, Y["batsch"], BOLD_H, "center", 0.32, BOLD_STROKE)
    caps = stroke_polygons(pl, BOLD_STROKE)
    boxes["MARCA_BATSCHAUER_AUDIO"] = bb
    return {"texts": texts, "strokes": strokes, "boxes": boxes, "liebling": lb, "liebling_bbox": lb_bbox, "liebling_polys": lb_polys,
            "batsch_polylines": pl, "batsch_capsules": caps, "batsch_bbox": bb, "liebling_mf": d3.min_feature(lb_polys, lb_bbox)}


# ------------------------------------------------------------------ peças fixas da face de cima
def led_meter():
    cols = ["green"] * 6 + ["yellow"] * 3 + ["red"] * 2 + ["blue"]
    hexs = {"green": P.G, "yellow": P.Y, "red": P.R, "blue": P.B}
    dbs = [-42, -36, -30, -24, -20, -16, -12, -9, -6, -3, 0, None]
    return [{"id": "M%d" % (i + 1), "x": round(x, 3), "y": Y["meter_led"], "pkg": "0805", "color": c, "hex": hexs[c], "dbfs": d,
             "label": "SAT" if d is None else str(d)} for i, (x, c, d) in enumerate(zip(METER_X, cols, dbs))]


def led_gain():
    return [{"id": "G%d" % (i + 1), "x": x, "y": Y["gain_led"], "pkg": "0603", "rot": 90, "color": "white", "gain_db": 3 * i,
             "label": {0: "0", 4: "+12", 8: "+24", 12: "+36", 14: "+42"}.get(i)} for i, x in enumerate(GAIN_X)]


def fixed_rects():
    r = []
    for m in led_meter():
        r.append((m["id"], m["x"] - 1.475, m["y"] - 0.7, m["x"] + 1.475, m["y"] + 0.7))
    for g in led_gain():
        r.append((g["id"], g["x"] - .475, g["y"] - 1.2, g["x"] + .475, g["y"] + 1.2))
    for k, x in zip(("SW1", "SW2"), BTN_X):
        r.append((k, x - 3.15, BTN_Y - 3.15, x + 3.15, BTN_Y + 3.15))
    return r


def ov(a, b, m=0.0):
    return not (a[2] + m <= b[0] or b[2] + m <= a[0] or a[3] + m <= b[1] or b[3] + m <= a[1])


def check_art(art):
    boxes = art["boxes"]
    conf = []
    pads = fixed_rects() + [("PLUG", *PLUG_KO[:1], PLUG_KO[2], PLUG_KO[1], PLUG_KO[3])]
    pads = [(p[0], p[1], p[2], p[3], p[4]) for p in pads]
    pads[-1] = ("PLUG", PLUG_KO[0], PLUG_KO[2], PLUG_KO[1], PLUG_KO[3])
    for m in P.MIC_X:
        pads.append(("MK", m - 2.0, Y["mic"] - 1.5, m + 2.0, Y["mic"] + 1.5))
    gold_in = CONT_OFF + 0.11 + 0.15
    for tid, bb in boxes.items():
        for pid, x0, y0, x1, y1 in pads:
            if ov(bb, (x0, y0, x1, y1), 0.15):
                conf.append({"tipo": "texto x pad/zona", "a": tid, "b": pid})
        if bb[1] < gold_in or bb[3] > D1 - gold_in or bb[0] < gold_in or bb[2] > W - gold_in:
            conf.append({"tipo": "texto x contorno dourado", "a": tid})
    ids = list(boxes)
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            if ov(boxes[a], boxes[b], 0.15):
                conf.append({"tipo": "texto x texto", "a": a, "b": b})
    return conf


def gold_contour(depth, closed_front_at=None):
    """Polilinha do contorno dourado a CONT_OFF da borda; aberta junto ao plugue (±5,4). closed_front_at: y da linha reta de fechamento (V2)."""
    o = CONT_OFF
    c1 = 1.5 + o * (math.sqrt(2) - 1)          # chanfro de trás deslocado
    pts = [(CX - 5.4, o), (c1, o), (o, c1)]
    if closed_front_at is None:
        c3 = 3.0 + o * (math.sqrt(2) - 1)
        yb = depth - o
        pts += [(o, depth - c3), (c3, yb), (W - c3, yb), (W - o, depth - c3)]
    else:
        yb = closed_front_at
        pts += [(o, yb), (W - o, yb)]
    pts += [(W - o, c1), (W - c1, o), (CX + 5.4, o)]
    return [[round(a, 3), round(b, 3)] for a, b in pts]


def outline(depth):
    pts = [(1.5, 0.0), (W - 1.5, 0.0), (W, 1.5), (W, depth - 3.0), (W - 3.0, depth), (3.0, depth), (0.0, depth - 3.0), (0.0, 1.5)]
    return [[round(a, 3), round(b, 3)] for a, b in pts]


# ------------------------------------------------------------------ peças a posicionar (partes.json)
SIZES = {"Capacitor_SMD:C_0402_1005Metric": (1.9, 1.0), "Resistor_SMD:R_0402_1005Metric": (1.9, 1.0), "Capacitor_SMD:C_0603_1608Metric": (3.0, 1.5),
         "Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm": (4.2, 3.4), "Package_DFN_QFN:QFN-60-1EP_7x7mm_P0.4mm_EP3.4x3.4mm": (8.29, 8.29),
         "Package_SO:SOIC-16_3.9x9.9mm_P1.27mm": (7.49, 10.49), "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm": (7.4, 5.4),
         "Package_TO_SOT_SMD:SOT-23": (3.6, 3.3), "Package_TO_SOT_SMD:SOT-23-6": (3.6, 3.3), "TestPoint:TestPoint_Pad_D1.0mm": (1.5, 1.5),
         "liebling:L_AOTA-B201610S3R3_Abracon": (3.0, 2.4)}
TSSOP16 = (7.4, 5.4)


def movable_parts(tssop=False):
    d = json.load(open(os.path.join(HERE, "..", "pcb", "build", "partes.json"), encoding="utf-8"))
    out = []
    for p in d:
        fp = p["fp"]
        if fp not in SIZES:
            continue
        w, h = SIZES[fp]
        if tssop and fp.startswith("Package_SO:SOIC-16"):
            w, h = TSSOP16
        out.append({"ref": p["ref"], "fp": fp.split(":")[-1], "w": w, "h": h})
    return out


# ------------------------------------------------------------------ máscara livre e empacotamento
CELL = 0.1


def poly_mask(poly, nx, ny):
    from matplotlib.path import Path
    xs = (np.arange(nx) + 0.5) * CELL
    ys = (np.arange(ny) + 0.5) * CELL
    gx, gy = np.meshgrid(xs, ys)
    return Path(np.array(poly)).contains_points(np.column_stack([gx.ravel(), gy.ravel()])).reshape(ny, nx)


def rect_block(mask, x0, y0, x1, y1):
    i0, i1 = max(int(math.floor(y0 / CELL)), 0), min(int(math.ceil(y1 / CELL)), mask.shape[0])
    j0, j1 = max(int(math.floor(x0 / CELL)), 0), min(int(math.ceil(x1 / CELL)), mask.shape[1])
    if i1 > i0 and j1 > j0:
        mask[i0:i1, j0:j1] = True


def front_blocked(depth, art, edge=0.3, interface_edge=0.9, with_text=True):
    nx, ny = int(round(W / CELL)), int(round(depth / CELL))
    inside = poly_mask(outline(depth), nx, ny)
    blocked = ~inside
    # margem da borda
    from scipy import ndimage
    er = ndimage.binary_erosion(inside, iterations=int(round(edge / CELL)))
    blocked |= ~er
    # contorno dourado e margem de segurança na região da interface (y < 22): 0,9 da borda
    er2 = ndimage.binary_erosion(inside, iterations=int(round(interface_edge / CELL)))
    rows = int(D1 / CELL)
    blocked[:rows, :] |= ~er2[:rows, :]
    for _, x0, y0, x1, y1 in fixed_rects():
        rect_block(blocked, x0 - 0.3, y0 - 0.3, x1 + 0.3, y1 + 0.3)
    rect_block(blocked, PLUG_KO[0], PLUG_KO[2], PLUG_KO[1], PLUG_KO[3] + 0.3)
    rect_block(blocked, 0, 0, SLEEVE, LUVA_Y)
    rect_block(blocked, W - SLEEVE, 0, W, LUVA_Y)
    rect_block(blocked, FLEX[0], FLEX[2], FLEX[1], FLEX[3])
    if with_text:
        for tid, bb in art["boxes"].items():
            rect_block(blocked, bb[0] - 0.3, bb[1] - 0.3, bb[2] + 0.3, bb[3] + 0.3)
    return blocked


def back_blocked(depth=D1, edge=0.3):
    nx, ny = int(round(W / CELL)), int(round(depth / CELL))
    inside = poly_mask(outline(depth), nx, ny)
    from scipy import ndimage
    blocked = ~ndimage.binary_erosion(inside, iterations=int(round(edge / CELL)))
    rect_block(blocked, 0, 0, SLEEVE, depth)
    rect_block(blocked, W - SLEEVE, 0, W, depth)
    rect_block(blocked, PLUG_KO[0], PLUG_KO[2], PLUG_KO[1], PLUG_KO[3])
    rect_block(blocked, FLEX[0], FLEX[2], FLEX[1], FLEX[3])
    return blocked


def pack(blocked, parts, gap):
    occ = blocked.copy()
    placed, failed = [], []
    order = sorted(parts, key=lambda p: -p["w"] * p["h"])
    for p in order:
        done = False
        for (w, h, rot) in ((p["w"], p["h"], 0), (p["h"], p["w"], 90)):
            iw, ih = int(math.ceil((w + gap) / CELL)), int(math.ceil((h + gap) / CELL))
            S = np.zeros((occ.shape[0] + 1, occ.shape[1] + 1), int)
            S[1:, 1:] = np.cumsum(np.cumsum(occ.astype(int), 0), 1)
            if iw > occ.shape[1] or ih > occ.shape[0]:
                continue
            sums = S[ih:, iw:] - S[:-ih, iw:] - S[ih:, :-iw] + S[:-ih, :-iw]
            ys, xs = np.nonzero(sums == 0)
            if len(ys) == 0:
                continue
            k = np.lexsort((xs, ys))[0]
            i, j = ys[k], xs[k]
            occ[i:i + ih, j:j + iw] = True
            cx = (j + iw / 2) * CELL
            cy = (i + ih / 2) * CELL
            placed.append({"ref": p["ref"], "fp": p["fp"], "x": round(cx, 2), "y": round(cy, 2), "w": w, "h": h, "rot": rot})
            done = True
            break
        if not done:
            failed.append(p["ref"])
    return placed, failed


def area_of(parts, gap=0.0):
    return sum((p["w"] + gap) * (p["h"] + gap) for p in parts)


def find_d2(art, parts, gap, step=0.5, dmax=45.0):
    d = 22.0
    while d <= dmax:
        blocked = front_blocked(d, art)
        placed, failed = pack(blocked, parts, gap)
        if not failed:
            return d, placed, blocked
        d += step
    return None, None, None


# ------------------------------------------------------------------ desenho
def draw_variant(name, depth, art, placed_front, placed_back, contour, fname, strip_from=None, title=""):
    fig, ax = plt.subplots(figsize=(13, 13 * (depth + 4) / 78))
    ax.set_xlim(-3, 75)
    ax.set_ylim(depth + 2.5, -2.5)
    ax.set_aspect("equal")
    ax.set_facecolor("#e9e9e9")
    ax.add_patch(MPoly(outline(depth), fc="#17171c", ec="k", lw=.8))
    for x0, x1 in ((0, SLEEVE), (W - SLEEVE, W)):
        ax.add_patch(Rectangle((x0, 0), x1 - x0, LUVA_Y, fc="#ff9d2e", alpha=.15, ec="#ff9d2e", lw=.6, ls="--"))
    ax.add_patch(Rectangle((PLUG_KO[0], PLUG_KO[2]), PLUG_KO[1] - PLUG_KO[0], PLUG_KO[3], fc="#555", alpha=.6))
    ax.add_patch(Rectangle((-0, -12.5), 0, 0))
    ax.add_patch(Rectangle((CX - 4.125, -2.2), 8.25, 2.2, fc="#d6dae0", ec="#6b7078"))
    ax.add_patch(Rectangle((FLEX[0], FLEX[2]), FLEX[1] - FLEX[0], FLEX[3] - FLEX[2], fc="none", ec="#2a9d8f", lw=.6, ls=":"))
    for m in led_meter():
        ax.add_patch(Rectangle((m["x"] - 1, m["y"] - .6), 2, 1.2, fc=m["hex"], ec="none"))
    for g in led_gain():
        ax.add_patch(Rectangle((g["x"] - .4, g["y"] - .8), .8, 1.6, fc="#f1f1ea", ec="none"))
    for x in BTN_X:
        ax.add_patch(Rectangle((x - 2.55, BTN_Y - 2.55), 5.1, 5.1, fc="#8d929c", ec="#d0d4da", lw=.5))
    for mx in P.MIC_X:
        ax.add_patch(Circle((mx, Y["mic"]), 3.2, fc="none", ec="#c9a24a", lw=1.2))
        ax.add_patch(Rectangle((mx - 2, Y["mic"] - 1.5), 4, 3, fc="#cfd2d8", ec="none"))
    ax.plot([p[0] for p in contour], [p[1] for p in contour], color="#c9a24a", lw=.9)
    for pg in art["liebling"]:
        ax.add_patch(MPoly(pg["outer"], fc="#c9a24a", ec="none"))
        for h in pg["holes"]:
            ax.add_patch(MPoly(h, fc="#17171c", ec="none"))
    for c in art["batsch_capsules"]:
        ax.add_patch(MPoly(c, fc="#c9a24a", ec="none"))
    for tid, s in art["strokes"].items():
        for pl in s["polylines"]:
            ax.plot([p[0] for p in pl], [p[1] for p in pl], color="w", lw=.9, solid_capstyle="round")
    for p in placed_front or []:
        ax.add_patch(Rectangle((p["x"] - p["w"] / 2, p["y"] - p["h"] / 2), p["w"], p["h"], fc="#6fb5ff", ec="#235", lw=.3, alpha=.8))
        if p["w"] > 4 and p["h"] > 3:
            ax.text(p["x"], p["y"], p["ref"], color="k", ha="center", va="center", fontsize=6)
    ax.set_title(title, fontsize=9)
    ax.axis("off")
    plt.tight_layout()
    plt.savefig(os.path.join(HERE_IMG, fname + ".png"), dpi=130)
    plt.close()


def svg_variant(name, depth, art, placed, contour, fname):
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="-3 -14 78 %d" width="1560" font-family="Arial">' % int(depth + 20),
         '<rect x="-3" y="-14" width="78" height="%d" fill="#f4f4f4"/>' % int(depth + 20)]
    o.append('<rect x="%s" y="-12.5" width="8.25" height="12.5" fill="#d6dae0" stroke="#6b7078" stroke-width=".15"/>' % (CX - 4.125))
    o.append('<polygon points="%s" fill="#17171c" stroke="#000" stroke-width=".15"/>' % " ".join("%s,%s" % tuple(p) for p in outline(depth)))
    for x0, x1 in ((0, SLEEVE), (W - SLEEVE, W)):
        o.append('<rect x="%s" y="0" width="%s" height="%s" fill="#ff9d2e" fill-opacity=".12" stroke="#ff9d2e" stroke-width=".08" stroke-dasharray=".5 .3"/>' % (x0, x1 - x0, LUVA_Y))
    for m in led_meter():
        o.append('<rect x="%.2f" y="%.2f" width="2" height="1.2" fill="%s"/>' % (m["x"] - 1, m["y"] - .6, m["hex"]))
    for g in led_gain():
        o.append('<rect x="%.2f" y="%.2f" width=".8" height="1.6" fill="#f1f1ea"/>' % (g["x"] - .4, g["y"] - .8))
    for x in BTN_X:
        o.append('<rect x="%s" y="%s" width="5.1" height="5.1" rx=".4" fill="#8d929c"/>' % (x - 2.55, BTN_Y - 2.55))
    o.append('<polyline points="%s" fill="none" stroke="#c9a24a" stroke-width=".22"/>' % " ".join("%s,%s" % tuple(p) for p in contour))
    for mx in P.MIC_X:
        o.append('<circle cx="%s" cy="%s" r="3.2" fill="none" stroke="#c9a24a" stroke-width=".3"/><rect x="%s" y="%s" width="4" height="3" fill="#cfd2d8"/>' % (mx, Y["mic"], mx - 2, Y["mic"] - 1.5))
    for pg in art["liebling"]:
        d = "M " + " L ".join("%s,%s" % tuple(p) for p in pg["outer"]) + " Z " + " ".join("M " + " L ".join("%s,%s" % tuple(p) for p in h) + " Z" for h in pg["holes"])
        o.append('<path d="%s" fill="#c9a24a" fill-rule="evenodd"/>' % d)
    for pl in art["batsch_polylines"]:
        o.append('<polyline points="%s" fill="none" stroke="#c9a24a" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round"/>' % (" ".join("%s,%s" % tuple(p) for p in pl), BOLD_STROKE))
    for tid, s in art["strokes"].items():
        for pl in s["polylines"]:
            o.append('<polyline points="%s" fill="none" stroke="#fff" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round"/>' % (" ".join("%s,%s" % tuple(p) for p in pl), STROKE_THIN))
    for p in placed or []:
        o.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="#6fb5ff" fill-opacity=".7" stroke="#235" stroke-width=".06"/>' % (p["x"] - p["w"] / 2, p["y"] - p["h"] / 2, p["w"], p["h"]))
        if p["w"] > 4 and p["h"] > 3:
            o.append('<text x="%.2f" y="%.2f" font-size="1.2" text-anchor="middle">%s</text>' % (p["x"], p["y"] + .4, p["ref"]))
    o.append("</svg>")
    with open(os.path.join(HERE_IMG, fname + ".svg"), "w", encoding="utf-8") as f:
        f.write("".join(o))


def main():
    os.makedirs(HERE_IMG, exist_ok=True)
    art = build_art()
    conf = check_art(art)
    parts = movable_parts(False)
    parts_t = movable_parts(True)
    res = {"conflitos_serigrafia": conf, "liebling_min_feature": art["liebling_mf"], "n_pecas_moveis": len(parts),
           "area_pecas_sem_folga_mm2": round(area_of(parts), 1), "area_pecas_tssop_sem_folga_mm2": round(area_of(parts_t), 1),
           "y": Y, "botoes": {"x": BTN_X, "y": BTN_Y}, "bbox_marca": {"liebling": [round(v, 2) for v in art["liebling_bbox"]],
                                                                       "batschauer_audio": [round(v, 2) for v in art["batsch_bbox"]]}}
    # área livre na frente (22 mm) para a V2
    fb = front_blocked(D1, art)
    free_mm2 = float((~fb).sum()) * CELL * CELL
    res["V2_area_livre_frente_22mm_mm2"] = round(free_mm2, 1)
    # V1: tudo o que não é interface atrás
    bb = back_blocked()
    res["V1_area_livre_atras_mm2"] = round(float((~bb).sum()) * CELL * CELL, 1)
    for gap in (0.25, 0.5):
        pl, fl = pack(bb, parts, gap)
        res["V1_atras_gap%.2f" % gap] = {"falharam": fl, "colocadas": len(pl)}
        if gap == 0.25:
            back_placed = pl
        if gap == 0.5:
            back_placed_comfort = pl
    # V2: busca de D2
    out_v2 = {}
    for label, prts in (("soic16", parts), ("tssop16", parts_t)):
        for gap, tag in ((0.25, "justo"), (0.5, "folgado")):
            d2, placed, blocked = find_d2(art, prts, gap)
            out_v2["%s_%s" % (label, tag)] = {"D2": d2, "colocadas": len(placed) if placed else None}
            if tag == "folgado":
                out_v2["%s_%s" % (label, tag)]["_placed"] = placed
            else:
                out_v2["%s_%s" % (label, tag)]["_placed"] = placed
    res["V2"] = {k: {kk: vv for kk, vv in v.items() if kk != "_placed"} for k, v in out_v2.items()}
    # fatia de área: quanto ocupa em D2
    for k, v in out_v2.items():
        if v["D2"]:
            blocked = front_blocked(v["D2"], art)
            res["V2"][k]["area_livre_mm2"] = round(float((~blocked).sum()) * CELL * CELL, 1)
            res["V2"][k]["area_placa_mm2"] = round(W * v["D2"] - 9 - 2.25, 1)
    d2c = out_v2["soic16_folgado"]["D2"]
    d2t = out_v2["tssop16_folgado"]["D2"]
    # desenhos
    c22 = gold_contour(D1)
    draw_variant("V1", D1, art, [], back_placed, c22, "layout_v1", title="V1: 72 x 22, face de cima (interface); o resto vai atrás")
    svg_variant("V1", D1, art, [], c22, "layout_v1")
    for tag, d2, key in (("", d2c, "soic16_folgado"), ("_tssop", d2t, "tssop16_folgado")):
        if d2 is None:
            continue
        contour = gold_contour(d2, closed_front_at=D1 - CONT_OFF)
        draw_variant("V2", d2, art, out_v2[key]["_placed"], None, contour, "layout_v2" + tag, title="V2%s: todos os componentes na frente, D2 = %.1f mm" % (" (ULN2003A em TSSOP-16)" if tag else "", d2))
        svg_variant("V2", d2, art, out_v2[key]["_placed"], contour, "layout_v2" + tag)
    with open(os.path.join(HERE, "d4_resultados.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1, ensure_ascii=False)
    # ---------------- JSON de arte
    art_json = {
        "schema": "minimic_arte_d4/1", "units": "mm", "frame": "origem no canto superior esquerdo, y para baixo (KiCad); face de cima = F.Cu",
        "variants": {"V1": {"depth": D1, "outline": outline(D1), "gold_contour": gold_contour(D1)},
                     "V2": {"depth": d2c, "outline": outline(d2c) if d2c else None, "gold_contour": gold_contour(d2c, closed_front_at=D1 - CONT_OFF) if d2c else None,
                            "note": "a arte (y < 22) é a mesma da V1; abaixo da linha dourada y = %.2f fica a tira de componentes" % (D1 - CONT_OFF)}},
        "layers": {
            "F.Cu.exposed": {
                "liebling": {"polygons": art["liebling"], "font": "STIX General Bold Italic, SIL OFL 1.1 (matplotlib/mpl-data/fonts/ttf/STIXGeneralBolIta.ttf)", "size_mm": 3.5,
                             "bbox": [round(v, 3) for v in art["liebling_bbox"]], "min_feature": art["liebling_mf"]},
                "batschauer_audio": {"polylines": art["batsch_polylines"], "stroke_width": BOLD_STROKE, "cap_height": BOLD_H, "polygons_capsules": art["batsch_capsules"],
                                     "bbox": [round(v, 3) for v in art["batsch_bbox"]],
                                     "font": "letras desenhadas por script (fonte de traços grossa, sem serifa; sem licença de terceiros)",
                                     "min_feature": "traço de %.2f mm em toda a extensão, pontas arredondadas (r = %.2f): sem perda de pontas finas" % (BOLD_STROKE, BOLD_STROKE / 2),
                                     "note": "as cápsulas se sobrepõem na mesma rede; mesclar na importação"},
                "mic_rings": [{"cx": mx, "cy": Y["mic"], "radius_center": 3.2, "width": 0.3} for mx in P.MIC_X]},
            "F.Silkscreen": {"stroke_width": STROKE_THIN, "min_height": H_THIN, "strokes": art["strokes"]},
        },
        "inked_bboxes": {k: [round(v, 3) for v in b] for k, b in art["boxes"].items()},
    }
    with open(os.path.join(HERE, "arte_d4.json"), "w", encoding="utf-8") as f:
        json.dump(art_json, f, indent=1, ensure_ascii=False)
    # ---------------- envelope v3
    envp = os.path.join(HERE, "pcb_envelope.json")
    j = json.load(open(envp, encoding="utf-8"))
    bk = os.path.join(HERE, "pcb_envelope_v2_1.json")
    if j.get("schema") == "minimic_pcb_envelope/2.1" and not os.path.exists(bk):
        shutil.copyfile(envp, bk)
    j["schema"] = "minimic_pcb_envelope/3"
    j["revision"] = "R3MIC (versão A), D4: SPEC §10 itens 18 a 24"
    j["changes_since_v2_1"] = ["layout invertido: barra de ganho (y 7,0) logo abaixo do plugue, marca no meio, medidor (y 17,2) embaixo",
                               "botões TS-1187A em y = 7,0 nas pontas da barra", "barra de ganho com passo 2,0 mm (x 22 a 50)",
                               "BATSCHAUER.AUDIO em ENIG; Liebling em ENIG (STIX Bold Italic)", "contorno dourado a 0,55 mm da borda",
                               "duas variantes: V1 (interface na frente, resto atrás, 72 x 22) e V2 (tudo na frente, D2)"]
    j["board"]["outline"] = outline(D1)
    j["leds_meter"] = led_meter()
    j["leds_gain"] = led_gain()
    for b, x in zip(j["buttons"], BTN_X):
        b["x"], b["y"] = x, BTN_Y
    j["gold"]["contour"]["polyline"] = gold_contour(D1)
    j["gold"]["contour"]["note"] = "a 0,55 mm da borda; aberta junto ao plugue; V2 fecha com linha reta em y = %.2f" % (D1 - CONT_OFF)
    j["gold"]["brand"] = {"liebling": {"font": "STIX General Bold Italic (SIL OFL 1.1)", "bbox": [round(v, 3) for v in art["liebling_bbox"]]},
                          "batschauer_audio": {"font": "traços desenhados por script", "stroke": BOLD_STROKE, "bbox": [round(v, 3) for v in art["batsch_bbox"]]},
                          "geometry_in": "arte_d4.json -> layers.F.Cu.exposed"}
    j["silkscreen"]["texts"] = [{"id": i, "text": t, "x": x, "y_center": y, "height": h, "anchor": a} for i, t, x, y, h, a in art["texts"]]
    j["silkscreen"]["geometry_in"] = "arte_d4.json -> layers.F.Silkscreen"
    for k in j["keepouts"]:
        if k["id"] == "KO_PLUG":
            k["y1"] = 3.5
    j["variants"] = {
        "V1": {"depth": D1, "outline": outline(D1), "front": "plugue, microfones, 27 LEDs, 2 botões, marca, serigrafia, luvas",
               "back": "RP2350A, 2 x ULN2003A, flash, cristal, LDO, ESD, indutor, passivos, pontos de teste",
               "back_free_mm2": res["V1_area_livre_atras_mm2"], "back_pack": {"gap_0.25": res["V1_atras_gap0.25"], "gap_0.50": res["V1_atras_gap0.50"]},
               "back_exclusions": ["x < 13,3 e x > 58,7 (luva)", "zona do plugue x 30,5 a 41,5, y 0 a 3,5", "FLEX x 22 a 50, y 0 a 12 (sem capacitor, cristal)", "borda 0,3"],
               "indicative_back_placement": back_placed_comfort, "indicative_note": "posição indicativa de empacotamento (sem roteamento); a eletrônica refaz"},
        "V2": {"depth": d2c, "outline": outline(d2c) if d2c else None, "components": "todos na frente", "strip_y": [D1, d2c],
               "gold_contour": gold_contour(d2c, closed_front_at=D1 - CONT_OFF) if d2c else None,
               "front_free_mm2_at_22": res["V2_area_livre_frente_22mm_mm2"], "options": res["V2"],
               "indicative_front_placement": out_v2["soic16_folgado"]["_placed"],
               "indicative_front_placement_tssop": out_v2["tssop16_folgado"]["_placed"], "indicative_note": "posição indicativa de empacotamento (gap 0,8 mm); a eletrônica refaz",
               "sleeve_note": "as luvas (24 mm) cobrem y -1 a 23; abaixo disso a tira é livre em toda a largura (borda 0,3)"},
    }
    with open(envp, "w", encoding="utf-8") as f:
        json.dump(j, f, indent=1, ensure_ascii=False)
    print(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
