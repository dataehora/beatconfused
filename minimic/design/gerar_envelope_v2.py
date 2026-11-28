#!/usr/bin/env python3
"""Liebling (Batschauer), D1b (SPEC §10 itens 13 a 16): pcb_envelope.json versão 2 + SVGs de conferência.

    C:/Users/julia/.venvs/cadquery/Scripts/python.exe minimic/design/gerar_envelope_v2.py

Placa 72 x 22 x 1,0 mm, plugue GCT USB4155-03-C (sem entalhe, 2 furos oblongos), SAT em 0805, luva de espuma em cada ponta.
Os números do plugue são PARÂMETROS (bloco PLUG): a eletrônica confirma com o desenho e o footprint. O que foi suposto está em `assumptions`.
Reusa as posições de proto_r3.py e os auxiliares de gerar_envelope.py (D1). Escreve pcb_envelope.json (v2; a v1 fica em pcb_envelope_v1.json),
img/envelope_v2.svg, img/serigrafia_conferencia_v2.svg e .json."""
import json
import math
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import proto_r3 as P            # noqa: E402
import gerar_envelope as g1     # noqa: E402

W, D, T = 72.0, 22.0, 1.0
CX = W / 2
CH_FRONT, CH_BACK = 3.0, 1.5

# ------------------------------------------------------------------ plugue GCT USB4155-03-C (PARÂMETROS)
PLUG = {
    "mpn": "GCT USB4155-03-C", "lcsc": "C5183853",
    "exposed_length_from_board_edge": 12.5,           # E1b: carcaça 12,50 ± 0,2 além da borda (conta do desenho); a eletrônica confirma
    "shell": [8.25, 2.40],
    "z_center": T / 2,                                 # SUPOSTO: casca centrada na espessura
    "oblong_dx": 7.4,                                  # SUPOSTO: distância centro a centro dos dois furos
    "oblong_y": 2.1,                                   # SUPOSTO: 1,7 a 2,5 da borda
    "oblong_wh": [1.0, 1.8],                           # E1b
    "pad_zone": [31.3, 40.7, 0.0, 3.0],                # E1b (x0, x1, y0, y1)
    "body_keepout": [30.5, 41.5, 0.0, 3.5],            # SUPOSTO: corpo de 2,5 mm + aba de 1,0 sobre a placa = 3,5
    "terminals": {"count": 24, "pitch": 0.5, "span_A12_A1": 5.5, "face": "uma só (a eletrônica define no footprint)"},
    "mass_g": 1.4,
}
SLEEVE_LEN, SLEEVE_TOL = 13.0, 0.3
GAP_PHONE = 6.0


def outline():
    pts = [(CH_BACK, 0.0), (W - CH_BACK, 0.0), (W, CH_BACK), (W, D - CH_FRONT), (W - CH_FRONT, D), (CH_FRONT, D), (0.0, D - CH_FRONT), (0.0, CH_BACK)]
    return [[round(x, 3), round(y, 3)] for x, y in pts]


def meter():
    out = []
    for m in g1.meter():
        m = dict(m)
        if m["id"] == "M12":
            m["pkg"] = "0805"
            m["meaning"] = "saturou (pisca com os dois vermelhos, ~8 Hz, ~2 s)"
        out.append(m)
    return out


# pads estimados: 0805 2,95 x 1,40 (todos os 12 iguais), 0603 girado 0,95 x 2,40, botão 4,2 x 3,4, microfone 4 x 3
def pads_rects():
    r = []
    for m in meter():
        r.append((m["id"], m["x"] - 1.475, m["y"] - 0.7, m["x"] + 1.475, m["y"] + 0.7))
    for l in g1.gain():
        r.append((l["id"], l["x"] - .475, l["y"] - 1.2, l["x"] + .475, l["y"] + 1.2))
    for b in g1.buttons():
        r.append((b["id"], b["x"] - 2.1, b["y"] - 1.7, b["x"] + 2.1, b["y"] + 1.7))
    for m in g1.mics():
        r.append((m["id"], m["x"] - 2.0, m["y"] - 1.5, m["x"] + 2.0, m["y"] + 1.5))
    pz = PLUG["pad_zone"]
    r.append(("PLUG_PADS", pz[0], pz[2], pz[1], pz[3]))
    return r


# ------------------------------------------------------------------ serigrafia v2 (altura 1,0; traço 0,15; largura 0,8)
def silk():
    t = []
    t.append(("T_LEVEL", "LEVEL dBFS", 14.3, 1.8, 1.0, "left"))
    for m in meter():
        t.append(("T_" + m["id"], m["label"], m["x"], 4.7, 1.0, "center"))      # y 4,7: abaixo da zona de pads do plugue (até 3,0) e acima dos LEDs (pad a 5,6)
    for l in g1.gain():
        if l["label"]:
            t.append(("T_" + l["id"], l["label"], l["x"], 18.2, 1.0, "center"))
    t.append(("T_GAIN", "GAIN dB", 36.0, 13.0, 1.0, "center"))
    for b in g1.buttons():
        t.append(("T_" + b["id"], b["glyph"], b["x"], 18.6, 1.4, "center"))
    t.append(("T_L", "L", P.MIC_X[0], 19.4, 1.0, "center"))
    t.append(("T_R", "R", P.MIC_X[1], 19.4, 1.0, "center"))
    t.append(("T_BATSCH", "BATSCHAUER", 14.7, 13.0, 0.9, "left"))
    return t


BRAND = g1.BRAND


def silk_check(items):
    pads = pads_rects()
    res = []
    pz = PLUG["body_keepout"]
    for i, (idt, bb) in enumerate(items):
        for pid, *pr in pads:
            if g1.overlap(bb, tuple(pr), 0.15) and not (idt == "MARCA" and pid.startswith("MK")):
                res.append({"tipo": "texto x pad", "a": idt, "b": pid})
        if g1.overlap(bb, (pz[0], pz[2], pz[1], pz[3]), 0.15):
            res.append({"tipo": "texto x corpo do plugue", "a": idt, "b": "keepout do plugue"})
        if bb[1] < 0.8 + 0.11 + 0.15:
            res.append({"tipo": "texto x contorno dourado", "a": idt, "b": "linha y=0,8"})
        if bb[0] < 0.3 or bb[2] > W - 0.3 or bb[3] > D - 0.3:
            res.append({"tipo": "texto x borda", "a": idt, "b": "borda"})
        for idu, bu in items[i + 1:]:
            if g1.overlap(bb, bu, 0.1):
                res.append({"tipo": "texto x texto", "a": idt, "b": idu})
        for m in g1.mics():
            nx, ny = min(max(m["x"], bb[0]), bb[2]), min(max(m["y"], bb[1]), bb[3])
            if math.hypot(nx - m["x"], ny - m["y"]) < g1.RING_R + g1.RING_W / 2 + 0.15:
                res.append({"tipo": "texto x anel dourado", "a": idt, "b": m["id"]})
    return res


def sleeve_clearances(items):
    """Folga das luvas (borda da luva em x = 13,0 + 0,3 e 72 - 13,3) a pads, textos e LEDs."""
    xl, xr = SLEEVE_LEN + SLEEVE_TOL, W - SLEEVE_LEN - SLEEVE_TOL
    out = []
    for pid, x0, y0, x1, y1 in pads_rects():
        if pid.startswith("MK") or pid == "PLUG_PADS":
            continue
        d = min(x0 - xl, xr - x1) if (x0 > W / 2 or x1 < W / 2) else None
        if x1 < W / 2:
            d = x0 - xl
        elif x0 > W / 2:
            d = xr - x1
        else:
            d = None
        if d is not None:
            out.append((pid, round(d, 2)))
    near = sorted(out, key=lambda t: t[1])[:6]
    txt = []
    for idt, bb in items:
        if bb[2] <= W / 2:
            txt.append((idt, round(bb[0] - xl, 2)))
        elif bb[0] >= W / 2:
            txt.append((idt, round(xr - bb[2], 2)))
    return near, sorted(txt, key=lambda t: t[1])[:6]


def build():
    pz = PLUG["pad_zone"]
    n = PLUG["oblong_dx"] / 2
    xl, xr = SLEEVE_LEN + SLEEVE_TOL, W - SLEEVE_LEN - SLEEVE_TOL
    j = {
        "schema": "minimic_pcb_envelope/2", "revision": "R3MIC (versão A), D1b: SPEC §10 itens 13 a 16", "date": "2026-11-28",
        "owner": "mic-design (a eletrônica só lê; mudanças são pedidas no relatório)", "units": "mm",
        "frame": {"origin": "canto superior esquerdo da placa, vista de cima (face de componentes = F.Cu)", "x": "para a direita, 0..72",
                  "y": "para BAIXO, 0..22 (sentido do KiCad, sem espelhar); y = 0 é o lado do plugue", "z": "0 = face de baixo, 1.0 = face de cima",
                  "note": "peças na face de baixo: espelhar só em x"},
        "changes_since_v1": ["espessura 1,2 -> 1,0", "sem entalhe (outline_no_notch vira outline)", "plugue GCT: saliência 12,5, 2 furos oblongos", "SAT 1206 -> 0805",
                             "luvas de espuma nas pontas (keepouts)", "microfone: porta por baixo, furo Ø0,8, espuma na face de baixo", "números do medidor em y = 4,7",
                             "colar de silicone no plugue", "zona de cobre sólido (flexão)"],
        "board": {"size": [W, D], "thickness": T, "layers": 2, "mask": "preta fosca", "finish": "ENIG", "outline": outline(), "notch": None,
                  "chamfer_front_mm": CH_FRONT, "chamfer_back_mm": CH_BACK, "copper_to_edge_min": 0.3,
                  "area_mm2": round(g1.area(outline()), 2)},
        "plug": {
            "id": "J1", "mpn": PLUG["mpn"], "lcsc": PLUG["lcsc"], "x": CX, "z_center": PLUG["z_center"], "shell_wxh": PLUG["shell"],
            "exposed_length_from_board_edge": PLUG["exposed_length_from_board_edge"],
            "box": {"x0": round(CX - PLUG["shell"][0] / 2, 3), "x1": round(CX + PLUG["shell"][0] / 2, 3), "y0": -PLUG["exposed_length_from_board_edge"], "y1": 0.0},
            "oblong_holes": [{"id": "OB1", "x": round(CX - n, 3), "y": PLUG["oblong_y"], "w": PLUG["oblong_wh"][0], "h": PLUG["oblong_wh"][1], "plated": True},
                             {"id": "OB2", "x": round(CX + n, 3), "y": PLUG["oblong_y"], "w": PLUG["oblong_wh"][0], "h": PLUG["oblong_wh"][1], "plated": True}],
            "leg_pad_zone": {"x0": pz[0], "x1": pz[1], "y0": pz[2], "y1": pz[3]},
            "body_keepout": {"x0": PLUG["body_keepout"][0], "x1": PLUG["body_keepout"][1], "y0": PLUG["body_keepout"][2], "y1": PLUG["body_keepout"][3],
                             "kind": "no_parts_no_silk"},
            "terminals": PLUG["terminals"], "mass_g": PLUG["mass_g"],
            "pad_advice": "pads das abas o maiores possível (anel de cobre ≥ 1,5 mm em volta de cada oblongo, até y = 3,5), cantos arredondados r ≥ 0,3, sem trilha fina cruzando a borda da zona de pads",
            "assumptions": ["saliência 12,5 (conta do desenho rev. A1 pelo E1b)", "furos oblongos a 7,4 mm centro a centro e y = 2,1", "casca centrada na espessura (z = 0,5)",
                            "corpo+aba de 4,0 mm sobre a placa (keepout)", "massa 1,4 g", "capacidade da aba soldada 25 N (ficha sem número)", "os 24 terminais SMD não contam na resistência"],
        },
        "phone_interface": {"board_to_phone_body_nominal": GAP_PHONE, "receptacle_depth_assumed": 6.5, "plug_insertion_nominal": 6.5,
                            "silicone_collar": {"inner": [8.25, 2.40], "outer": [11.25, 5.40], "thickness": 0.5, "interference": 0.1, "distance_from_plug_tip": 6.3,
                                                "material": "silicone 40 Shore A, peça solta, desliza na casca; sem cola", "note": "não é peça da PCB: está aqui só para a folga"}},
        "mics": [dict(m, acoustic_hole_d=0.8, mount_face="top", port="bottom (furo atravessa a placa)", foam_face="bottom") for m in g1.mics()],
        "mic_pair": {"spacing": P.MIC_X[1] - P.MIC_X[0], "margin_from_ends": P.MIC_X[0],
                     "port_note": "IM72D128VV01: porta por baixo, furo Ø0,8 (ficha lida pelo E1b); posição do furo no encapsulamento SUPOSTA no centro"},
        "leds_meter": meter(), "leds_gain": g1.gain(), "buttons": g1.buttons(),
        "foam_sleeves": {
            "type": "luva de espuma de PU de célula aberta com fenda, encaixada por atrito (sem cola), uma em cada ponta",
            "count": 2, "slot_depth_from_end": SLEEVE_LEN, "slot_depth_tolerance": SLEEVE_TOL, "end_wall": 2.0, "slot_gap": 0.8, "outer_wxh": [SLEEVE_LEN + 2.0, 24.0], "height": 6.5,
            "top_wall": 2.5, "top_pocket_for_mic": [4.6, 3.6, 1.3], "bottom_wall_over_hole": 3.0,
            "board_zone_left": {"x0": 0.0, "x1": xl}, "board_zone_right": {"x0": xr, "x1": W},
            "clearance_to_button_pad": round(g1.BTN_PADS[0] and (13.9 - xl), 2), "clearance_to_button_body": round(14.3 - xl, 2),
            "clearance_to_first_led_pad": round(14.525 - xl, 2),
            "note": "dentro de x < 13,3 e x > 58,7 não há LED, botão nem peça alta; a silkscreen L/R fica coberta pela luva (pergunta à gestão)",
        },
        "keepouts": [
            {"id": "KO_SLEEVE_L", "kind": "no_parts_except_mic_no_tall", "shape": "rect", "x0": 0.0, "x1": xl, "y0": 0.0, "y1": D},
            {"id": "KO_SLEEVE_R", "kind": "no_parts_except_mic_no_tall", "shape": "rect", "x0": xr, "x1": W, "y0": 0.0, "y1": D},
            {"id": "KO_HOLE_L", "kind": "no_copper_no_mask_bridge", "shape": "circle", "cx": P.MIC_X[0], "cy": P.MIC_Y, "r": 0.4 + 0.3},
            {"id": "KO_HOLE_R", "kind": "no_copper_no_mask_bridge", "shape": "circle", "cx": P.MIC_X[1], "cy": P.MIC_Y, "r": 0.4 + 0.3},
            {"id": "KO_PLUG", "kind": "no_parts_no_silk", "shape": "rect", "x0": PLUG["body_keepout"][0], "x1": PLUG["body_keepout"][1], "y0": 0.0, "y1": PLUG["body_keepout"][3]},
            {"id": "FLEX_COPPER", "kind": "solid_copper_both_layers_no_ceramic_no_crystal", "shape": "rect", "x0": 22.0, "x1": 50.0, "y0": 0.0, "y1": 12.0,
             "note": "zona de flexão: pour sólido de GND nas duas faces (nos intervalos sem pads), sem capacitor cerâmico nem cristal; LEDs e resistores podem ficar; sem trilha fina paralela à borda y = 3"},
            {"id": "KO_EDGE", "kind": "copper_to_edge", "value": 0.3},
        ],
        "heavy_parts_advice": "RP2350A, flash, ULN2003A, regulador, os dois botões e os maiores capacitores o mais perto possível da borda do plugue (y < 12) e no meio (x 20 a 52): o centro de massa fica perto do eixo do plugue",
        "gold": {"mic_rings": [{"cx": m["x"], "cy": m["y"], "r_center": g1.RING_R, "width": g1.RING_W} for m in g1.mics()],
                 "contour": {"width": 0.22, "polyline": g1.gold_contour(), "note": "a linha termina a ±5,4 do centro; com o plugue sem entalhe, a eletrônica pode abri-la em x 30,5 a 41,5 (keepout do plugue)"},
                 "brand": {"text": "Liebling", "x": BRAND["x"], "y_baseline": BRAND["y_baseline"], "size": BRAND["size"], "bbox": BRAND["bbox_est"]}},
        "silkscreen": {"min_height": 1.0, "width": 0.8, "stroke": 0.15, "color": "white",
                       "texts": [{"id": i, "text": t, "x": x, "y_center": y, "height": h, "anchor": a} for i, t, x, y, h, a in silk()],
                       "rules": "sem texto sobre pad, sem texto sobre texto, sem frase de saturação; só SAT sob M12"},
        "heights": {"board_top_z": T, "led": 0.6, "button": 1.6, "mic": 1.0, "sleeve_total": 6.5, "plug_shell_z": [round(PLUG["z_center"] - 1.2, 2), round(PLUG["z_center"] + 1.2, 2)]},
        "status": "plugue, furos oblongos, corpo e massa SUPOSTOS pelo E1b/design; a eletrônica confirma e troca os pads estimados pelos footprints",
    }
    return j


def svg_env(j):
    o = [g1.svg_header("-14 -16 100 58", 1500)]
    o.append('<rect x="-14" y="-16" width="100" height="58" fill="#fafafa"/>')
    b = j["plug"]["box"]
    o.append('<rect x="%s" y="%s" width="%s" height="%s" rx="1.2" fill="#d6dae0" stroke="#6b7078" stroke-width=".18"/>' % (b["x0"], b["y0"], b["x1"] - b["x0"], -b["y0"]))
    o.append('<text x="36" y="-6" font-size="1.2" fill="#333" text-anchor="middle">plugue GCT, 12,5 além da borda (parâmetro)</text>')
    o.append(g1.poly_svg(j["board"]["outline"], fill="#2a2a30", stroke="#000", stroke_width=".2"))
    for k in j["keepouts"]:
        if k.get("shape") == "rect":
            col = {"KO_SLEEVE_L": "#ff9d2e", "KO_SLEEVE_R": "#ff9d2e", "FLEX_COPPER": "#2a9d8f"}.get(k["id"], "#e63946")
            o.append('<rect x="%s" y="%s" width="%s" height="%s" fill="%s" fill-opacity=".16" stroke="%s" stroke-width=".15" stroke-dasharray=".6 .4"/>' % (
                k["x0"], k["y0"], k["x1"] - k["x0"], k["y1"] - k["y0"], col, col))
        elif k.get("shape") == "circle":
            o.append('<circle cx="%s" cy="%s" r="%s" fill="#e63946" fill-opacity=".25"/>' % (k["cx"], k["cy"], k["r"]))
    pz = j["plug"]["leg_pad_zone"]
    o.append('<rect x="%s" y="%s" width="%s" height="%s" fill="#c9a24a" fill-opacity=".35" stroke="#c9a24a" stroke-width=".12"/>' % (pz["x0"], pz["y0"], pz["x1"] - pz["x0"], pz["y1"] - pz["y0"]))
    for h in j["plug"]["oblong_holes"]:
        o.append('<rect x="%s" y="%s" width="%s" height="%s" rx=".5" fill="#fafafa" stroke="#c9a24a" stroke-width=".15"/>' % (h["x"] - h["w"] / 2, h["y"] - h["h"] / 2, h["w"], h["h"]))
    o.append('<polyline points="%s" fill="none" stroke="#c9a24a" stroke-width=".22"/>' % " ".join("%s,%s" % tuple(p) for p in j["gold"]["contour"]["polyline"]))
    for m in j["mics"]:
        o.append('<circle cx="%s" cy="%s" r="%s" fill="none" stroke="#c9a24a" stroke-width="%s"/>' % (m["x"], m["y"], m["gold_ring"]["r_center"], m["gold_ring"]["width"]))
        o.append('<rect x="%s" y="%s" width="4" height="3" fill="#cfd2d8" stroke="#6b7078" stroke-width=".12"/>' % (m["x"] - 2, m["y"] - 1.5))
        o.append('<circle cx="%s" cy="%s" r="0.4" fill="#000"/>' % (m["x"], m["y"]))
    for l in j["leds_meter"]:
        o.append('<rect x="%.2f" y="%.2f" width="2" height="1.2" fill="%s"/>' % (l["x"] - 1, l["y"] - .6, l["hex"]))
    for l in j["leds_gain"]:
        o.append('<rect x="%.2f" y="%.2f" width=".8" height="1.6" fill="#f1f1ea"/>' % (l["x"] - .4, l["y"] - .8))
    for bt in j["buttons"]:
        o.append('<rect x="%s" y="%s" width="3.4" height="2.6" rx=".3" fill="#8d929c"/>' % (bt["x"] - 1.7, bt["y"] - 1.3))
    for t in j["silkscreen"]["texts"]:
        bb = g1.text_bbox(t["text"], t["x"], t["y_center"], t["height"], t["anchor"])
        o.append('<text x="%.2f" y="%.2f" font-size="%.2f" fill="#fff" text-anchor="middle">%s</text>' % ((bb[0] + bb[2]) / 2, t["y_center"] + t["height"] * .35, t["height"] * 1.05, t["text"]))
    bb = BRAND["bbox_est"]
    o.append('<text x="%s" y="%s" font-size="3" fill="#c9a24a" font-style="italic" font-family="Georgia,serif">Liebling</text>' % (BRAND["x"], BRAND["y_baseline"]))
    # cotas
    o.append('<text x="36" y="26.6" font-size="1.1" text-anchor="middle">72 x 22 x 1,0; x para a direita, y para baixo, origem no canto superior esquerdo</text>')
    o.append('<text x="6.6" y="-1.0" font-size="1.0" fill="#b66a00" text-anchor="middle">luva 13,3</text><text x="65.4" y="-1.0" font-size="1.0" fill="#b66a00" text-anchor="middle">luva 13,3</text>')
    o.append('<text x="-13" y="39.5" font-size="1.0" fill="#555">laranja = luva de espuma (sem peça alta, LED nem botão); vermelho = keepout do plugue; verde = cobre sólido nas 2 faces; dourado = zona de pads/oblongos do GCT</text>')
    o.append('</svg>')
    return "".join(o)


def svg_silk(res, items, j):
    o = [g1.svg_header("-3 -3 78 28", 1560)]
    o.append('<rect x="-3" y="-3" width="78" height="28" fill="#fafafa"/>')
    o.append(g1.poly_svg(j["board"]["outline"], fill="#1d1d22", stroke="#000", stroke_width=".15"))
    xl, xr = SLEEVE_LEN + SLEEVE_TOL, W - SLEEVE_LEN - SLEEVE_TOL
    for x0, x1 in ((0, xl), (xr, W)):
        o.append('<rect x="%s" y="0" width="%s" height="22" fill="#ff9d2e" fill-opacity=".18" stroke="#ff9d2e" stroke-width=".1" stroke-dasharray=".5 .3"/>' % (x0, x1 - x0))
    for pid, x0, y0, x1, y1 in pads_rects():
        o.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="#c9a24a" fill-opacity=".5" stroke="#c9a24a" stroke-width=".07"/>' % (x0, y0, x1 - x0, y1 - y0))
    bad = {c["a"] for c in res} | {c["b"] for c in res}
    for idt, bb in items:
        col = "#ff4d4d" if idt in bad else "#ffffff"
        o.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="none" stroke="%s" stroke-width=".08"/>' % (bb[0], bb[1], bb[2] - bb[0], bb[3] - bb[1], col))
    o.append('<text x="-2.7" y="23.7" font-size=".8" fill="#222">caixas brancas = texto (1,0 mm); vermelho = conflito; dourado = pads estimados e zona do plugue; laranja = luvas</text>')
    o.append("</svg>")
    return "".join(o)


def main():
    old = os.path.join(HERE, "pcb_envelope.json")
    v1 = os.path.join(HERE, "pcb_envelope_v1.json")
    if os.path.exists(old) and not os.path.exists(v1):
        shutil.copyfile(old, v1)
    j = build()
    with open(old, "w", encoding="utf-8") as f:
        json.dump(j, f, indent=1, ensure_ascii=False)
    with open(os.path.join(HERE, "img", "envelope_v2.svg"), "w", encoding="utf-8") as f:
        f.write(svg_env(j))
    items = [(i, g1.text_bbox(t, x, y, h, a)) for i, t, x, y, h, a in silk()]
    items.append(("MARCA", tuple(BRAND["bbox_est"])))
    res = silk_check(items)
    near_pads, near_txt = sleeve_clearances(items)
    with open(os.path.join(HERE, "img", "serigrafia_conferencia_v2.svg"), "w", encoding="utf-8") as f:
        f.write(svg_silk(res, items, j))
    # distâncias do corpo do plugue às LEDs do medidor e aos números
    out = {"conflitos": res, "luva_pads_mais_proximos": near_pads, "luva_textos_mais_proximos": near_txt,
           "M11_M12_folga_pad_a_pad_mm": round(3.65 - 2.95, 2)}
    with open(os.path.join(HERE, "img", "serigrafia_conferencia_v2.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
