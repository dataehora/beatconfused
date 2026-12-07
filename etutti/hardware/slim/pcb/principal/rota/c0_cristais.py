"""Session C0 (SPEC R39SL item 2): the local crystal correction. KiCad python.

    c0_cristais.py <board.kicad_pcb> [...]

On every board given (placed or routed): R102 moves next to the XTALI ball (P11) and Y101 gets the new LCSC code (SCTF SX3B24.000F0810F30, C2901675, ESR 30 ohm,
drive level 100 uW max, same 3225 land and 8 pF load). On a routed board (it has XTAL_B tracks) also: XTALI rejoined where the old R102 pad closed it, a stub to the
new R102 pad, and XTAL_B (R102.2 -> R103.1) routed again by a small two-layer grid search; zones refilled. Idempotent: a board already moved is left alone.
"""
import heapq
import math
import sys

import pcbnew

M, mm = pcbnew.FromMM, pcbnew.ToMM
NEW_R102 = (156.1, 61.94)          # centre; pad 1 (XTALI) at y 62.45, pad 2 (XTAL_B) at y 61.43
LCSC_Y101 = "C2901675"
DESC_Y101 = "C0/R39SL: SCTF SX3B24.000F0810F30 (ESR 30 ohm max, C0 3 pF, DL 100 uW max, 8 pF); substitui o C524739, cuja folha nao declara DL maximo"
W, CL, VIA, DRILL = 0.2, 0.152, 0.45, 0.2
GRID = 0.1
WIN = (150.0, 52.0, 164.0, 63.0)
F, B = pcbnew.F_Cu, pcbnew.B_Cu
KEEP = []


def P(x, y):
    return pcbnew.VECTOR2I(M(x), M(y))


def track(b, a, c, net, layer, w=W):
    t = pcbnew.PCB_TRACK(b)
    t.SetStart(P(*a))
    t.SetEnd(P(*c))
    t.SetWidth(M(w))
    t.SetLayer(layer)
    t.SetNet(b.FindNet(net))
    b.Add(t)
    KEEP.append(t)


def via(b, a, net):
    v = pcbnew.PCB_VIA(b)
    v.SetPosition(P(*a))
    v.SetWidth(M(VIA))
    v.SetDrill(M(DRILL))
    v.SetViaType(pcbnew.VIATYPE_THROUGH)
    v.SetLayerPair(F, B)
    v.SetNet(b.FindNet(net))
    b.Add(v)
    KEEP.append(v)


def remove(b, t):
    b.Remove(t)
    KEEP.append(t)


def seg_dist(p, a, c):
    ax, ay, cx, cy = a[0], a[1], c[0], c[1]
    dx, dy = cx - ax, cy - ay
    L = dx * dx + dy * dy
    u = 0.0 if L == 0 else max(0.0, min(1.0, ((p[0] - ax) * dx + (p[1] - ay) * dy) / L))
    return math.hypot(p[0] - ax - u * dx, p[1] - ay - u * dy)


def route_xtal_b(b):
    net = "XTAL_B"
    segs, rects, smd = [], [], []
    for t in b.GetTracks():
        n = t.GetNetname()
        if t.Type() == pcbnew.PCB_VIA_T:
            q = (mm(t.GetPosition().x), mm(t.GetPosition().y))
            segs.append((n, None, q, q, mm(t.GetWidth(F)) / 2))
        else:
            segs.append((n, t.GetLayer(), (mm(t.GetStart().x), mm(t.GetStart().y)), (mm(t.GetEnd().x), mm(t.GetEnd().y)), mm(t.GetWidth()) / 2))
    for f in b.GetFootprints():
        for p in f.Pads():
            bb = p.GetBoundingBox()
            r = (mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom()))
            lay = None if p.HasHole() else (F if p.IsOnLayer(F) else B)
            rects.append((p.GetNetname(), lay, r))

    def rdist(q, r):
        return math.hypot(max(r[0] - q[0], 0, q[0] - r[2]), max(r[1] - q[1], 0, q[1] - r[3]))

    def free(q, layer, half, any_pad=False):
        for n, l, a, c, hw in segs:
            if n != net and (l is None or l == layer or any_pad) and seg_dist(q, a, c) < hw + half + CL:
                return False
        for n, l, r in rects:
            if (n != net or any_pad) and (l is None or l == layer) and rdist(q, r) < half + CL:
                return False
        return True

    nx, ny = int((WIN[2] - WIN[0]) / GRID) + 1, int((WIN[3] - WIN[1]) / GRID) + 1
    xy = lambda i, j: (round(WIN[0] + i * GRID, 3), round(WIN[1] + j * GRID, 3))
    ij = lambda q: (int(round((q[0] - WIN[0]) / GRID)), int(round((q[1] - WIN[1]) / GRID)))
    cache = {}

    def ok(i, j, l):
        k = (i, j, l)
        if k not in cache:
            cache[k] = free(xy(i, j), l, W / 2)
        return cache[k]

    def okvia(i, j):
        k = (i, j, "v")
        if k not in cache:
            cache[k] = free(xy(i, j), F, VIA / 2, True) and free(xy(i, j), B, VIA / 2, True)
        return cache[k]

    start_xy = pad_xy(b, "R102", "2")
    goal_xy = pad_xy(b, "R103", "1")
    s = ij(start_xy) + (B,)
    g = ij(goal_xy) + (B,)
    best, prev, h = {s: 0.0}, {}, [(0.0, 0.0, s)]
    steps = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]
    while h:
        _, d, n = heapq.heappop(h)
        if n == g:
            break
        if d > best[n]:
            continue
        i, j, l = n
        nb = [((i + a, j + c, l), math.hypot(a, c) * GRID) for a, c in steps if 0 <= i + a < nx and 0 <= j + c < ny and ok(i + a, j + c, l)]
        if okvia(i, j):
            nb.append(((i, j, F if l == B else B), 1.5))
        for m, w in nb:
            if n in prev and prev[n][2] == l and m[2] == l:      # small bend penalty
                pi, pj, _l = prev[n]
                if (i - pi, j - pj) != (m[0] - i, m[1] - j):
                    w += 0.03
            if d + w < best.get(m, 1e9):
                best[m] = d + w
                prev[m] = n
                heapq.heappush(h, (d + w + math.hypot(m[0] - g[0], m[1] - g[1]) * GRID, d + w, m))
    if g not in best:
        sys.exit("ERRO: XTAL_B sem caminho")
    path = [g]
    while path[-1] != s:
        path.append(prev[path[-1]])
    path.reverse()
    pts = [(xy(i, j), l) for i, j, l in path]
    pts[0], pts[-1] = (start_xy, B), (goal_xy, B)
    out = [pts[0]]
    for k in range(1, len(pts) - 1):
        a, c, d = out[-1], pts[k], pts[k + 1]
        if a[1] == c[1] == d[1] and abs((c[0][0] - a[0][0]) * (d[0][1] - a[0][1]) - (c[0][1] - a[0][1]) * (d[0][0] - a[0][0])) < 1e-6:
            continue
        out.append(c)
    out.append(pts[-1])
    nv = 0
    for a, c in zip(out, out[1:]):
        if a[1] != c[1]:
            via(b, a[0], net)
            nv += 1
        elif a[0] != c[0]:
            track(b, a[0], c[0], net, a[1])
    print("  XTAL_B refeita: %.2f mm, %d vias" % (sum(math.dist(a[0], c[0]) for a, c in zip(out, out[1:]) if a[1] == c[1]), nv))


def pad_xy(b, ref, num):
    for p in b.FindFootprintByReference(ref).Pads():
        if p.GetNumber() == num:
            q = p.GetPosition()
            return (round(mm(q.x), 3), round(mm(q.y), 3))


def near(q, a):
    return abs(mm(q.x) - a[0]) < 0.02 and abs(mm(q.y) - a[1]) < 0.02


def find(b, net, a, c):
    for t in b.GetTracks():
        if t.GetNetname() == net and t.Type() != pcbnew.PCB_VIA_T:
            s, e = t.GetStart(), t.GetEnd()
            if (near(s, a) and near(e, c)) or (near(s, c) and near(e, a)):
                return t


def main():
    for path in sys.argv[1:]:
        b = pcbnew.LoadBoard(path)
        r = b.FindFootprintByReference("R102")
        old = (mm(r.GetPosition().x), mm(r.GetPosition().y))
        y = b.FindFootprintByReference("Y101")
        for fl in y.GetFields():
            if fl.GetName().upper() == "LCSC":
                fl.SetText(LCSC_Y101)
            if fl.GetName() == "Description":
                fl.SetText(DESC_Y101)
        routed = any(t.GetNetname() == "XTAL_B" for t in b.GetTracks())
        if math.dist(old, NEW_R102) > 0.01:
            r.SetPosition(P(*NEW_R102))
            print("%s: R102 (%.2f, %.2f) -> (%.2f, %.2f)" % (path, old[0], old[1], *NEW_R102))
            if routed:
                for t in [t for t in b.GetTracks() if t.GetNetname() == "XTAL_B"]:
                    remove(b, t)
                tiny = find(b, "XTALI", (158.0, 58.51), (158.0, 58.5))
                diag = find(b, "XTALI", (158.0, 58.5), (155.55, 60.95))
                vert = find(b, "XTALI", (155.55, 62.2), (155.55, 64.3))
                if not (tiny and diag and vert):
                    sys.exit("ERRO: trilhas XTALI esperadas nao encontradas")
                for t in (tiny, diag, vert):
                    remove(b, t)
                track(b, (157.75, 58.75), (155.55, 60.95), "XTALI", B)
                track(b, (155.55, 62.2), (155.55, 62.45), "XTALI", B)
                track(b, (155.55, 62.45), (155.55, 64.3), "XTALI", B)
                track(b, (155.55, 62.45), (156.1, 62.45), "XTALI", B)
                route_xtal_b(b)
                pcbnew.ZONE_FILLER(b).Fill(b.Zones())
        else:
            print("%s: R102 ja no lugar" % path)
        pcbnew.SaveBoard(path, b)
        print("  Y101 LCSC:", [fl.GetText() for fl in y.GetFields() if fl.GetName().upper() == "LCSC"])


if __name__ == "__main__":
    main()
