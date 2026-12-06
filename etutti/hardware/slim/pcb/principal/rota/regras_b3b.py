"""Session B3b: the rules of the B3b boards = the B3 rules (escape_b3.py) with two USB changes, written to kicad/b3b/slim_principal.kicad_dru (+ the .kicad_pro). Plain python.

  * "USB: so na B.Cu" now allows the one F.Cu hop of D+ (swap of sides, usb_b3b.py) inside the rule area 'Troca USB';
  * the pair gap rule keeps its MIN (0.15) but loses its MAX: the fan-outs (0.26 at J201), the hop and the swap are not coupled at 0.15 and KiCad flags every uncoupled stretch.
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
B3 = os.path.join(HERE, "kicad", "b3")
B3B = os.path.join(HERE, "kicad", "b3b")
os.makedirs(B3B, exist_ok=True)
t = open(os.path.join(B3, "slim_principal.kicad_dru"), encoding="utf-8").read()
reps = [
    ("""(rule "USB: so na B.Cu"
    (condition "A.Type == 'track' && A.NetClass == 'USB' && A.Layer != 'B.Cu'")""",
     """(rule "USB: so na B.Cu (salvo o salto de troca de lado)"
    (condition "A.Type == 'track' && A.NetClass == 'USB' && A.Layer != 'B.Cu' && !A.insideArea('Troca USB')")"""),
    ("(constraint diff_pair_gap (min 0.15mm) (max 0.15mm))", "(constraint diff_pair_gap (min 0.15mm))"),
]
for a, b in reps:
    if a not in t:
        raise SystemExit("regras do B3 mudaram: " + a[:40])
    t = t.replace(a, b)
open(os.path.join(B3B, "slim_principal.kicad_dru"), "w", encoding="utf-8").write(t)
shutil.copy2(os.path.join(B3, "escape_b3.kicad_pro"), os.path.join(B3B, "slim_principal.kicad_pro"))
print("regras escritas em", B3B)
