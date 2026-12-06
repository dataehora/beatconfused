"""Session B3 (SPEC R31SL 8.22), step 3: the USB pair from the RT1062 (L8 / M8) to the ESD chip U201 and the USB-C J201. KiCad python.

    python etutti/hardware/slim/rodar_verificado.py --arquivos etutti/hardware/slim/pcb/principal/rota/kicad/b3/usb_b3.kicad_pcb -- \
        "C:/Program Files/KiCad/10.0/bin/python.exe" etutti/hardware/slim/pcb/principal/rota/usb_b3.py

Reads kicad/b3/rotas_b3.kicad_pcb (roteia_b3.py), writes kicad/b3/usb_b3.kicad_pcb and build/usb_b3.json.
  * the neck: the two 0.127 tracks leave the BGA 0.8 apart (B2 plan, bottom exit), outside the zone they taper 45 deg to the 0.24 / 0.15 pair (centres 0.39 apart);
  * the wide section: the pair is routed as ONE fat track 0.63 wide on B.Cu only (A*, roteia_b3's grid, 45 deg turns), then split into two 0.24 tracks offset +-0.195
    (mitred at every bend, so the two stay 0.15 apart);
  * the end: the legs to U201 and J201 use the ordinary router (B.Cu only);
  * D+ / D- length match: a 45 deg bump on the shorter line, sized from the measured lengths, written last.
"""
import importlib.util
import json
import math
import os
import sys

import numpy as np
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
B3 = os.path.join(HERE, "kicad", "b3")
os.environ.setdefault("R_SRC", os.path.join(B3, "escape_b3.kicad_pcb"))      # the pair goes FIRST: it needs a corridor 0.88 wide through the neck of the board
os.environ["R_DST"] = os.path.join(B3, "usb_b3.kicad_pcb")
os.environ["R_LOG"] = os.path.join(HERE, "build", "usb_b3_rot.json")
spec = importlib.util.spec_from_file_location("roteia_b3", os.path.join(HERE, "roteia_b3.py"))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
V = m.V
T0 = V.inicio()
V.forcar("usb_b3")
M = pcbnew.FromMM
mm = pcbnew.ToMM
OUTJ = os.path.join(HERE, "build", "usb_b3.json")
H = 0.195                                   # half of the pair pitch: 0.24 + 0.15 = 0.39
EXIT = {"USB_DP": (151.95, 77.1), "USB_DN": (152.75, 77.1)}
XC = 152.35
Y_START = 79.6                              # first point of the fat path (below the 17 mm escape zone, which ends at y 79.2)
TARGET = tuple(float(v) for v in os.environ.get("U_TARGET", "141.5,42.2").split(","))      # where the pair ends, under U201 (pads at y 40.14)

m.TURN[2] = float(os.environ.get("U_TURN90", 8.0))     # no 90 degree turn for the pair (a 45 degree one only)


class RU(m.Router):
    def allow(self, net):
        al, v = super().allow(net)
        if net == "USBPAIR" or net.startswith("USB_D") or net == os.environ.get("U_NET"):
            al[0] = np.zeros_like(al[0])        # B.Cu only (rule "USB: so na B.Cu")
            v = np.zeros_like(v)
        return al, v


def simplify(pts):
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        ax, ay = out[-1]
        bx, by = pts[i]
        cx, cy = pts[i + 1]
        if abs((bx - ax) * (cy - by) - (by - ay) * (cx - bx)) > 1e-9:
            out.append(pts[i])
    out.append(pts[-1])
    return out


def offset_poly(P, d):
    """polyline offset by d to the left of the travel direction normal n = (-dy, dx), mitred."""
    segs = []
    for a, c in zip(P, P[1:]):
        dx, dy = c[0] - a[0], c[1] - a[1]
        L = math.hypot(dx, dy)
        n = (-dy / L, dx / L)
        segs.append(((a[0] + d * n[0], a[1] + d * n[1]), (c[0] + d * n[0], c[1] + d * n[1])))
    out = [segs[0][0]]
    for (a1, c1), (a2, c2) in zip(segs, segs[1:]):
        x1, y1, x2, y2 = a1[0], a1[1], c1[0], c1[1]
        x3, y3, x4, y4 = a2[0], a2[1], c2[0], c2[1]
        den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        if abs(den) < 1e-12:
            out.append(c1)
            continue
        t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / den
        out.append((x1 + t * (x2 - x1), y1 + t * (y2 - y1)))
    out.append(segs[-1][1])
    return out


def length(P):
    return sum(math.hypot(c[0] - a[0], c[1] - a[1]) for a, c in zip(P, P[1:]))


def build(way=None, net_way=None):
    b, g, nets, nid, pads, tr, vi = m.load()
    nets["USBPAIR"] = len(nets)
    R = RU(g, nets)
    # 1. neck taper (the 0.127 stubs already end at the exit points)
    dy_t = 0.3
    x_dp, x_dn = XC - H, XC + H
    taper = {}
    for net, x_in, x_out in (("USB_DP", EXIT["USB_DP"][0], x_dp), ("USB_DN", EXIT["USB_DN"][0], x_dn)):
        y0 = EXIT[net][1]
        taper[net] = [(x_in, y0), (x_in, y0 + dy_t), (x_out, y0 + dy_t + abs(x_out - x_in))]
    # 2. fat path
    src = {(1, *g.cell(XC, Y_START))}
    tgt = {(1, *g.cell(*TARGET))}
    path, n = R.search(os.environ.get("U_NET", "USBPAIR"), src, tgt, [1.0, 1.0])
    if path is None:
        V.falha("o par USB nao fechou como trilha gorda")
    pts = [(X0, Y0) for X0, Y0 in [(m.X0 + (idx % m.W) * m.G, m.Y0 + (idx // m.W) * m.G) for li, idx, *_ in path]]
    P = simplify([(XC, Y_START)] + pts[1:])
    if P[0] != pts[0]:
        P[0] = pts[0]
    P = simplify([(XC, EXIT["USB_DP"][1] + dy_t + H)] + P)      # the centre line starts at the end of the taper, heading down
    left = offset_poly(P, +H)      # +n = (-dy, dx): heading down (0, +1) that is -x = D+
    right = offset_poly(P, -H)     # D-
    polys = {"USB_DP": left, "USB_DN": right}
    for net in ("USB_DP", "USB_DN"):
        for a, c in zip(taper[net], taper[net][1:]):
            R.add_seg(net, 1, a, c)
        full = polys[net]
        # the first offset point must match the taper end (the fat path starts at XC, Y_START)
        for a, c in zip(full, full[1:]):
            R.add_seg(net, 1, a, c)
    # 3. legs to the pads (ordinary router, B.Cu only)
    log = {"par": {"pontos": len(P), "comprimento_eixo_mm": round(length(P), 2)}, "pernas": []}
    for net in ("USB_DP", "USB_DN"):
        pl = [p for p in pads if p["net"] == net and p["ref"] != "U101"]
        todo = list(pl)
        while todo:
            def dist(p):
                return min(math.hypot(m.X0 + ix * m.G - p["x"], m.Y0 + iy * m.G - p["y"]) for li, ix, iy in R.tree[net])
            todo.sort(key=dist)
            p = todo.pop(0)
            cells = [(1, *g.cell(p["x"], p["y"]))] if 1 in p["layers"] else []
            if not cells:
                log["pernas"].append((net, p["ref"], p["num"], "pad fora da B.Cu: " + str(p["layers"])))
                continue
            if cells[0] in R.tree[net]:
                continue
            if way is not None and net == net_way and p["ref"] == "J201":
                wc = (1, *g.cell(*way))
                pb, nb = R.search(net, {wc}, set(R.tree[net]), [1.0, 1.0])       # waypoint -> tree first, then the pad -> waypoint
                if pb is None:
                    return None
                R.commit(net, pb)
                pa, na = R.search(net, cells, {wc}, [1.0, 1.0])
                if pa is None:
                    return None
                R.commit(net, pa, p_src=p)
                log["pernas"].append((net, p["ref"], p["num"], "ok via ponto " + str(way)))
                continue
            path2, n2 = R.search(net, cells, set(R.tree[net]), [1.0, 1.0])
            log["pernas"].append((net, p["ref"], p["num"], "ok" if path2 else "FALHOU", n2))
            if path2:
                R.commit(net, path2, p_src=p)
            else:
                return None
    L = {"USB_DP": 0.0, "USB_DN": 0.0}
    for net, li, p, q, w in R.tracks:
        if net in L:
            L[net] += math.hypot(q[0] - p[0], q[1] - p[1])
    for net, li, p, q, w in tr:
        if net in L:
            L[net] += math.hypot(q[0] - p[0], q[1] - p[1])
    log["comprimentos_mm"] = {k: round(v, 3) for k, v in L.items()}
    return R, log, L


def main():
    R, log, L = build()
    print("sem ajuste: DP %.3f DN %.3f dif %.3f" % (L["USB_DP"], L["USB_DN"], L["USB_DN"] - L["USB_DP"]), flush=True)
    d0 = L["USB_DN"] - L["USB_DP"]
    best = (abs(d0), None, None, (R, log, L))
    if abs(d0) > 0.15:
        net_way = "USB_DP" if d0 > 0 else "USB_DN"
        tried = 0
        cand = [(139, 40)] + [(x, y) for x in range(139, 127, -1) for y in range(36, 50)]
        for wx, wy in cand[:40]:
            if True:
                r = build((float(wx), float(wy)), net_way)
                tried += 1
                if r is None:
                    continue
                dd = abs(r[2]["USB_DN"] - r[2]["USB_DP"])
                if dd < best[0]:
                    best = (dd, (wx, wy), net_way, r)
                    print("  ponto (%d,%d) em %s: dif %.3f" % (wx, wy, net_way, dd), flush=True)
                if dd <= 0.15:
                    break
            if best[0] <= 0.15:
                break
        log["candidatos"] = tried
    R, log, L = best[3]
    log["ponto"] = best[1]
    log["dif_final_mm"] = round(L["USB_DN"] - L["USB_DP"], 3)
    m.write(R)
    json.dump(log, open(OUTJ, "w"), indent=1)
    print(json.dumps(log), flush=True)
    V.exige([os.environ["R_DST"], OUTJ], T0, "usb_b3")


main()
