"""B3e: last vias on pads, one at a time (KiCad python).  local_vip_b3e.py <src> <dst> REF:PAD
The via is removed; if its net splits, a 3-layer A* (F.Cu, In1, B.Cu; 0.05 mm grid; new vias never on a pad) joins the two pieces again. No other copper is touched."""
import heapq
import math
import shutil
import sys

import pcbnew

import confere_travados as CT
import vip_b3e

M, mm = pcbnew.FromMM, pcbnew.ToMM
VD, VH, ST = 0.45, 0.2, 0.05
CLR = 0.1285
src, dst, alvo = sys.argv[1:4]
b = pcbnew.LoadBoard(src)
LY = (pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.B_Cu)
CU = (pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu)
SOFT = "--soft" in sys.argv
ref, num = alvo.split(":")
if ref == "net":
    net, p0 = num, None
else:
    old = next(v for a, n, v in vip_b3e.lista(b) if a == ref and n == num)
    net, p0 = old.GetNetname(), (mm(old.GetPosition().x), mm(old.GetPosition().y))
    b.Remove(old)
HARD = set(CT.NETS) | {"GND", "+3V3", "VBUS", "BB_L1", "BB_L2"}
W = (0.3, 0.2, 0.127) if net in ("BB_L1", "BB_L2", "VBUS") else (0.127,)


def V(x, y):
    return pcbnew.VECTOR2I(M(x), M(y))


def XY(p):
    return mm(p.x), mm(p.y)


def track(a, c, w, layer):
    t = pcbnew.PCB_TRACK(b)
    t.SetStart(V(*a))
    t.SetEnd(V(*c))
    t.SetWidth(M(w))
    t.SetLayer(layer)
    t.SetNet(b.FindNet(net))
    return t


def via(p):
    v = pcbnew.PCB_VIA(b)
    v.SetPosition(V(*p))
    v.SetViaType(pcbnew.VIATYPE_THROUGH)
    v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
    v.SetWidth(M(VD))
    v.SetDrill(M(VH))
    v.SetNet(b.FindNet(net))
    return v


mine = [t for t in b.GetTracks() if t.GetNetname() == net] + [pd for f in b.GetFootprints() for pd in f.Pads() if pd.GetNetname() == net]


def layers(x):
    if isinstance(x, pcbnew.PAD):
        return [l for l in CU if x.IsOnLayer(l)]
    return list(CU) if x.Type() == pcbnew.PCB_VIA_T else [x.GetLayer()]


def touch(a, c):
    return any(a.GetEffectiveShape(l).Collide(c.GetEffectiveShape(l), 0) for l in set(layers(a)) & set(layers(c)))


group = list(range(len(mine)))


def root(i):
    while group[i] != i:
        group[i] = group[group[i]]
        i = group[i]
    return i


for i in range(len(mine)):
    for j in range(i):
        if root(i) != root(j) and touch(mine[i], mine[j]):
            group[root(i)] = root(j)
clusters = {}
for i, x in enumerate(mine):
    clusters.setdefault(root(i), []).append(x)
cl = sorted(clusters.values(), key=len)
print("pieces of", net, [len(c) for c in cl])
if p0 is None:
    if len(cl) < 2:
        sys.exit("nothing to join")
    x = cl[0][0]
    p0 = XY(x.GetPosition())
near = lambda q, r: math.dist(q, p0) < r
tracks = [t for t in b.GetTracks() if min(math.dist(XY(t.GetStart()), p0), math.dist(XY(t.GetEnd()), p0)) < 25]
pads = [pd for f in b.GetFootprints() for pd in f.Pads() if near(XY(pd.GetPosition()), 14)]
GRAVE = []


def clear(shape, layer, hit=None):
    for t in tracks:
        if SOFT and t.GetNetname() != net and t.GetNetname() not in HARD and (t.Type() == pcbnew.PCB_VIA_T or t.GetLayer() == layer):
            if hit is not None and t.GetEffectiveShape(layer).Collide(shape, M(CLR)):
                hit[t.m_Uuid.AsString()] = t
            continue
        if t.GetNetname() != net and (t.Type() == pcbnew.PCB_VIA_T or t.GetLayer() == layer) and t.GetEffectiveShape(layer).Collide(shape, M(CLR)):
            return False
    return not any(q.GetNetname() != net and q.IsOnLayer(layer) and q.GetEffectiveShape(layer).Collide(shape, M(CLR)) for q in pads)


def samples(items):
    out = {}
    for x in items:
        if isinstance(x, pcbnew.PAD):
            pts = [XY(x.GetPosition())]
        elif x.Type() == pcbnew.PCB_VIA_T:
            pts = [XY(x.GetPosition())]
        else:
            a, c = XY(x.GetStart()), XY(x.GetEnd())
            n = int(math.dist(a, c) / 0.1) + 1
            pts = [(a[0] + (c[0] - a[0]) * i / n, a[1] + (c[1] - a[1]) * i / n) for i in range(n + 1)]
        for q in pts:
            if near(q, 8):
                for l in layers(x):
                    if l in LY:
                        out.setdefault((round(q[0] / ST), round(q[1] / ST), l), q)
    return out


if len(cl) > 1:
    S, G = samples(cl[0]), samples([x for c_ in cl[1:] for x in c_])
    fc, vc = {}, {}

    def at(n):
        return (n[0] * ST, n[1] * ST)

    def free(n, w):
        k = (n, w)
        if k not in fc:
            a = at(n)
            hit = {}
            fc[k] = (clear(track(a, (a[0] + 0.001, a[1]), w + 0.006, n[2]).GetEffectiveShape(n[2]), n[2], hit), len(hit))
        return fc[k][0]

    def viaok(x, y):
        if (x, y) not in vc:
            q = at((x, y))
            v = via(q)
            probe = v.GetEffectiveShape(pcbnew.B_Cu)
            vc[x, y] = (not any(pd.IsOnLayer(l) and pd.GetEffectiveShape(l).Collide(probe, M(0.03)) for pd in pads for l in (pcbnew.F_Cu, pcbnew.B_Cu))
                        and not any(t.Type() == pcbnew.PCB_VIA_T and math.dist(XY(t.GetPosition()), q) < VH + 0.25 for t in tracks)
                        and all(clear(v.GetEffectiveShape(l), l) for l in CU))
            if SOFT:
                hit = {}
                for l in CU:
                    clear(v.GetEffectiveShape(l), l, hit)
                vc[x, y] = vc[x, y] and len(hit) <= 8
        return vc[x, y]
    found = None
    for w in W:
        heap = [(0.0, 0.0, n) for n in S]
        best, prev = {n: 0.0 for n in S}, {}
        heapq.heapify(heap)
        while heap and not found:
            _, g, n = heapq.heappop(heap)
            if g > best[n]:
                continue
            if n in G:
                path = [n]
                while path[-1] in prev:
                    path.append(prev[path[-1]])
                found = (path[::-1], w)
                break
            step = [((n[0] + dx, n[1] + dy, n[2]), math.hypot(dx, dy)) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if dx or dy]
            if viaok(n[0], n[1]):
                step += [((n[0], n[1], l), 12.0) for l in LY if l != n[2]]
            for m, c in step:
                h = g + c + (6.0 * fc[m, w][1] if SOFT and (m, w) in fc else 0)
                if h < best.get(m, 1e18) and abs(m[0] * ST - p0[0]) < 7 and abs(m[1] * ST - p0[1]) < 7 and (m in G or free(m, w)):
                    best[m], prev[m] = h, n
                    heapq.heappush(heap, (h, h, m))
        if found:
            break
    if not found:
        sys.exit("SEM CAMINHO")
    path, w = found
    pts = [S[path[0]]] + [at(n) for n in path] + [G[path[-1]]]
    ly = [path[0][2]] + [n[2] for n in path] + [path[-1][2]]
    new, start = [], 0
    for i in range(1, len(pts)):
        turn = i + 1 < len(pts) and ly[i + 1] == ly[i] and abs((pts[i][0] - pts[start][0]) * (pts[i + 1][1] - pts[i][1]) - (pts[i][1] - pts[start][1]) * (pts[i + 1][0] - pts[i][0])) < 1e-9
        if not turn:
            if math.dist(pts[start], pts[i]) > 1e-4:
                new.append(track(pts[start], pts[i], w, ly[i]))
            if i + 1 < len(pts) and ly[i + 1] != ly[i]:
                new.append(via(pts[i]))
            start = i
    if SOFT:
        gone = {}
        for t in new:
            for l in (CU if t.Type() == pcbnew.PCB_VIA_T else [t.GetLayer()]):
                clear(t.GetEffectiveShape(l), l, gone)
        for t in gone.values():
            b.Remove(t)
        print("ripped", sorted(t.GetNetname() for t in gone.values()))
        open(dst + ".nets", "w").write(" ".join(sorted({t.GetNetname() for t in gone.values()})))
    for t in new:
        b.Add(t)
        GRAVE.append(t)
    print("joined with width %.3f, %d items" % (w, len(new)))
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(dst, b)
for e in (".kicad_pro", ".kicad_dru"):
    shutil.copy2(src.replace(".kicad_pcb", e), dst.replace(".kicad_pcb", e))
