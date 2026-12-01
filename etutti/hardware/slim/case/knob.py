"""eTutti Slim (R17SL item 4 / A8): the OWN knob, Nord-style (black, white indicator line), D15 x 7.5, D-hole for the 6 mm shaft.  CadQuery.

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/case/knob.py   -> case/out/knob_corpo.{step,stl}, knob_linha.{step,stl}, knob.json

Local frame: axis on z, z = 0 at the knob's bottom face; the D-hole's flat is on the -y side (the shaft's flat faces -y), the white line points to +y (see ANGLE_LINE).
The same knob is used on both parts (SRBV170501 registers and RK09L1140A2U volume): both have a D6 shaft with the flat 4.5 across (Alps drawing, detail "a": D6, 4.5) and the flat
starts at z 23.5 on both once cut to the tip z 29.1 (uncut L = 20: tip 35.5, flat 12 mm).  The knob's bottom is z 23.0 (0.5 above the 22.5 bushing top).
Printed like the buttons (PA12, MJF).  Convex only: the top edge has a R1.0 fillet, the bottom edge 0.4 chamfer, nothing sharp where the hand rests.
"""
import json
import math
import os
import sys

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..")))
import case as C  # noqa: E402
import verificacao as V  # noqa: E402

OUT = os.path.join(HERE, "out")
D, H = C.KNOB_D, C.KNOB_H                      # 15.0 x 7.5
SHAFT_D = 6.0
FLAT_ACROSS = 4.5                              # Alps: D6 with 4.5 across the flat -> the flat is 1.5 from the axis
HOLE_D = 6.1                                   # +0.1 (push fit in PA12; MJF +-0.3 on a hole this size: a RISK, plan B = M2 grub screw, see FIT_CHECK A8)
HOLE_FLAT = FLAT_ACROSS - SHAFT_D / 2 + 0.05    # 1.55 from the axis
SKIRT_RECESS = (6.3, 0.8)                      # round part of the hole at the bottom: the shaft is round (D6) up to z 23.5 (0.5 above the knob's bottom) -> D6.3 x 0.8 deep
HOLE_TOP = 6.3                                 # blind hole depth from the bottom (z 23.0 .. 29.3): roof 1.2 mm
LINE_W, LINE_R0, LINE_R1, LINE_DEEP = 0.9, 2.6, 6.9, 0.4     # white line (inlay): width, from r, to r, depth in the top
ANGLE_LINE = 90.0                              # degrees from +x (the line points to +y when the flat is on -y)


def build():
    body = cq.Workplane("XY").circle(D / 2).extrude(H)
    body = body.faces(">Z").edges().fillet(1.0)
    body = body.faces("<Z").edges().chamfer(0.4)
    # round counterbore, then the D-hole above it
    body = body.cut(cq.Workplane("XY").circle(SKIRT_RECESS[0] / 2).extrude(SKIRT_RECESS[1]))
    dh = cq.Workplane("XY").circle(HOLE_D / 2).extrude(HOLE_TOP)
    dh = dh.cut(cq.Workplane("XY").box(HOLE_D + 2, HOLE_D, HOLE_TOP + 2, centered=(True, False, False)).translate((0, -HOLE_FLAT - HOLE_D, -1)))
    body = body.cut(dh)
    # line recess + inlay
    a = math.radians(ANGLE_LINE)
    ln = cq.Workplane("XY").workplane(offset=H - LINE_DEEP).rect(LINE_R1 - LINE_R0, LINE_W, centered=(False, True)).extrude(LINE_DEEP + 0.5)
    ln = ln.translate((LINE_R0, 0, 0)).rotate((0, 0, 0), (0, 0, 1), ANGLE_LINE)
    body = body.cut(ln)
    inlay = cq.Workplane("XY").workplane(offset=H - LINE_DEEP).rect(LINE_R1 - LINE_R0, LINE_W, centered=(False, True)).extrude(LINE_DEEP)
    inlay = inlay.translate((LINE_R0, 0, 0)).rotate((0, 0, 0), (0, 0, 1), ANGLE_LINE)
    return body, inlay


def export(name, wp):
    cq.exporters.export(wp, os.path.join(OUT, name + ".step"))
    cq.exporters.export(wp, os.path.join(OUT, name + ".stl"), tolerance=0.03, angularTolerance=0.1)


def main():
    T0 = V.inicio()
    body, inlay = build()
    if not (body.val().isValid() and inlay.val().isValid()):
        V.falha("knob invalido")
    V.forcar("knob")
    export("knob_corpo", body)
    export("knob_linha", inlay)
    bb = body.val().BoundingBox()
    zk, zt = C.KNOB_Z, C.KNOB_Z + H
    nums = {"d_mm": D, "altura_mm": H, "z_base": zk, "z_topo": zt, "folga_ao_botao_mais_alto_mm": round(31.0 - zt, 2),
            "furo": {"d": HOLE_D, "chato_a_partir_do_eixo": HOLE_FLAT, "profundidade": HOLE_TOP, "fundo_redondo_d": SKIRT_RECESS[0], "fundo_redondo_prof": SKIRT_RECESS[1], "teto_mm": round(H - HOLE_TOP, 2)},
            "eixo_cortado": {"ponta_z": C.SHAFT_TIP_Z, "chato_comeca_z": 23.5, "chato_restante_mm": round(C.SHAFT_TIP_Z - 23.5, 2), "chato_encaixado_mm": round(C.SHAFT_TIP_Z - (zk + SKIRT_RECESS[1]), 2),
                            "folga_ponta_ao_fundo_do_furo_mm": round(zk + HOLE_TOP - C.SHAFT_TIP_Z, 2)},
            "corte_SRBV170501_mm": round(35.5 - C.SHAFT_TIP_Z, 2), "corte_RK09L1140A2U_mm": round(35.45 - C.SHAFT_TIP_Z, 2),
            "volume_mm3": round(body.val().Volume(), 1), "caixa": [round(bb.xlen, 2), round(bb.ylen, 2), round(bb.zlen, 2)]}
    json.dump(nums, open(os.path.join(OUT, "knob.json"), "w", encoding="utf-8"), indent=1)
    print(json.dumps(nums, indent=1))
    V.exige([os.path.join(OUT, n) for n in ("knob_corpo.step", "knob_corpo.stl", "knob_linha.step", "knob_linha.stl", "knob.json")], T0, "knob")


if __name__ == "__main__":
    main()
