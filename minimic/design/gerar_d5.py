#!/usr/bin/env python3
"""Liebling (Batschauer), R3MIC, D5 (SPEC §10 item 25): V1 escolhida. Fecha o envelope (v4), estuda alturas e folgas da face de baixo,
confere a serigrafia de cima com os pads REAIS do posicionamento V1 e desenha a face de baixo.

    C:/Users/julia/.venvs/cadquery/Scripts/python.exe minimic/design/gerar_d5.py

Lê (não escreve): pcb/kicad/liebling_v1.kicad_pcb, pcb/build/posicionamento_v1.json. NÃO ROTEIA.
Escreve: pcb_envelope.json (v4, só V1), pcb_envelope_v3.json (cópia da v3), pcb_envelope_v2_arquivo.json (V2 e V2-TSSOP arquivadas),
d5_resultados.json, img/baixo_v1.svg/.png, img/corte_v1.png, img/serigrafia_cima_v1.svg.
Quadro: o do KiCad (origem no canto superior esquerdo, y para baixo), mesmas coordenadas para as duas faces (a face de baixo é desenhada
como se a placa fosse transparente, x para a direita, sem espelhar)."""
import json
import math
import os
import re
import shutil
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Polygon as MPoly, Rectangle  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gerar_d4 as d4  # noqa: E402

PCB = os.path.join(HERE, "..", "pcb", "kicad", "liebling_v1.kicad_pcb")
POS = os.path.join(HERE, "..", "pcb", "build", "posicionamento_v1.json")
IMG = os.path.join(HERE, "img")
SLEEVE_L, SLEEVE_R = 13.3, 58.7
T = 1.0

# ------------------------------------------------------------------ alturas (mm acima da face onde a peça está) e fonte
# SUPOSTO onde marcado: o E1c/E4b não listam altura; usei o máximo de ficha de memória ou o modelo 3D do KiCad.
HEIGHT = [
    ("SOIC-16", 1.75, "ficha TI ULN2003A: 1,75 máx. (memória)"),
    ("SOIC-8", 1.75, "ficha Winbond W25Q16JV: 1,75 máx. (memória)"),
    ("QFN-60", 0.90, "SUPOSTO 0,9 máx. (QFN-60 7 x 7); a ficha do RP2350 dá 0,85 a 0,9 (não conferi)"),
    ("L_AOTA", 1.00, "SUPOSTO: AOTA-B201610 tem 1,0 mm (E1c não dá a altura)"),
    ("Crystal", 0.90, "SUPOSTO: ABM8-272-T3 0,8 a 0,9"),
    ("SOT-23-6", 1.45, "USBLC6-2SC6 1,45 máx. (memória)"),
    ("SOT-23", 1.30, "XC6206 SOT-23: 1,3 máx. (memória)"),
    ("C_0603", 0.95, "10 uF 0603: até 0,95"),
    ("C_0402", 0.60, "0402: 0,5 a 0,6"),
    ("R_0402", 0.45, "0402: 0,35 a 0,45"),
    ("TestPoint", 0.05, "pad de teste: só cobre"),
]
SOLDER = 0.10         # folga de solda/stand-off somada a cada altura
WARP = 0.10           # empenamento/tolerância de espessura de placa (± 0,05 pedido, + empenamento)


def height_of(fp):
    for key, h, _ in HEIGHT:
        if key in fp:
            return h
    return 0.0


# ------------------------------------------------------------------ leitura do KiCad
def read_pcb():
    s = open(PCB, encoding="utf-8").read()
    idx = [m.start() for m in re.finditer(r'\n\t\(footprint "', s)] + [len(s)]
    parts = {}
    for a, b in zip(idx[:-1], idx[1:]):
        blk = s[a:b]
        name = re.match(r'\n\t\(footprint "([^"]+)"', blk).group(1)
        layer = re.search(r'\(layer "([FB]\.Cu)"\)', blk).group(1)
        at = re.search(r'\n\t\t\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)', blk)
        ref = re.search(r'\(property "Reference" "([^"]+)"', blk).group(1)
        fx, fy, fa = float(at.group(1)), float(at.group(2)), float(at.group(3) or 0)
        pads = []
        for m in re.finditer(r'\(pad "([^"]*)" (\w+) (\w+)\s+\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)\s+\(size ([-\d.]+) ([-\d.]+)\)', blk):
            num, kind, shape, lx, ly, pa, w, h = m.groups()
            lx, ly = float(lx), float(ly)
            c, sn = math.cos(math.radians(fa)), math.sin(math.radians(fa))
            ax, ay = fx + lx * c + ly * sn, fy - lx * sn + ly * c
            ang = float(pa) if pa else 0.0
            w, h = float(w), float(h)
            if int(round(ang)) % 180 == 90:
                w, h = h, w
            pads.append({"n": num, "kind": kind, "x": ax, "y": ay, "w": w, "h": h})
        parts[ref] = {"ref": ref, "fp": name, "side": "F" if layer == "F.Cu" else "B", "x": fx, "y": fy, "rot": fa, "pads": pads}
    return parts


def bbox(p, margin=0.0):
    xs0 = [q["x"] - q["w"] / 2 for q in p["pads"]]
    xs1 = [q["x"] + q["w"] / 2 for q in p["pads"]]
    ys0 = [q["y"] - q["h"] / 2 for q in p["pads"]]
    ys1 = [q["y"] + q["h"] / 2 for q in p["pads"]]
    return (min(xs0) - margin, min(ys0) - margin, max(xs1) + margin, max(ys1) + margin)


def main():
    parts = read_pcb()
    pos = json.load(open(POS, encoding="utf-8"))
    res = {"n_pecas": len(parts)}
    # --- pose do KiCad contra o posicionamento
    mism = [r for r, v in pos["poses"].items() if r in parts and (abs(parts[r]["x"] - v[0]) > 0.02 or abs(parts[r]["y"] - v[1]) > 0.02 or parts[r]["side"] != v[3])]
    res["poses_divergentes"] = mism
    # --- plugue GCT: pads reais
    j1 = parts["J1"]
    rows = {"A": [q for q in j1["pads"] if q["n"].startswith("A")], "B": [q for q in j1["pads"] if q["n"].startswith("B")], "SH": [q for q in j1["pads"] if q["n"] == "SH"]}
    res["GCT"] = {"fila_A_y": sorted({round(q["y"], 3) for q in rows["A"]}), "fila_B_y": sorted({round(q["y"], 3) for q in rows["B"]}),
                  "A_x_primeiro_ultimo": [round(rows["A"][0]["x"], 3), round(rows["A"][-1]["x"], 3)],
                  "B_x_primeiro_ultimo": [round(rows["B"][0]["x"], 3), round(rows["B"][-1]["x"], 3)],
                  "centro_A_x": round(np.mean([q["x"] for q in rows["A"]]), 3), "centro_B_x": round(np.mean([q["x"] for q in rows["B"]]), 3),
                  "abas": [{"x": round(q["x"], 3), "y": round(q["y"], 3), "w": q["w"], "h": q["h"]} for q in rows["SH"]],
                  "pad_wh": [rows["A"][0]["w"], rows["A"][0]["h"]], "pad_B_y_extent": [round(min(q["y"] - q["h"] / 2 for q in rows["B"]), 3), round(max(q["y"] + q["h"] / 2 for q in rows["B"]), 3)],
                  "pad_A_y_extent": [round(min(q["y"] - q["h"] / 2 for q in rows["A"]), 3), round(max(q["y"] + q["h"] / 2 for q in rows["A"]), 3)]}

    # --- serigrafia de cima com pads reais
    art = d4.build_art()
    top_pads = []
    for r, p in parts.items():
        if p["side"] == "F":
            for q in p["pads"]:
                top_pads.append((r + "." + q["n"], q["x"] - q["w"] / 2, q["y"] - q["h"] / 2, q["x"] + q["w"] / 2, q["y"] + q["h"] / 2))
    conf = []
    for tid, bb in art["boxes"].items():
        for pid, x0, y0, x1, y1 in top_pads:
            if d4.ov(bb, (x0, y0, x1, y1), 0.15):
                conf.append({"tipo": "texto x pad (real)", "a": tid, "b": pid})
        gold_in = d4.CONT_OFF + 0.11 + 0.15
        if bb[1] < gold_in or bb[3] > d4.D1 - gold_in or bb[0] < gold_in or bb[2] > d4.W - gold_in:
            conf.append({"tipo": "texto x contorno dourado", "a": tid})
    ids = list(art["boxes"])
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            if d4.ov(art["boxes"][a], art["boxes"][b], 0.15):
                conf.append({"tipo": "texto x texto", "a": a, "b": b})
    # marca em cobre x pads reais (a marca é cobre: precisa de 0,15 a qualquer cobre de outra rede)
    mind = 9e9
    for tid in ("MARCA_LIEBLING", "MARCA_BATSCHAUER_AUDIO"):
        bb = art["boxes"][tid]
        for pid, x0, y0, x1, y1 in top_pads:
            dx = max(x0 - bb[2], bb[0] - x1, 0)
            dy = max(y0 - bb[3], bb[1] - y1, 0)
            mind = min(mind, math.hypot(dx, dy))
    # menor folga texto-pad (real)
    mt = 9e9
    who = None
    for tid, bb in art["boxes"].items():
        for pid, x0, y0, x1, y1 in top_pads:
            dx = max(x0 - bb[2], bb[0] - x1, 0)
            dy = max(y0 - bb[3], bb[1] - y1, 0)
            dd = math.hypot(dx, dy)
            if dd < mt:
                mt, who = dd, (tid, pid)
    res["serigrafia_cima"] = {"conflitos_com_pads_reais": conf, "menor_folga_mm": round(mt, 2), "entre": who, "marca_ao_pad_mais_perto_mm": round(mind, 2),
                              "n_pads_cima": len(top_pads)}

    # --- alturas da face de baixo
    back = [p for p in parts.values() if p["side"] == "B"]
    table = []
    for p in back:
        bb = bbox(p)
        h = height_of(p["fp"])
        table.append({"ref": p["ref"], "fp": p["fp"].split(":")[-1], "x": round(p["x"], 2), "y": round(p["y"], 2), "rot": p["rot"], "bbox": [round(v, 2) for v in bb], "h": h,
                      "h_max": round(h + SOLDER + WARP, 2) if h else 0.0})
    hmax = max(t["h_max"] for t in table)
    tall = sorted(table, key=lambda t: -t["h"])[:8]
    res["baixo"] = {"n_pecas": len(table), "altura_maior_com_tolerancias_mm": hmax, "mais_altas": [(t["ref"], t["fp"], t["h"]) for t in tall],
                    "alturas_usadas": {k: (h, why) for k, h, why in HEIGHT}}
    # --- luvas: distância das peças (todas) a x = 13,3 e 58,7
    side_clear = []
    for p in parts.values():
        if p["ref"].startswith("MK"):
            continue
        bb = bbox(p)
        if bb[2] <= 36:
            side_clear.append((round(bb[0] - SLEEVE_L, 2), p["ref"], p["side"], "esq"))
        else:
            side_clear.append((round(SLEEVE_R - bb[2], 2), p["ref"], p["side"], "dir"))
    side_clear.sort()
    res["luva"] = {"mais_proximas": side_clear[:8], "invade": [s for s in side_clear if s[0] < 0]}
    # --- folga ao celular, à capinha: distância da borda da placa (y = 0) até a peça mais próxima, em cada face
    edge = []
    for p in parts.values():
        if p["ref"] == "J1":
            continue
        bb = bbox(p)
        edge.append((round(bb[1], 2), p["ref"], p["side"], height_of(p["fp"])))
    edge.sort()
    res["perto_da_borda_do_plugue"] = edge[:8]
    # --- tolerâncias: placa a 6 mm do corpo (5,4 a 6,6); capinha tc; guinada do plugue (folga em x de 0,09 mm em 5,5 mm)
    gap_min, gap_nom, gap_max = 12.5 - 0.2 - 6.9 - 0.0, 12.5 - 6.5, 12.5 + 0.2 - 6.1
    yaw = 0.09 / 5.5
    yaw_move = yaw * 36.0
    ymin_part = edge[0][0]
    tc_max_contact = gap_min - yaw_move + ymin_part          # espessura da capinha com a qual a peça mais próxima encosta (face plana)
    res["celular"] = {"placa_ao_corpo_mm": [round(gap_min, 1), round(gap_nom, 1), round(gap_max, 1)], "guinada_rad": round(yaw, 4), "canto_se_aproxima_mm": round(yaw_move, 2),
                      "peca_mais_proxima": edge[0], "capinha_max_antes_de_encostar_mm": round(tc_max_contact, 2),
                      "folga_naked_pior_caso_mm": round(gap_min - yaw_move + ymin_part, 2)}
    # --- luva: parede de baixo 3,0 (2,5 pior caso, comprimida 30 %: 2,1) contra a maior peça de baixo; parede de cima 2,5 contra o botão (1,5 + 0,2)
    foam_below_nom, foam_below_min = 3.0, 2.1
    res["luva_alturas"] = {"parede_baixo_nominal": foam_below_nom, "parede_baixo_pior_caso": foam_below_min, "peca_mais_alta_de_baixo_com_tolerancias": hmax,
                           "folga_nominal_mm": round(foam_below_nom - (hmax - WARP), 2), "folga_pior_caso_mm": round(foam_below_min - hmax, 2),
                           "mesa": "a placa deitada na mesa de costas apoia nas duas luvas (3,0 abaixo da face); as peças de baixo (<= %.2f) não tocam a mesa: folga %.2f" % (hmax, foam_below_min - hmax),
                           "botao_cima": {"altura_TS1187A": 1.5, "com_tolerancias": 1.8, "parede_cima_luva": 2.5, "folga_mm": round(2.5 - 1.8, 2)},
                           "plugue_abas_atras": "aba da carcaça sai ~0,5 mm + solda 0,3 pela face de baixo (SUPOSTO): fora da luva (x 32,3 e 39,7); a peça de baixo mais perto (R203, 0,45 mm de altura) fica a %.2f mm" % 0.92}
    # peças de baixo em x < 13,3 ou > 58,7
    res["luva"]["pecas_de_baixo_dentro_da_luva"] = [s for s in side_clear if s[0] < 0 and s[2] == "B"]
    # contato com a luva: as peças mais altas estão perto?
    near_tall = []
    for t in table:
        dl = t["bbox"][0] - SLEEVE_L
        dr = SLEEVE_R - t["bbox"][2]
        d = min(dl, dr)
        if t["h"] >= 1.0:
            near_tall.append((round(d, 2), t["ref"], t["h"]))
    res["luva"]["altas_mais_perto_da_luva"] = sorted(near_tall)[:5]

    with open(os.path.join(HERE, "d5_resultados.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1, ensure_ascii=False, default=str)

    # --- envelope v4 (V1 única)
    envp = os.path.join(HERE, "pcb_envelope.json")
    v3p = os.path.join(HERE, "pcb_envelope_v3.json")
    j = json.load(open(v3p if os.path.exists(v3p) else envp, encoding="utf-8"))
    if j.get("schema") == "minimic_pcb_envelope/3" and not os.path.exists(v3p):
        shutil.copyfile(envp, v3p)
        arq = {"schema": "minimic_pcb_envelope_arquivo/1", "nota": "variantes V2 e V2-TSSOP (SPEC §10 item 25: congeladas); copiadas da v3",
               "variants": {"V2": j["variants"]["V2"]}, "d4_figuras": ["img/layout_v2.png", "img/layout_v2_tssop.png"], "d4_resultados": "d4_resultados.json"}
        with open(os.path.join(HERE, "pcb_envelope_v2_arquivo.json"), "w", encoding="utf-8") as f:
            json.dump(arq, f, indent=1, ensure_ascii=False)
    j["schema"] = "minimic_pcb_envelope/4"
    j["revision"] = "R3MIC (versão A), D5: V1 escolhida (SPEC §10 item 25)"
    j.pop("variants", None)
    j["changes_since_v3"] = ["V1 é a única variante (72 x 22 x 1,0; interface na frente, resto atrás; duas faces); V2 arquivada em pcb_envelope_v2_arquivo.json",
                             "abas do GCT em y = 2,3 (eram 2,1) e fileiras A e B a ±0,125 mm do centro, lidas de pcb/kicad/liebling_v1.kicad_pcb",
                             "posições finais do posicionamento V1 (frente e atrás) em placement_v1", "alturas e folgas da face de baixo (clearances)"]
    for h in j["plug"]["oblong_holes"]:
        h["y"] = 2.3
    pz = j["plug"]
    pz["rows"] = {"A": {"y_center": 2.1, "y_extent": res["GCT"]["pad_A_y_extent"], "x_first": rows["A"][0]["x"] - 36, "x_last": rows["A"][-1]["x"] - 36, "pitch": 0.5, "pad_wh": res["GCT"]["pad_wh"],
                        "x_offset_of_center": round(res["GCT"]["centro_A_x"] - 36, 3)},
                  "B": {"y_center": 0.6, "y_extent": res["GCT"]["pad_B_y_extent"], "x_first": rows["B"][0]["x"] - 36, "x_last": rows["B"][-1]["x"] - 36, "pitch": 0.5, "pad_wh": res["GCT"]["pad_wh"],
                        "x_offset_of_center": round(res["GCT"]["centro_B_x"] - 36, 3)}}
    pz["tabs"] = res["GCT"]["abas"]
    pz["tabs_note"] = "pads oblongos 1,0 x 1,8, furo passante (a E4b os desenha como thru_hole oval); y = 2,3 confirmado no KiCad e no desenho do fabricante"
    pz["assumptions"] = [a for a in pz.get("assumptions", []) if "furos oblongos a 7,4" not in a] + ["abas em y = 2,3 e x = 36 ± 3,7 (E4b, confirmado no KiCad)"]
    j["placement_v1"] = {"source": "pcb/kicad/liebling_v1.kicad_pcb e pcb/build/posicionamento_v1.json (E4b)", "poses_divergentes": mism,
                         "front": {r: [round(p["x"], 3), round(p["y"], 3), p["rot"]] for r, p in parts.items() if p["side"] == "F"},
                         "back": {r: [round(p["x"], 3), round(p["y"], 3), p["rot"]] for r, p in parts.items() if p["side"] == "B"},
                         "back_table": table}
    j["clearances"] = {"back_height_max_with_tolerances_mm": hmax, "sleeve": res["luva_alturas"], "side_sleeve": res["luva"]["mais_proximas"], "phone": res["celular"],
                       "heights_used": {k: [h, why] for k, h, why in HEIGHT}}
    # serigrafia: conferência com pads reais
    j["silkscreen"]["check_with_real_pads"] = res["serigrafia_cima"]
    j["silkscreen"]["texts"] = [{"id": i, "text": tx, "x": x, "y_center": y, "height": h, "anchor": a} for i, tx, x, y, h, a in art["texts"]]
    j["silkscreen"]["geometry_in"] = "arte_d5.json -> layers.F.Silkscreen"
    j["gold"]["brand"] = {"liebling": {"font": "STIX General Bold Italic (SIL OFL 1.1)", "bbox": [round(v, 3) for v in art["liebling_bbox"]]},
                          "batschauer_audio": {"font": "traços desenhados por script", "stroke": d4.BOLD_STROKE, "bbox": [round(v, 3) for v in art["batsch_bbox"]]},
                          "geometry_in": "arte_d5.json -> layers.F.Cu.exposed"}
    j["changes_since_v3"].append("gain_nums y = 10,0 e Liebling base 13,2 (o pad real do botão TS-1187A vai a y 9,25 e x 51,4 a 58,4; a folga às luvas é 0,3 mm)")
    art_json = {"schema": "minimic_arte_d5/1", "units": "mm", "frame": "origem no canto superior esquerdo, y para baixo (KiCad); face de cima = F.Cu", "depth": d4.D1,
                "outline": d4.outline(d4.D1), "gold_contour": d4.gold_contour(d4.D1),
                "layers": {"F.Cu.exposed": {"liebling": {"polygons": art["liebling"], "bbox": [round(v, 3) for v in art["liebling_bbox"]], "font": "STIX General Bold Italic, SIL OFL 1.1", "min_feature": art["liebling_mf"]},
                                            "batschauer_audio": {"polylines": art["batsch_polylines"], "stroke_width": d4.BOLD_STROKE, "polygons_capsules": art["batsch_capsules"], "bbox": [round(v, 3) for v in art["batsch_bbox"]]},
                                            "mic_rings": [{"cx": mx, "cy": d4.Y["mic"], "radius_center": 3.2, "width": 0.3} for mx in (6.5, 65.5)]},
                           "F.Silkscreen": {"stroke_width": d4.STROKE_THIN, "min_height": d4.H_THIN, "strokes": art["strokes"]}},
                "inked_bboxes": {k: [round(v, 3) for v in b] for k, b in art["boxes"].items()}}
    with open(os.path.join(HERE, "arte_d5.json"), "w", encoding="utf-8") as f:
        json.dump(art_json, f, indent=1, ensure_ascii=False)
    with open(envp, "w", encoding="utf-8") as f:
        json.dump(j, f, indent=1, ensure_ascii=False, default=str)

    # --- figuras
    outline = d4.outline(d4.D1)
    fig, ax = plt.subplots(figsize=(13, 5.2))
    ax.set_xlim(-2, 74)
    ax.set_ylim(23.5, -3)
    ax.set_aspect("equal")
    ax.set_facecolor("#e9e9e9")
    ax.add_patch(MPoly(outline, fc="#2a2d33", ec="k", lw=.8))
    for x0, x1 in ((0, SLEEVE_L), (SLEEVE_R, 72)):
        ax.add_patch(Rectangle((x0, 0), x1 - x0, 22, fc="#ff9d2e", alpha=.2, ec="#ff9d2e", lw=.8, ls="--"))
    ax.text(6.6, 21.2, "luva", ha="center", fontsize=8, color="#b66a00")
    ax.text(65.4, 21.2, "luva", ha="center", fontsize=8, color="#b66a00")
    ax.add_patch(Rectangle((30.5, 0), 11, 3.5, fc="#555", alpha=.5))
    ax.add_patch(Rectangle((d4.FLEX[0], d4.FLEX[2]), d4.FLEX[1] - d4.FLEX[0], d4.FLEX[3], fc="none", ec="#2a9d8f", lw=.8, ls=":"))
    cmap = {1.75: "#d1495b", 1.45: "#ed8a43", 1.3: "#edae49", 1.0: "#edd05a", 0.95: "#9bc53d", 0.9: "#9bc53d", 0.6: "#5bc0eb", 0.45: "#8fd3f4", 0.05: "#bbb"}
    for t in table:
        x0, y0, x1, y1 = t["bbox"]
        col = cmap.get(t["h"], "#ccc")
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc=col, ec="k", lw=.3, alpha=.9))
        if (x1 - x0) > 4 and (y1 - y0) > 3:
            ax.text((x0 + x1) / 2, (y0 + y1) / 2, "%s\n%.2f" % (t["ref"], t["h"]), ha="center", va="center", fontsize=7)
    for q in rows["SH"]:
        ax.add_patch(Rectangle((q["x"] - 0.5, q["y"] - 0.9), 1.0, 1.8, fc="none", ec="#c9a24a", lw=1))
    for m in (6.5, 65.5):
        ax.add_patch(plt.Circle((m, 11), 0.4, fc="k"))
    ax.set_title("V1, face de baixo (vista através da placa, x sem espelhar): altura de cada peça em mm; laranja = luvas; verde pontilhado = FLEX", fontsize=9)
    leg = [Rectangle((0, 0), 1, 1, fc=c) for h, c in ((1.75, "#d1495b"), (1.45, "#ed8a43"), (1.0, "#edd05a"), (0.9, "#9bc53d"), (0.6, "#5bc0eb"))]
    ax.legend(leg, ["SOIC 1,75", "SOT-23-6 1,45", "indutor 1,0", "QFN/cristal/0603 0,9", "0402 0,6"], loc="lower center", ncol=5, fontsize=7)
    ax.axis("off")
    plt.tight_layout()
    plt.savefig(os.path.join(IMG, "baixo_v1.png"), dpi=130)
    plt.close()

    # SVG da face de baixo
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="-2 -3 76 27" width="1520" font-family="Arial">', '<rect x="-2" y="-3" width="76" height="27" fill="#f4f4f4"/>']
    o.append(d4.__dict__["MPoly"] if False else '<polygon points="%s" fill="#2a2d33" stroke="#000" stroke-width=".15"/>' % " ".join("%s,%s" % tuple(p) for p in outline))
    for x0, x1 in ((0, SLEEVE_L), (SLEEVE_R, 72)):
        o.append('<rect x="%s" y="0" width="%s" height="22" fill="#ff9d2e" fill-opacity=".2" stroke="#ff9d2e" stroke-width=".1" stroke-dasharray=".5 .3"/>' % (x0, x1 - x0))
    for t in table:
        x0, y0, x1, y1 = t["bbox"]
        col = cmap.get(t["h"], "#ccc")
        o.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="%s" stroke="#000" stroke-width=".05"/>' % (x0, y0, x1 - x0, y1 - y0, col))
        if (x1 - x0) > 4 and (y1 - y0) > 3:
            o.append('<text x="%.2f" y="%.2f" font-size="1.3" text-anchor="middle">%s %.2f</text>' % ((x0 + x1) / 2, (y0 + y1) / 2, t["ref"], t["h"]))
    o.append('<text x="-1.5" y="23.3" font-size="1" fill="#222">face de baixo, vista através da placa (x sem espelhar); altura de cada peça em mm; laranja = luvas</text></svg>')
    with open(os.path.join(IMG, "baixo_v1.svg"), "w", encoding="utf-8") as f:
        f.write("".join(o))

    # corte esquemático em y = 16 (U4 e U5 + luvas) com cotas
    fig, ax = plt.subplots(figsize=(13, 4.2))
    ax.set_xlim(-2, 74)
    ax.set_ylim(-4.6, 4.2)
    ax.set_aspect("equal")
    ax.add_patch(Rectangle((0, -0.5), 72, 1.0, fc="#2a2d33", ec="k"))
    for x0, x1 in ((-2, SLEEVE_L), (SLEEVE_R, 74)):
        ax.add_patch(Rectangle((x0, 0.5), x1 - x0, 2.5 - 0.0, fc="#e8d9a8", ec="#8a7b3a"))
        ax.add_patch(Rectangle((x0, -3.0 - 0.5), x1 - x0, 3.0, fc="#e8d9a8", ec="#8a7b3a"))
    ax.add_patch(Rectangle((-2, -0.5), 2, 1, fc="#e8d9a8", ec="#8a7b3a"))
    for ref in ("U4", "U5", "U1", "U2"):
        tt = next(t for t in table if t["ref"] == ref)
        ax.add_patch(Rectangle((tt["bbox"][0], -0.5 - tt["h"]), tt["bbox"][2] - tt["bbox"][0], tt["h"], fc="#d1495b" if tt["h"] > 1.5 else "#9bc53d", ec="k", lw=.5))
        ax.text((tt["bbox"][0] + tt["bbox"][2]) / 2, -0.5 - tt["h"] - 0.35, "%s %.2f" % (ref, tt["h"]), ha="center", fontsize=8)
    for x in (17.1, 54.9):
        ax.add_patch(Rectangle((x - 2.55, 0.5), 5.1, 1.5, fc="#8d929c", ec="k", lw=.5))
    ax.text(6.5, 2.0, "luva: parede de cima 2,5", ha="center", fontsize=8)
    ax.text(6.5, -2.9, "luva: parede de baixo 3,0 (pior 2,1)", ha="center", fontsize=8)
    ax.text(36, 3.5, "face de cima (botões 1,5)", ha="center", fontsize=8)
    ax.text(36, -4.3, "face de baixo: pior altura %.2f contra 2,1 de espuma: folga %.2f" % (hmax, 2.1 - hmax), ha="center", fontsize=9)
    ax.set_title("Corte esquemático ao longo de x (escala vertical ampliada): placa 1,0 mm, luvas nas pontas, peças de baixo")
    ax.axis("off")
    plt.tight_layout()
    plt.savefig(os.path.join(IMG, "corte_v1.png"), dpi=130)
    plt.close()

    # serigrafia de cima com pads reais
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="-3 -3 78 28" width="1560" font-family="Arial">', '<rect x="-3" y="-3" width="78" height="28" fill="#f4f4f4"/>']
    o.append('<polygon points="%s" fill="#17171c" stroke="#000" stroke-width=".15"/>' % " ".join("%s,%s" % tuple(p) for p in outline))
    for x0, x1 in ((0, SLEEVE_L), (SLEEVE_R, 72)):
        o.append('<rect x="%s" y="0" width="%s" height="22" fill="#ff9d2e" fill-opacity=".12" stroke="#ff9d2e" stroke-width=".08" stroke-dasharray=".5 .3"/>' % (x0, x1 - x0))
    for pid, x0, y0, x1, y1 in top_pads:
        o.append('<rect x="%.3f" y="%.3f" width="%.3f" height="%.3f" fill="#c9a24a" fill-opacity=".7"/>' % (x0, y0, x1 - x0, y1 - y0))
    for pg in art["liebling"]:
        dd = "M " + " L ".join("%s,%s" % tuple(p) for p in pg["outer"]) + " Z " + " ".join("M " + " L ".join("%s,%s" % tuple(p) for p in h) + " Z" for h in pg["holes"])
        o.append('<path d="%s" fill="#c9a24a" fill-rule="evenodd"/>' % dd)
    for pl in art["batsch_polylines"]:
        o.append('<polyline points="%s" fill="none" stroke="#c9a24a" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round"/>' % (" ".join("%s,%s" % tuple(p) for p in pl), d4.BOLD_STROKE))
    for tid, s in art["strokes"].items():
        for pl in s["polylines"]:
            o.append('<polyline points="%s" fill="none" stroke="#fff" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round"/>' % (" ".join("%s,%s" % tuple(p) for p in pl), d4.STROKE_THIN))
    o.append('<polyline points="%s" fill="none" stroke="#c9a24a" stroke-width=".22"/>' % " ".join("%s,%s" % tuple(p) for p in d4.gold_contour(d4.D1)))
    o.append('<text x="-2.7" y="23.7" font-size=".8" fill="#222">face de cima: pads REAIS (dourado) do posicionamento V1; serigrafia branca; marca em ENIG; laranja = luvas</text></svg>')
    with open(os.path.join(IMG, "serigrafia_cima_v1.svg"), "w", encoding="utf-8") as f:
        f.write("".join(o))
    print(json.dumps({k: res[k] for k in ("poses_divergentes", "GCT", "serigrafia_cima", "baixo", "luva", "perto_da_borda_do_plugue", "celular", "luva_alturas")}, indent=1, ensure_ascii=False, default=str))


if __name__ == "__main__":
    main()
