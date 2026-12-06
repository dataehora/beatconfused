"""B3e: the new locked reference = ref_b3d with the USB / crystal copper of the equalised board. KiCad python.  ref_b3e.py <equalised board>"""
import os
import shutil
import sys

import pcbnew

import confere_travados as CT

K = os.path.join(CT.HERE, "kicad")
b = pcbnew.LoadBoard(os.path.join(K, "ref_b3d.kicad_pcb"))
print("removed %d, copied %d" % CT.restaura(b, sys.argv[1]))
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(os.path.join(K, "ref_b3e.kicad_pcb"), b)
for e in (".kicad_pro", ".kicad_dru"):
    shutil.copy2(os.path.join(K, "ref_b3d" + e), os.path.join(K, "ref_b3e" + e))
