"""eTutti Slim (R18SL / A9, item 6): the knob, Keychron-Q0-Max style (a low knurled cylinder; the look only), D16 x 8.0, top at z 31.0, with its D-hole for the 6 mm shaft.  CadQuery.

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/case/knob_a9.py   -> case/out/knob_a9_{volume,registros}.{step,stl}, knob_a9_linha.{step,stl}, knob_a9.json

Local frame: axis on z, z = 0 at the knob's bottom face; the D-hole's flat is on the -y side, the indicator line points to +y.  The SAME look on both knobs; they differ only in the depth of the round
counterbore under the D-hole (the round part of the shaft below its flat) and in the roof: VOLUME (C3: Bourns PRS11R-415F: flat 5.0 from z 24.8 to the tip z 29.8) 0.65 mm, REGISTERS (SRBV170501) none.
Printed like the buttons (PA12, MJF).  Convex only: top edge R0.8, bottom edge 0.4 chamfer; 36 knurl flutes (D0.9 grooves at 10 deg), 0.3 mm deep.
Heights (instrument frame, board top z 8.0): PRS11R bushing top 21.8, shaft tip 29.8, flat 5 mm down from the tip;
The registers' line is at local 180 deg too: the Alps drawing (p.141) shows position 1 (terminal 2 = L) with the flat towards terminals 1-5 (-y on the board), turning clockwise.
The volume's indicator line is turned (local 180 deg): the PRS11R's flat at full CCW (datasheet, 30 deg off the terminal axis) puts it at 7 o'clock, 300 deg of travel to 5 o'clock.
 SRBV bushing top 22.5, tip 35.5 uncut, flat from 23.5.
"""
import json
import math
import os
import sys

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..")))
import solido  # noqa: E402
import verificacao as V  # noqa: E402

OUT = os.path.join(HERE, "out")
D, H = 16.0, 8.0
Z_BOT = 24.15                                  # R23SL: 0.5 above the plane (z 23.65); was 23.0 on the A11 lid
Z_BOT_OLD = 23.0                                   # knob bottom: 1.0 above the highest lid point under it (22.0) = 0.5 push travel + 0.5 margin; also 0.5 above the SRBV bushing top 22.5
Z_TOP = Z_BOT + H                              # 31.0 = the highest button (SPEC R18SL item 6)
ROOF = 0.8                                     # the blind D-hole stops 0.8 mm under the top
SHAFT_D, FLAT_ACROSS = 6.0, 4.5
HOLE_D = 6.1
HOLE_FLAT = FLAT_ACROSS - SHAFT_D / 2 + 0.05   # 1.55 from the axis
CB_D = 6.3                                     # round counterbore
RIB_D, RIB_BITE, RIB_LEAD = 0.8, 0.05, 1.0
BITES = {"m00": 0.0, "m08": 0.08, "m15": 0.15}   # C6 review: SLA tolerance is larger than the bite: print three fits of each knob and keep the best
#      # C6: three crush ribs (two on the round, one on the flat) bite 0.05 into the D6 shaft: they hold and centre the knob; they start 1.0 above the bore's mouth
FLUTES, FLUTE_D, FLUTE_DEEP = 36, 0.9, 0.3
LINE_W, LINE_R0, LINE_R1, LINE_DEEP = 0.9, 2.8, 7.0, 0.4
PUSH_TRAVEL = 0.5                              # PRS11R switch travel (0.5 +0.4/-0.3; 0.9 worst case)
LID_TOP_MAX = 23.65                           # highest point of the lid's top surface (case.S, y = 62)
PARTS = {"volume": {"cb": 0.65, "flat_from_z": 24.8, "tip_stock": 29.8, "tip_L15": None, "tip_cut": 29.8, "line_deg": 180.0, "roof": ROOF},   # C3: PRS11R-415F: not cut; line at 7 o'clock at full CCW
         "registros": {"cb": 0.0, "flat_from_z": 23.5, "tip_stock": 35.5, "tip_L15": None, "tip_cut": 31.25, "line_deg": 180.0, "roof": round(Z_TOP - 31.25, 3)}}      # C6: the roof is at the cut tip: pushed home, the knob stops 0.50 above the lid (it was 0.40)


def build(cb, line_deg=90.0, roof=ROOF, bite=RIB_BITE):
    body = cq.Workplane("XY").circle(D / 2).extrude(H)
    body = body.faces(">Z").edges().fillet(0.8)
    body = body.faces("<Z").edges().chamfer(0.4)
    for k in range(FLUTES):
        a = math.radians(k * 360.0 / FLUTES)
        x, y = (D / 2 + FLUTE_D / 2 - FLUTE_DEEP) * math.cos(a), (D / 2 + FLUTE_D / 2 - FLUTE_DEEP) * math.sin(a)
        body = body.cut(cq.Workplane("XY").workplane(offset=-1).center(x, y).circle(FLUTE_D / 2).extrude(H + 2))
    if cb > 0:
        body = body.cut(cq.Workplane("XY").circle(CB_D / 2).extrude(cb))
    dh = cq.Workplane("XY").workplane(offset=cb).circle(HOLE_D / 2).extrude(H - roof - cb)
    dh = dh.cut(cq.Workplane("XY").workplane(offset=cb - 0.1).box(HOLE_D + 2, HOLE_D, H, centered=(True, False, False)).translate((0, -HOLE_FLAT - HOLE_D, 0)))
    body = body.cut(dh)
    z0, z1 = cb + RIB_LEAD, H - roof
    for ang, r in ((30.0, SHAFT_D / 2), (150.0, SHAFT_D / 2), (270.0, FLAT_ACROSS - SHAFT_D / 2)):
        c = r - bite + RIB_D / 2
        a = math.radians(ang)
        body = body.union(cq.Workplane("XY").workplane(offset=z0).center(c * math.cos(a), c * math.sin(a)).circle(RIB_D / 2).extrude(z1 - z0))
    ln = cq.Workplane("XY").workplane(offset=H - LINE_DEEP).rect(LINE_R1 - LINE_R0, LINE_W, centered=(False, True)).extrude(LINE_DEEP + 0.5)
    ln = ln.translate((LINE_R0, 0, 0)).rotate((0, 0, 0), (0, 0, 1), line_deg)
    inlay = cq.Workplane("XY").workplane(offset=H - LINE_DEEP).rect(LINE_R1 - LINE_R0, LINE_W, centered=(False, True)).extrude(LINE_DEEP).translate((LINE_R0, 0, 0)).rotate((0, 0, 0), (0, 0, 1), line_deg)
    return body.cut(ln), inlay


def export(name, wp, printed=True):
    if printed:                                                   # R54SL: a printed file is ONE closed solid, or the export stops
        return solido.exporta(wp, os.path.join(OUT, name), name, tolerance=0.03)
    cq.exporters.export(wp, os.path.join(OUT, name + ".step"))
    cq.exporters.export(wp, os.path.join(OUT, name + ".stl"), tolerance=0.03, angularTolerance=0.1)


def main():
    T0 = V.inicio()
    nums = {"revisao": "R48SL/C6", "estilo": "Keychron Q0 Max (so a aparencia): cilindro baixo serrilhado", "d_mm": D, "altura_mm": H, "z_base": Z_BOT, "z_topo": Z_TOP, "teto_mm": ROOF,
            "serrilha": {"estrias": FLUTES, "d": FLUTE_D, "fundo_mm": FLUTE_DEEP}, "folga_ao_botao_mais_alto_mm": round(32.35 - Z_TOP, 2),
            "folga_ao_tampo_em_repouso_mm": round(Z_BOT - LID_TOP_MAX, 3), "volume_apertado_folga_ao_fundo_do_rebaixo_mm": round(Z_BOT - PUSH_TRAVEL - (LID_TOP_MAX - 0.6), 3), "curso_da_chave_mm": PUSH_TRAVEL,
            "furo": {"d": HOLE_D, "chato_a_partir_do_eixo": HOLE_FLAT, "fundo_redondo_d": CB_D}, "pecas": {}}
    out_ok = []
    for nm, pr in PARTS.items():
        body, inlay = build(pr["cb"], pr["line_deg"], pr["roof"])
        if not (body.val().isValid() and inlay.val().isValid()):
            V.falha("knob %s invalido" % nm)
        out_ok.append((nm, body, inlay, pr))
    V.forcar("knob_a9")
    for nm, body, inlay, pr in out_ok:
        export("knob_a9_" + nm, body)
        hole_top = round(Z_TOP - pr["roof"], 3)
        d = {"contrabore_redondo_mm": pr["cb"], "teto_mm": pr["roof"], "nervuras": {"n": 3, "d": RIB_D, "interferencia_mm": RIB_BITE, "comecam_acima_da_boca_mm": RIB_LEAD},
             "folga_ao_tampo_com_o_knob_no_fundo_mm": 0.5 if nm == "registros" else None, "chato_do_eixo_comeca_z": pr["flat_from_z"], "ponta_do_eixo_sem_cortar_z": pr["tip_stock"], "ponta_cortada_z": pr["tip_cut"],
             "corte_do_eixo_mm": round(pr["tip_stock"] - pr["tip_cut"], 2), "furo_cego_ate_z": hole_top, "folga_ponta_ao_teto_mm": round(hole_top - pr["tip_cut"], 2),
             "encaixe_do_chato_mm": round(pr["tip_cut"] - max(pr["flat_from_z"], Z_BOT + pr["cb"]), 2), "volume_mm3": round(body.val().Volume(), 1)}
        if pr["tip_L15"]:
            d["variante_L1_15_encomenda_especial"] = {"ponta_z": pr["tip_L15"], "chato_comeca_z": pr["tip_L15"] - 10.0, "corte_mm": 0,
                                                      "encaixe_do_chato_mm": round(pr["tip_L15"] - (Z_BOT + 0.5), 2), "contrabore_mm": 0.5}
        nums["pecas"][nm] = d
    for nm, pr in PARTS.items():
        for tag, bite in BITES.items():
            body = build(pr["cb"], pr["line_deg"], pr["roof"], bite)[0]
            if not body.val().isValid():
                V.falha("knob %s %s invalido" % (nm, tag))
            export("knob_a9_%s_%s" % (nm, tag), body)
    export("knob_a9_linha", out_ok[1][2], printed=False)              # the white line is paint: not a printed part
    export("knob_a9_linha_volume", out_ok[0][2], printed=False)
    json.dump(nums, open(os.path.join(OUT, "knob_a9.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(json.dumps(nums, indent=1, ensure_ascii=False))
    V.exige([os.path.join(OUT, n) for n in ("knob_a9_volume.step", "knob_a9_registros.step", "knob_a9_linha.step", "knob_a9_linha_volume.step", "knob_a9.json")], T0, "knob_a9")


if __name__ == "__main__":
    main()
