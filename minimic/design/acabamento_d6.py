#!/usr/bin/env python3
"""Liebling (Batschauer), R3MIC, D6: opções de acabamento da face de cima (A atual; B, C, D = aproximações crescentes de
design/img/referencia_acabamento_j.png). NÃO ROTEIA; não altera pcb/kicad/liebling_v1.kicad_pcb.

    C:/Users/julia/.venvs/cadquery/Scripts/python.exe minimic/design/acabamento_d6.py

Escreve: arte_d6_A.json ... arte_d6_D.json (mesmo esquema de arte_d5.json + camadas novas), d6_resultados.json,
img/acabamento_A.svg/.png ... D (figura plana da face de cima), img/acabamento_comparacao.png.
Fontes: "Liebling" e as letras L e B do emblema = STIX General Bold Italic (SIL OFL 1.1, do matplotlib);
"BATSCHAUER.AUDIO" (B, C, D) = DejaVu Sans Bold (licença Bitstream Vera + domínio público, permissiva; LICENSE_DEJAVU do matplotlib),
comprimida a 85 % na horizontal; na A, o traço grosso desenhado por script (D4). Textos de serigrafia: fonte de traços do D4.
Quadro: origem no canto superior esquerdo, y para baixo (KiCad), face de cima = F.Cu."""
import json
import math
import os
import sys

import numpy as np
import matplotlib
from matplotlib.font_manager import FontProperties
from matplotlib.path import Path
from matplotlib.textpath import TextPath
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Polygon as MPoly, Rectangle  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gerar_d4 as d4  # noqa: E402
import gerar_d5 as d5  # noqa: E402
import gerar_arte_d3 as d3  # noqa: E402
import proto_r3 as P  # noqa: E402

IMG = os.path.join(HERE, "img")
FONT_DIR = os.path.join(os.path.dirname(matplotlib.__file__), "mpl-data", "fonts", "ttf")
STIX_BI = os.path.join(FONT_DIR, "STIXGeneralBolIta.ttf")
DEJAVU_B = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
W, D = 72.0, 22.0
SLEEVE_L, SLEEVE_R = 13.3, 58.7
MIC_Y = 11.0
GOLD, SILV = "#c9a24a", "#d9d9d9"
EDGE_MIN = 0.3
LINE_SILK = 0.15


# ------------------------------------------------------------------ geometria utilitária
def poly_with_holes(polys):
    paths = [Path(p) for p in polys]
    depth = [sum(1 for j, q in enumerate(paths) if j != i and q.contains_point(polys[i][0])) for i in range(len(polys))]
    out = []
    for i, d in enumerate(depth):
        if d % 2 == 0:
            holes = [polys[j] for j, dd in enumerate(depth) if dd % 2 == 1 and paths[i].contains_point(polys[j][0])]
            out.append({"outer": [[round(float(a), 3), round(float(b), 3)] for a, b in polys[i]],
                        "holes": [[[round(float(a), 3), round(float(b), 3)] for a, b in h] for h in holes]})
    return out


def text_polys(txt, font, size, x0, baseline, xscale=1.0, centered=False):
    tp = TextPath((0, 0), txt, size=size, prop=FontProperties(fname=font))
    polys = [np.asarray(p) for p in tp.to_polygons(closed_only=True)]
    allp = np.vstack(polys)
    xmin, xmax = allp[:, 0].min(), allp[:, 0].max()
    w = (xmax - xmin) * xscale
    ox = (x0 - w / 2) if centered else x0
    polys = [np.column_stack([ox + (p[:, 0] - xmin) * xscale, baseline - p[:, 1]]) for p in polys]
    allp = np.vstack(polys)
    bbox = (float(allp[:, 0].min()), float(allp[:, 1].min()), float(allp[:, 0].max()), float(allp[:, 1].max()))
    return polys, bbox


def circle_pts(cx, cy, r, n=64):
    return [[round(cx + r * math.cos(2 * math.pi * k / n), 3), round(cy + r * math.sin(2 * math.pi * k / n), 3)] for k in range(n)]


def arc_pts(cx, cy, r, a0, a1, n=24):
    return [[round(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), 3), round(cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n)), 3)] for k in range(n + 1)]


def ring_with_dots(cx, cy, r_in, r_out, n_dots=8, dot_d=0.5):
    holes = [circle_pts(cx, cy, r_in, 72)]
    rm = (r_in + r_out) / 2
    for k in range(n_dots):
        a = 2 * math.pi * k / n_dots + math.pi / 8
        holes.append(circle_pts(cx + rm * math.cos(a), cy + rm * math.sin(a), dot_d / 2, 16))
    return {"outer": circle_pts(cx, cy, r_out, 96), "holes": holes}


def outline_poly(c_back, c_front, depth=D):
    pts = [(c_back, 0.0), (W - c_back, 0.0), (W, c_back), (W, depth - c_front), (W - c_front, depth), (c_front, depth), (0.0, depth - c_front), (0.0, c_back)]
    return [[round(a, 3), round(b, 3)] for a, b in pts]


def contour(c_back, c_front, off, open_half=5.4, depth=D):
    kb = c_back + off * (math.sqrt(2) - 1)
    kf = c_front + off * (math.sqrt(2) - 1)
    pts = [(W / 2 - open_half, off), (kb, off), (off, kb), (off, depth - kf), (kf, depth - off), (W - kf, depth - off), (W - off, depth - kf), (W - off, kb), (W - kb, off), (W / 2 + open_half, off)]
    return [[round(a, 3), round(b, 3)] for a, b in pts]


def dist_pt_rect(px, py, r):
    dx = max(r[0] - px, px - r[2], 0)
    dy = max(r[1] - py, py - r[3], 0)
    return math.hypot(dx, dy)


def min_feature_group(polys_arrays):
    """perda (fração da área) por abertura morfológica com discos de 0,10 / 0,127 / 0,15 mm, ponderada pela área; cada polígono separado."""
    res = {"perda_0.100": 0.0, "perda_0.127": 0.0, "perda_0.150": 0.0}
    tot = 0.0
    for arrs in polys_arrays:                   # arrs = [outer, hole1, ...] como arrays
        bb = (min(a[:, 0].min() for a in arrs), min(a[:, 1].min() for a in arrs), max(a[:, 0].max() for a in arrs), max(a[:, 1].max() for a in arrs))
        mf = d3.min_feature(arrs, bb)
        area = abs(sum(((a[:, 0] * np.roll(a[:, 1], -1) - np.roll(a[:, 0], -1) * a[:, 1]).sum() / 2) * (1 if i == 0 else -1) for i, a in enumerate(arrs)))
        tot += area
        for k, kk in (("perda_aberta_0.100", "perda_0.100"), ("perda_aberta_0.127", "perda_0.127"), ("perda_aberta_0.150", "perda_0.150")):
            res[kk] += mf[k] * area
    return {k: round(v / tot, 3) for k, v in res.items()} if tot else res


# ------------------------------------------------------------------ montagem de cada opção
TOP_PADS = None


def top_pads():
    global TOP_PADS
    if TOP_PADS is None:
        parts = d5.read_pcb()
        TOP_PADS = []
        for r, p in parts.items():
            if p["side"] == "F":
                for q in p["pads"]:
                    TOP_PADS.append((r + "." + q["n"], q["x"] - q["w"] / 2, q["y"] - q["h"] / 2, q["x"] + q["w"] / 2, q["y"] + q["h"] / 2))
    return TOP_PADS


def base_texts(nums_y, plus42_dx, gain_label, glyph_y=2.4):
    t = []
    t.append(("T_GAIN",) + gain_label)
    for i, x in enumerate(d4.GAIN_X):
        lab = {0: "0", 4: "+12", 8: "+24", 12: "+36", 14: "+42"}.get(i)
        if lab:
            t.append(("T_G%d" % (i + 1), lab, x + (plus42_dx if i == 14 else 0), nums_y, d4.H_THIN, "center"))
    t.append(("T_SW_DN", "-", d4.BTN_X[0], glyph_y, 1.4, "center"))
    t.append(("T_SW_UP", "+", d4.BTN_X[1], glyph_y, 1.4, "center"))
    labels = ["-42", "-36", "-30", "-24", "-20", "-16", "-12", "-9", "-6", "-3", "0", "SAT"]
    for i, (x, lab) in enumerate(zip(d4.METER_X, labels)):
        t.append(("T_M%d" % (i + 1), lab, x, d4.Y["meter_nums"], d4.H_THIN, "center"))
    t.append(("T_LEVEL", "LEVEL dBFS", d4.CX, d4.Y["level"], d4.H_THIN, "center"))
    t.append(("T_L", "L", P.MIC_X[0], 19.4, d4.H_THIN, "center"))
    t.append(("T_R", "R", P.MIC_X[1], 19.4, d4.H_THIN, "center"))
    return t


def silk_from(texts):
    strokes, boxes = {}, {}
    for tid, s, x, y, h, a in texts:
        pl, bb = d4.strokes_for(s, x, y, h, a, 0.3, d4.STROKE_THIN)
        strokes[tid] = {"text": s, "x": x, "y_center": y, "height": h, "anchor": a, "polylines": pl}
        boxes[tid] = bb
    return strokes, boxes


def option_A():
    art = json.load(open(os.path.join(HERE, "arte_d5.json"), encoding="utf-8"))
    ex = art["layers"]["F.Cu.exposed"]
    o = {"id": "A", "nome": "A: atual (D5)", "outline": outline_poly(1.5, 3.0), "chamfers": [1.5, 3.0],
         "gold_polys": [dict(p, id="liebling") for p in ex["liebling"]["polygons"]],
         "gold_lines": [{"id": "batschauer_audio_%d" % i, "pts": pl, "w": ex["batschauer_audio"]["stroke_width"]} for i, pl in enumerate(ex["batschauer_audio"]["polylines"])],
         "gold_circles": [{"id": "anel_%s" % k, "c": (m["cx"], m["cy"]), "r": m["radius_center"], "w": m["width"]} for k, m in zip("LR", ex["mic_rings"])],
         "contour": {"pts": art["gold_contour"], "w": 0.22, "off": 0.55},
         "silk_strokes": art["layers"]["F.Silkscreen"]["strokes"], "silk_lines": [], "sleeve_windows": [], "notes": []}
    o["boxes"] = {k: tuple(v) for k, v in art["inked_bboxes"].items()}
    o["min_feature"] = {"liebling": min_feature_group([[np.asarray(p["outer"])] + [np.asarray(h) for h in p["holes"]] for p in o["gold_polys"]]), "batschauer": "traço 0,34 uniforme, sem pontas finas"}
    return o


def stack_layout():
    """Posições verticais com as duas linhas separadoras (B, C, D)."""
    nums_c = 9.0
    nums_bot = nums_c + 0.5 + 0.08
    line1 = nums_bot + 0.2 + LINE_SILK / 2
    lieb_top = line1 + LINE_SILK / 2 + 0.2
    return {"nums": nums_c, "line1": round(line1, 3), "lieb_top": round(lieb_top, 3)}


def make_option(oid, nome, c_back, c_front, c_w, c_off, rings, emblem, orn, pads5, window, lines_gold):
    sl = stack_layout()
    # Liebling (STIX) : baseline ajustada para o topo ficar em lieb_top
    polys0, bb0 = text_polys("Liebling", STIX_BI, 3.5, 0, 13.0)
    base = 13.0 + (sl["lieb_top"] - bb0[1])
    # BATSCHAUER.AUDIO em DejaVu Sans Bold comprimida (cap 1.8)
    em = 1.8 / 0.729
    polysB, bbB = text_polys("BATSCHAUER.AUDIO", DEJAVU_B, em, 0, 0.0, xscale=0.85)
    wB = bbB[2] - bbB[0]
    # posição horizontal
    if emblem:
        blk = 2.6 + 4.9 + 0.8 + wB
        left = 36.0 - blk / 2
        ecx = left + 2.6
        tx0 = ecx + 4.9 + 0.8
    else:
        tx0 = 36.0 - wB / 2
    polysL, bbL = text_polys("Liebling", STIX_BI, 3.5, tx0 + wB / 2, base, centered=True)
    lieb_bot = bbL[3]
    batsch_top = lieb_bot + 0.2
    polysB, bbB = text_polys("BATSCHAUER.AUDIO", DEJAVU_B, em, tx0, 0.0, xscale=0.85)
    # deslocar para que o topo seja batsch_top
    dy = batsch_top - bbB[1]
    polysB = [p + np.array([0.0, dy]) for p in polysB]
    bbB = (bbB[0], bbB[1] + dy, bbB[2], bbB[3] + dy)
    line2 = bbB[3] + 0.25 + LINE_SILK / 2
    gold_polys = [dict(p, id="liebling") for p in poly_with_holes(polysL)] + [dict(p, id="batschauer_audio") for p in poly_with_holes(polysB)]
    gold_lines, gold_circles, silk_lines = [], [], []
    boxes = {"MARCA_LIEBLING": bbL, "MARCA_BATSCHAUER_AUDIO": bbB}
    notes = []
    mf = {"liebling": min_feature_group([[p] for p in polysL]), "batschauer_audio": min_feature_group([[p] for p in polysB])}
    # linhas separadoras: entre os anéis (x 14,0 a 58,0)
    x0, x1 = 14.0, 58.0
    if lines_gold:
        gold_lines += [{"id": "sep_cima", "pts": [[x0, sl["line1"]], [x1, sl["line1"]]], "w": 0.2}, {"id": "sep_baixo", "pts": [[x0, round(line2, 3)], [x1, round(line2, 3)]], "w": 0.2}]
    else:
        silk_lines += [{"id": "sep_cima", "pts": [[x0, sl["line1"]], [x1, sl["line1"]]], "w": LINE_SILK}, {"id": "sep_baixo", "pts": [[x0, round(line2, 3)], [x1, round(line2, 3)]], "w": LINE_SILK}]
    # anéis
    mic_rings = []
    for mx in P.MIC_X:
        if rings == "thin":
            gold_circles.append({"id": "anel_%.0f" % mx, "c": (mx, MIC_Y), "r": 3.2, "w": 0.3})
        else:
            rg = ring_with_dots(mx, MIC_Y, 3.5, 4.8, 8, 0.5)
            gold_polys.append(dict(outer=rg["outer"], holes=rg["holes"], id="anel_largo_%.0f" % mx))
    # emblema LB + ondas
    if emblem:
        ecy = (sl["lieb_top"] + bbB[3]) / 2
        r_o, r_i = (2.3, 1.95) if orn else (2.6, 2.25)
        ring = {"outer": circle_pts(ecx, ecy, r_o, 96), "holes": [circle_pts(ecx, ecy, r_i, 96)], "id": "emblema_anel"}
        gold_polys.append(ring)
        # L e B (STIX Bold Italic) dentro do círculo: altura 3,0 mm
        em_l = 3.0 / 0.66
        pL, bL = text_polys("L", STIX_BI, em_l, 0, 0.0)
        pB, bB = text_polys("B", STIX_BI, em_l, 0, 0.0)
        # L à esquerda e para baixo, B à direita (sobrepostos)
        def place(polys, bb, cx, cy):
            sx = cx - (bb[0] + bb[2]) / 2
            sy = cy - (bb[1] + bb[3]) / 2
            return [p + np.array([sx, sy]) for p in polys], (bb[0] + sx, bb[1] + sy, bb[2] + sx, bb[3] + sy)
        pL, bL = place(pL, bL, ecx - 0.45, ecy + 0.1)
        pB, bB = place(pB, bB, ecx + 0.55, ecy)
        for p in poly_with_holes(pL):
            gold_polys.append(dict(p, id="emblema_L"))
        for p in poly_with_holes(pB):
            gold_polys.append(dict(p, id="emblema_B"))
        mf["emblema_letras"] = min_feature_group([[p] for p in pL + pB])
        # ondas: 3 arcos concentricos à direita
        for k, r in enumerate((3.5, 4.2, 4.9)):
            gold_lines.append({"id": "onda_%d" % k, "pts": arc_pts(ecx, ecy, r, -38, 38), "w": 0.3})
        if orn:
            gold_polys.append({"outer": circle_pts(ecx, ecy, 2.6, 96), "holes": [circle_pts(ecx, ecy, 2.45, 96)], "id": "emblema_anel_externo"})
            gold_lines.append({"id": "floreio_1", "pts": arc_pts(ecx - 0.3, ecy + 0.2, 1.6, 200, 320), "w": 0.15})
            gold_lines.append({"id": "floreio_2", "pts": arc_pts(ecx + 0.3, ecy - 0.2, 1.6, 20, 140), "w": 0.15})
            notes.append("emblema ornamentado: anel duplo (0,35 e 0,15 mm) e dois floreios de 0,15 mm")
        boxes["EMBLEMA"] = (ecx - (2.6 if orn else r_o), ecy - (2.6 if orn else r_o), ecx + 4.9 + 0.15, ecy + (2.6 if orn else r_o))
    # 5 almofadas decorativas
    gain_label = ("GAIN dB", d4.CX, d4.Y["gain_label"], d4.H_THIN, "center")
    if pads5:
        for k in range(5):
            x = 31.2 + 2.4 * k
            gold_polys.append({"outer": [[x - 0.8, 4.05], [x + 0.8, 4.05], [x + 0.8, 4.95], [x - 0.8, 4.95]], "holes": [], "id": "almofada_%d" % k})
        gain_label = ("GAIN dB", 22.0, d4.Y["gain_label"], d4.H_THIN, "left")
    texts = base_texts(9.0, -0.4, gain_label)
    strokes, tb = silk_from(texts)
    boxes.update(tb)
    off, cw = c_off, c_w
    cont = {"pts": contour(c_back, c_front, off), "w": cw, "off": off}
    o = {"id": oid, "nome": nome, "outline": outline_poly(c_back, c_front), "chamfers": [c_back, c_front], "gold_polys": gold_polys, "gold_lines": gold_lines,
         "gold_circles": gold_circles, "contour": cont, "silk_strokes": strokes, "silk_lines": silk_lines, "sleeve_windows": [(mx, MIC_Y, 5.2) for mx in P.MIC_X] if window else [],
         "boxes": boxes, "min_feature": mf, "notes": notes, "stack": dict(sl, liebling_base=round(base, 3), line2=round(line2, 3), batsch_bbox=[round(v, 2) for v in bbB],
                                                                                 liebling_bbox=[round(v, 2) for v in bbL], emblema_cx=round(ecx, 2) if emblem else None)}
    return o


def check(o):
    conf = []
    pads = top_pads()
    boxes = o["boxes"]
    c = o["contour"]
    inner = c["off"] + c["w"] / 2 + 0.15
    keys = list(boxes)
    for tid, bb in boxes.items():
        for pid, x0, y0, x1, y1 in pads:
            if d4.ov(bb, (x0, y0, x1, y1), 0.15):
                conf.append({"tipo": "texto/marca x pad", "a": tid, "b": pid})
        if bb[1] < inner or bb[3] > D - inner or bb[0] < inner or bb[2] > W - inner:
            conf.append({"tipo": "texto x contorno", "a": tid})
    for i, a in enumerate(keys):
        for b in keys[i + 1:]:
            if d4.ov(boxes[a], boxes[b], 0.15):
                conf.append({"tipo": "texto x texto/marca", "a": a, "b": b})
    # linhas separadoras e almofadas x textos
    for ln in o["silk_lines"] + [l for l in o["gold_lines"] if l["id"].startswith("sep")]:
        y = ln["pts"][0][1]
        for tid, bb in boxes.items():
            if tid.startswith("T_") and not (tid.startswith(("T_L", "T_R")) and len(tid) == 3) and bb[1] - 0.15 < y + ln["w"] / 2 and bb[3] + 0.15 > y - ln["w"] / 2 and bb[0] < 58 and bb[2] > 14:
                conf.append({"tipo": "linha x texto", "a": ln["id"], "b": tid})
        # linhas x pads
        for pid, x0, y0, x1, y1 in pads:
            if y1 + 0.15 > y - ln["w"] / 2 and y0 - 0.15 < y + ln["w"] / 2 and x1 > ln["pts"][0][0] and x0 < ln["pts"][1][0]:
                conf.append({"tipo": "linha x pad", "a": ln["id"], "b": pid})
    # contorno de cobre x pads (distância mínima) e cobre exposto x pads de outras redes
    def pts_of(o_):
        for p in o_["gold_polys"]:
            for q in p["outer"]:
                yield p["id"], q[0], q[1], 0.0
        for l in o_["gold_lines"]:
            for q in l["pts"]:
                yield l["id"], q[0], q[1], l["w"] / 2
        for ci in o_["gold_circles"]:
            for k in range(48):
                a = 2 * math.pi * k / 48
                yield ci["id"], ci["c"][0] + ci["r"] * math.cos(a), ci["c"][1] + ci["r"] * math.sin(a), ci["w"] / 2
        for q in o_["contour"]["pts"]:
            yield "contorno", q[0], q[1], o_["contour"]["w"] / 2
    mind, who = 9e9, None
    for pid_, x, y, hw in pts_of(o):
        for pad, x0, y0, x1, y1 in pads:
            if pad.startswith("MK"):
                continue
            dd = dist_pt_rect(x, y, (x0, y0, x1, y1)) - hw
            if dd < mind:
                mind, who = dd, (pid_, pad)
    # cobre à borda
    edge = min(c["off"] - c["w"] / 2, EDGE_MIN + 9)
    # cantos x peças: distância dos pads (todos, frente e trás) à linha do chanfro
    parts = d5.read_pcb()
    cb, cf = o["chamfers"]
    corner_min = 9e9
    corner_who = None
    for r, p in parts.items():
        for q in p["pads"]:
            for (x0, y0, x1, y1) in [(q["x"] - q["w"] / 2, q["y"] - q["h"] / 2, q["x"] + q["w"] / 2, q["y"] + q["h"] / 2)]:
                for cx_, cy_ in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
                    # distância ao chanfro de cada canto (reta x + y = c, etc.) para pontos dentro do triângulo
                    d_tl = (cx_ + cy_ - cb) / math.sqrt(2)
                    d_tr = ((W - cx_) + cy_ - cb) / math.sqrt(2)
                    d_bl = (cx_ + (D - cy_) - cf) / math.sqrt(2)
                    d_br = ((W - cx_) + (D - cy_) - cf) / math.sqrt(2)
                    dm = min(d_tl, d_tr, d_bl, d_br)
                    if dm < corner_min:
                        corner_min, corner_who = dm, (r, p["side"])
    # contorno x chanfro (já derivado) / contorno x pads do plugue ok
    return {"conflitos": conf, "cobre_exposto_ao_pad_mais_perto_mm": [round(mind, 2), who], "contorno_borda_ao_cobre_mm": round(c["off"] - c["w"] / 2, 2),
            "peca_mais_perto_do_chanfro_mm": [round(corner_min, 2), corner_who]}


# ------------------------------------------------------------------ desenho plano
def draw(o, fname, title_extra=""):
    fig, ax = plt.subplots(figsize=(14, 5.6))
    ax.set_xlim(-2, 74)
    ax.set_ylim(24, -14.5)
    ax.set_aspect("equal")
    ax.set_facecolor("#ededed")
    ax.add_patch(Rectangle((d4.CX - 4.125, -12.5), 8.25, 12.5, fc="#d6dae0", ec="#6b7078"))
    ax.add_patch(MPoly(o["outline"], fc="#16161a", ec="k", lw=.8))
    for x0, x1 in ((0, SLEEVE_L), (SLEEVE_R, W)):
        ax.add_patch(Rectangle((x0, 0), x1 - x0, D, fc="#ff9d2e", alpha=.10, ec="#ff9d2e", lw=.5, ls="--"))
    for (cx, cy, r) in o["sleeve_windows"]:
        ax.add_patch(plt.Circle((cx, cy), r, fc="#16161a", ec="#ff9d2e", lw=.6, ls="--", alpha=1.0))
    for pad, x0, y0, x1, y1 in top_pads():
        if pad.startswith("J1"):
            continue
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc="#8b8f98" if pad.startswith("SW") else "#b5b8be", ec="none", alpha=.9))
    for m in d4.led_meter():
        ax.add_patch(Rectangle((m["x"] - 1, m["y"] - .6), 2, 1.2, fc=m["hex"], ec="none"))
    for g in d4.led_gain():
        ax.add_patch(Rectangle((g["x"] - .4, g["y"] - .8), .8, 1.6, fc="#f1f1ea", ec="none"))
    from matplotlib.patches import PathPatch
    for p in o["gold_polys"]:
        verts, codes = [], []
        def sa(r):
            return sum(r[i][0] * r[(i + 1) % len(r)][1] - r[(i + 1) % len(r)][0] * r[i][1] for i in range(len(r)))
        rings = [p["outer"]] + [h if sa(h) * sa(p["outer"]) < 0 else h[::-1] for h in p["holes"]]
        for ring in rings:
            verts += [tuple(q) for q in ring] + [tuple(ring[0])]
            codes += [Path.MOVETO] + [Path.LINETO] * (len(ring) - 1) + [Path.CLOSEPOLY]
        ax.add_patch(PathPatch(Path(verts, codes), fc=GOLD, ec="none", fill=True))
    for mx in P.MIC_X:
        ax.add_patch(Rectangle((mx - 1.5, MIC_Y - 2), 3, 4, fc="#cfd2d8", ec="none"))
    for l in o["gold_lines"]:
        ax.plot([q[0] for q in l["pts"]], [q[1] for q in l["pts"]], color=GOLD, lw=l["w"] * 2.9, solid_capstyle="round")
    for ci in o["gold_circles"]:
        ax.add_patch(plt.Circle(ci["c"], ci["r"], fc="none", ec=GOLD, lw=ci["w"] * 2.9))
    c = o["contour"]
    ax.plot([q[0] for q in c["pts"]], [q[1] for q in c["pts"]], color=GOLD, lw=c["w"] * 2.9)
    for l in o["silk_lines"]:
        ax.plot([q[0] for q in l["pts"]], [q[1] for q in l["pts"]], color="w", lw=l["w"] * 2.9)
    for tid, s in o["silk_strokes"].items():
        for pl in s["polylines"]:
            ax.plot([q[0] for q in pl], [q[1] for q in pl], color="w", lw=.55, solid_capstyle="round")
    ax.set_title("%s%s" % (o["nome"], title_extra), fontsize=10)
    ax.axis("off")
    plt.tight_layout()
    plt.savefig(os.path.join(IMG, fname + ".png"), dpi=130)
    # SVG
    s = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="-3 -14 78 38" width="1560" font-family="Arial"><rect x="-3" y="-14" width="78" height="38" fill="#f4f4f4"/>',
         '<rect x="%s" y="-12.5" width="8.25" height="12.5" fill="#d6dae0" stroke="#6b7078" stroke-width=".15"/>' % (d4.CX - 4.125),
         '<polygon points="%s" fill="#16161a" stroke="#000" stroke-width=".15"/>' % " ".join("%s,%s" % tuple(p) for p in o["outline"])]
    for x0, x1 in ((0, SLEEVE_L), (SLEEVE_R, W)):
        s.append('<rect x="%s" y="0" width="%s" height="22" fill="#ff9d2e" fill-opacity=".10" stroke="#ff9d2e" stroke-width=".08" stroke-dasharray=".5 .3"/>' % (x0, x1 - x0))
    for (cx, cy, r) in o["sleeve_windows"]:
        s.append('<circle cx="%s" cy="%s" r="%s" fill="#16161a" stroke="#ff9d2e" stroke-width=".1" stroke-dasharray=".4 .3"/>' % (cx, cy, r))
    for pad, x0, y0, x1, y1 in top_pads():
        if pad.startswith("J1"):
            continue
        s.append('<rect x="%.3f" y="%.3f" width="%.3f" height="%.3f" fill="%s"/>' % (x0, y0, x1 - x0, y1 - y0, "#8b8f98" if pad.startswith("SW") else "#b5b8be"))
    for m in d4.led_meter():
        s.append('<rect x="%.2f" y="%.2f" width="2" height="1.2" fill="%s"/>' % (m["x"] - 1, m["y"] - .6, m["hex"]))
    for g in d4.led_gain():
        s.append('<rect x="%.2f" y="%.2f" width=".8" height="1.6" fill="#f1f1ea"/>' % (g["x"] - .4, g["y"] - .8))
    for p in o["gold_polys"]:
        dd = "M " + " L ".join("%s,%s" % tuple(q) for q in p["outer"]) + " Z " + " ".join("M " + " L ".join("%s,%s" % tuple(q) for q in h) + " Z" for h in p["holes"])
        s.append('<path d="%s" fill="%s" fill-rule="evenodd"/>' % (dd, GOLD))
    for l in o["gold_lines"]:
        s.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round"/>' % (" ".join("%s,%s" % tuple(q) for q in l["pts"]), GOLD, l["w"]))
    for ci in o["gold_circles"]:
        s.append('<circle cx="%s" cy="%s" r="%s" fill="none" stroke="%s" stroke-width="%s"/>' % (ci["c"][0], ci["c"][1], ci["r"], GOLD, ci["w"]))
    s.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="%s"/>' % (" ".join("%s,%s" % tuple(q) for q in c["pts"]), GOLD, c["w"]))
    for l in o["silk_lines"]:
        s.append('<polyline points="%s" fill="none" stroke="#fff" stroke-width="%s"/>' % (" ".join("%s,%s" % tuple(q) for q in l["pts"]), l["w"]))
    for tid, st in o["silk_strokes"].items():
        for pl in st["polylines"]:
            s.append('<polyline points="%s" fill="none" stroke="#fff" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round"/>' % (" ".join("%s,%s" % tuple(q) for q in pl), d4.STROKE_THIN))
    s.append('<text x="-2.7" y="23.4" font-size=".9" fill="#222">%s</text></svg>' % o["nome"])
    with open(os.path.join(IMG, fname + ".svg"), "w", encoding="utf-8") as f:
        f.write("".join(s))
    plt.close()


def to_json(o):
    return {"schema": "minimic_arte_d6/1", "id": o["id"], "nome": o["nome"], "units": "mm", "frame": "origem no canto superior esquerdo, y para baixo (KiCad); face de cima",
            "outline": o["outline"], "chamfers_back_front": o["chamfers"], "gold_contour": o["contour"]["pts"], "gold_contour_width": o["contour"]["w"],
            "layers": {"F.Cu.exposed": {"polygons": o["gold_polys"], "lines": o["gold_lines"], "circles": [{"id": c["id"], "cx": c["c"][0], "cy": c["c"][1], "radius_center": c["r"], "width": c["w"]} for c in o["gold_circles"]]},
                       "F.Silkscreen": {"stroke_width": d4.STROKE_THIN, "strokes": o["silk_strokes"], "lines": o["silk_lines"]}},
            "sleeve_windows": [{"cx": a, "cy": b, "radius": r} for a, b, r in o["sleeve_windows"]], "inked_bboxes": {k: [round(v, 3) for v in b] for k, b in o["boxes"].items()},
            "min_feature": o["min_feature"], "stack": o.get("stack"), "notes": o["notes"]}


def main():
    os.makedirs(IMG, exist_ok=True)
    opts = [option_A(),
            make_option("B", "B: refinada (marca em sans condensada, linhas separadoras, contorno 0,35, 4 chanfros de 3 mm)", 3.0, 3.0, 0.35, 0.65, "thin", False, False, False, False, False),
            make_option("C", "C: B + anéis largos com 8 pontos + emblema LB geométrico com 3 ondas, contorno 0,4, chanfros 3,5", 3.5, 3.5, 0.40, 0.70, "wide", True, False, False, False, False),
            make_option("D", "D: C + emblema ornamentado + 5 almofadas douradas + linhas em cobre + luva com janela, chanfros 4", 4.0, 4.0, 0.40, 0.70, "wide", True, True, True, True, True)]
    res = {}
    for o in opts:
        ck = check(o)
        res[o["id"]] = {"nome": o["nome"], "checagem": ck, "min_feature": o["min_feature"], "stack": o.get("stack"), "notes": o["notes"]}
        with open(os.path.join(HERE, "arte_d6_%s.json" % o["id"]), "w", encoding="utf-8") as f:
            json.dump(to_json(o), f, indent=1, ensure_ascii=False)
        draw(o, "acabamento_%s" % o["id"])
    with open(os.path.join(HERE, "d6_resultados.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1, ensure_ascii=False, default=str)
    # comparação
    from PIL import Image
    ims = [Image.open(os.path.join(IMG, "acabamento_%s.png" % o["id"])) for o in opts]
    w, h = ims[0].size
    sheet = Image.new("RGB", (w, h * 4), "white")
    for i, im in enumerate(ims):
        sheet.paste(im, (0, h * i))
    sheet.save(os.path.join(IMG, "acabamento_comparacao.png"))
    print(json.dumps(res, indent=1, ensure_ascii=False, default=str))


if __name__ == "__main__":
    main()
