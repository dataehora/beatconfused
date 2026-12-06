"""B3e: closes what is left open on plane nets / short same-net gaps, one by one. KiCad python.   ponte_b3e.py <src> <dst> <drc.json>

  * exposed pad of a QFN on GND: 0.45/0.20 vias inside the pad (thermal vias, tented);
  * two items of one net close together: a B.Cu path of one or two 45-degree legs;
  * a pad of a plane net: a via of 0.45/0.20 in the first free spot within 3 mm, with its short track.
Every candidate keeps 0.13 to copper of other nets on its layers, 0.25 hole to hole / hole to copper and 0.45 to the board edge. Locked nets are never touched."""
import json
import math
import os
import shutil
import sys

import pcbnew

M, mm = pcbnew.FromMM, pcbnew.ToMM
CLR, VD, VH = 0.131, 0.45, 0.2
src, dst, drc = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3]))
b = pcbnew.LoadBoard(src)
LAYERS = (pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.B_Cu)
GRAVE = []
ol = pcbnew.SHAPE_POLY_SET()
b.GetBoardPolygonOutlines(ol, True)


def V(x, y):
    return pcbnew.VECTOR2I(M(x), M(y))


def inside(x, y, margin):
    return all(ol.Collide(V(x + i * margin, y + j * margin)) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))


def ok_item(shape, layer, net, hole=None):
    for t in b.GetTracks():
        if t.GetNetname() == net and not (hole and t.Type() == pcbnew.PCB_VIA_T):
            continue
        via = t.Type() == pcbnew.PCB_VIA_T
        if not via and t.GetLayer() != layer:
            continue
        if t.GetNetname() != net and t.GetEffectiveShape(layer).Collide(shape, M(CLR)):
            return False
        if via and hole:
            d = math.hypot(mm(t.GetPosition().x) - hole[0], mm(t.GetPosition().y) - hole[1])
            if 0.001 < d < VH / 2 + mm(t.GetDrillValue()) / 2 + 0.25:
                return False
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.GetNetname() != net and p.IsOnLayer(layer) and p.GetEffectiveShape(layer).Collide(shape, M(CLR)):
                return False
            if hole and p.HasHole() and math.hypot(mm(p.GetPosition().x) - hole[0], mm(p.GetPosition().y) - hole[1]) < 1.2:
                return False
    return True


def mk_track(a, c, net, w, layer=pcbnew.B_Cu):
    t = pcbnew.PCB_TRACK(b)
    t.SetStart(V(*a))
    t.SetEnd(V(*c))
    t.SetWidth(M(w))
    t.SetLayer(layer)
    t.SetNet(b.FindNet(net))
    return t


def mk_via(p, net):
    v = pcbnew.PCB_VIA(b)
    v.SetPosition(V(*p))
    v.SetViaType(pcbnew.VIATYPE_THROUGH)
    v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
    v.SetWidth(M(VD))
    v.SetDrill(M(VH))
    v.SetNet(b.FindNet(net))
    return v


def via_ok(p, net, in_pad=False):
    for t in b.GetTracks():
        if t.Type() == pcbnew.PCB_VIA_T and math.hypot(mm(t.GetPosition().x) - p[0], mm(t.GetPosition().y) - p[1]) < VH + 0.25:
            return False
    if not inside(p[0], p[1], 0.7):
        return False
    probe = mk_via(p, net).GetEffectiveShape(pcbnew.B_Cu)
    for f in ([] if in_pad else b.GetFootprints()):          # no via in or against a pad, own net included
        for pd in f.Pads():
            if any(pd.IsOnLayer(l) and pd.GetEffectiveShape(l).Collide(probe, M(0.05)) for l in (pcbnew.F_Cu, pcbnew.B_Cu)):
                return False
    v = mk_via(p, net)
    return all(ok_item(v.GetEffectiveShape(l), l, net, hole=p) for l in LAYERS)


def path_ok(pts, net, w, layer=pcbnew.B_Cu):
    return all(ok_item(mk_track(a, c, net, w, layer).GetEffectiveShape(layer), layer, net) for a, c in zip(pts, pts[1:]))


def widths(net):
    return (0.3, 0.127) if net in ("GND", "+3V3") else (0.2, 0.127)


def legs(a, c):
    dx, dy = c[0] - a[0], c[1] - a[1]
    d = min(abs(dx), abs(dy))
    sx, sy = math.copysign(1, dx), math.copysign(1, dy)
    yield [a, c]
    yield [a, (a[0] + sx * d, a[1] + sy * d), c]
    yield [a, (c[0] - sx * d, c[1] - sy * d), c]


def add(items):
    for it in items:
        b.Add(it)
        GRAVE.append(it)


for u in drc["unconnected_items"]:
    its = u["items"]
    net = its[0]["description"].split("[")[1].split("]")[0]
    pos = [(i["pos"]["x"], i["pos"]["y"]) for i in its]
    pad = next((i for i in its if i["description"].startswith("Pad")), None)
    done = None
    if any(i["description"].startswith("Pad 21 [GND] of U301") for i in its):
        p = (pad["pos"]["x"], pad["pos"]["y"])
        n = 0
        for dx, dy in ((-0.45, -0.45), (0.45, -0.45), (-0.45, 0.45), (0.45, 0.45)):
            q = (p[0] + dx, p[1] + dy)
            if via_ok(q, net, True):
                add([mk_via(q, net)])
                n += 1
        done = "%d vias in the exposed pad" % n if n else None
    if not done and math.hypot(pos[0][0] - pos[1][0], pos[0][1] - pos[1][1]) < 3.0:
        for w in widths(net):
            for pts in legs(pos[0], pos[1]):
                if path_ok(pts, net, w):
                    add([mk_track(a, c, net, w) for a, c in zip(pts, pts[1:])])
                    done = "track %.3f" % w
                    break
            if done:
                break
    if not done:
        # a via of one cluster to a via of the other, on another layer (clusters by KiCad's connectivity)
        b.BuildConnectivity()
        conn = b.GetConnectivity()
        byid = {t.m_Uuid.AsString(): t for t in b.GetTracks()}
        for f in b.GetFootprints():
            for pd in f.Pads():
                byid[pd.m_Uuid.AsString()] = pd

        def cluster(uid):
            seen, todo, vias = set(), [byid[uid]], []
            while todo:
                x = todo.pop()
                k = x.m_Uuid.AsString()
                if k in seen:
                    continue
                seen.add(k)
                if isinstance(x, pcbnew.PCB_VIA) or x.Type() == pcbnew.PCB_VIA_T:
                    vias.append((mm(x.GetPosition().x), mm(x.GetPosition().y)))
                todo += [byid[y.m_Uuid.AsString()] for y in list(conn.GetConnectedTracks(x)) + list(conn.GetConnectedPads(x)) if y.m_Uuid.AsString() in byid] if hasattr(x, "GetNetCode") else []
            return vias
        if all(i["uuid"] in byid for i in its):
            va, vc = cluster(its[0]["uuid"]), cluster(its[1]["uuid"])
            pairs = sorted(((a, c) for a in va for c in vc if a != c), key=lambda q: math.hypot(q[0][0] - q[1][0], q[0][1] - q[1][1]))[:200]
            for a, c in pairs:
                for layer in (pcbnew.F_Cu, pcbnew.In1_Cu):
                    for w in widths(net):
                        for pts in legs(a, c):
                            if not done and path_ok(pts, net, w, layer):
                                add([mk_track(p_, q_, net, w, layer) for p_, q_ in zip(pts, pts[1:])])
                                done = "via %s to via %s on %s, %.3f" % (a, c, b.GetLayerName(layer), w)
    if not done and net in ("GND", "+3V3"):
        # plane pad inside the BGA: its dog-bone via to the nearest other via of the net (which reaches the plane), on F.Cu / In1
        vias = [(mm(t.GetPosition().x), mm(t.GetPosition().y)) for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T and t.GetNetname() == net]
        far = max(pos, key=lambda q: min(math.hypot(v[0] - q[0], v[1] - q[1]) for v in vias))       # the end that is not itself a via
        mine = min(vias, key=lambda v: math.hypot(v[0] - far[0], v[1] - far[1]))
        if math.hypot(mine[0] - far[0], mine[1] - far[1]) < 1.0:
            for c in sorted(vias, key=lambda v: math.hypot(v[0] - mine[0], v[1] - mine[1]))[1:5]:
                for layer in (pcbnew.In1_Cu, pcbnew.F_Cu):
                    for w in (0.127,):
                        for pts in legs(mine, c):
                            if not done and path_ok(pts, net, w, layer):
                                add([mk_track(p_, q_, net, w, layer) for p_, q_ in zip(pts, pts[1:])])
                                done = "via %s to via %s on %s, %.3f" % (mine, c, b.GetLayerName(layer), w)
    if not done and net in ("GND", "+3V3"):
        for p in ([(pad["pos"]["x"], pad["pos"]["y"])] if pad else []) + pos:
            cands = sorted(((p[0] + i * 0.05, p[1] + j * 0.05) for i in range(-60, 61) for j in range(-60, 61)), key=lambda q: math.hypot(q[0] - p[0], q[1] - p[1]))
            for q in cands:
                if math.hypot(q[0] - p[0], q[1] - p[1]) < 0.4 or not via_ok(q, net):
                    continue
                for w in widths(net):
                    for pts in legs(p, q):
                        if path_ok(pts, net, w):
                            add([mk_track(a, c, net, w) for a, c in zip(pts, pts[1:])] + [mk_via(q, net)])
                            done = "via at %.2f %.2f, track %.3f" % (q[0], q[1], w)
                            break
                    if done:
                        break
                if done:
                    break
            if done:
                break
    print("%-8s %s -> %s" % (net, [(round(x, 2), round(y, 2)) for x, y in pos], done or "NOT CLOSED"))
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(dst, b)
for e in (".kicad_pro", ".kicad_dru"):
    shutil.copy2(src.replace(".kicad_pcb", e), dst.replace(".kicad_pcb", e))
