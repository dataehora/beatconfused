"""eTutti Slim (SPEC R49SL §8.37 item 2, session C7): RV401 checked against the MAKER's STEP and drawing (Bourns PRS11R-415F-S103B1, data sheet REV 08/25 p.3). Nothing is changed.

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/estudos/rv401/conferencia_c7.py
    -> estudos/rv401/conferencia_c7.json, estudos/rv401/c7_achatado.png

Fails if the STEP differs from the drawing, from the board's footprint / schematic or from the case (heights, knob line, volume scale).
Part frame (maker's STEP): z 0 = bushing's seating face (board face at z -6.8), terminals 1-2-3 on -y, shaft towards +z.
Bearings below are seen from above, clockwise, 0 = the instrument's back (+y).
"""
import json
import math
import os
import re
import sys

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
HW = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HW)
sys.path.insert(0, os.path.join(HW, "case"))
import case as C  # noqa: E402
import knob_a9 as K  # noqa: E402
import verificacao as V  # noqa: E402

MAKER = os.path.join(HW, "modelos", "bourns_PRS11R", "PRS11R-415F-Sxxxx.stp")
EASY = os.path.join(HW, "modelos", "baixados", "prs11r_C17371045.step")
FP = os.path.join(HW, "pcb", "kicad", "slim.pretty", "Pot_Bourns_PRS11R-4xxF-S_Vertical.kicad_mod")
POS = json.load(open(os.path.join(HW, "pcb", "principal", "posicao_principal.json"), encoding="utf-8"))
# drawing p.3, PRS11R-4xxF-Sxxxxx, with the L 15 / LB 7 / L1 5 row of p.2
SHEET = {"corpo_ate_a_bucha": 6.8, "L": 15.0, "LB": 7.0, "L1": 5.0, "eixo_d": 6.0, "chato_entre_faces": 4.5, "angulo_chato_no_fim_anti_horario_graus": 30.0, "tolerancia_do_angulo": "+10/-5 (no angulo de 60 da folha)",
         "curso_graus": 300.0, "tolerancia_do_curso": 10.0, "pinos_123": [[-2.5, -7.5], [0.0, -7.5], [2.5, -7.5]], "pinos_45": [[-2.5, 7.0], [2.5, 7.0]], "rasgos_largura_x_altura": [1.8, 2.6], "rasgos_de_fora_a_fora": 11.1, "furo_d": 1.0}


def sections(solids, z):
    plane = cq.Workplane("XY").box(40, 40, 0.02).translate((0, 0, z)).val()
    out = []
    for s in solids:
        for p in s.intersect(plane).Solids():
            b = p.BoundingBox()
            out.append(((b.xmin + b.xmax) / 2, (b.ymin + b.ymax) / 2, b.xlen, b.ylen))
    return out


def measure(path):
    solids = cq.importers.importStep(path).solids().vals()
    shaft = max(solids, key=lambda s: s.BoundingBox().zmax)
    flats = []
    for f in shaft.Faces():
        if f.geomType() == "PLANE":
            n, c, b = f.normalAt(), f.Center(), f.BoundingBox()
            if abs(n.z) < 0.01 and b.zmax > shaft.BoundingBox().zmax - 0.01:
                flats.append((n, c, b))
    if len(flats) != 1:
        V.falha("%s: %d faces planas na ponta do eixo" % (path, len(flats)))
    n, c, b = flats[0]
    bush = max((s for s in solids if s is not shaft), key=lambda s: s.BoundingBox().zmax)
    pins = sorted((round(x, 2), round(y, 2)) for x, y, dx, dy in sections(solids, -9.5) if abs(dx - 0.9) < 0.1)
    lugs = [(x, dx, dy) for x, y, dx, dy in sections(solids, -8.0) if abs(x) > 4.0]
    return {"solidos": len(solids), "volume_mm3": round(sum(s.Volume() for s in solids), 1), "ponta_z": round(shaft.BoundingBox().zmax, 2), "bucha_topo_z": round(bush.BoundingBox().zmax, 2),
            "chato_comprimento": round(b.zmax - b.zmin, 2), "eixo_d": round(shaft.BoundingBox().xlen, 2), "chato_entre_faces": round(shaft.BoundingBox().xlen / 2 + abs(c.x * n.x + c.y * n.y), 2),
            "chato_azimute_no_quadro_da_peca": round(math.degrees(math.atan2(n.x, n.y)) % 360, 1), "pinos": pins, "abas_x_de_fora": round(max(x + dx / 2 for x, dx, dy in lugs), 3),
            "abas_altura": round(max(dy for x, dx, dy in lugs), 2)}


def main():
    T0 = V.inicio()
    m = measure(MAKER)
    e = measure(EASY) if os.path.exists(EASY) else None
    dif = {k: [e[k], m[k]] for k in m if e and e[k] != m[k] and k != "solidos"} if e else "STEP da EasyEDA ausente"
    err = []

    def ok(name, got, want, tol=0.05):
        if abs(got - want) > tol:
            err.append("%s: %s (esperado %s)" % (name, got, want))

    ok("ponta do eixo (L)", m["ponta_z"], SHEET["L"])
    ok("topo da bucha (LB)", m["bucha_topo_z"], SHEET["LB"])
    ok("chato (L1)", m["chato_comprimento"], SHEET["L1"])
    ok("eixo D", m["eixo_d"], SHEET["eixo_d"])
    ok("chato entre faces", m["chato_entre_faces"], SHEET["chato_entre_faces"])
    want_pins = sorted((x, y) for x, y in SHEET["pinos_123"] + SHEET["pinos_45"])
    for (gx, gy), (wx, wy) in zip(m["pinos"], want_pins):
        ok("pino x", gx, wx)
        ok("pino y", gy, wy)
    if len(m["pinos"]) != 5:
        err.append("pinos: %s" % m["pinos"])
    ok("abas de fora a fora", 2 * m["abas_x_de_fora"], SHEET["rasgos_de_fora_a_fora"], 0.1)

    # footprint against the drawing
    txt = open(FP, encoding="utf-8").read()
    pads = {}
    for g in re.finditer(r'\(pad "(\w+)" thru_hole (\w+) \(at ([-\d.]+) ([-\d.]+)\) \(size ([-\d.]+) ([-\d.]+)\) \(drill (oval )?([-\d.]+)(?: ([-\d.]+))?', txt):
        pads.setdefault(g.group(1), []).append((float(g.group(3)), float(g.group(4)), float(g.group(8)), float(g.group(9) or g.group(8))))
    for n, (x, y) in zip(("1", "2", "3", "S1", "S2"), SHEET["pinos_123"] + SHEET["pinos_45"]):
        px, py, d, _ = pads[n][0]
        ok("pegada %s x" % n, px, x)
        ok("pegada %s y (KiCad desce)" % n, py, -y)
        ok("pegada %s furo" % n, d, SHEET["furo_d"])
    for px, py, w, h in pads["MP"]:
        ok("rasgo borda de fora", abs(px) + w / 2, SHEET["rasgos_de_fora_a_fora"] / 2)
        ok("rasgo largura", w, 1.8)
        ok("rasgo altura", h, 2.6)

    # schematic: terminal 1 = full CCW = 0 V (data sheet: the wiper starts at terminal 1)
    sch = open(os.path.join(HW, "pcb", "schematic.py"), encoding="utf-8").read()
    if '{"1": "GND", "2": "VOL_W", "3": "+3V3"' not in sch:
        err.append("esquema: terminais 1/2/3 do RV401 nao sao GND / VOL_W / +3V3")

    # board and case
    q = POS["pecas"]["RV401"]
    ok("giro na placa", q["rot"], -90.0, 0.1)
    top = C.BOARD_BOT + C.BOARD_T
    heights = {"face_da_placa_z": top, "bucha_topo_z": round(top + 6.8 + m["bucha_topo_z"], 2), "ponta_z": round(top + 6.8 + m["ponta_z"], 2),
               "chato_comeca_z": round(top + 6.8 + m["ponta_z"] - m["chato_comprimento"], 2)}
    ok("case: bucha", heights["bucha_topo_z"], C.VOL_BUSH_TOP)
    ok("knob: ponta", heights["ponta_z"], K.PARTS["volume"]["tip_stock"])
    ok("knob: inicio do chato", heights["chato_comeca_z"], K.PARTS["volume"]["flat_from_z"])

    # angles on the instrument: the footprint turned -90 on the board = +90 of bearing
    flat_ccw = (SHEET["angulo_chato_no_fim_anti_horario_graus"] - q["rot"]) % 360
    flat_mid = (flat_ccw + SHEET["curso_graus"] / 2) % 360
    flat_step = (m["chato_azimute_no_quadro_da_peca"] - q["rot"]) % 360
    ok("STEP do fabricante em meio curso", flat_step, flat_mid, 0.5)
    # knob: flat of the D-hole at local -y (bearing 180), line at math angle line_deg (bearing 90 - line_deg)
    line_after_flat = ((90.0 - K.PARTS["volume"]["line_deg"]) - 180.0) % 360
    line_ccw = (flat_ccw + line_after_flat) % 360
    marks = C.marks()[:11]
    ticks = [round(math.degrees(math.atan2(mk[0] - C.VOL[0], mk[1] - C.VOL[1])) % 360, 1) for mk in marks]
    ok("traco no fim anti-horario x 1o risco", line_ccw, ticks[0], 0.5)
    ok("traco no fim horario x ultimo risco", (line_ccw + SHEET["curso_graus"]) % 360, ticks[-1], 0.5)
    res = {"revisao": "R49SL/C7", "pn": "PRS11R-415F-S103B1", "step_fabricante": os.path.relpath(MAKER, HW).replace(os.sep, "/"), "folha": "fornecimento/datasheets/prs11r_bourns.pdf (REV 08/25)",
           "folha_valores": SHEET, "step_medido": m, "diferencas_easyeda_x_fabricante": dif, "alturas_no_instrumento": heights,
           "azimutes_vistos_de_cima": {"chato_no_fim_anti_horario": flat_ccw, "chato_em_meio_curso": flat_mid, "chato_no_STEP": flat_step, "traco_no_fim_anti_horario": line_ccw,
                                       "traco_no_fim_horario": (line_ccw + SHEET["curso_graus"]) % 360, "riscos_da_escala": ticks,
                                       "faixa_do_traco_no_fim_anti_horario_pela_tolerancia": [line_ccw - 10, line_ccw + 5]},
           "erros": err}

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    def xy(b, r):
        return r * math.sin(math.radians(b)), r * math.cos(math.radians(b))

    fig, axs = plt.subplots(1, 3, figsize=(18, 6.6))
    for ax, (nome, turn) in zip(axs, (("fim anti-horário (volume 0)", 0.0), ("meio curso", 150.0), ("fim horário (volume máximo)", 300.0))):
        for pd in POS["pads"]:
            if pd["ref"] == "RV401":
                dx, dy = pd["x"] - q["x"], pd["y"] - q["y"]
                ax.plot(dx, dy, "o", color="#8a6d3b", ms=7)
                ax.text(dx, dy + 0.7, pd["n"], fontsize=9, ha="center")
        ax.add_patch(plt.Circle((0, 0), 8.0, fill=False, color="#222", lw=1.2))
        b = flat_ccw + turn
        pts = [xy(b + a, 3.0) for a in range(int(math.degrees(math.acos(1.5 / 3.0))), 360 - int(math.degrees(math.acos(1.5 / 3.0))) + 1, 3)]
        ax.fill([p[0] for p in pts], [p[1] for p in pts], color="#c9c9d6", ec="#333")
        fx, fy = xy(b, 1.5)
        ax.annotate("", xy=xy(b, 4.6), xytext=(fx, fy), arrowprops={"arrowstyle": "->", "color": "#b3261e", "lw": 1.6})
        lb = line_ccw + turn
        ax.plot(*zip(xy(lb, 2.8 + 1.2), xy(lb, 7.0)), color="#000", lw=4)
        for i, t in enumerate(ticks):
            ax.plot(*zip(xy(t, 9.3), xy(t, 11.3 if i in (0, 5, 10) else 10.5)), color="#1f5fa8", lw=2)
        ax.set_title("%s\nachatado a %d°, traço a %d°" % (nome, b % 360, lb % 360), fontsize=11)
        ax.set_aspect("equal")
        ax.set_xlim(-12.5, 12.5)
        ax.set_ylim(-12.5, 12.5)
        ax.axis("off")
    fig.suptitle("RV401 visto de cima (fundo do instrumento para cima): eixo em D (cinza, seta = face chata), traço do knob (preto), escala do tampo (azul), terminais (marrom)", fontsize=12)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    V.forcar("conferencia_c7")
    f1 = os.path.join(HERE, "c7_achatado.png")
    f2 = os.path.join(HERE, "conferencia_c7.json")
    fig.savefig(f1, dpi=110)
    json.dump(res, open(f2, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(json.dumps(res, indent=1, ensure_ascii=False))
    if err:
        V.falha("RV401 diverge: " + "; ".join(err))
    V.exige([f1, f2], T0, "conferencia_c7")


if __name__ == "__main__":
    main()
