"""C8 step 2 (R52SL): main board 1.6 mm, JLC04161H-7628, ENIG. Text edit of the board file only: the general thickness and a stack-up block.
No footprint, track, via or zone is touched (checked: the file without those two edits is byte-identical to the input).
Stack-up read on 12 Dec 2026 at https://jlcpcb.com/impedance (4 layers, 1.6 mm, 1 oz outer / 0.5 oz inner).
    python etutti/hardware/slim/pcb/principal/espessura_c8.py"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "rota_b4"))
from comum import V  # noqa: E402

PCB = os.path.join(HERE, "..", "kicad_principal", "slim_principal.kicad_pcb")
L = [("F.SilkS", '(type "Top Silk Screen")'), ("F.Paste", '(type "Top Solder Paste")'), ("F.Mask", '(type "Top Solder Mask") (thickness 0.01)'),
     ("F.Cu", '(type "copper") (thickness 0.035)'),
     ("dielectric 1", '(type "prepreg") (thickness 0.2104) (material "7628") (epsilon_r 4.4) (loss_tangent 0.02)'),
     ("In1.Cu", '(type "copper") (thickness 0.0152)'),
     ("dielectric 2", '(type "core") (thickness 1.065) (material "FR4") (epsilon_r 4.6) (loss_tangent 0.02)'),
     ("In2.Cu", '(type "copper") (thickness 0.0152)'),
     ("dielectric 3", '(type "prepreg") (thickness 0.2104) (material "7628") (epsilon_r 4.4) (loss_tangent 0.02)'),
     ("B.Cu", '(type "copper") (thickness 0.035)'),
     ("B.Mask", '(type "Bottom Solder Mask") (thickness 0.01)'), ("B.Paste", '(type "Bottom Solder Paste")'), ("B.SilkS", '(type "Bottom Silk Screen")')]
BLOCO = "\t\t(stackup\n" + "".join('\t\t\t(layer "%s" %s)\n' % x for x in L) + '\t\t\t(copper_finish "ENIG")\n\t\t\t(dielectric_constraints no)\n\t\t)\n'

T0 = V.inicio()
orig = open(PCB, encoding="utf-8", newline="").read()
nl = "\r\n" if "\r\n" in orig else "\n"
txt = orig.replace("\r\n", "\n")
base = re.sub(r"\t\t\(stackup\n.*?\n\t\t\)\n", "", txt, flags=re.S)          # idempotent: drop a block written by an earlier run
base = base.replace("(thickness 1.6)", "(thickness 1.2)", 1) if "(thickness 1.6)" in base[:200] else base
if base.count("\t(setup\n") != 1 or "(thickness 1.2)" not in base[:200]:
    V.falha("o cabecalho da placa nao e o esperado")
new = base.replace("(thickness 1.2)", "(thickness 1.6)", 1).replace("\t(setup\n", "\t(setup\n" + BLOCO, 1)
if new.replace(BLOCO, "", 1).replace("(thickness 1.6)", "(thickness 1.2)", 1) != base:
    V.falha("a edicao mudou mais que o empilhamento")
open(PCB, "w", encoding="utf-8", newline="").write(new.replace("\n", nl))
soma = 2 * (0.035 + 0.2104 + 0.0152) + 1.065
print("cobre + dieletricos: %.4f mm (nominal 1,6); resto do arquivo identico" % soma)
V.exige([PCB], T0, "espessura_c8")
