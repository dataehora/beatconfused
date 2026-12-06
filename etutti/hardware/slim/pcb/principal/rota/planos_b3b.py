"""Session B3b (SPEC R32SL 8.23), steps 4-5: the planes and the crystal guard on the board with USB + crystals (derived from planos_b3.py; the board is written UNFILLED for the DSN and FILLED for the DRC): the planes and the crystal guard, then the final board. KiCad python.

    python etutti/hardware/slim/rodar_verificado.py --arquivos etutti/hardware/slim/pcb/principal/rota/kicad/b3/slim_principal.kicad_pcb -- \
        "C:/Program Files/KiCad/10.0/bin/python.exe" etutti/hardware/slim/pcb/principal/rota/planos_b3.py

Reads kicad/b3/rotas_b3.kicad_pcb (usb_b3.py, then roteia_b3.py), writes kicad/b3/slim_principal.kicad_pcb (the board the DRC reads):
  * In2.Cu: GND pour over the whole outline (the reference of the B.Cu escape and of the USB pair);
  * In1.Cu: +3V3 pour over the whole outline (VDD_SOC has no plane: its vias are joined by track in roteia_b3.py);
  * B.Cu: a GND guard pour round the two crystals and their load capacitors (priority above the others, it only fills what is free);
then fills every zone.
"""
import json
import os
import shutil
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
SLIM = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, SLIM)
import verificacao as V  # noqa: E402

T0 = V.inicio()
V.forcar("planos_b3b")
B3 = os.path.join(HERE, "kicad", "b3")
B3B = os.path.join(HERE, "kicad", "b3b")
SRC = os.environ.get("R_SRC", os.path.join(B3B, "cristais.kicad_pcb"))
OUT = os.environ.get("R_DST", os.path.join(B3B, "planos.kicad_pcb"))
M = pcbnew.FromMM
mm = pcbnew.ToMM

b = pcbnew.LoadBoard(SRC)
ol = pcbnew.SHAPE_POLY_SET()
b.GetBoardPolygonOutlines(ol, True)


def pour(layer, net, name, prio, poly=None):
    z = pcbnew.ZONE(b)
    z.SetLayer(layer)
    z.SetNet(b.FindNet(net))
    z.SetZoneName(name)
    z.SetAssignedPriority(prio)
    z.SetMinThickness(M(0.2))
    z.SetLocalClearance(M(0.2))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(M(0.2))
    z.SetThermalReliefSpokeWidth(M(0.25))
    if poly is None:
        o = z.Outline()
        o.NewOutline()
        ch = ol.Outline(0)
        for i in range(ch.PointCount()):
            q = ch.CPoint(i)
            o.Append(q.x, q.y)      # plain points: copying the SHAPE_POLY_SET (it carries arc data) crashes SaveBoard
    else:
        o = z.Outline()
        o.NewOutline()
        for x, y in poly:
            o.Append(M(x), M(y))
    b.Add(z)
    return z


pour(pcbnew.In2_Cu, "GND", "GND In2", 0)
pour(pcbnew.In1_Cu, "+3V3", "3V3 In1", 0)
# guard: x 146.0..158.5, y 53.8..60.0 round Y101 (154-156, 56-59), Y102 (147.8-150.2, 58) and C120..C123 (y 54.5-56); only what the tracks leave free
pour(pcbnew.B_Cu, "GND", "Guarda cristais", 5, [(146.0, 53.8), (158.5, 53.8), (158.5, 60.0), (146.0, 60.0)])
pcbnew.SaveBoard(OUT, b)                       # unfilled: what the DSN export reads
filler = pcbnew.ZONE_FILLER(b)
filler.Fill(b.Zones())
OUTF = OUT.replace(".kicad_pcb", "_cheio.kicad_pcb")
pcbnew.SaveBoard(OUTF, b)
V.exige([OUT, OUTF], T0, "planos_b3b")
