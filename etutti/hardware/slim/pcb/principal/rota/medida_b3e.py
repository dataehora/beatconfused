"""B3e: USB lengths PAD TO PAD on the copper, segment by segment, vias counted (1.121 mm each, KiCad's stack-up height). KiCad python.

    "C:/Program Files/KiCad/10.0/bin/python.exe" medida_b3e.py <board.kicad_pcb> [out.json]

Exit 1 if any D+/D- difference is above 0.15 mm.
"""
import json
import sys

import pcbnew

import medida_b3b as MB

VIA_LEN = 1.1212
mm = pcbnew.ToMM


def graph(b, net):
    """copper only: nodes = track ends (1 um); NO zero-length join through pads (the tracks of the pair end on the pad centres)."""
    edges, nodes = {}, []

    def key(x, y):
        for n in nodes:
            if abs(n[0] - x) < 0.006 and abs(n[1] - y) < 0.006:
                return n
        nodes.append((round(x, 4), round(y, 4)))
        return nodes[-1]
    segs = []
    for t in b.GetTracks():
        if t.GetNetname() != net or t.Type() == pcbnew.PCB_VIA_T:
            continue
        segs.append((key(mm(t.GetStart().x), mm(t.GetStart().y)), key(mm(t.GetEnd().x), mm(t.GetEnd().y))))
    for a, c in segs:
        dx, dy = c[0] - a[0], c[1] - a[1]
        L2 = dx * dx + dy * dy or 1e-12
        on = []
        for n in nodes:
            u = ((n[0] - a[0]) * dx + (n[1] - a[1]) * dy) / L2
            if -1e-3 <= u <= 1 + 1e-3 and abs((n[0] - a[0]) * dy - (n[1] - a[1]) * dx) / L2 ** 0.5 < 0.006:
                on.append((u, n))
        on.sort()
        for (_, p), (_, q) in zip(on, on[1:]):
            w = ((q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2) ** 0.5
            edges.setdefault(p, []).append((q, w, None))
            edges.setdefault(q, []).append((p, w, None))
    return edges, key


def main():
    b = pcbnew.LoadBoard(sys.argv[1])
    ball = {}
    for f in b.GetFootprints():
        if f.GetReference() == "U101":
            for p in f.Pads():
                if p.GetNetname() in ("USB_DP", "USB_DN"):
                    ball[p.GetNetname()] = (mm(p.GetPosition().x), mm(p.GetPosition().y))
    nv = {n: sum(1 for t in b.GetTracks() if t.GetNetname() == n and t.Type() == pcbnew.PCB_VIA_T) for n in ball}
    g = {n: graph(b, n) for n in ball}

    def d(net, a, c):
        e, key = g[net]
        return MB.shortest(e, key, a, c)
    P = lambda r, n: MB.pad_xy(b, r, n)
    rows = {
        "bola -> U201 (D+ pino 6, D- pino 4)": (d("USB_DP", ball["USB_DP"], P("U201", "6")) + nv["USB_DP"] * VIA_LEN, d("USB_DN", ball["USB_DN"], P("U201", "4")) + nv["USB_DN"] * VIA_LEN),
        "U201 pino 6/4 -> pino 1/3": (d("USB_DP", P("U201", "6"), P("U201", "1")), d("USB_DN", P("U201", "4"), P("U201", "3"))),
        "U201 pino 1/3 -> J201 lado A (A6/A7)": (d("USB_DP", P("U201", "1"), P("J201", "A6")), d("USB_DN", P("U201", "3"), P("J201", "A7"))),
        "U201 pino 1/3 -> J201 lado B (B6/B7)": (d("USB_DP", P("U201", "1"), P("J201", "B6")), d("USB_DN", P("U201", "3"), P("J201", "B7"))),
    }
    out, ok = {"vias": nv}, True
    for k, (p, n) in rows.items():
        out[k] = {"dp_mm": round(p, 3), "dn_mm": round(n, 3), "dif_mm": round(p - n, 3)}
        ok &= abs(p - n) <= 0.15
        print("%-42s D+ %7.3f  D- %7.3f  dif %+.3f" % (k, p, n, p - n))
    for side in ("A", "B"):
        k = "U201 pino 1/3 -> J201 lado %s (%s6/%s7)" % (side, side, side)
        t = [rows["bola -> U201 (D+ pino 6, D- pino 4)"][i] + rows["U201 pino 6/4 -> pino 1/3"][i] + rows[k][i] for i in (0, 1)]
        out["total lado " + side] = {"dp_mm": round(t[0], 3), "dn_mm": round(t[1], 3), "dif_mm": round(t[0] - t[1], 3)}
        print("total ate o lado %s  D+ %7.3f  D- %7.3f  dif %+.3f" % (side, t[0], t[1], t[0] - t[1]))
    out["ok"] = ok
    print("MEDIDA_B3E", "OK" if ok else "FORA (> 0,15 mm)")
    if len(sys.argv) > 2:
        json.dump(out, open(sys.argv[2], "w"), indent=1)
    sys.exit(0 if ok else 1)


main()
