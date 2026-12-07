"""B4 stage 2: the delicate copper, before any automatic routing. KiCad python.

    python etutti/hardware/slim/rodar_verificado.py -- "C:/Program Files/KiCad/10.0/bin/python.exe" etutti/hardware/slim/pcb/principal/rota_b4/critico.py

kicad/10_usb -> kicad/20_critico:
  1. every decoupling / filter / bootstrap / hot-loop pair of the A19 table joined by its own track on B.Cu (widest that fits);
  2. thermal vias in the exposed pads of U202, U204 and U301;
  3. an own via to the plane beside every GND and +3V3 pad (capacitors first).
"""
import json
import math
import os

import pcbnew

from comum import BUILD, V, board_path, drc, save, show
from grade import Grid

mm = pcbnew.ToMM
# (from, to, widths to try)
POT = (0.5, 0.4, 0.3, 0.25, 0.2, 0.15)
PIN = (0.4, 0.3, 0.25, 0.2)                                      # into the 0.5 mm pitch pins of U204
SIG = (0.2, 0.15)
PARES = [("L201.1", "U204.4", PIN), ("L201.2", "U204.2", PIN), ("C209.1", "C208.1", POT),
         ("C210.1", "U204.8", (0.3, 0.25, 0.2)), ("C211.1", "U204.10", PIN), ("C102.1", "J101.2", (0.3, 0.25)), ("C101.1", "C102.1", POT),
         ("C103.1", "J101.74", (0.3, 0.25)), ("C201.1", "U202.13", POT), ("C202.1", "U202.11", POT), ("U202.10", "U202.11", (0.25, 0.2)),
         ("C203.1", "U202.3", POT), ("U202.2", "U202.3", (0.25, 0.2)), ("C302.1", "U301.3", (0.25, 0.2)), ("C301.1", "C302.1", (0.3, 0.25, 0.2)),
         ("C307.1", "U301.5", (0.25, 0.2, 0.15)), ("C303.1", "C304.1", (0.3, 0.25, 0.2)),
         ("C306.1", "U301.20", (0.25, 0.2, 0.15)), ("C305.1", "U302.3", POT), ("C308.1", "U302.2", POT), ("C212.1", "U201.5", POT),
         ("C204.1", "J101.20", SIG), ("C253.1", "J101.22", SIG), ("C254.1", "J101.49", SIG), ("R105.1", "J101.58", SIG), ("R605.1", "J101.47", SIG),
         ("R606.1", "J101.32", SIG), ("R607.1", "J101.10", SIG),
         ("C305.2", "U302.1", PIN)]                  # GND return noted in A19 (C212 to U201.2 does not fit: 0.35 mm between pads)
EPS = ("U202.17", "U204.11", "U301.21")
EP_PINS = ("U204.3", "U204.7", "U204.9")                       # GND pins that tie into their own exposed pad


def rect_cells(g, p):
    x0, y0, x1, y1 = p["rect"]
    sx, sy = (x1 - x0) * 0.25, (y1 - y0) * 0.25
    return g.cells((x0 + sx, y0 + sy, x1 - sx, y1 - sy), p["layers"][0])


def join(g, a, b, widths):
    pa, pb = g.pad(a)[0], g.pad(b)[0]
    if pa["net"] != pb["net"]:
        V.falha("%s (%s) e %s (%s) nao sao da mesma rede" % (a, pa["net"], b, pb["net"]))
    for w in widths:
        free = g.free(pa["net"], w / 2)
        free[1][:] = False                                       # B.Cu only
        src, dst = rect_cells(g, pa), rect_cells(g, pb)
        for c in src + dst:
            free[c[0]][c[1], c[2]] = True
        path = g.search(free, src, dst, limit=250000)
        if path:
            g.draw(pa["net"], path, w)
            return w, sum(math.dist(g.xy(p), g.xy(q)) for p, q in zip(path, path[1:]))
    return None, None


def own_via(g, name, p, widths=(0.4, 0.3, 0.25, 0.2, 0.15)):
    li = p["layers"][0]
    x0, y0, x1, y1 = p["rect"]
    for w in widths:
        if w > min(x1 - x0, y1 - y0) + 0.02:
            continue
        free = g.free(p["net"], w / 2)
        src = rect_cells(g, p)
        for c in src:
            free[c[0]][c[1], c[2]] = True
        free[1 - li][:] = False
        path = g.search(free, src, [], vfree=g.vfree(p["net"]), via_goal=True, limit=60000)
        if path:
            g.draw(p["net"], path, w, via_end=True)
            return math.dist(p["c"], g.xy(path[-1])), w
    return None, None


def main():
    T0 = V.inicio()
    b = pcbnew.LoadBoard(board_path("10_usb"))
    g = Grid(b, 0.05)
    rep = {"pares": {}, "ep": {}, "vias_proprias": {}, "falhas": []}
    from comum import Pen
    pen = Pen(b)
    # the two pins at the ends of U204's left column by hand: 0.4 wide up to the chip, pin width (0.24) into the pin, clear of L1 / L2
    for name, net, wide, neck in (("C207.1-U204.5", "VSYS", [(152.70, 51.95), (153.45, 52.70), (153.45, 53.60)], [(153.45, 53.60), (153.60, 53.95), (153.60, 54.00)]),
                                  ("C208.1-U204.1", "+3V3", [(153.25, 58.05), (153.45, 57.85), (153.45, 56.40)], [(153.45, 56.40), (153.60, 56.05), (153.60, 56.00)])):
        for t in pen.track(net, wide, 0.4) + pen.track(net, neck, 0.24):
            g.add_item(t)
        pts = wide + neck[1:]
        rep["pares"][name] = {"largura": 0.4, "trilha_mm": round(sum(math.dist(p, q) for p, q in zip(pts, pts[1:])), 2)}
    # +3V3 pin 12 of U301 to C304 by hand: it leaves room below for the clock's via
    pts = [(115.95, 41.10), (116.43, 41.10), (116.63, 40.90), (117.40, 40.90)]
    for t in pen.track("+3V3", pts, 0.2):
        g.add_item(t)
    rep["pares"]["C304.1-U301.12"] = {"largura": 0.2, "trilha_mm": round(sum(math.dist(p, q) for p, q in zip(pts, pts[1:])), 2)}
    for a, c, widths in PARES:
        w, L = join(g, a, c, widths)
        rep["pares"]["%s-%s" % (a, c)] = {"largura": w, "trilha_mm": None if L is None else round(L, 2)}
        if w is None:
            rep["falhas"].append("%s-%s" % (a, c))
    for ep in EPS:
        p = max(g.pad(ep), key=lambda q: (q["rect"][2] - q["rect"][0]) * (q["rect"][3] - q["rect"][1]))
        x0, y0, x1, y1 = p["rect"]
        nx, ny = 2, 3 if (y1 - y0) > 2.0 else 2
        placed = 0
        for i in range(nx):
            for j in range(ny):
                q = (p["c"][0] + (i - (nx - 1) / 2) * 0.8, p["c"][1] + (j - (ny - 1) / 2) * 0.8)
                if x0 + 0.27 <= q[0] <= x1 - 0.27 and y0 + 0.27 <= q[1] <= y1 - 0.27:
                    g.add_item(pen.via("GND", (round(q[0], 3), round(q[1], 3))))
                    placed += 1
        rep["ep"][ep] = {"vias": placed, "pad_mm": [round(x1 - x0, 2), round(y1 - y0, 2)]}
    for name in EP_PINS:
        p, e = g.pad(name)[0], g.pad("U204.11")[0]
        for t in pen.track("GND", [p["c"], (p["c"][0] + (0.7 if p["c"][0] < e["c"][0] else -0.7), p["c"][1])], 0.25):
            g.add_item(t)
    # the audio master clock's way out of U301 pin 13, drawn before the own vias so that none walls it in
    for t in pen.track("AUD_MCLK", [(115.95, 41.50), (116.70, 41.50), (116.72, 41.52)], 0.15):
        g.add_item(t)
    g.add_item(pen.via("AUD_MCLK", (116.72, 41.52)))
    # U301.12 gets no via of its own: it ties to C304 (which has one) and a via there would wall in pin 13 (AUD_MCLK)
    skip = set(EPS) | set(EP_PINS) | {"U301.12"}
    todo = []
    for p in g.pads:
        name = "%s.%s" % (p["ref"], p["n"])
        if p["net"] in ("GND", "+3V3") and not p["hole"] and not p["npth"] and name not in skip and p["ref"] not in ("U202", "U301") or (p["ref"] in ("U202", "U301") and p["net"] in ("GND", "+3V3") and name not in skip):
            todo.append((name, p))
    prio = {"C": 0, "U": 1, "J": 2}
    todo.sort(key=lambda t: (prio.get(t[1]["ref"][0], 3), t[1]["ref"], t[1]["n"]))
    seen = []
    for name, p in todo:
        if any(math.dist(p["c"], s) < 0.05 for s in seen):
            continue
        seen.append(p["c"])
        d, w = own_via(g, name, p)
        rep["vias_proprias"]["%s %.2f,%.2f" % (name, p["c"][0], p["c"][1])] = {"rede": p["net"], "pad_a_via_mm": None if d is None else round(d, 2), "largura": w}
        if d is None:
            rep["falhas"].append("via %s %s" % (name, p["net"]))
    out = board_path("20_critico")
    save(b, out)
    res, dj = drc(out, "20_critico")
    print("falhas:", rep["falhas"])
    print("pares:", json.dumps(rep["pares"]))
    print("EP:", rep["ep"], "| vias proprias:", sum(v["pad_a_via_mm"] is not None for v in rep["vias_proprias"].values()), "de", len(rep["vias_proprias"]))
    print("DRC:", res)
    show(dj, 25)
    js = os.path.join(BUILD, "critico.json")
    json.dump(rep, open(js, "w"), indent=1)
    V.exige([out, js], T0, "critico")


if __name__ == "__main__":
    main()
