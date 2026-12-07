"""C3 review finding: J202 (battery wires) had no polarity mark. Writes "+" at pad 1 (VBAT) and "-" at pad 2 (GND) on B.SilkS of the official board, as board lines
(text edit: nothing else changes). Idempotent: replaces the lines of a previous run."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import verificacao as V  # noqa: E402

PCB = os.path.join(HERE, "..", "kicad_principal", "slim_principal.kicad_pcb")
Y = 44.5 + 3.4                      # J202 pads 3 x 4 at (128; 44.5) = VBAT and (132; 44.5) = GND
H = 0.9                             # half length of a stroke
LINES = [(128 - H, Y, 128 + H, Y), (128, Y - H, 128, Y + H), (132 - H, Y, 132 + H, Y)]
T0 = V.inicio()
t = open(PCB, encoding="utf-8", newline="").read()
nl = "\r\n" if "\r\n" in t else "\n"
t = t.replace("\r\n", "\n")
OLD = re.compile(r'\t\(gr_line\n(?:\t\t[^\n]*\n)*?\t\t\(uuid "c3a00000-[0-9a-f-]+"\)\n\t\)\n')
t = OLD.sub("", t)
add = "".join('\t(gr_line\n\t\t(start %.4f %.4f)\n\t\t(end %.4f %.4f)\n\t\t(stroke\n\t\t\t(width 0.3)\n\t\t\t(type solid)\n\t\t)\n\t\t(layer "B.SilkS")\n'
              '\t\t(uuid "c3a00000-0000-4000-8000-00000000000%d")\n\t)\n' % (line + (i,)) for i, line in enumerate(LINES))
end = t.rstrip().rfind(")")
t = t[:end] + add + t[end:]
open(PCB, "w", encoding="utf-8", newline=nl).write(t)
print("linhas de polaridade:", t.count("c3a00000-"), "em y", Y)
V.exige([PCB], T0, "silk_j202_c3")
