"""B4: no footprint of the main board moved against the placement approved at gate P (origin/main before B4). KiCad python.

    "C:/Program Files/KiCad/10.0/bin/python.exe" etutti/hardware/slim/pcb/principal/confere_pecas_b4.py [other_board.kicad_pcb]
"""
import os
import subprocess
import sys
import tempfile

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", "..", "..", ".."))
GATE = "a6eb44d:etutti/hardware/slim/pcb/kicad_principal/slim_principal.kicad_pcb"
PCB = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "kicad_principal", "slim_principal.kicad_pcb")


def state(path):
    b = pcbnew.LoadBoard(path)
    out = {}
    for f in b.GetFootprints():
        out[f.GetReference()] = (f.GetPosition().x, f.GetPosition().y, round(f.GetOrientationDegrees(), 3), f.IsFlipped(),
                                 tuple(sorted((p.GetNumber(), p.GetPosition().x, p.GetPosition().y, p.GetNetname()) for p in f.Pads())))
    return out


tmp = os.path.join(tempfile.mkdtemp(), "gate.kicad_pcb")
open(tmp, "wb").write(subprocess.run(["git", "show", GATE], cwd=ROOT, capture_output=True, check=True).stdout)
a, b = state(tmp), state(PCB)
bad = [r for r in sorted(set(a) | set(b)) if a.get(r) != b.get(r)]
print("%d pecas no portao P, %d agora, %d diferentes: %s" % (len(a), len(b), len(bad), bad))
sys.exit(1 if bad else 0)
