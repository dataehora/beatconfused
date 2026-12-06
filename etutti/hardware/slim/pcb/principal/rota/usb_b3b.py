"""Session B3b (SPEC R32SL 8.23), step 3: the USB pair from the RT1062 (L8 / M8) to the ESD chip U201 and the USB-C J201, by script. KiCad python.

    python etutti/hardware/slim/rodar_verificado.py --arquivos etutti/hardware/slim/pcb/principal/rota/kicad/b3b/usb_b3b.kicad_pcb -- \
        "C:/Program Files/KiCad/10.0/bin/python.exe" etutti/hardware/slim/pcb/principal/rota/usb_b3b.py

Reads kicad/b3/escape_b3.kicad_pcb (escape_b3.py), writes kicad/b3b/usb_b3b.kicad_pcb and build/usb_b3b.json.
  * neck: the two 0.127 tracks leave the BGA shadow 0.8 apart (B2 plan, bottom exit) and taper at 45 deg to the 0.24 / 0.15 pair (91.2 ohm, impedancia_b3b.py);
  * trunk: the pair is ONE fat 0.63 track found by the B3 grid A* (B.Cu only) from the neck to (141.0, 56), then straight up to (141.0, 52.4), split into two 0.24 tracks
    offset +-0.195 (mitred). Heading north the right-hand line is D+, i.e. EAST, but U201 has D+ on the west: the pair swaps sides at y 52-49.7 with ONE F.Cu hop of D+
    (two vias 0.50/0.30) under which D- runs on B.Cu: the only place the pair leaves B.Cu;
  * end: the pair goes through the 0.9 mm gap between the two pads of C203 (x 141.0), D+ to U201 pin 6 and D- (diagonal) to pin 4; D+ loops west and D- east round
    the chip to pins 1 / 3; from there the pair goes north, turns west (D+ the inner line) and ends at J201's four signal pads (D+: south joiner, D-: north joiner);
  * length match: a 45 deg bump on the shorter net, on free cells, sized from the measured lengths.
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
os.makedirs(os.path.join(HERE, "kicad", "b3b"), exist_ok=True)
os.environ["R_SRC"] = os.path.join(B3, "escape_b3.kicad_pcb")
os.environ["R_DST"] = os.path.join(HERE, "kicad", "b3b", "usb_b3b.kicad_pcb")
os.environ["R_LOG"] = os.path.join(HERE, "build", "usb_b3b_rot.json")
spec = importlib.util.spec_from_file_location("roteia_b3", os.path.join(HERE, "roteia_b3.py"))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
V = m.V
T0 = V.inicio()
V.forcar("usb_b3b")
OUTJ = os.path.join(HERE, "build", "usb_b3b.json")
H = 0.195                                   # half of the pair pitch: 0.24 + 0.15 = 0.39
EXIT = {"USB_DP": (151.95, 77.1), "USB_DN": (152.75, 77.1)}
XC = 152.35
Y_START = 79.6                              # first point of the fat path (below the 17 mm escape zone, which ends at y 79.2)
XS = 139.3                                  # the pair swaps sides at x 139.3 (west of the SW401 mounting pad MP: x 139.8..142.8, y 49.3..52.3)
XG2 = 139.82                                # corridor between R252 (x <= 139.32) and Q201 (x >= 140.32)
XG = 141.0                                  # the gap between the two pads of C203 (x 140.55 .. 141.45) is 0.9 mm: the 0.63 pair + 2 x 0.127 = 0.884 fits at x 141.0
Y_SEARCH = float(os.environ.get("U_YS", 56.6))
Y_HOP = 55.8                                # where the straight trunk ends and the swap starts
BUMP_X = os.environ.get("U_BUMP")

m.TURN[2] = float(os.environ.get("U_TURN90", 8.0))     # no 90 degree turn for the pair (a 45 degree one only)


class RU(m.Router):
    def allow(self, net):
        al, v = super().allow(net)
        if net == "USBPAIR" or net.startswith("USB_D"):
            al[0] = np.zeros_like(al[0])
            v = np.zeros_like(v)
        if net == "USBPAIR":
            # the base class lets a net use the narrow 0.2 clearance inside the escape zone: the fat pair is 0.63 wide everywhere, and may not enter the zone at all
            g, nidn = self.g, self.nets[net]
            wide = (g.T[0.63][1] == m.FREE) | (g.T[0.63][1] == nidn)
            al[1] = wide & ~g.IZ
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


def poly(R, net, li, pts):
    for a, c in zip(pts, pts[1:]):
        R.add_seg(net, li, a, c)


def build(u=0.0):
    dx2, sh = max(u, 0.0), min(u, 0.0)       # u > 0: V2 further west (D+ longer); u < 0: both vias closer to the pair (D+ shorter)
    b, g, nets, nid, pads, tr, vi = m.load()
    nets["USBPAIR"] = len(nets)
    R = RU(g, nets)
    # 1. neck taper
    dy_t = 0.3
    x_dp, x_dn = XC - H, XC + H
    taper = {}
    for net, x_in, x_out in (("USB_DP", EXIT["USB_DP"][0], x_dp), ("USB_DN", EXIT["USB_DN"][0], x_dn)):
        y0 = EXIT[net][1]
        taper[net] = [(x_in, y0), (x_in, y0 + dy_t), (x_out, y0 + dy_t + abs(x_out - x_in))]
    # 2. fat path to (XS, Y_SEARCH), then straight up to Y_HOP (start of the swap)
    X1 = XC - 0.9
    src = {(1, *g.cell(X1, Y_START))}
    tgt = {(1, *g.cell(XS, Y_SEARCH))}
    path, n = R.search("USBPAIR", src, tgt, [1.0, 1.0])
    if path is None:
        V.falha("o par USB nao fechou como trilha gorda ate (%.1f, %.1f)" % (XS, Y_SEARCH))
    pts = [(m.X0 + (idx % m.W) * m.G, m.Y0 + (idx // m.W) * m.G) for li, idx, *_ in path]
    P = simplify([(X1, Y_START)] + pts[1:])
    P[-1] = (XS, Y_SEARCH)
    P = simplify(P + [(XS, Y_HOP)])
    if abs(P[-1][0] - P[-2][0]) > 1e-9:
        V.falha("o ultimo trecho do tronco nao e vertical")
    P = simplify([(XC, EXIT["USB_DP"][1] + dy_t + H), (XC, Y_START - 0.9)] + P)
    right = offset_poly(P, +H)      # +n = (-dy, dx): heading north (0, -1) that is +x: D+ is EAST at the end of the trunk
    left = offset_poly(P, -H)       # D-
    polys = {"USB_DP": right, "USB_DN": left}
    for net in ("USB_DP", "USB_DN"):
        poly(R, net, 1, taper[net])
        poly(R, net, 1, polys[net])
    # 3. the swap: D+ (east, x XS+H) goes out to V1, under D- on F.Cu, V2, and back on B.Cu WEST of D-; D- (west, XS-H) shifts east. One hop, two vias.
    xe, xw = XS + H, XS - H
    y0 = Y_HOP
    V1 = (XS + 1.05 + sh, y0 - 1.4)
    V2 = (XS - 1.05 - dx2 - sh, y0 - 1.4)
    poly(R, "USB_DP", 1, [(xe, y0), (xe, y0 - 0.0), (V1[0], y0 - (V1[0] - xe)), V1])
    R.add_via("USB_DP", *V1)
    poly(R, "USB_DP", 0, [V1, V2])
    R.add_via("USB_DP", *V2)
    ya = V2[1] - 0.7
    # D+ back on B.Cu: up, 45 deg east to x = xw, north
    poly(R, "USB_DP", 1, [V2, (V2[0], ya), (xw, ya - (xw - V2[0]))])
    # D-: straight north from (xw, y0), then 45 deg east to xe
    yb = ya - (xw - V2[0]) + 0.6
    # centre line of the swapped pair (D+ = xw side west after the swap) from y1 on
    y1 = ya - (xw - V2[0]) - 0.8       # first y at which both lines are straight again at their post-swap x
    poly(R, "USB_DN", 1, [(xw, y0), (xw, yb), (xe, yb - 2 * H)])
    # post-swap pair: centre line P2, +n (east for north) = D-, -n = D+; D+ already ends at (xw, ya - (xw - V2x)); D- at (xe, yb - 2H)
    yend_dp = ya - (xw - V2[0])
    yend_dn = yb - 2 * H
    ys = min(yend_dp, yend_dn) - 0.2
    P2 = simplify([(XS, ys), (XS, 49.2), (XG2, 49.2 - (XG2 - XS)), (XG2, 44.74), (XG, 44.74), (XG, 42.0)])
    dn2 = offset_poly(P2, +H)
    dp2 = offset_poly(P2, -H)
    poly(R, "USB_DP", 1, [(xw, yend_dp), dp2[0]] if abs(dp2[0][0] - xw) > 1e-9 or abs(dp2[0][1] - yend_dp) > 1e-9 else [(xw, yend_dp)])
    poly(R, "USB_DN", 1, [(xe, yend_dn), dn2[0]] if abs(dn2[0][0] - xe) > 1e-9 or abs(dn2[0][1] - yend_dn) > 1e-9 else [(xe, yend_dn)])
    poly(R, "USB_DP", 1, dp2)
    poly(R, "USB_DN", 1, dn2)
    # 4. end: dp2 ends at (XG - H, 42.0) = (140.805, 42.0), dn2 at (141.195, 42.0)
    xp, xn = XG - H, XG + H
    poly(R, "USB_DP", 1, [(xp, 42.0), (xp, 40.6)])                                   # pin 6
    poly(R, "USB_DP", 1, [(xp, 42.0), (xp - 1.025, 42.0 - 1.025), (139.78, 37.9), (140.4, 37.9)])      # west loop to pin 1
    poly(R, "USB_DN", 1, [(xn, 42.0), (142.45, 42.0 - (142.45 - xn))])                  # pin 4
    poly(R, "USB_DN", 1, [(142.45, 40.14), (143.35, 40.14), (143.35, 37.86), (142.45, 37.86)])      # east loop to pin 3
    yD = 35.29
    yN = 34.9
    poly(R, "USB_DP", 1, [(140.55, 37.86), (140.55, yD + 1.29), (140.55 - 1.29, yD), (134.75, yD), (134.75, 38.34), (134.75, 39.55), (133.75, 39.55), (133.75, 38.34)])
    poly(R, "USB_DN", 1, [(142.45, 37.86), (142.45, yN), (134.25, yN), (134.25, 37.3), (133.25, 37.3), (133.25, 38.34)])
    poly(R, "USB_DN", 1, [(134.25, 37.3), (134.25, 38.34)])
    L = lens(R, tr)
    return R, L, tr


VIA_LEN = 1.1212          # KiCad counts a through via in the skew (DRC: 2 vias = 2.2424 mm)


def lens(R, tr):
    L = {"USB_DP": 0.0, "USB_DN": 0.0}
    for v in R.vias:
        if v[0] in L:
            L[v[0]] += VIA_LEN
    for net, li, p, q, w in list(R.tracks) + list(tr):
        if net in L:
            L[net] += math.hypot(q[0] - p[0], q[1] - p[1])
    return L


def bump_try(R, net, h, side, ids):
    """one 45 deg bump of height h on the first free long segment of `net` (B.Cu), or None."""
    c = 0.5
    need = 2 * h + c + 0.8
    g = R.g
    nid = R.nets[net]
    T = g.T[0.24][1]
    for k in ids:
        n_, li, p, q, w = R.tracks[k]
        L = math.hypot(q[0] - p[0], q[1] - p[1])
        if L < need or li != 1 or n_ != net or min(p[1], q[1]) < 53.0:
            continue
        ux, uy = (q[0] - p[0]) / L, (q[1] - p[1]) / L
        nx_, ny_ = -uy * side, ux * side
        a = (L - (2 * h + c)) / 2
        P1 = (p[0] + ux * a, p[1] + uy * a)
        P2 = (P1[0] + ux * h + nx_ * h, P1[1] + uy * h + ny_ * h)
        P3 = (P2[0] + ux * c, P2[1] + uy * c)
        P4 = (P3[0] + ux * h - nx_ * h, P3[1] + uy * h - ny_ * h)
        poly_ = [p, P1, P2, P3, P4, q]
        ok = True
        for A, B in zip(poly_[1:-1], poly_[2:-1]):
            n = int(math.hypot(B[0] - A[0], B[1] - A[1]) / 0.05) + 1
            for j in range(n + 1):
                x = A[0] + (B[0] - A[0]) * j / n
                y = A[1] + (B[1] - A[1]) * j / n
                ix, iy = g.cell(x, y)
                if abs(x - m.CX) < m.ZH + 0.8 and abs(y - m.CY) < m.ZH + 0.8:
                    ok = False
                    break
                if not (0 <= ix < m.W and 0 <= iy < m.H) or T[iy, ix] not in (m.FREE, nid):
                    ok = False
                    break
            if not ok:
                break
        if ok:
            return k, [(net, 1, A, B, w) for A, B in zip(poly_, poly_[1:]) if math.hypot(B[0] - A[0], B[1] - A[1]) > 1e-6]
    return None


def main():
    # the length match is made by the width of the F.Cu hop (dx2 = how far V2 sits west of the minimum): F.Cu is free of parts there, D+ is the short line
    cache = {}

    def d_of(dx2):
        R, L, tr = build(dx2)
        cache[round(dx2, 4)] = (R, L, tr)
        return L["USB_DN"] - L["USB_DP"]
    x0, x1 = 0.0, -0.3
    f0, f1 = d_of(x0), d_of(x1)
    print("dx2 %.3f dif %.3f | dx2 %.3f dif %.3f" % (x0, f0, x1, f1), flush=True)
    for _ in range(5):
        if abs(f1) < 0.03 or f1 == f0:
            break
        x2 = x1 - f1 * (x1 - x0) / (f1 - f0)
        x0, f0 = x1, f1
        x1 = max(-0.33, x2)
        f1 = d_of(x1)
        print("dx2 %.4f dif %.4f" % (x1, f1), flush=True)
    R, L, tr = cache[round(x1, 4)]
    log = {"dx2_mm": round(x1, 4), "comprimentos_mm": {k: round(v, 3) for k, v in L.items()}, "dif_final_mm": round(L["USB_DN"] - L["USB_DP"], 3)}
    log["vias"] = [[v[0]] + [round(c, 3) for c in v[1:]] for v in R.vias if v[0].startswith("USB")]
    m.write(R)
    b = pcbnew.LoadBoard(os.environ["R_DST"])
    za = pcbnew.ZONE(b)
    ls = pcbnew.LSET()
    ls.AddLayer(pcbnew.F_Cu)
    za.SetLayerSet(ls)
    za.SetZoneName("Troca USB")
    za.SetIsRuleArea(True)
    za.SetDoNotAllowTracks(False)
    za.SetDoNotAllowVias(False)
    za.SetDoNotAllowZoneFills(False)
    za.SetDoNotAllowFootprints(False)
    za.SetDoNotAllowPads(False)
    o = za.Outline()
    o.NewOutline()
    ys = [v[2] for v in R.vias if v[0] == "USB_DP"]
    xs = [v[1] for v in R.vias if v[0] == "USB_DP"]
    for x, y in ((min(xs) - 1.0, min(ys) - 1.0), (max(xs) + 1.0, min(ys) - 1.0), (max(xs) + 1.0, max(ys) + 1.0), (min(xs) - 1.0, max(ys) + 1.0)):
        o.Append(m.M(x), m.M(y))
    b.Add(za)
    pcbnew.SaveBoard(os.environ["R_DST"], b)
    json.dump(log, open(OUTJ, "w"), indent=1)
    print(json.dumps(log), flush=True)
    V.exige([os.environ["R_DST"], OUTJ], T0, "usb_b3b")


main()
