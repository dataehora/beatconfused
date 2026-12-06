"""Session B3b: measures copper lengths on a board of the chain. KiCad python.

    "C:/Program Files/KiCad/10.0/bin/python.exe" medida_b3b.py <board.kicad_pcb> [out.json]

For the crystals: the copper path ball -> crystal pad (and ball -> each load part pad); for the USB pair: D+ and D- from the BGA ball to the U201 and J201 pads,
and the difference. Length = sum of the segments along the shortest copper path (nodes = segment ends / pad centres rounded to 1 um; layer ignored,
vias join by position). Also prints widths used along the way.
"""
import heapq
import json
import math
import os
import sys

import pcbnew

mm = pcbnew.ToMM


def graph(b, net):
    edges = {}
    nodes = []

    def key(x, y):
        for n in nodes:
            if abs(n[0] - x) < 0.03 and abs(n[1] - y) < 0.03:
                return n
        nodes.append((round(x, 3), round(y, 3)))
        return nodes[-1]

    def add(a, c, w, info):
        ka, kc = key(*a), key(*c)
        edges.setdefault(ka, []).append((kc, w, info))
        edges.setdefault(kc, []).append((ka, w, info))
    for t in b.GetTracks():
        if t.GetNetname() != net or t.GetClass() == "PCB_VIA":
            continue
        a = (mm(t.GetStart().x), mm(t.GetStart().y))
        c = (mm(t.GetEnd().x), mm(t.GetEnd().y))
        add(a, c, math.hypot(c[0] - a[0], c[1] - a[1]), (mm(t.GetWidth()), "F" if t.GetLayer() == pcbnew.F_Cu else "B"))
    # a pad joins every track end that lies on it (zero length)
    for f in b.GetFootprints():
        for pd in f.Pads():
            if pd.GetNetname() != net:
                continue
            bb = pd.GetBoundingBox()
            r = (mm(bb.GetLeft()) - 0.02, mm(bb.GetTop()) - 0.02, mm(bb.GetRight()) + 0.02, mm(bb.GetBottom()) + 0.02)
            inn = [n for n in list(edges) if r[0] <= n[0] <= r[2] and r[1] <= n[1] <= r[3]]
            for u in inn[1:]:
                edges[inn[0]].append((u, 0.0, None))
                edges[u].append((inn[0], 0.0, None))
    return edges, key


def pad_xy(b, ref, num, net=None):
    for f in b.GetFootprints():
        if f.GetReference() == ref:
            for p in f.Pads():
                if p.GetNumber() == num and (net is None or p.GetNetname() == net):
                    q = p.GetPosition()
                    return mm(q.x), mm(q.y)
    return None


def shortest(edges, key, a, c):
    ka, kc = key(*a), key(*c)
    # snap the pad centre to the nearest node within 0.4 mm (the track may end at the pad centre or on its edge)
    def snap(k):
        best = min(edges, key=lambda n: math.hypot(n[0] - k[0], n[1] - k[1]), default=None)
        if best is None or math.hypot(best[0] - k[0], best[1] - k[1]) > 1.2:
            return None
        return best
    sa, sc = snap(ka), snap(kc)
    if sa is None or sc is None:
        return None
    dist = {sa: 0.0}
    h = [(0.0, sa)]
    while h:
        d, n = heapq.heappop(h)
        if n == sc:
            return d + math.hypot(sa[0] - ka[0], sa[1] - ka[1]) + math.hypot(sc[0] - kc[0], sc[1] - kc[1])
        if d > dist.get(n, 1e18):
            continue
        for m, w, _ in edges.get(n, []):
            if d + w < dist.get(m, 1e18):
                dist[m] = d + w
                heapq.heappush(h, (d + w, m))
    return None


def medidas(b):
    out = {}
    ball = {"XTALI": "U101", "XTALO": "U101", "RTC_XTALI": "U101", "RTC_XTALO": "U101", "USB_DP": "U101", "USB_DN": "U101"}
    # find the U101 ball of each net
    balls = {}
    for f in b.GetFootprints():
        if f.GetReference() == "U101":
            for p in f.Pads():
                if p.GetNetname() in ball:
                    q = p.GetPosition()
                    balls[p.GetNetname()] = (mm(q.x), mm(q.y), p.GetNumber())
    targets = {"XTALI": [("Y101", "1"), ("C121", "1"), ("R102", "1")], "XTALO": [("Y101", "3"), ("C120", "1")],
               "RTC_XTALI": [("Y102", "1"), ("C123", "1")], "RTC_XTALO": [("Y102", "2"), ("C122", "1")],
               "USB_DP": [("U201", "1"), ("U201", "6"), ("J201", "A6"), ("J201", "B6")], "USB_DN": [("U201", "3"), ("U201", "4"), ("J201", "A7"), ("J201", "B7")]}
    for net, tl in targets.items():
        edges, key = graph(b, net)
        if net not in balls:
            continue
        bx, by, bn = balls[net]
        r = {}
        for ref, num in tl:
            xy = pad_xy(b, ref, num)
            if xy is None:
                continue
            r["%s.%s" % (ref, num)] = shortest(edges, key, (bx, by), xy)
        total = sum(w for n, l in edges.items() for m, w, _ in l) / 2
        out[net] = {"bola": bn, "caminhos_mm": {k: (round(v, 3) if v is not None else None) for k, v in r.items()}, "cobre_total_mm": round(total, 3)}
    return out


if __name__ == "__main__":
    b = pcbnew.LoadBoard(sys.argv[1])
    r = medidas(b)
    print(json.dumps(r, indent=1))
    if len(sys.argv) > 2:
        json.dump(r, open(sys.argv[2], "w"), indent=1)
