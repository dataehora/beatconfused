"""eTutti Slim (C2): 3D model BUILT from the dimensioned drawing of the Cellevia LP803040 data sheet (p.3 and p.5). Approved exception (R42SL).

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/modelos/construidos/bateria_LP803040.py  ->  bateria_LP803040.step

From the sheet: 42.5 max (length, PCM included) x 31.0 max (width) x 8.5 max (thickness); PCM at one short end under Kapton tape; two AWG26 UL1007 wires out of that end.
NOT dimensioned in the sheet (assumed for the picture only; the envelope stays the maximum one): pouch length 38.5, edge radius 2.0, PCM zone 29.0 x 4.0 x 5.0 centred at z 4.25.
Local frame: x 0..31, y 0..42.5 (wires leave at y = 42.5), z 0..8.5. The wires are drawn by case/fios_a12.py (their real path in the case).
"""
import os
import sys

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..")))
import verificacao as V  # noqa: E402

W, L, T = 31.0, 42.5, 8.5
POUCH_L, R = 38.5, 2.0


def build():
    pouch = cq.Workplane("XY").box(W, POUCH_L, T, centered=False).edges("|Y").fillet(R)
    pcm = cq.Workplane("XY").box(29.0, L - POUCH_L, 5.0, centered=False).translate((1.0, POUCH_L, T / 2 - 2.5))
    return pouch.union(pcm)


if __name__ == "__main__":
    t0 = V.inicio()
    out = os.path.join(HERE, "bateria_LP803040.step")
    s = build()
    bb = s.val().BoundingBox()
    print("envelope %.2f x %.2f x %.2f mm" % (bb.xlen, bb.ylen, bb.zlen))
    cq.exporters.export(s, out)
    V.exige([out], t0, "bateria_LP803040")
