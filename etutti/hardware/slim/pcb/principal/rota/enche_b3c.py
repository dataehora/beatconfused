"""B3c helper: fills every zone of a board and writes <name>_cheio.kicad_pcb (the file the DRC reads). KiCad python.

    python etutti/hardware/slim/rodar_verificado.py --arquivos <name>_cheio.kicad_pcb -- "C:/Program Files/KiCad/10.0/bin/python.exe" etutti/hardware/slim/pcb/principal/rota/enche_b3c.py <board.kicad_pcb>
"""
import os
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "..")))
import verificacao as V  # noqa: E402

T0 = V.inicio()
src = sys.argv[1]
out = src.replace(".kicad_pcb", "_cheio.kicad_pcb")
b = pcbnew.LoadBoard(src)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(out, b)
V.exige([out], T0, "enche_b3c")
print("PLACA VERIFICADA: %s | gravada %s" % (os.path.normpath(out), V.data(out)))
