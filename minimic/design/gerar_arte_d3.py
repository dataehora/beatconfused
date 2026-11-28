#!/usr/bin/env python3
"""Liebling (Batschauer), R3MIC, D3: arte final da face de cima como dados para a E4 (SVG + JSON por camada).

    C:/Users/julia/.venvs/cadquery/Scripts/python.exe minimic/design/gerar_arte_d3.py

Lê pcb_envelope.json (v2), aplica o ajuste de botões/serigrafia que a BOM E1c exige (TS-1187A tem 5,1 x 5,1 mm, não os 3,4 x 2,6 do protótipo),
grava o envelope como versão 2.1 (a v2 fica em pcb_envelope_v2.json) e escreve:
  arte_d3.json                       camadas: Edge.Cuts, F.Cu exposto (marca, contorno dourado, anéis), F.Mask (aberturas), F.Silkscreen (traços)
  img/arte_face_cima.svg             a face de cima com tudo
  img/arte_conferencia.json          conflitos e folgas (texto x texto, texto x pad, texto x luva, ...)
Fonte da marca: STIX General Italic (STIX Fonts, SIL Open Font License 1.1), a mesma que acompanha o matplotlib (nada baixado);
contornos pelo TextPath do matplotlib; licença em design/fontes/LICENSE_STIX_OFL.txt. Serigrafia: fonte de traços própria (script), sem licença de terceiros.
Quadro: origem no canto superior esquerdo da placa, y para baixo (sentido do KiCad)."""
import json
import math
import os
import shutil
import sys

import numpy as np
import matplotlib
from matplotlib.font_manager import FontProperties
from matplotlib.path import Path
from matplotlib.textpath import TextPath
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import proto_r3 as P  # noqa: E402
import gerar_envelope as g1  # noqa: E402

W, D, T = 72.0, 22.0, 1.0
STROKE = 0.16                           # traço da serigrafia (>= 0,15)
H_TXT = 1.0                             # altura de letra (>= 1,0)
SLEEVE_EDGE = 13.0 + 0.3                # luva: fenda 13,0 + tolerância 0,3

# ------------------------------------------------------------------ fonte de traços (x, y em [0,1], y para cima; largura em múltiplos da altura)
GLYPHS = {
    "L": (0.7, [[(0, 1), (0, 0), (1, 0)]]),
    "E": (0.7, [[(1, 1), (0, 1), (0, 0), (1, 0)], [(0, .5), (.8, .5)]]),
    "V": (0.8, [[(0, 1), (.5, 0), (1, 1)]]),
    "A": (0.8, [[(0, 0), (.5, 1), (1, 0)], [(.2, .38), (.8, .38)]]),
    "B": (0.7, [[(0, 0), (0, 1), (.7, 1), (.95, .85), (.95, .65), (.7, .52), (0, .52)], [(.7, .52), (1, .36), (1, .16), (.75, 0), (0, 0)]]),
    "F": (0.7, [[(0, 0), (0, 1), (1, 1)], [(0, .5), (.8, .5)]]),
    "S": (0.7, [[(1, .9), (.7, 1), (.3, 1), (0, .85), (0, .65), (.3, .52), (.7, .48), (1, .35), (1, .15), (.7, 0), (.3, 0), (0, .1)]]),
    "G": (0.75, [[(1, .85), (.7, 1), (.3, 1), (0, .8), (0, .2), (.3, 0), (.7, 0), (1, .2), (1, .45), (.55, .45)]]),
    "I": (0.3, [[(.5, 0), (.5, 1)], [(.05, 1), (.95, 1)], [(.05, 0), (.95, 0)]]),
    "N": (0.75, [[(0, 0), (0, 1), (1, 0), (1, 1)]]),
    "T": (0.8, [[(0, 1), (1, 1)], [(.5, 1), (.5, 0)]]),
    "C": (0.75, [[(1, .85), (.7, 1), (.3, 1), (0, .8), (0, .2), (.3, 0), (.7, 0), (1, .15)]]),
    "H": (0.75, [[(0, 0), (0, 1)], [(1, 0), (1, 1)], [(0, .5), (1, .5)]]),
    "U": (0.75, [[(0, 1), (0, .2), (.3, 0), (.7, 0), (1, .2), (1, 1)]]),
    "R": (0.7, [[(0, 0), (0, 1), (.7, 1), (.95, .85), (.95, .65), (.7, .5), (0, .5)], [(.55, .5), (1, 0)]]),
    "d": (0.7, [[(1, 0), (1, 1)], [(1, .2), (.7, 0), (.3, 0), (0, .2), (0, .4), (.3, .6), (.7, .6), (1, .4)]]),
    "0": (0.7, [[(.3, 0), (.7, 0), (1, .2), (1, .8), (.7, 1), (.3, 1), (0, .8), (0, .2), (.3, 0)]]),
    "1": (0.5, [[(.1, .8), (.55, 1), (.55, 0)]]),
    "2": (0.7, [[(0, .8), (.3, 1), (.7, 1), (1, .8), (1, .6), (0, 0), (1, 0)]]),
    "3": (0.7, [[(0, .9), (.3, 1), (.7, 1), (1, .85), (1, .65), (.7, .52), (.4, .52)], [(.7, .52), (1, .38), (1, .15), (.7, 0), (.3, 0), (0, .1)]]),
    "4": (0.75, [[(.75, 0), (.75, 1), (0, .3), (1, .3)]]),
    "5": (0.7, [[(1, 1), (.1, 1), (0, .55), (.6, .62), (1, .45), (1, .15), (.7, 0), (.3, 0), (0, .1)]]),
    "6": (0.7, [[(.9, .95), (.6, 1), (.3, .95), (0, .6), (0, .2), (.3, 0), (.7, 0), (1, .2), (1, .4), (.7, .6), (.3, .6), (0, .4)]]),
    "7": (0.7, [[(0, 1), (1, 1), (.35, 0)]]),
    "8": (0.7, [[(.5, .52), (.15, .64), (.1, .85), (.35, 1), (.65, 1), (.9, .85), (.85, .64), (.5, .52), (.1, .36), (0, .16), (.3, 0), (.7, 0), (1, .16), (.9, .36), (.5, .52)]]),
    "9": (0.7, [[(1 - x, 1 - y) for x, y in [(.9, .95), (.6, 1), (.3, .95), (0, .6), (0, .2), (.3, 0), (.7, 0), (1, .2), (1, .4), (.7, .6), (.3, .6), (0, .4)]]]),
    "+": (0.7, [[(.5, .15), (.5, .85)], [(0, .5), (1, .5)]]),
    "-": (0.6, [[(0, .5), (1, .5)]]),
    " ": (0.5, []),
}
GAP = 0.3


def text_strokes(txt, x, yc, h, anchor):
    """Retorna lista de polilinhas (pontos em mm, y para baixo) e a caixa de tinta (inclui meia largura do traço)."""
    adv = [(GLYPHS[c][0] + GAP) * h for c in txt]
    total = sum(adv) - GAP * h
    x0 = x - total / 2 if anchor == "center" else x
    polys = []
    cur = x0
    for c, a in zip(txt, adv):
        gw, lines = GLYPHS[c]
        for ln in lines:
            polys.append([(round(cur + px * gw * h, 3), round(yc + (0.5 - py) * h, 3)) for px, py in ln])
        cur += a
    pts = [p for pl in polys for p in pl]
    hw = STROKE / 2
    bb = (min(p[0] for p in pts) - hw, min(p[1] for p in pts) - hw, max(p[0] for p in pts) + hw, max(p[1] for p in pts) + hw)
    return polys, bb


# ------------------------------------------------------------------ marca em cobre (polígonos da fonte OFL)
FONT_DIR = os.path.join(os.path.dirname(matplotlib.__file__), "mpl-data", "fonts", "ttf")


def brand_polygons(x0, baseline, size):
    fp = FontProperties(fname=os.path.join(FONT_DIR, "STIXGeneralBolIta.ttf"))
    tp = TextPath((0, 0), "Liebling", size=size, prop=fp)
    polys = [np.asarray(p) for p in tp.to_polygons(closed_only=True)]
    ext = tp.get_extents()
    ox = x0 - ext.x0
    polys = [np.column_stack([p[:, 0] + ox, baseline - p[:, 1]]) for p in polys]
    # buracos: contagem de aninhamento
    paths = [Path(p) for p in polys]
    out = []
    for i, p in enumerate(polys):
        depth = sum(1 for j, q in enumerate(paths) if j != i and q.contains_point(p[0]))
        out.append((i, depth))
    solids = [i for i, d in out if d % 2 == 0]
    result = []
    for i in solids:
        holes = [polys[j] for j, d in out if d % 2 == 1 and paths[i].contains_point(polys[j][0])]
        result.append({"outer": [[round(float(a), 3), round(float(b), 3)] for a, b in polys[i]],
                       "holes": [[[round(float(a), 3), round(float(b), 3)] for a, b in h] for h in holes]})
    allpts = np.vstack(polys)
    bbox = (float(allpts[:, 0].min()), float(allpts[:, 1].min()), float(allpts[:, 0].max()), float(allpts[:, 1].max()))
    return result, bbox, polys


def min_feature(polys, bbox, res=0.01):
    """Largura mínima aproximada dos traços da marca (abertura morfológica): fração da área perdida com discos de 0,10 e 0,127 mm de largura."""
    x0, y0, x1, y1 = bbox
    xs = np.arange(x0 - 0.1, x1 + 0.1, res)
    ys = np.arange(y0 - 0.1, y1 + 0.1, res)
    gx, gy = np.meshgrid(xs, ys)
    pts = np.column_stack([gx.ravel(), gy.ravel()])
    mask = np.zeros(len(pts), bool)
    paths = [Path(p) for p in polys]
    # regra par-ímpar
    cnt = np.zeros(len(pts), int)
    for p in paths:
        cnt += p.contains_points(pts).astype(int)
    mask = (cnt % 2 == 1).reshape(gx.shape)
    out = {}
    for w in (0.10, 0.127, 0.15):
        r = int(round(w / 2 / res))
        yy, xx = np.ogrid[-r:r + 1, -r:r + 1]
        disk = (xx ** 2 + yy ** 2) <= r * r
        op = ndimage.binary_opening(mask, structure=disk)
        out["perda_aberta_%.3f" % w] = round(float(1 - op.sum() / mask.sum()), 4)
    return out


# ------------------------------------------------------------------ envelope 2.1 (botões reais da E1c)
BTN = {"x": (17.1, 54.9), "y": 14.3, "body": [5.1, 5.1], "env": [6.3, 6.3]}   # TS-1187A: 5,1 x 5,1; envelope SUPOSTO = corpo + 0,6 por lado


def pads(j):
    r = []
    for m in j["leds_meter"]:
        r.append((m["id"], m["x"] - 1.475, m["y"] - 0.7, m["x"] + 1.475, m["y"] + 0.7))
    for l in j["leds_gain"]:
        r.append((l["id"], l["x"] - .475, l["y"] - 1.2, l["x"] + .475, l["y"] + 1.2))
    for b in j["buttons"]:
        w, h = b["pads_est"]
        r.append((b["id"], b["x"] - w / 2, b["y"] - h / 2, b["x"] + w / 2, b["y"] + h / 2))
    for m in j["mics"]:
        r.append((m["id"], m["x"] - 2.0, m["y"] - 1.5, m["x"] + 2.0, m["y"] + 1.5))
    pz = j["plug"]["body_keepout"]
    r.append(("PLUG", pz["x0"], pz["y0"], pz["x1"], pz["y1"]))
    return r


def ov(a, b, m=0.0):
    return not (a[2] + m <= b[0] or b[2] + m <= a[0] or a[3] + m <= b[1] or b[3] + m <= a[1])


def main():
    envp = os.path.join(HERE, "pcb_envelope.json")
    v2p = os.path.join(HERE, "pcb_envelope_v2.json")
    j = json.load(open(envp, encoding="utf-8"))
    if j.get("schema") == "minimic_pcb_envelope/2" and not os.path.exists(v2p):
        shutil.copyfile(envp, v2p)
    # --- botões TS-1187A
    old_btn = [dict(b) for b in j["buttons"]]
    for b, x in zip(j["buttons"], BTN["x"]):
        b.update({"x": x, "y": BTN["y"], "body": BTN["body"], "pads_est": BTN["env"], "part": "TS-1187A-B-A-B (C318884) 5,1 x 5,1 x 1,5",
                  "note": "D3: o protótipo desenhava 3,4 x 2,6; a peça da E1c tem 5,1 x 5,1 (envelope com as 4 pernas SUPOSTO 6,3 x 6,3: a eletrônica confirma o footprint)"})
    j["schema"] = "minimic_pcb_envelope/2.1"
    j["revision"] = "R3MIC (versão A), D1b + D3"
    j.setdefault("changes_since_v2", [])
    j["changes_since_v2"] = ["botões TS-1187A 5,1 x 5,1 em (17,1; 14,3) e (54,9; 14,3) (eram 3,4 x 2,6 em x 16 e 56, y 15,5)", "marca e BATSCHAUER em x = 21,0; GAIN dB centrado em x = 46",
                             "glifos + e − em y = 19,4", "serigrafia e marca com geometria real (arte_d3.json)"]
    fm = j["foam_sleeves"]
    fm["clearance_to_button_pad"] = round(BTN["x"][0] - BTN["env"][0] / 2 - SLEEVE_EDGE, 2)
    fm["clearance_to_button_body"] = round(BTN["x"][0] - BTN["body"][0] / 2 - SLEEVE_EDGE, 2)
    # --- serigrafia v2.1
    texts = []
    texts.append(("T_LEVEL", "LEVEL dBFS", 14.3, 1.8, H_TXT, "left"))
    for m in j["leds_meter"]:
        texts.append(("T_" + m["id"], m["label"], m["x"], 4.7, H_TXT, "center"))
    for l in j["leds_gain"]:
        if l["label"]:
            texts.append(("T_" + l["id"], l["label"], l["x"], 18.2, H_TXT, "center"))
    texts.append(("T_GAIN", "GAIN dB", 46.0, 13.0, H_TXT, "center"))
    texts.append(("T_SW_DN", "-", BTN["x"][0], 19.4, 1.4, "center"))
    texts.append(("T_SW_UP", "+", BTN["x"][1], 19.4, 1.4, "center"))
    texts.append(("T_L", "L", P.MIC_X[0], 19.4, H_TXT, "center"))
    texts.append(("T_R", "R", P.MIC_X[1], 19.4, H_TXT, "center"))
    texts.append(("T_BATSCH", "BATSCHAUER", 21.0, 13.0, H_TXT, "left"))
    strokes, boxes = {}, {}
    for tid, t, x, y, h, a in texts:
        pl, bb = text_strokes(t, x, y, h, a)
        strokes[tid] = {"text": t, "x": x, "y_center": y, "height": h, "anchor": a, "polylines": pl}
        boxes[tid] = bb
    # --- marca
    bsize = 3.5
    brand, bbbox, bpolys = brand_polygons(21.0, 11.3, bsize)
    mf = min_feature(bpolys, bbbox)
    boxes["MARCA"] = bbbox
    j["gold"]["brand"] = {"text": "Liebling", "font": "STIX General Bold Italic (SIL OFL 1.1)", "size_mm": bsize, "x": 21.0, "y_baseline": 11.3,
                          "bbox": [round(v, 3) for v in bbbox], "polygons_in": "arte_d3.json -> layers.F.Cu.exposed.brand"}
    j["silkscreen"]["texts"] = [{"id": i, "text": t, "x": x, "y_center": y, "height": h, "anchor": a} for i, t, x, y, h, a in texts]
    j["silkscreen"]["stroke"] = STROKE
    j["silkscreen"]["geometry_in"] = "arte_d3.json -> layers.F.Silkscreen"
    # --- conferências
    prect = pads(j)
    conf = []
    for tid, bb in boxes.items():
        for pid, *pr in prect:
            if tid == "MARCA" and pid.startswith("MK"):
                continue
            if ov(bb, tuple(pr), 0.15):
                conf.append({"tipo": "texto x pad", "a": tid, "b": pid})
        if bb[1] < 0.8 + 0.11 + 0.15:
            conf.append({"tipo": "texto x contorno dourado", "a": tid})
        if bb[0] < 0.3 or bb[2] > W - 0.3 or bb[3] > D - 0.3:
            conf.append({"tipo": "texto x borda", "a": tid})
        for m in j["mics"]:
            nx, ny = min(max(m["x"], bb[0]), bb[2]), min(max(m["y"], bb[1]), bb[3])
            if math.hypot(nx - m["x"], ny - m["y"]) < g1.RING_R + g1.RING_W / 2 + 0.15:
                conf.append({"tipo": "texto x anel dourado", "a": tid, "b": m["id"]})
    ids = list(boxes)
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            if ov(boxes[a], boxes[b], 0.15):
                conf.append({"tipo": "texto x texto", "a": a, "b": b})
    # luva
    sl = []
    xr = W - SLEEVE_EDGE
    for pid, x0, y0, x1, y1 in prect:
        if pid in ("PLUG",) or pid.startswith("MK"):
            continue
        d = (x0 - SLEEVE_EDGE) if x1 < W / 2 else (xr - x1)
        sl.append((pid, round(d, 2)))
    for tid, bb in boxes.items():
        d = (bb[0] - SLEEVE_EDGE) if bb[2] < W / 2 else ((xr - bb[2]) if bb[0] > W / 2 else None)
        if d is not None:
            sl.append((tid, round(d, 2)))
    sl.sort(key=lambda t: t[1])
    # --- arte_d3.json
    cont = j["gold"]["contour"]["polyline"]
    rings = j["gold"]["mic_rings"]
    art = {
        "schema": "minimic_arte_d3/1", "revision": "R3MIC D3", "units": "mm",
        "frame": "origem no canto superior esquerdo da placa, y para baixo (KiCad); face de cima",
        "edge_cuts": {"polygon": j["board"]["outline"], "chamfer_front": 3.0, "chamfer_back": 1.5},
        "layers": {
            "F.Cu.exposed": {
                "note": "cobre sobre a máscara, aberto na máscara (ENIG); a abertura de máscara é igual ao cobre (F.Mask)",
                "brand": {"polygons": brand, "font": "STIX General Bold Italic, SIL OFL 1.1 (matplotlib/mpl-data/fonts/ttf/STIXGeneralBolIta.ttf)", "size_mm": bsize,
                          "bbox": [round(v, 3) for v in bbbox], "min_feature": mf,
                          "aviso": "polígonos com furos (b, e); a eletrônica pode importar o SVG ou os pontos; netlist: sem rede (cobre isolado) ou GND"},
                "contour": {"polyline": cont, "width": j["gold"]["contour"]["width"], "open_ended": True, "net": "GND ou sem rede"},
                "mic_rings": [{"cx": r["cx"], "cy": r["cy"], "radius_center": r["r_center"], "width": r["width"]} for r in rings],
            },
            "F.Mask": {"openings": "mesmas formas do F.Cu.exposed (marca, contorno dourado, anéis) mais as aberturas dos pads; nenhuma abertura sobre a serigrafia"},
            "F.Silkscreen": {"stroke_width": STROKE, "min_height": H_TXT, "color": "white", "strokes": strokes,
                             "kicad_text": [{"id": tid, "text": s["text"], "x": s["x"], "y": s["y_center"], "size": [round(0.8 * s["height"] / 1.0, 2), s["height"]],
                                             "thickness": STROKE, "justify": "left" if s["anchor"] == "left" else "center"} for tid, s in strokes.items()]},
        },
        "inked_bboxes": {k: [round(v, 3) for v in bb] for k, bb in boxes.items()},
    }
    with open(os.path.join(HERE, "arte_d3.json"), "w", encoding="utf-8") as f:
        json.dump(art, f, indent=1, ensure_ascii=False)
    with open(envp, "w", encoding="utf-8") as f:
        json.dump(j, f, indent=1, ensure_ascii=False)
    conf_out = {"conflitos": conf, "luva_mais_proximos": sl[:8], "marca_bbox": [round(v, 2) for v in bbbox], "marca_traco_minimo": mf,
                "botao_antigo": {"x": 16, "env": [4.2, 3.4]}, "botao_E1c_em_x16_borda_esquerda": round(16 - 3.15, 2),
                "folga_luva_se_botao_ficasse_em_x16": round(16 - 3.15 - SLEEVE_EDGE, 2),
                "comprimento_maximo_da_fenda_para_0.6_com_botao_em_x16": round(16 - 3.15 - 0.6 - 0.3, 2),
                "x_minimo_do_botao_para_luva_13_0": round(SLEEVE_EDGE + 0.6 + 3.15, 2)}
    with open(os.path.join(HERE, "img", "arte_conferencia.json"), "w", encoding="utf-8") as f:
        json.dump(conf_out, f, indent=1, ensure_ascii=False)
    # --- SVG
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="-3 -3 78 28" width="1560" font-family="Arial,Helvetica,sans-serif">',
         '<rect x="-3" y="-3" width="78" height="28" fill="#f4f4f4"/>']
    o.append(g1.poly_svg(j["board"]["outline"], fill="#17171c", stroke="#000", stroke_width=".15"))
    for x0, x1 in ((0, SLEEVE_EDGE), (xr, W)):
        o.append('<rect x="%s" y="0" width="%s" height="22" fill="#ff9d2e" fill-opacity=".10" stroke="#ff9d2e" stroke-width=".08" stroke-dasharray=".5 .3"/>' % (x0, x1 - x0))
    # pads estimados
    for pid, x0, y0, x1, y1 in prect:
        o.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="#888" fill-opacity=".35" stroke="#aaa" stroke-width=".05"/>' % (x0, y0, x1 - x0, y1 - y0))
    for m in j["leds_meter"]:
        o.append('<rect x="%.2f" y="%.2f" width="2" height="1.2" fill="%s" fill-opacity=".9"/>' % (m["x"] - 1, m["y"] - .6, m["hex"]))
    for l in j["leds_gain"]:
        o.append('<rect x="%.2f" y="%.2f" width=".8" height="1.6" fill="#f1f1ea" fill-opacity=".8"/>' % (l["x"] - .4, l["y"] - .8))
    for b in j["buttons"]:
        o.append('<rect x="%s" y="%s" width="5.1" height="5.1" rx=".4" fill="#8d929c"/>' % (b["x"] - 2.55, b["y"] - 2.55))
    # ouro
    o.append('<polyline points="%s" fill="none" stroke="#c9a24a" stroke-width="%s"/>' % (" ".join("%s,%s" % tuple(p) for p in cont), j["gold"]["contour"]["width"]))
    for r in rings:
        o.append('<circle cx="%s" cy="%s" r="%s" fill="none" stroke="#c9a24a" stroke-width="%s"/>' % (r["cx"], r["cy"], r["r_center"], r["width"]))
    for m in j["mics"]:
        o.append('<rect x="%s" y="%s" width="4" height="3" fill="#cfd2d8"/><circle cx="%s" cy="%s" r=".4" fill="#000"/>' % (m["x"] - 2, m["y"] - 1.5, m["x"], m["y"]))
    for pg in brand:
        d = "M " + " L ".join("%s,%s" % tuple(p) for p in pg["outer"]) + " Z " + " ".join("M " + " L ".join("%s,%s" % tuple(p) for p in h) + " Z" for h in pg["holes"])
        o.append('<path d="%s" fill="#c9a24a" fill-rule="evenodd"/>' % d)
    for tid, s in strokes.items():
        for pl in s["polylines"]:
            o.append('<polyline points="%s" fill="none" stroke="#ffffff" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round"/>' % (" ".join("%s,%s" % tuple(p) for p in pl), STROKE))
    bad = {c["a"] for c in conf} | {c.get("b") for c in conf}
    for tid, bb in boxes.items():
        o.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="none" stroke="%s" stroke-width=".05" stroke-dasharray=".2 .15"/>' % (bb[0], bb[1], bb[2] - bb[0], bb[3] - bb[1], "#ff4d4d" if tid in bad else "#59a8ff"))
    o.append('<text x="-2.7" y="23.7" font-size=".8" fill="#222">branco = serigrafia (traço 0,16; altura ≥ 1,0); dourado = F.Cu exposto (marca STIX Bold Italic OFL, contorno, anéis); cinza = pads estimados; laranja = luvas; caixas azuis = tinta de cada texto; vermelho = conflito</text>')
    o.append("</svg>")
    with open(os.path.join(HERE, "img", "arte_face_cima.svg"), "w", encoding="utf-8") as f:
        f.write("".join(o))
    print(json.dumps(conf_out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
