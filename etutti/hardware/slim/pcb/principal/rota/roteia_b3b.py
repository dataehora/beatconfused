"""Session B3b (SPEC R32SL 8.23), step 5, alternative "own router": the rest of the board by the B3 grid A* (roteia_b3.Router), widened to the whole main board. KiCad python.

    R_WIN=100,30,178,106 python etutti/hardware/slim/rodar_verificado.py --arquivos <out> -- "C:/Program Files/KiCad/10.0/bin/python.exe" etutti/hardware/slim/pcb/principal/rota/roteia_b3b.py [--src=board] [--dst=board] [--nets=A,B] [--max-tent=N]

Reads kicad/b3b/planos.kicad_pcb (USB + crystals + escape + planes, unfilled), keeps every item on it, and
  1. finds, per net, the connected components of the copper already there (pads, tracks, vias; geometric overlap), and joins them one pair at a time (nearest first)
     with the A* (a net only joins its own copper; a net that fails goes first in the next attempt);
  2. gives every SMD pad of a plane net (GND on In2, +3V3 on In1) a via to its plane (search_via), unless a via already touches its copper.
Writes kicad/b3b/ro_<tag>.kicad_pcb (zones filled) and build/ro_<tag>.json (per net: ok / failed, mm, vias, seconds).
"""
import importlib.util
import json
import math
import os
import sys
import time

import numpy as np
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
B3B = os.path.join(HERE, "kicad", "b3b")
args = {a.split("=", 1)[0]: (a.split("=", 1)[1] if "=" in a else "1") for a in sys.argv[1:] if a.startswith("--")}
SRC = args.get("--src", os.path.join(B3B, "planos.kicad_pcb"))
TAG = args.get("--tag", "a")
DST = args.get("--dst", os.path.join(B3B, "ro_%s.kicad_pcb" % TAG))
os.environ["R_SRC"] = SRC
os.environ.setdefault("R_WIN", "100,30,178,106")
os.environ["R_DST"] = DST
os.environ["R_LOG"] = os.path.join(HERE, "build", "ro_%s_rot.json" % TAG)
spec = importlib.util.spec_from_file_location("roteia_b3", os.path.join(HERE, "roteia_b3.py"))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
V = m.V
T0 = V.inicio()
V.forcar("roteia_b3b")
mm = pcbnew.ToMM
G = m.G
PLANE = m.PLANE


class UF:
    def __init__(self):
        self.p = {}

    def f(self, a):
        self.p.setdefault(a, a)
        while self.p[a] != a:
            self.p[a] = self.p[self.p[a]]
            a = self.p[a]
        return a

    def u(self, a, b):
        self.p[self.f(a)] = self.f(b)


def components(b, net):
    """(components, plane_via) : components = list of {'cells': set((li,ix,iy)), 'pads': [pad dicts]}; plane_via = {pad id: True} when a via touches the pad's copper."""
    items = []     # (kind, geom, layers)
    uf = UF()
    pads = []
    for fp in b.GetFootprints():
        for p in fp.Pads():
            if p.GetNetname() != net:
                continue
            bb = p.GetBoundingBox()
            r = (mm(bb.GetLeft()) - 0.02, mm(bb.GetTop()) - 0.02, mm(bb.GetRight()) + 0.02, mm(bb.GetBottom()) + 0.02)
            q = p.GetPosition()
            lay = [i for i, L in enumerate(m.LAYERS) if p.IsOnLayer(L)]
            pads.append({"ref": fp.GetReference(), "num": p.GetNumber(), "rect": r, "x": mm(q.x), "y": mm(q.y), "layers": lay, "pth": p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH, "id": ("pad", fp.GetReference(), p.GetNumber(), len(pads))})
    tracks, vias = [], []
    for t in b.GetTracks():
        if t.GetNetname() != net:
            continue
        if t.GetClass() == "PCB_VIA":
            vias.append({"x": mm(t.GetX()), "y": mm(t.GetY()), "id": ("via", len(vias))})
        else:
            tracks.append({"a": (mm(t.GetStart().x), mm(t.GetStart().y)), "c": (mm(t.GetEnd().x), mm(t.GetEnd().y)), "li": 0 if t.GetLayer() == pcbnew.F_Cu else (1 if t.GetLayer() == pcbnew.B_Cu else 2), "w": mm(t.GetWidth()), "id": ("trk", len(tracks))})
    tracks = [t for t in tracks if t["li"] < 2]
    for p in pads:
        uf.f(p["id"])
    for t in tracks:
        uf.f(t["id"])
    for v in vias:
        uf.f(v["id"])

    def in_rect(pt, r):
        return r[0] <= pt[0] <= r[2] and r[1] <= pt[1] <= r[3]
    for t in tracks:
        for p in pads:
            if t["li"] in p["layers"] and (in_rect(t["a"], p["rect"]) or in_rect(t["c"], p["rect"])):
                uf.u(t["id"], p["id"])
        for v in vias:
            for e in (t["a"], t["c"]):
                if math.hypot(e[0] - v["x"], e[1] - v["y"]) < 0.06:
                    uf.u(t["id"], v["id"])
    for i, t in enumerate(tracks):
        for s in tracks[i + 1:]:
            if t["li"] != s["li"]:
                continue
            for e in (t["a"], t["c"]):
                for f in (s["a"], s["c"]):
                    if math.hypot(e[0] - f[0], e[1] - f[1]) < 0.03:
                        uf.u(t["id"], s["id"])
    for v in vias:
        for p in pads:
            if in_rect((v["x"], v["y"]), p["rect"]):
                uf.u(v["id"], p["id"])
    # a pad that touches a track in the middle of the track (not at an end): rare, ignored
    comps = {}
    for p in pads:
        comps.setdefault(uf.f(p["id"]), {"pads": [], "cells": set(), "vias": 0})["pads"].append(p)
    for t in tracks:
        c = comps.setdefault(uf.f(t["id"]), {"pads": [], "cells": set(), "vias": 0})
        n = max(1, int(round(max(abs(t["c"][0] - t["a"][0]), abs(t["c"][1] - t["a"][1])) / G)))
        for k in range(n + 1):
            x = t["a"][0] + (t["c"][0] - t["a"][0]) * k / n
            y = t["a"][1] + (t["c"][1] - t["a"][1]) * k / n
            c["cells"].add((t["li"], int(round((x - m.X0) / G)), int(round((y - m.Y0) / G))))
    for v in vias:
        c = comps.setdefault(uf.f(v["id"]), {"pads": [], "cells": set(), "vias": 0})
        c["vias"] += 1
        for li in (0, 1):
            c["cells"].add((li, int(round((v["x"] - m.X0) / G)), int(round((v["y"] - m.Y0) / G))))
    for c in comps.values():
        for p in c["pads"]:
            for li in p["layers"]:
                c["cells"].add((li, int(round((p["x"] - m.X0) / G)), int(round((p["y"] - m.Y0) / G))))
    return list(comps.values())


def dist_cells(a, c):
    best = 1e9
    sa = list(a["cells"])[:: max(1, len(a["cells"]) // 200)]
    sc = list(c["cells"])[:: max(1, len(c["cells"]) // 200)]
    for x in sa:
        for y in sc:
            d = (x[1] - y[1]) ** 2 + (x[2] - y[2]) ** 2
            if d < best:
                best = d
    return math.sqrt(best) * G


def main():
    only = args.get("--nets", "").split(",") if args.get("--nets") else None
    t0 = time.time()
    b, g, nets, nid, pads_all, tr, vi = m.load()
    print("grade %dx%d e obstaculos: %.1fs" % (m.W, m.H, time.time() - t0), flush=True)
    names = sorted({p.GetNetname() for fp in b.GetFootprints() for p in fp.Pads() if p.GetNetname() and not p.GetNetname().startswith("unconnected")})
    todo_nets = []
    info = {}
    for n in names:
        if n in PLANE:
            continue
        if n.startswith("USB_D"):
            continue
        cs = components(b, n)
        if len(cs) > 1:
            todo_nets.append(n)
            info[n] = len(cs)
    if only:
        todo_nets = [n for n in todo_nets if n in only]
    print("redes com mais de um componente: %d (%d ligacoes)" % (len(todo_nets), sum(info[n] - 1 for n in todo_nets)), flush=True)
    order = sorted(todo_nets, key=lambda n: (info[n], n))
    log = {"tentativas": []}
    maxt = int(args.get("--max-tent", 3))
    for k in range(maxt):
        if k:
            b, g, nets, nid, pads_all, tr, vi = m.load()
        R = m.Router(g, nets)
        failed, okn = [], []
        for net in order:
            cs = components(b, net)
            R.tree[net] = set().union(*[c["cells"] for c in cs])
            lc = m.layer_cost(net, set())
            ok = True
            while len(cs) > 1:
                # join the two nearest components: grow the first one (the one with most pads) towards the nearest other
                cs.sort(key=lambda c: -len(c["pads"]))
                a = cs[0]
                rest = cs[1:]
                rest.sort(key=lambda c: dist_cells(a, c))
                c = rest[0]
                ts = time.time()
                path, n = R.search(net, set(c["cells"]), set(a["cells"]), lc)
                print("  %s: %d comp, %s, %d exp, %.1fs" % (net, len(cs), "ok" if path else "FALHOU", n, time.time() - ts), flush=True)
                if path is None:
                    ok = False
                    break
                R.commit(net, path)
                a["cells"] |= c["cells"]
                a["pads"] += c["pads"]
                cs = [a] + rest[1:]
            (okn if ok else failed).append(net)
        log["tentativas"].append({"falhas": failed, "ok": len(okn), "segundos": round(time.time() - t0, 1)})
        print("tentativa %d: %d ok, %d redes com falha %s (%.1fs)" % (k + 1, len(okn), len(failed), failed, time.time() - t0), flush=True)
        if not failed:
            break
        order = failed + [n for n in order if n not in failed]
    # plane vias
    n_ok, n_fail = 0, []
    for fp in b.GetFootprints():
        for p in fp.Pads():
            n = p.GetNetname()
            if n not in PLANE or p.GetAttribute() != pcbnew.PAD_ATTRIB_SMD:
                continue
            q = p.GetPosition()
            x, y = mm(q.x), mm(q.y)
            if not (m.X0 < x < m.X1 and m.Y0 < y < m.Y1):
                continue
            # already has a via on it / next to it joined by a track of the net?
            has = any(abs(vx - x) < 1.2 and abs(vy - y) < 1.2 and vn == n for vn, vx, vy, vd, vdr in R.vias) or any(vn == n and abs(vx - x) < 1.2 and abs(vy - y) < 1.2 for vn, vx, vy, vd, vdr in vi)
            if has:
                continue
            lay = [i for i, L in enumerate(m.LAYERS) if p.IsOnLayer(L)]
            cells = [(li, *g.cell(x, y)) for li in lay]
            R.tree.setdefault(n, set()).update(cells)
            path, nn = R.search_via(n, cells, [1.0, 1.0])
            if path is None:
                n_fail.append((fp.GetReference(), p.GetNumber(), n))
                continue
            R.commit(n, path, p_src={"x": x, "y": y}, via_at_end=True)
            n_ok += 1
    print("vias de plano: %d ok, %d falhas %s" % (n_ok, len(n_fail), n_fail[:20]), flush=True)
    log["vias_de_plano"] = n_ok
    log["vias_de_plano_falhas"] = n_fail
    m.write(R)
    b2 = pcbnew.LoadBoard(DST)
    pcbnew.ZONE_FILLER(b2).Fill(b2.Zones())
    pcbnew.SaveBoard(DST, b2)
    log["trilhas"] = len(R.tracks)
    log["vias"] = len(R.vias)
    log["segundos"] = round(time.time() - t0, 1)
    json.dump(log, open(os.path.join(HERE, "build", "ro_%s.json" % TAG), "w"), indent=1)
    V.exige([DST], T0, "roteia_b3b")


main()
