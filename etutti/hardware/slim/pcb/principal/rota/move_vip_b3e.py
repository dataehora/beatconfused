"""B3e: moves each via that sits on an SMD pad to a free spot beside it, one at a time (KiCad python).   move_vip_b3e.py <src> <dst>
The old centre stays joined to the new via by short legs on every layer that used it (pad layer included). Locked nets are never touched."""
import heapq
import math
import shutil
import sys

import pcbnew

import confere_travados as CT
import vip_b3e

M, mm = pcbnew.FromMM, pcbnew.ToMM
VD, VH = 0.45, 0.2
src, dst = sys.argv[1], sys.argv[2]
b = pcbnew.LoadBoard(src)
ol = pcbnew.SHAPE_POLY_SET()
b.GetBoardPolygonOutlines(ol, True)
CU = (pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu)
GRAVE = []


def V(x, y):
    return pcbnew.VECTOR2I(M(x), M(y))


def XY(p):
    return mm(p.x), mm(p.y)


def track(a, c, net, w, layer):
    t = pcbnew.PCB_TRACK(b)
    t.SetStart(V(*a))
    t.SetEnd(V(*c))
    t.SetWidth(M(w))
    t.SetLayer(layer)
    t.SetNet(b.FindNet(net))
    return t


def via(p, net):
    v = pcbnew.PCB_VIA(b)
    v.SetPosition(V(*p))
    v.SetViaType(pcbnew.VIATYPE_THROUGH)
    v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
    v.SetWidth(M(VD))
    v.SetDrill(M(VH))
    v.SetNet(b.FindNet(net))
    return v


def clear(shape, layer, net, clr, tracks, pads):
    for t in tracks:
        if t.GetNetname() != net and (t.Type() == pcbnew.PCB_VIA_T or t.GetLayer() == layer) and t.GetEffectiveShape(layer).Collide(shape, M(clr)):
            return False
    return not any(p.GetNetname() != net and p.IsOnLayer(layer) and p.GetEffectiveShape(layer).Collide(shape, M(clr)) for p in pads)


def largas(net, w0):
    return (max(w0, 0.3),) if net in ("VBUS", "BB_L1", "BB_L2") else (min(w0, 0.2), 0.127)


def legs(a, c):
    dx, dy = c[0] - a[0], c[1] - a[1]
    d = min(abs(dx), abs(dy))
    sx, sy = math.copysign(1, dx), math.copysign(1, dy)
    yield [a, c]
    yield [a, (a[0] + sx * d, a[1] + sy * d), c]
    yield [a, (c[0] - sx * d, c[1] - sy * d), c]
    yield [a, (c[0], a[1]), c]
    yield [a, (a[0], c[1]), c]


def astar(p, q, net, layer, w, clr, tracks, pads, cache, step=0.05):
    goal = (round((q[0] - p[0]) / step), round((q[1] - p[1]) / step))

    def at(n):
        return (p[0] + n[0] * step, p[1] + n[1] * step)

    def free(n):
        k = (n, layer, w, clr)
        if k not in cache:
            a = at(n)
            cache[k] = clear(track(a, (a[0] + 0.001, a[1]), net, w + 0.004, layer).GetEffectiveShape(layer), layer, net, clr, tracks, pads)
        return cache[k]
    heap, best, prev = [(0.0, 0.0, (0, 0))], {(0, 0): 0.0}, {}
    while heap:
        _, g, n = heapq.heappop(heap)
        if math.dist(at(n), q) <= step:
            pts = [q, at(n)]
            while n in prev:
                n = prev[n]
                pts.append(at(n))
            pts = pts[::-1]
            out = [pts[0]]
            for a, c, d in zip(pts, pts[1:], pts[2:]):
                if abs((c[0] - a[0]) * (d[1] - c[1]) - (c[1] - a[1]) * (d[0] - c[0])) > 1e-9:
                    out.append(c)
            return out + [pts[-1]]
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            m = (n[0] + dx, n[1] + dy)
            h = g + math.hypot(dx, dy)
            if abs(m[0] - goal[0]) > 60 or abs(m[1] - goal[1]) > 60 or h > 120 or h >= best.get(m, 1e9) or not free(m):
                continue
            best[m], prev[m] = h, n
            heapq.heappush(heap, (h + math.dist(m, goal), h, m))
    return None


done, left = 0, []
for ref, num, old in vip_b3e.lista(b):
    net, p = old.GetNetname(), XY(old.GetPosition())
    if net in CT.NETS:
        left.append((ref, num, net, "locked"))
        continue
    pads_all = [pd for f in b.GetFootprints() for pd in f.Pads()]
    near_pads = [pd for pd in pads_all if math.dist(XY(pd.GetPosition()), p) < 6]
    tracks = [t for t in b.GetTracks() if t.m_Uuid.AsString() != old.m_Uuid.AsString()
              and min(math.dist(XY(t.GetStart()), p), math.dist(XY(t.GetEnd()), p)) < 15]
    use = {}
    for t in tracks:
        if t.Type() != pcbnew.PCB_VIA_T and t.GetNetname() == net:
            if t.HitTest(old.GetPosition(), M(0.15)):
                use[t.GetLayer()] = max(use.get(t.GetLayer(), 0), mm(t.GetWidth()))
    for pd in near_pads:
        if pd.GetNetname() == net and pd.HitTest(old.GetPosition()):
            use.setdefault(pcbnew.B_Cu if pd.IsOnLayer(pcbnew.B_Cu) else pcbnew.F_Cu, 0.127)
    # copper that only touched the old via (not at its centre) is first tied to that centre
    for t in tracks:
        if t.Type() != pcbnew.PCB_VIA_T and t.GetNetname() == net:
            for e in (XY(t.GetStart()), XY(t.GetEnd())):
                if 0.002 < math.dist(e, p) < VD / 2 + mm(t.GetWidth()) / 2:
                    tie = track(e, p, net, mm(t.GetWidth()), t.GetLayer())
                    b.Add(tie)
                    GRAVE.append(tie)
                    use[t.GetLayer()] = max(use.get(t.GetLayer(), 0), mm(t.GetWidth()))
    cands = sorted(((p[0] + i * 0.025, p[1] + j * 0.025) for i in range(-80, 81) for j in range(-80, 81)), key=lambda q: math.dist(p, q))
    found, cache = None, {}
    for clr, slow, reach in ((0.1285, False, 2.0), (0.1285, True, 3.0)):
        tried = []
        for q in cands:
            if slow and (len(tried) >= 25 or any(math.dist(q, t_) < 0.2 for t_ in tried)):
                continue
            if not 0.25 < math.dist(p, q) <= reach:
                continue
            v = via(q, net)
            probe = v.GetEffectiveShape(pcbnew.B_Cu)
            if any(pd.IsOnLayer(l) and pd.GetEffectiveShape(l).Collide(probe, M(0.03)) for pd in near_pads for l in (pcbnew.F_Cu, pcbnew.B_Cu)):
                continue
            if any(t.Type() == pcbnew.PCB_VIA_T and math.dist(XY(t.GetPosition()), q) < VH + 0.25 for t in tracks):
                continue
            if any(pd.HasHole() and math.dist(XY(pd.GetPosition()), q) < 1.2 for pd in near_pads):
                continue
            if not all(ol.Collide(V(q[0] + i, q[1] + j)) for i, j in ((0.7, 0), (-0.7, 0), (0, 0.7), (0, -0.7))):
                continue
            if not all(clear(v.GetEffectiveShape(l), l, net, clr, tracks, near_pads) for l in CU):
                continue
            if slow:
                tried.append(q)
            new = [v]
            for layer, w0 in use.items():
                path = next((([track(a, c, net, w, layer) for a, c in zip(pts, pts[1:]) if math.dist(a, c) > 1e-4])
                             for w in largas(net, w0) for pts in legs(p, q)
                             if all(clear(track(a, c, net, w, layer).GetEffectiveShape(layer), layer, net, clr, tracks, near_pads)
                                    for a, c in zip(pts, pts[1:]) if math.dist(a, c) > 1e-4)), None)
                if path is None and slow:
                    for w in largas(net, w0):
                        pts = astar(p, q, net, layer, w, clr, tracks, near_pads, cache)
                        if pts:
                            path = [track(a, c, net, w, layer) for a, c in zip(pts, pts[1:]) if math.dist(a, c) > 1e-4]
                            break
                if path is None:
                    break
                new += path
            else:
                found = (q, new, clr)
                break
        if found:
            break
    if found:
        b.Remove(old)
        GRAVE.append(old)
        for it in found[1]:
            b.Add(it)
            GRAVE.append(it)
        done += 1
        print("  %-5s %-4s %-10s -> (%.3f, %.3f), %.2f mm, folga %.3f" % (ref, num, net, *found[0], math.dist(p, found[0]), found[2]))
    else:
        left.append((ref, num, net, "sem vaga"))
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(dst, b)
for e in (".kicad_pro", ".kicad_dru"):
    shutil.copy2(src.replace(".kicad_pcb", e), dst.replace(".kicad_pcb", e))
print("movidas:", done, "| restantes:", left)
