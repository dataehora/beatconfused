"""C0: the new locked reference = ref_b3e with R102 / Y101 of C0 and the locked (USB + crystal) copper of the corrected routed board. KiCad python.  ref_c0.py"""
import os
import shutil

import pcbnew

import c0_cristais as C0
import confere_travados as CT

K = os.path.join(CT.HERE, "kicad")
b = pcbnew.LoadBoard(os.path.join(K, "ref_b3e.kicad_pcb"))
b.FindFootprintByReference("R102").SetPosition(C0.P(*C0.NEW_R102))
print("removed %d, copied %d" % CT.restaura(b, os.path.join(K, "slim_principal_roteada.kicad_pcb")))
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(os.path.join(K, "ref_c0.kicad_pcb"), b)
for e in (".kicad_pro", ".kicad_dru"):
    shutil.copy2(os.path.join(K, "ref_b3e" + e), os.path.join(K, "ref_c0" + e))
