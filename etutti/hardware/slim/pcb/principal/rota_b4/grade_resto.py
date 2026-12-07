"""B4 alternative: our own grid router (grade.py) for the open nets of 30_planos, F.Cu + B.Cu, failed connections go first in the next attempt.  KiCad python.  grade_resto.py <tag> [attempts]"""
import math
import sys
import time

import pcbnew

from comum import ALIM, POT, V, board_path
from grade import Grid
from pos import fecha

SKIP = ("GND", "+3V3", "USB_DP", "USB_DN", "")


def widths(net):
    return (0.4, 0.25, 0.15) if net in POT else ((0.25, 0.15) if net in ALIM else (0.15, 0.127))


def clusters(g, net):
    """connected pieces of a net: lists of grid cells (layer, j, i), one list per piece"""
    nodes = []
    for p in g.pads:
        if p["net"] == net:
            nodes.append(("p", p))
    for s in g.segs:
        if s[0] == net:
            nodes.append(("s", s))
    for v in g.vias:
        if v[0] == net:
            nodes.append(("v", v))
    par = list(range(len(nodes)))

    def find(i):
        while par[i] != i:
            par[i] = par[par[i]]
            i = par[i]
        return i

    def pts(n):
        if n[0] == "p":
            return [(li, n[1]["c"]) for li in n[1]["layers"]]
        if n[0] == "s":
            return [(n[1][1], n[1][2]), (n[1][1], n[1][3])]
        return [(0, n[1][1]), (1, n[1][1])]

    def touch(a, b):
        for li, q in pts(a):
            if b[0] == "p":
                r = b[1]["rect"]
                if li in b[1]["layers"] and r[0] - 0.01 <= q[0] <= r[2] + 0.01 and r[1] - 0.01 <= q[1] <= r[3] + 0.01:
                    return True
            elif b[0] == "s":
                n, bl, s, e, w = b[1]
                if li == bl:
                    L = math.dist(s, e)
                    t = max(0, min(1, ((q[0] - s[0]) * (e[0] - s[0]) + (q[1] - s[1]) * (e[1] - s[1])) / (L * L))) if L else 0
                    if math.dist(q, (s[0] + t * (e[0] - s[0]), s[1] + t * (e[1] - s[1]))) < 0.02:
                        return True
            elif math.dist(q, b[1][1]) < 0.05:
                return True
        return False

    for i in range(len(nodes)):
        for k in range(len(nodes)):
            if i != k and touch(nodes[i], nodes[k]):
                par[find(i)] = find(k)
    out = {}
    for i, n in enumerate(nodes):
        c = out.setdefault(find(i), {"cells": [], "pad": False})
        if n[0] == "p":
            c["pad"] = True
            x0, y0, x1, y1 = n[1]["rect"]
            sx, sy = (x1 - x0) * 0.3, (y1 - y0) * 0.3
            for li in n[1]["layers"]:
                c["cells"] += g.cells((x0 + sx, y0 + sy, x1 - sx, y1 - sy), li)
        elif n[0] == "v":
            c["cells"] += [(li, int(round((n[1][1][1] - g.y0) / g.step)), int(round((n[1][1][0] - g.x0) / g.step))) for li in (0, 1)]
    return [c["cells"] for c in out.values() if c["pad"]]


def one(order, log):
    b = pcbnew.LoadBoard(board_path("30_planos"))
    g = Grid(b, 0.1)
    failed = []
    for net, k in order:
        cl = clusters(g, net)
        while len(cl) > 1:
            def centre(c):
                return (sum(x[1] for x in c) / len(c), sum(x[2] for x in c) / len(c))
            # the closest pair of pieces
            i, j = min(((i, j) for i in range(len(cl)) for j in range(i + 1, len(cl))), key=lambda p: math.dist(centre(cl[p[0]]), centre(cl[p[1]])))
            path = None
            for w in widths(net):
                free = g.free(net, w / 2)
                path = g.search(free, cl[i], cl[j], vfree=g.vfree(net), via_cost=15.0, limit=700000)
                if path:
                    g.draw(net, path, w)
                    break
            if not path:
                failed.append((net, k))
                break
            cl[i] = cl[i] + cl[j] + path
            del cl[j]
    return b, failed


def main():
    T0 = V.inicio()
    tag = sys.argv[1]
    attempts = int(sys.argv[2]) if len(sys.argv) > 2 else 12
    b0 = pcbnew.LoadBoard(board_path("30_planos"))
    g0 = Grid(b0, 0.1)
    nets = sorted({p["net"] for p in g0.pads} - set(SKIP))

    def span(n):
        ps = [p["c"] for p in g0.pads if p["net"] == n]
        return max(p[0] for p in ps) - min(p[0] for p in ps) + max(p[1] for p in ps) - min(p[1] for p in ps)

    order = [(n, 0) for n in sorted((n for n in nets if len(clusters(g0, n)) > 1), key=span)]
    best, first, t0 = None, [], time.time()
    for a in range(attempts):
        o = first + [x for x in order if x not in first]
        b, failed = one(o, None)
        print("tentativa %d: falhas %s (%.0f s)" % (a + 1, [f[0] for f in failed], time.time() - t0), flush=True)
        if best is None or len(failed) < len(best[1]):
            best = (b, failed)
        if not failed or time.time() - t0 > 1500:
            break
        first = failed + [x for x in first if x not in failed]
    out, res, d = fecha(best[0], tag, round(time.time() - t0))
    V.exige([out], T0, "grade_resto")


if __name__ == "__main__":
    main()
