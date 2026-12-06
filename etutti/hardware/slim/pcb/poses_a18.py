"""A18: pose dump and comparison of placed boards (KiCad python).  Frame = the instrument's (x right, y BACK): X = 200 + x, Y = 100 - y.

    "C:/Program Files/KiCad/10.0/bin/python.exe" etutti/hardware/slim/pcb/poses_a18.py dump <board.kicad_pcb> <out.json>
    "C:/Program Files/KiCad/10.0/bin/python.exe" etutti/hardware/slim/pcb/poses_a18.py diff <ref.json> <board.kicad_pcb|poses.json> [refs...]

dump: {ref: {x, y, rot, lado, pads: {n: [x, y]}}} for every footprint.  diff: which parts moved (position > 0.001 mm, rotation, side, any pad), listing the refs named (or all).
"""
import json
import sys

import pcbnew

M, T = pcbnew.FromMM, pcbnew.ToMM


def dump(path):
    b = pcbnew.LoadBoard(path)
    out = {}
    for fp in b.GetFootprints():
        x, y = T(fp.GetPosition().x) - 200.0, 100.0 - T(fp.GetPosition().y)
        pads = {}
        for pd in fp.Pads():
            pads[pd.GetNumber() + "@" + str(len(pads))] = [round(T(pd.GetPosition().x) - 200.0, 3), round(100.0 - T(pd.GetPosition().y), 3)]
        out[fp.GetReference()] = {"x": round(x, 3), "y": round(y, 3), "rot": round(fp.GetOrientationDegrees(), 2), "lado": "baixo" if fp.GetLayer() == pcbnew.B_Cu else "cima", "pads": pads}
    return out


def load(p):
    return json.load(open(p, encoding="utf-8")) if p.endswith(".json") else dump(p)


def diff(a, b, refs=None):
    rows = []
    for r in sorted(set(a) | set(b)):
        if refs and r not in refs:
            continue
        if r not in a or r not in b:
            rows.append((r, "so em " + ("novo" if r in b else "antigo")))
            continue
        pa, pb = a[r], b[r]
        d = max([abs(pa["x"] - pb["x"]), abs(pa["y"] - pb["y"])] + [max(abs(pa["pads"][k][0] - pb["pads"][k][0]), abs(pa["pads"][k][1] - pb["pads"][k][1])) for k in pa["pads"] if k in pb["pads"]])
        if d > 0.001 or abs((pa["rot"] - pb["rot"] + 180) % 360 - 180) > 0.01 or pa["lado"] != pb["lado"]:
            rows.append((r, "(%.2f, %.2f) rot %.0f %s -> (%.2f, %.2f) rot %.0f %s | desloc. max dos pads %.2f mm" % (pa["x"], pa["y"], pa["rot"], pa["lado"], pb["x"], pb["y"], pb["rot"], pb["lado"], d)))
    return rows


if __name__ == "__main__":
    if sys.argv[1] == "dump":
        json.dump(dump(sys.argv[2]), open(sys.argv[3], "w", encoding="utf-8"), indent=0)
        print("gravado", sys.argv[3])
    else:
        rows = diff(load(sys.argv[2]), load(sys.argv[3]), set(sys.argv[4:]) or None)
        for r, t in rows:
            print("%-6s %s" % (r, t))
        print("%d peca(s) diferente(s)" % len(rows))
