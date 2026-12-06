"""B3e step 1 (SPEC R38SL 8.28 item 1): equalises the locked USB pair PAD TO PAD, by editing the copper of an existing board. KiCad python.

    "C:/Program Files/KiCad/10.0/bin/python.exe" usb_b3e.py <src.kicad_pcb> <dst.kicad_pcb>

  * U201: the two long loops that joined pins 6-1 (D+) and 4-3 (D-) become one straight 2.3 mm link each (symmetric);
  * J201: both nets arrive on their B pad (D+ B6, D- B7) and reach the A pad through a joiner of the same length (D+ below the pads, D- above them);
  * U201 -> J201: the shorter D+ gets 4 bumps;  ball -> U201: D- (no vias) gets 4 bumps on the straight trunk, in the first free window;
  * any other copper (never a locked net) closer than the clearance to the new tracks is removed and reported (the closing stage routes it again).
"""
import math
import os
import shutil
import sys

import pcbnew

M, mm = pcbnew.FromMM, pcbnew.ToMM
W, CLR, CH = 0.24, 0.127, 0.1
LOCKED = ("USB_DP", "USB_DN", "XTALI", "XTALO", "RTC_XTALI", "RTC_XTALO")
VIA_LEN = 1.1212
GRAVE = []


def pts(t):
    return (mm(t.GetStart().x), mm(t.GetStart().y)), (mm(t.GetEnd().x), mm(t.GetEnd().y))


def seg_pt(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    L2 = dx * dx + dy * dy
    u = 0 if L2 == 0 else max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L2))
    return math.hypot(p[0] - a[0] - u * dx, p[1] - a[1] - u * dy)


def dist(a, b, c, d):
    def cr(o, p, q):
        return (p[0] - o[0]) * (q[1] - o[1]) - (p[1] - o[1]) * (q[0] - o[0])
    if cr(a, b, c) * cr(a, b, d) < 0 and cr(c, d, a) * cr(c, d, b) < 0:
        return 0.0
    return min(seg_pt(a, c, d), seg_pt(b, c, d), seg_pt(c, a, b), seg_pt(d, a, b))


def bumps(p, q, n, a, side, start, width, gap):
    """polyline p -> q (axis aligned) with n rectangular bumps (45 deg chamfer CH) of depth a towards `side` (unit vector); first bump `start` mm from p."""
    L = math.hypot(q[0] - p[0], q[1] - p[1])
    u = ((q[0] - p[0]) / L, (q[1] - p[1]) / L)

    def at(s, h):
        return (p[0] + u[0] * s + side[0] * h, p[1] + u[1] * s + side[1] * h)
    out = [p]
    s = start
    for _ in range(n):
        out += [at(s, 0), at(s + CH, CH), at(s + CH, a - CH), at(s + 2 * CH, a), at(s + width - 2 * CH, a), at(s + width - CH, a - CH), at(s + width - CH, CH), at(s + width, 0)]
        s += width + gap
    return out + [q]


def depth(need, n):
    return (need / n + 4 * CH * (2 - math.sqrt(2))) / 2


def obstacles(b, net, layer):
    for t in b.GetTracks():
        if t.GetNetname() == net:
            continue
        if t.Type() == pcbnew.PCB_VIA_T:
            p = (mm(t.GetPosition().x), mm(t.GetPosition().y))
            yield p, p, mm(t.GetWidth(pcbnew.F_Cu)) / 2, t
        elif t.GetLayer() == layer:
            a, c = pts(t)
            yield a, c, mm(t.GetWidth()) / 2, t
    for f in b.GetFootprints():
        for pd in f.Pads():
            if pd.GetNetname() == net or not pd.IsOnLayer(layer):
                continue
            bb = pd.GetBoundingBox()
            x0, y0, x1, y1 = mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())
            for e in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
                yield e[0], e[1], 0.0, None


def free(b, net, poly, locked_only=True):
    for a, c, r, item in obstacles(b, net, pcbnew.B_Cu):
        # copper that can be routed again does not block the search
        if locked_only and item is not None and item.GetNetname() not in LOCKED and item.GetNetname() not in ("GND",):
            continue
        for p, q in zip(poly, poly[1:]):
            if dist(p, q, a, c) < W / 2 + r + CLR - 1e-4:
                return False
    return True


def add(b, net, poly, new):
    for p, q in zip(poly, poly[1:]):
        if math.hypot(q[0] - p[0], q[1] - p[1]) < 1e-5:
            continue
        t = pcbnew.PCB_TRACK(b)
        t.SetStart(pcbnew.VECTOR2I(M(p[0]), M(p[1])))
        t.SetEnd(pcbnew.VECTOR2I(M(q[0]), M(q[1])))
        t.SetWidth(M(W))
        t.SetLayer(pcbnew.B_Cu)
        t.SetNet(b.FindNet(net))
        b.Add(t)
        GRAVE.append(t)
        new.append((net, p, q))


def rm(b, t):
    b.Remove(t)
    GRAVE.append(t)



def main():
    src, dst = sys.argv[1], sys.argv[2]
    b = pcbnew.LoadBoard(src)
    for t in list(b.GetTracks()):
        n = t.GetNetname()
        if n not in ("USB_DP", "USB_DN") or t.Type() == pcbnew.PCB_VIA_T:
            continue
        (x0, y0), (x1, y1) = pts(t)
        lo_y, hi_y, lo_x, hi_x = min(y0, y1), max(y0, y1), min(x0, x1), max(x0, x1)
        # J201 end and U201 -> J201 run
        if hi_x < 136 and hi_y < 40:
            rm(b, t)
        elif lo_y < 36 and hi_y < 38.4 and hi_x < 142.6:
            rm(b, t)
        # the U201 loops
        elif n == "USB_DP" and abs(x0 - 140.805) < 0.01 and abs(x1 - 140.805) < 0.01 and lo_y > 40 and hi_y < 42.1:
            rm(b, t)
        elif n == "USB_DN" and abs(max(y0, y1) - 42.0) < 0.01 and abs(min(y0, y1) - 40.745) < 0.01:
            rm(b, t)
        elif n == "USB_DP" and lo_x < 140.45 and hi_y < 42.05 and lo_y > 37 and hi_x < 140.9:
            rm(b, t)
        elif n == "USB_DN" and hi_x > 143.0 and hi_y < 40.2 and lo_y > 37:
            rm(b, t)

    new = []
    # U201 links
    add(b, "USB_DP", [(140.805, 42.0), (140.805, 40.3925), (140.55, 40.1375), (140.55, 37.8625)], new)
    add(b, "USB_DN", [(141.195, 42.0), (142.45, 40.745), (142.45, 40.1375), (142.45, 37.8625)], new)
    # J201: D+ arrives on B6, joiner under the pads to A6;  D- arrives on B7, joiner above the pads to A7
    yS, yT = 39.35, 36.9
    j_dp = 1.0 + 2 * (yS - 38.34)
    a_j = (j_dp - 1.0) / 2
    add(b, "USB_DN", [(142.45, 37.8625), (142.45, 34.9), (133.25, 34.9), (133.25, yT)], new)
    add(b, "USB_DN", [(133.25, yT), (133.25, 38.34)], new)
    add(b, "USB_DN", [(133.25, yT), (133.6, yT), (133.6, yT - a_j), (134.25, yT - a_j), (134.25, 38.34)], new)
    add(b, "USB_DP", [(134.75, 38.34), (134.75, yS), (133.75, yS), (133.75, 38.34)], new)
    # U201 -> J201: D+ is shorter
    d_dn = (37.8625 - 34.9) + (142.45 - 133.25) + (38.34 - 34.9)
    d_dp = (37.8625 - 36.58) + math.hypot(1.29, 1.29) + (139.26 - 134.75) + (38.34 - 35.29)
    a1 = depth(d_dn - d_dp, 4)
    add(b, "USB_DP", [(140.55, 37.8625), (140.55, 36.58), (139.26, 35.29)], new)
    add(b, "USB_DP", bumps((139.26, 35.29), (134.75, 35.29), 4, a1, (0, 1), 0.2, 0.55, 0.45) + [(134.75, 38.34)], new)
    # ball -> U201: D+ has two vias
    need = float(os.environ.get("U_NEED", 1.37))
    # straight D- stretches of the wide pair outside the BGA, with the side that points away from D+
    cands = [((139.105, 74.331), (139.105, 64.5), (-1, 0)), ((146.55, 79.395), (150.969, 79.395), (0, 1)),
             ((137.605, 61.481), (137.605, 58.019), (-1, 0)), ((140.015, 48.761), (140.015, 44.935), (1, 0))]
    chosen = None
    for n_, width, gap in ((4, 0.55, 0.4), (3, 0.55, 0.4), (2, 0.55, 0.4)):
        a2 = depth(need, n_)
        span = n_ * width + (n_ - 1) * gap
        for p0, p1, side in cands:
            L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
            s = 0.1
            while s + span < L - 0.1 and chosen is None:
                poly = bumps(p0, p1, n_, a2, side, s, width, gap)
                if free(b, "USB_DN", poly[1:-1], os.environ.get("U_ALL") is None):
                    chosen, where = poly, (p0, p1, n_, s)
                s += 0.05
            if chosen:
                break
        if chosen:
            break
    if chosen is None:
        sys.exit("no free window for the trunk bumps")
    p0, p1 = where[0], where[1]
    t = None
    for k in b.GetTracks():
        if k.GetNetname() == "USB_DN" and k.Type() != pcbnew.PCB_VIA_T:
            e = pts(k)
            if sorted((round(q[0], 3), round(q[1], 3)) for q in e) == sorted((p0, p1)):
                t = k
    if t is None:
        sys.exit("stretch %s %s not found" % (p0, p1))
    rm(b, t)
    add(b, "USB_DN", chosen, new)
    # rip what is now too close
    gone = []
    for net, p, q in new:
        for a, c, r, item in list(obstacles(b, net, pcbnew.B_Cu)):
            if item is None or item.GetNetname() in LOCKED or item.m_Uuid.AsString() in [g[0] for g in gone]:
                continue
            if dist(p, q, a, c) < W / 2 + r + CLR - 1e-4:
                gone.append((item.m_Uuid.AsString(), item.GetNetname(), item))
    for _, _, item in gone:
        rm(b, item)
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    pcbnew.SaveBoard(dst, b)
    for ext in (".kicad_pro", ".kicad_dru"):
        s_ = src.replace(".kicad_pcb", ext)
        if os.path.abspath(src) != os.path.abspath(dst) and os.path.exists(s_):
            shutil.copy2(s_, dst.replace(".kicad_pcb", ext))
    print("bumps U201->J201: 4 x %.3f | trunk: %d x %.3f on %s -> %s from %.2f mm | joiner %.2f mm" % (a1, where[2], a2, p0, p1, where[3], j_dp))
    print("copper removed:", sorted((g[1] for g in gone)))


main()
