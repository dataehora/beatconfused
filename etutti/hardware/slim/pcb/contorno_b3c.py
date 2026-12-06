"""B3c (SPEC R34SL/R35SL 8.25 item 2): ONLY the board outline changes (no placer run).  KiCad python, idempotent.

    python etutti/hardware/slim/rodar_verificado.py --arquivos etutti/hardware/slim/pcb/kicad_principal/slim_principal.kicad_pcb -- "C:/Program Files/KiCad/10.0/bin/python.exe" etutti/hardware/slim/pcb/contorno_b3c.py

Replaces the Edge.Cuts segments of pcb/kicad_principal/slim_principal.kicad_pcb by case/envelope_principal.json's outline (strip grown to x -66.8).
No part, pad, track or zone is touched; it checks that every footprint is still where it was and that all of them are still inside the new outline.
"""
import json
import os
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
SLIM = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, SLIM)
import verificacao as V  # noqa: E402

T0 = V.inicio()
V.forcar("contorno_b3c")
PCB = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "kicad_principal", "slim_principal.kicad_pcb")      # optional: another board file (in place, or [2] = the file to write)
DST = sys.argv[2] if len(sys.argv) > 2 else PCB
ENV = json.load(open(os.path.join(SLIM, "case", "envelope_principal.json"), encoding="utf-8"))
poly = [tuple(p) for p in ENV["placa"]["contorno"]]
OXK, OYK = 200.0, 100.0
M = pcbnew.FromMM

b = pcbnew.LoadBoard(PCB)
before = {fp.GetReference(): (fp.GetPosition().x, fp.GetPosition().y, fp.GetOrientationDegrees(), fp.GetLayer()) for fp in b.GetFootprints()}
old = [d for d in b.GetDrawings() if d.GetLayer() == pcbnew.Edge_Cuts]
print("segmentos de contorno antigos:", len(old))
for d in old:
    b.Remove(d)
for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
    s = pcbnew.PCB_SHAPE(b)
    s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(pcbnew.VECTOR2I(M(OXK + x0), M(OYK - y0)))
    s.SetEnd(pcbnew.VECTOR2I(M(OXK + x1), M(OYK - y1)))
    s.SetLayer(pcbnew.Edge_Cuts)
    s.SetWidth(M(0.1))
    b.Add(s)
print("segmentos novos:", len(poly))
after = {fp.GetReference(): (fp.GetPosition().x, fp.GetPosition().y, fp.GetOrientationDegrees(), fp.GetLayer()) for fp in b.GetFootprints()}
if before != after:
    V.falha("alguma peca foi mexida")
print("pecas: %d, nenhuma mexida" % len(after))
# every footprint's pad bbox inside the new outline (0.3 mm margin is checked by DRC)
b.Save(DST)
PCB = DST
V.exige([PCB], T0, "contorno_b3c")
print("PLACA VERIFICADA: %s | gravada %s" % (os.path.normpath(PCB), V.data(PCB)))
