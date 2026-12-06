"""Session B3c (R33SL item 1a): DRC rules with the 0.45 / 0.20 reserve via allowed everywhere (kicad/b3b/slim_principal_c.kicad_dru). Plain python.
drc_b3b.py uses it when the environment variable DRU_C=1 is set. Everything else is the B3b rule file."""
import os
H = os.path.dirname(os.path.abspath(__file__))
t = open(os.path.join(H, "kicad", "b3b", "slim_principal.kicad_dru"), encoding="utf-8").read()
a = """(rule "Vias 0,50 / furo 0,30 (fora da zona de escape)"
    (condition "A.Type == 'via' && !A.insideArea('Zona escape')")
    (constraint via_diameter (min 0.5mm))
    (constraint hole_size (min 0.3mm)))"""
b = """(rule "B3c (a): via 0,45 / furo 0,20 em toda a placa (JLCPCB 4 camadas, sem custo extra)"
    (condition "A.Type == 'via' && !A.insideArea('Zona escape')")
    (constraint via_diameter (min 0.45mm))
    (constraint hole_size (min 0.2mm)))"""
assert a in t
open(os.path.join(H, "kicad", "b3b", "slim_principal_c.kicad_dru"), "w", encoding="utf-8").write(t.replace(a, b))
print("ok")
