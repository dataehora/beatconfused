"""B3e post-processing: removes dangling ends WITHOUT opening connections. KiCad python.   pontas_b3e.py <src> <dst> <drc.json>
For each track KiCad flags as dangling: the loose end is pulled back to the last point where something of the same net really touches the track (end of another track
mid-segment, via, pad); a track with nothing on it but one end is deleted. A dangling via is deleted. Locked nets are never touched."""
import json
import math
import shutil
import sys

import pcbnew

import confere_travados as CT

M, mm = pcbnew.FromMM, pcbnew.ToMM
src, dst, drc = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3]))
b = pcbnew.LoadBoard(src)
GRAVE = []
byid = {t.m_Uuid.AsString(): t for t in b.GetTracks()}
n_del = n_trim = 0
for v in drc["violations"]:
    if v["type"] not in ("track_dangling", "via_dangling"):
        continue
    t = byid.pop(v["items"][0]["uuid"], None)
    if t is None or t.GetNetname() in CT.NETS:
        continue
    if t.Type() == pcbnew.PCB_VIA_T:
        # tracks of ONE layer may meet only through the via's copper: join their ends to its centre before removing it
        c0 = t.GetPosition()
        r = t.GetWidth(pcbnew.F_Cu) // 2
        ends = [(o.GetLayer(), o.GetWidth(), q) for o in b.GetTracks() if o.Type() != pcbnew.PCB_VIA_T and o.GetNetname() == t.GetNetname()
                for q in (o.GetStart(), o.GetEnd()) if math.hypot(q.x - c0.x, q.y - c0.y) <= r + o.GetWidth() // 2]
        if len({e[0] for e in ends}) == 1 and len(ends) > 1:
            for lay_, w_, q in ends:
                if math.hypot(q.x - c0.x, q.y - c0.y) > M(0.005):
                    s_ = pcbnew.PCB_TRACK(b)
                    s_.SetStart(pcbnew.VECTOR2I(q.x, q.y))
                    s_.SetEnd(pcbnew.VECTOR2I(c0.x, c0.y))
                    s_.SetWidth(w_)
                    s_.SetLayer(lay_)
                    s_.SetNet(t.GetNet())
                    b.Add(s_)
                    GRAVE.append(s_)
        b.Remove(t)
        GRAVE.append(t)
        n_del += 1
        continue
    net, lay, w = t.GetNetname(), t.GetLayer(), mm(t.GetWidth())
    a = (mm(t.GetStart().x), mm(t.GetStart().y))
    c = (mm(t.GetEnd().x), mm(t.GetEnd().y))
    L = math.hypot(c[0] - a[0], c[1] - a[1]) or 1e-9
    u_ = ((c[0] - a[0]) / L, (c[1] - a[1]) / L)
    touch = []

    def on(p, r):
        s = (p[0] - a[0]) * u_[0] + (p[1] - a[1]) * u_[1]
        d = abs((p[0] - a[0]) * u_[1] - (p[1] - a[1]) * u_[0])
        if -r <= s <= L + r and d <= r:
            touch.append(max(0.0, min(L, s)))
    for o in b.GetTracks():
        if o.GetNetname() != net or o.m_Uuid.AsString() == t.m_Uuid.AsString():
            continue
        if o.Type() == pcbnew.PCB_VIA_T:
            on((mm(o.GetPosition().x), mm(o.GetPosition().y)), mm(o.GetWidth(pcbnew.F_Cu)) / 2)
        elif o.GetLayer() == lay:
            for q in (o.GetStart(), o.GetEnd()):
                on((mm(q.x), mm(q.y)), w / 2 + 0.001)
    for f in b.GetFootprints():
        for pd in f.Pads():
            if pd.GetNetname() == net and pd.IsOnLayer(lay):
                for k in range(int(L / 0.02) + 2):
                    s = min(L, k * 0.02)
                    if pd.HitTest(pcbnew.VECTOR2I(M(a[0] + u_[0] * s), M(a[1] + u_[1] * s))):
                        touch.append(s)
    lo, hi = (min(touch), max(touch)) if touch else (0, 0)
    if hi - lo < 0.01:
        b.Remove(t)
        GRAVE.append(t)
        n_del += 1
    elif lo > 0.005 or hi < L - 0.005:
        t.SetStart(pcbnew.VECTOR2I(M(a[0] + u_[0] * lo), M(a[1] + u_[1] * lo)))
        t.SetEnd(pcbnew.VECTOR2I(M(a[0] + u_[0] * hi), M(a[1] + u_[1] * hi)))
        n_trim += 1
    else:
        print("kept (both ends touch):", net, a, c)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(dst, b)
for e in (".kicad_pro", ".kicad_dru"):
    shutil.copy2(src.replace(".kicad_pcb", e), dst.replace(".kicad_pcb", e))
print("deleted %d, trimmed %d" % (n_del, n_trim))
