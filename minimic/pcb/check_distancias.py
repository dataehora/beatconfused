"""Liebling (E4b): distances (mm, in the plane) of the parts that must stay together, on a placed board.

    "C:/Program Files/KiCad/10.0/bin/python.exe" minimic/pcb/check_distancias.py v1|v2|v2_tssop
"""
import json
import math
import os
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
tag = sys.argv[1]
b = pcbnew.LoadBoard(os.path.join(HERE, "kicad", "liebling_%s.kicad_pcb" % tag))
fps = {f.GetReference(): f for f in b.GetFootprints()}


def pad(ref, n):
    for p in fps[ref].Pads():
        if p.GetNumber() == n:
            return (pcbnew.ToMM(p.GetPosition().x), pcbnew.ToMM(p.GetPosition().y))


T = {}
for i, pin in enumerate((1, 11, 20, 30, 38, 45, 6, 23, 39, 44, 53)):
    T["C%d" % (101 + i)] = ("U1", str(pin), "1")
T.update({"C112": ("U2", "8", "1"), "C115": ("U1", "49", "1"), "C116": ("U1", "50", "1"), "C117": ("U1", "46", "1"),
          "R101": ("U1", "46", "2"), "C113": ("Y1", "1", "1"), "C114": ("Y1", "3", "1"), "R102": ("U1", "22", "1"),
          "R103": ("U1", "60", "1"), "R202": ("J1", "A6", "1"), "R203": ("J1", "A7", "1"), "R201": ("J1", "A5", "1"),
          "U6": ("J1", "A6", "1"), "U3": ("J1", "A4", "3"), "C201": ("U3", "3", "1"), "C202": ("U3", "2", "1")})
out = {}
for r, (ic, pn, mypad) in T.items():
    a, c = pad(r, mypad), pad(ic, pn)
    out[r] = (ic + "." + pn, round(math.hypot(a[0] - c[0], a[1] - c[1]), 1), "B" if fps[r].IsFlipped() else "T")
print("\n".join("%-5s -> %-8s %5.1f mm  (%s)" % (r, v[0], v[1], v[2]) for r, v in out.items()))
y1, u1 = fps["Y1"].GetPosition(), fps["U1"].GetPosition()
print("Y1 a U1: %.1f mm" % math.hypot(pcbnew.ToMM(y1.x - u1.x), pcbnew.ToMM(y1.y - u1.y)))
decap = [v[1] for k, v in out.items() if k.startswith("C1") and k not in ("C112", "C113", "C114")]
print("desacopladores do U1: max %.1f mm, media %.1f mm" % (max(decap), sum(decap) / len(decap)))
json.dump(out, open(os.path.join(HERE, "build", "distancias_%s.json" % tag), "w"), indent=1)
