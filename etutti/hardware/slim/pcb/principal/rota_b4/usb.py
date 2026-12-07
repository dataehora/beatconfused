"""B4 stage 1: the USB pair J101 (pads 3 / 5) -> U201 -> J201, drawn by script on B.Cu from end to end, no via. KiCad python.

    python etutti/hardware/slim/rodar_verificado.py -- "C:/Program Files/KiCad/10.0/bin/python.exe" etutti/hardware/slim/pcb/principal/rota_b4/usb.py

Reads the placed board (pcb/kicad_principal/, gate P), writes kicad/10_usb/ and build/usb.json (pad-to-pad lengths measured on the copper).
Trunk: north out of J101, west between J101 and the SW401 pins, north past the SW401 mounting pad, east into U201 pins 3 (D-) and 1 (D+): D+ never crosses D-.
U201 -> J201: D+ goes round the north of C212 and joins A6 / B6 from the north; D- peels south and joins B7 / A7 from the south.
The shorter net gets a U-shaped bump on the long vertical run (x 139.5..142, free area).
"""
import json
import math
import os

import pcbnew

from comum import BUILD, SRC, Pen, V, board_path, drc, save, show

W, G = 0.22, 0.13                                 # about 90 ohm calculated (impedancia.py); 0.57 wide fits between the SW401 pins and R277
H = (W + G) / 2                                   # half pitch of the pair
mm = pcbnew.ToMM


def offset(path, d):
    """parallel polyline at distance d to the RIGHT of the walking direction (board coordinates, y down)"""
    lines = []
    for (x0, y0), (x1, y1) in zip(path, path[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        nx, ny = -(y1 - y0) / L, (x1 - x0) / L     # y down: heading north (0,-1) gives (+1, 0) = east = right
        lines.append(((x0 + nx * d, y0 + ny * d), (x1 + nx * d, y1 + ny * d)))
    out = [lines[0][0]]
    for (a, b), (c, e) in zip(lines, lines[1:]):
        r = (b[0] - a[0], b[1] - a[1])
        s = (e[0] - c[0], e[1] - c[1])
        den = r[0] * s[1] - r[1] * s[0]
        t = ((c[0] - a[0]) * s[1] - (c[1] - a[1]) * s[0]) / den
        out.append((a[0] + t * r[0], a[1] + t * r[1]))
    out.append(lines[-1][1])
    return out


# centre line of the pair, from J101 to the turn under U201
CENTRE = [(153.70, 65.55), (153.70, 62.905), (153.10, 62.305), (139.82, 62.305), (139.22, 61.705), (139.22, 51.00), (139.30, 50.92), (139.30, 49.05),
          (139.75, 48.60), (139.75, 41.66), (140.19, 41.22), (140.60, 41.22)]


def trunk(bump_net, bump):
    """the two lines of the trunk; `bump` mm of extra length on bump_net"""
    dp, dn = offset(CENTRE, H), offset(CENTRE, -H)       # D+ is the right-hand line (east at J101)
    line = {"USB_DP": dp, "USB_DN": dn}
    if bump > 0.01:
        c = 0.2                                          # U bump on the outer side of its line (D- is the west line: it bumps west)
        d = (bump + 4 * (2 - math.sqrt(2)) * c) / 2.0    # the four 0.2 chamfers shorten the path a little
        pts = line[bump_net]
        i = next(k for k in range(len(pts) - 1) if abs(pts[k][0] - pts[k + 1][0]) < 1e-6 and abs(pts[k][1] - pts[k + 1][1]) > 8 and pts[k][1] > 55)
        x = pts[i][0]
        s = 1.0 if bump_net == "USB_DP" else -1.0
        ya, yb = 56.9, 53.4
        U = [(x, ya + c), (x + s * c, ya), (x + s * (d - c), ya), (x + s * d, ya - c), (x + s * d, yb + c), (x + s * (d - c), yb), (x + s * c, yb), (x, yb - c)]
        line[bump_net] = pts[:i + 1] + U + pts[i + 1:]
    return line


def draw(pen, bump_net, bump):
    t = trunk(bump_net, bump)
    dp, dn = t["USB_DP"], t["USB_DN"]
    # J101 pads (centres 153.95 / 153.45 at y 66.725): straight up, then 45 deg to the pair pitch
    pen.track("USB_DP", [(153.95, 66.725), (153.95, 65.80), dp[0]] + dp[1:-1], W)
    pen.track("USB_DN", [(153.45, 66.725), (153.45, 65.80), dn[0]] + dn[1:-1], W)
    # into U201: D- peels north into pin 3, D+ goes on east into pin 1
    pen.track("USB_DN", [dn[-2], (140.35, dn[-1][1]), (140.55, dn[-1][1] - 0.2), (140.55, 40.138)], W)
    pen.track("USB_DP", [dp[-2], (142.05, dp[-1][1]), (142.45, dp[-1][1] - 0.4), (142.45, 40.138)], W)
    # through the ESD chip's two pads of each line (same net inside the part)
    pen.track("USB_DP", [(142.45, 40.138), (142.45, 37.862)], W)
    pen.track("USB_DN", [(140.55, 40.138), (140.55, 37.862)], W)
    # D+: pin 6 -> north of C212 (0.45 further out: room for C212's own GND via) -> west -> down into B6, branch to A6
    pen.track("USB_DP", [(142.45, 37.862), (142.45, 34.30), (142.20, 34.05), (140.75, 34.05), (140.30, 34.50), (135.30, 34.50), (134.75, 35.05), (134.75, 38.34)], W)
    pen.track("USB_DP", [(134.75, 36.55), (134.40, 36.90), (134.10, 36.90), (133.75, 37.25), (133.75, 38.34)], W)
    # D-: pin 4 -> a little north -> west -> south east of the shell leg -> under the pads -> up into A7 and B7
    pen.track("USB_DN", [(140.55, 37.862), (140.55, 35.14), (140.30, 34.89), (139.70, 34.89), (139.35, 35.24), (139.35, 39.30), (139.00, 39.65),
                         (134.60, 39.65)], W)
    pen.track("USB_DN", [(134.60, 39.65), (134.25, 39.30), (134.25, 38.34)], W)
    pen.track("USB_DN", [(134.60, 39.65), (133.55, 39.65), (133.25, 39.35), (133.25, 38.34)], W)


def lengths(b, net, src_pad, dst_pads):
    """shortest copper path between pad centres (graph of the track ends; ends inside a pad are joined to it)"""
    segs = [t for t in b.GetTracks() if t.GetNetname() == net]
    pts = {}

    def key(p):
        return (round(mm(p.x), 3), round(mm(p.y), 3))

    edges = {}

    def add(a, c, L):
        edges.setdefault(a, []).append((c, L))
        edges.setdefault(c, []).append((a, L))

    ends = [key(t.GetStart()) for t in segs] + [key(t.GetEnd()) for t in segs]
    for t in segs:                                   # a branch may start in the middle of a segment (T)
        a, c = key(t.GetStart()), key(t.GetEnd())
        L = math.dist(a, c)
        on = [p for p in set(ends) if abs(math.dist(a, p) + math.dist(p, c) - L) < 1e-4]
        on.sort(key=lambda p: math.dist(a, p))
        for p, q in zip(on, on[1:]):
            add(p, q, math.dist(p, q))
    for f in b.GetFootprints():
        for pad in f.Pads():
            if pad.GetNetname() == net:
                name = "%s.%s" % (f.GetReference(), pad.GetNumber())
                c = key(pad.GetPosition())
                pts[name] = c
                for p in set(ends):
                    if p != c and pad.HitTest(pcbnew.VECTOR2I(pcbnew.FromMM(p[0]), pcbnew.FromMM(p[1]))):
                        add(c, p, math.dist(c, p))
    import heapq
    dist, h = {pts[src_pad]: 0.0}, [(0.0, pts[src_pad])]
    while h:
        d, n = heapq.heappop(h)
        for m, L in edges.get(n, []):
            if d + L < dist.get(m, 1e9):
                dist[m] = d + L
                heapq.heappush(h, (d + L, m))
    return {p: (round(dist[pts[p]], 3) if pts[p] in dist else None) for p in dst_pads}


def measure(b):
    return {"USB_DP": lengths(b, "USB_DP", "J101.3", ["U201.1", "U201.6", "J201.A6", "J201.B6"]),
            "USB_DN": lengths(b, "USB_DN", "J101.5", ["U201.3", "U201.4", "J201.A7", "J201.B7"])}


def build(bump_net, bump):
    b = pcbnew.LoadBoard(os.path.join(SRC, "slim_principal.kicad_pcb"))
    b.GetDesignSettings().SetBoardThickness(pcbnew.FromMM(1.2))
    draw(Pen(b), bump_net, bump)
    return b


def main():
    T0 = V.inicio()
    m = measure(build("USB_DP", 0.0))
    # the mean of the two connector orientations of each net decides the bump
    mean = {n: (m[n][a] + m[n][c]) / 2 for n, a, c in (("USB_DP", "J201.A6", "J201.B6"), ("USB_DN", "J201.A7", "J201.B7"))}
    short = min(mean, key=mean.get)
    bump = abs(mean["USB_DP"] - mean["USB_DN"])
    print("sem compensacao:", m, "-> %s +%.3f mm" % (short, bump))
    b = build(short, bump)
    m = measure(b)
    out = board_path("10_usb")
    save(b, out)
    res, d = drc(out, "10_usb")
    print("com compensacao:", m)
    print("DRC:", res)
    show(d)
    mean = {"USB_DP": (m["USB_DP"]["J201.A6"] + m["USB_DP"]["J201.B6"]) / 2, "USB_DN": (m["USB_DN"]["J201.A7"] + m["USB_DN"]["J201.B7"]) / 2}
    js = os.path.join(BUILD, "usb.json")
    json.dump({"pad_a_pad_mm": m, "media_conector_mm": {k: round(v, 3) for k, v in mean.items()}, "diferenca_media_mm": round(mean["USB_DP"] - mean["USB_DN"], 3),
               "compensacao": [short, round(bump, 3)], "largura_vao": [W, G], "vias": 0}, open(js, "w"), indent=1)
    V.exige([out, js], T0, "usb")
    if res["erros"] or res["avisos"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
