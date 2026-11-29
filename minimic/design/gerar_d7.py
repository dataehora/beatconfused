"""Liebling (R4MIC, D7): a arte (acabamento C do D6) com o CONTORNO ENIG DA ZONA DO MICROFONE, e o envelope v5 (o contrato D7 -> E7).

    python minimic/design/gerar_d7.py arte        # escreve design/arte_d7.json
    python minimic/design/gerar_d7.py envelope    # depois do posicionamento: escreve design/pcb_envelope_v5.json

Plain CPython (stdlib).
  arte:      arte_d6_C.json (acabamento C, escolhido no D6) + (SPEC R4MIC 7) sai o anel ENIG antigo do MEMS (e a serigrafia do
             footprint do MEMS antigo) e entra um contorno ENIG chanfrado (0,4 mm, igual ao filete da borda): linha em x = 13 e
             x = 59 (borda interna da zona da espuma), chanfros de 3,5 mm que ligam ao filete de 0,7 mm da borda (o filete corre
             a y = 0,7 e y = 21,3). "L" e "R" ficam.
  envelope:  o contrato do posicionamento R4MIC: posicoes finais de todas as pecas (de pcb/build/r4/posicionamento_r4.json), as duas
             capsulas Primo EM297M1Z1 (eixo, recorte traseiro D6, pads), os dois MEMS IM72D128V01 (porta, corpo), a luva E1 (cotas),
             alturas e folgas, regras de imagem.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(HERE, "..", "pcb")
XZ = 13.0                     # borda interna da zona da espuma, ponta esquerda (a direita: 72 - XZ)
CH = 3.5                      # chanfro do contorno da zona
FILETE = 0.7                  # distancia do filete da borda ao contorno da placa


def zona_lines():
    """Polilinhas do contorno ENIG da zona (ponta esquerda e direita), y para baixo."""
    c = XZ - CH
    left = [(c, FILETE), (XZ, FILETE + CH), (XZ, 22.0 - FILETE - CH), (c, 22.0 - FILETE)]
    right = [(72.0 - x, y) for x, y in left]
    return [left, right]


def arte():
    d = json.load(open(os.path.join(HERE, "arte_d6_C.json"), encoding="utf-8"))
    d["schema"] = "minimic_arte_d7/1"
    d["id"] = "C-R4"
    d["nome"] = "C (D6) + contorno ENIG da zona do microfone (R4MIC item 7): sem o anel ENIG do MEMS, linha em x = 13 e 59 com chanfros de 3,5"
    ex = d["layers"]["F.Cu.exposed"]
    keep, drop = [], []
    for poly in ex["polygons"]:
        xs = [q[0] for q in poly["outer"]]
        (drop if max(xs) - min(xs) > 9 and (max(xs) < 14 or min(xs) > 58) else keep).append(poly)
    ex["polygons"] = keep
    d["gold_zone_lines"] = [[list(p) for p in ln] for ln in zona_lines()]
    d["gold_zone_width"] = d["gold_contour_width"]
    d["notes"] = list(d.get("notes", [])) + [
        "D7: %d poligono(s) do anel ENIG do MEMS removido(s); contorno da zona em gold_zone_lines (largura = gold_contour_width)" % len(drop),
        "D7: a serigrafia do footprint do MEMS antigo sai com o footprint (a V01 usa o footprint da E6; a serigrafia do footprint da Primo e so o ponto de pino)"]
    json.dump(d, open(os.path.join(HERE, "arte_d7.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("arte_d7.json: %d poligonos removidos, %d linhas de zona" % (len(drop), len(d["gold_zone_lines"])))


def envelope():
    pos = json.load(open(os.path.join(PCB, "build", "r4", "posicionamento_r4.json"), encoding="utf-8"))
    e = json.load(open(os.path.join(HERE, "pcb_envelope.json"), encoding="utf-8"))
    P = pos["poses"]
    e["schema"] = "minimic_pcb_envelope/5"
    e["revision"] = "R4MIC, D7: duas vias por canal (Primo EM297M1Z1 + IM72D128V01), conversor TLV320ADC5120 (SPEC bloco R4MIC)"
    e["date"] = "2026-11-29"
    e["changes_since_v4"] = [
        "outline com chanfros de 3,5 nos quatro cantos (acabamento C do D6)",
        "microfones: cada ponta tem uma capsula Primo EM297M1Z1 (Ø10 x 4,5, eixo em (6,5; 11,5) e (65,5; 11,5), pads para o lado do plugue, recorte traseiro D6 com lingueta) e um MEMS IM72D128V01 ao lado (porta em (6,5; 3,6) e (65,5; 3,6))",
        "luva de espuma E1 (reta) nas pontas, so uma delas nas imagens",
        "contorno ENIG da zona do microfone em x = 13 e 59 (arte_d7.json), sem anel ENIG do MEMS",
        "conversor TLV320ADC5120 na face de baixo, fora das zonas das luvas",
    ]
    e["board"]["outline"] = [[3.5, 0.0], [68.5, 0.0], [72.0, 3.5], [72.0, 18.5], [68.5, 22.0], [3.5, 22.0], [0.0, 18.5], [0.0, 3.5]]
    e["board"]["chamfer_front_mm"] = 3.5
    e["board"]["chamfer_back_mm"] = 3.5
    e["capsules"] = [
        {"id": "MC1", "channel": "L", "mpn": "Primo EM297M1Z1", "x": P["MC1"][0], "y": P["MC1"][1], "d": 10.0, "h": 4.5, "mount_face": "top",
         "pads": {"HOT": [P["MC1"][0] + 1.2, P["MC1"][1] - 1.75], "GND": [P["MC1"][0] - 1.1, P["MC1"][1] - 1.75], "size": [1.3, 1.4]},
         "rear_cut": {"kind": "Edge.Cuts", "r": 3.0, "tab_halfwidth": 2.2, "tab_edge_y_from_axis": -0.6,
                      "note": "recorte Ø6 atras da capsula, menos a lingueta dos pads; a face de baixo fica livre nesse circulo (r 3,4 de keepout)"},
         "rear_ports_pcd": 4.86, "model": "sem STEP oficial: corpo pelo desenho da ficha (Ø10 x 4,5, roseta frontal, pads, anel de aberturas)"},
        {"id": "MC2", "channel": "R", "mpn": "Primo EM297M1Z1", "x": P["MC2"][0], "y": P["MC2"][1], "d": 10.0, "h": 4.5, "mount_face": "top",
         "pads": {"HOT": [P["MC2"][0] + 1.2, P["MC2"][1] - 1.75], "GND": [P["MC2"][0] - 1.1, P["MC2"][1] - 1.75], "size": [1.3, 1.4]},
         "rear_cut": {"kind": "Edge.Cuts", "r": 3.0, "tab_halfwidth": 2.2, "tab_edge_y_from_axis": -0.6},
         "rear_ports_pcd": 4.86},
    ]
    e["mems"] = [
        {"id": "MK1", "channel": "L (graves)", "mpn": "IM72D128V01XTMA1 (C5119248)", "port": [P["MK1"][0], P["MK1"][1]], "pose": P["MK1"],
         "body": [4.0, 3.0, 1.3], "acoustic_hole_d": 0.8, "mount_face": "top", "port_face": "bottom (o furo atravessa a placa)",
         "model": "STEP da Infineon (J; fora do repositorio): PG-LLGA-5-3"},
        {"id": "MK2", "channel": "R (graves)", "mpn": "IM72D128V01XTMA1 (C5119248)", "port": [P["MK2"][0], P["MK2"][1]], "pose": P["MK2"],
         "body": [4.0, 3.0, 1.3], "acoustic_hole_d": 0.8, "mount_face": "top", "port_face": "bottom"},
    ]
    e["mic_pair"] = {"spacing": 59.0, "margin_from_ends": 6.5, "note": "as duas vias de cada lado ficam na mesma ponta: capsula e porta do MEMS no mesmo x (6,5 e 65,5)"}
    e["mics"] = "(R3MIC, obsoleto: ver capsules e mems)"
    z = e["foam_sleeves"]
    e["foam_sleeves"] = {
        "type": "E1: luva reta de espuma de PU de celula aberta, encaixada por atrito (sem cola), uma por ponta (o render mostra so a esquerda)",
        "count": 2, "x_open": XZ, "x_tip": -1.3, "outer_y": [-1.3, 23.3], "outer_z": [-2.6, 8.1],
        "slot": {"z": [0.1, 0.9], "gap": 0.8, "note": "fenda da placa (1,0 mm) com 0,2 de interferencia", "depth_from_open": XZ + 0.2},
        "capsule_pocket": {"d": 10.5, "depth_above_board": 4.7, "open_towards_plug": True,
                           "note": "canal aberto para o lado do plugue: a luva entra de x = 13 para a ponta e a capsula (4,5 de altura) passa por ele"},
        "mems_pocket": {"w": 3.6, "l": 4.6, "h": 1.5},
        "wall_top_over_capsule": 2.6, "wall_bottom": 2.6, "end_wall": 1.3,
        "zone_edge_contour": "x = 13 (borda interna da luva), igual ao contorno ENIG",
        "image_rule": "toda imagem nova: uma ponta com espuma e a outra sem"}
    e["keepouts"] = [k for k in e["keepouts"] if not k["id"].startswith("KO_HOLE")] + [
        {"id": "KO_REAR_MC1", "kind": "no_parts_no_copper_bottom", "shape": "circle", "cx": P["MC1"][0], "cy": P["MC1"][1], "r": 3.4},
        {"id": "KO_REAR_MC2", "kind": "no_parts_no_copper_bottom", "shape": "circle", "cx": P["MC2"][0], "cy": P["MC2"][1], "r": 3.4},
        {"id": "KO_HOLE_MK1", "kind": "no_copper_no_mask_bridge", "shape": "circle", "cx": P["MK1"][0], "cy": P["MK1"][1], "r": 0.7},
        {"id": "KO_HOLE_MK2", "kind": "no_copper_no_mask_bridge", "shape": "circle", "cx": P["MK2"][0], "cy": P["MK2"][1], "r": 0.7},
    ]
    e["gold"] = {"contour": e["gold"]["contour"], "zone_lines": zona_lines(), "note": "ver arte_d7.json; o anel ENIG do MEMS saiu"}
    e["heights"] = dict(e["heights"], capsule_top_z=1.0 + 4.5, sleeve_total=10.7, mems_body_top_z=1.0 + 1.3,
                        adc_bottom_z=-0.8)
    e["placement_r4"] = {"source": "pcb/kicad_r4/liebling_r4.kicad_pcb e pcb/build/r4/posicionamento_r4.json",
                         "face": {r: v[3] for r, v in P.items()}, "poses": P,
                         "drc": pos["drc"], "folga_minima_patios_mm": pos["folga_minima_patios_mm"]}
    e["status"] = "posicionamento R4MIC feito (DRC sem violacoes, paridade 0, nada roteado); gate P: aprovacao do J pendente"
    json.dump(e, open(os.path.join(HERE, "pcb_envelope_v5.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("pcb_envelope_v5.json escrito")


if __name__ == "__main__":
    {"arte": arte, "envelope": envelope}[sys.argv[1] if len(sys.argv) > 1 else "arte"]()
