"""C3 step 1 (KiCad python): every non-passive footprint of both boards in its own frame as seen from the side it is mounted on (bottom parts un-mirrored),
y DOWN, mm: pad number, centre, size, drill, layers, net, pin function. -> pads.json  (usage: dump.py [saida.json])"""
import json, os, sys
import pcbnew
HERE = os.path.dirname(os.path.abspath(__file__))
SLIM = os.path.dirname(os.path.dirname(HERE))
MM = pcbnew.ToMM
SKIP = ("C_0402", "C_0805", "R_0402", "L_0603")
out = {}
for board, path in (("principal", "pcb/kicad_principal/slim_principal.kicad_pcb"), ("regua", "pcb/kicad_regua/slim_regua.kicad_pcb")):
    b = pcbnew.LoadBoard(os.path.join(SLIM, path))
    for f in sorted(b.GetFootprints(), key=lambda f: f.GetReference()):
        name = str(f.GetFPID().GetLibItemName())
        if name.startswith(SKIP) or name.startswith("MountingHole"):
            continue
        flipped, ang = f.IsFlipped(), f.GetOrientationDegrees()
        pads = []
        for p in f.Pads():
            r = p.GetFPRelativePosition()
            x, y = MM(r.x), MM(r.y) * (-1 if flipped else 1)
            s = p.GetSize()
            d = p.GetDrillSize()
            pads.append({"n": p.GetNumber(), "x": round(x, 3), "y": round(y, 3), "w": round(MM(s.x), 3), "h": round(MM(s.y), 3),
                         "rot": round((p.GetOrientationDegrees() - ang) % 180, 1), "drill": [round(MM(d.x), 3), round(MM(d.y), 3)],
                         "npth": p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH, "paste": p.IsOnLayer(pcbnew.F_Paste) or p.IsOnLayer(pcbnew.B_Paste),
                         "net": p.GetNetname(), "fn": p.GetPinFunction()})
        out["%s:%s" % (board, f.GetReference())] = {"fp": name, "value": f.GetValue(), "lcsc": f.GetFieldText("LCSC") if f.HasField("LCSC") else "",
                                                     "bottom": flipped, "pos": [round(MM(f.GetPosition().x), 3), round(MM(f.GetPosition().y), 3)], "ang": ang, "pads": pads}
J = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "pads.json")
json.dump(out, open(J, "w"), indent=0)
print(len(out), "footprints ->", J)
