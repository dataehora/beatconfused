"""Session B3 (SPEC R31SL 8.22), step 2: joins the escape stubs of the RT1062 to the pads of the other parts, and gives every
neighbour's plane pad (GND, +3V3) a via to its plane. Own A* grid router, KiCad python (pcbnew + numpy), deterministic. Two signal layers (F.Cu, B.Cu).

    python etutti/hardware/slim/rodar_verificado.py --arquivos etutti/hardware/slim/pcb/principal/rota/kicad/b3/slim_principal.kicad_pcb -- \
        "C:/Program Files/KiCad/10.0/bin/python.exe" etutti/hardware/slim/pcb/principal/rota/roteia_b3.py [--nets=A,B] [--max=N]

Reads kicad/b3/escape_b3.kicad_pcb (escape_b3.py) and build/escape_b3.json, writes kicad/b3/slim_principal.kicad_pcb and build/roteia_b3.json.
Same idea as pcb/regua/rota/rota_grade.py (A* over cells no other net claims, a net only joins its own tree, a failed net goes first and the run starts again),
grid 0.05 mm over the window around the RT1062; track 0.2 (0.3 power and 0.24 USB outside the escape zone), clearance 0.127, via 0.5/0.3 (0.45/0.2 inside the
escape zone), hole clearance 0.25, copper-to-edge 0.25. A net that cannot close is reported, never forced.
"""
import heapq
import json
import math
import os
import sys
import time

import numpy as np
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
SLIM = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, SLIM)
import verificacao as V  # noqa: E402

T0 = V.inicio()
V.forcar("roteia_b3")
B3 = os.path.join(HERE, "kicad", "b3")
SRC = os.environ.get("R_SRC", os.path.join(B3, "escape_b3.kicad_pcb"))
DST = os.environ.get("R_DST", os.path.join(B3, "rotas_b3.kicad_pcb"))
ESC = json.load(open(os.path.join(HERE, "build", "escape_b3.json")))
PLAN = json.load(open(os.path.join(HERE, "build", "plano_escape_b2.json")))
LOG = os.environ.get("R_LOG", os.path.join(HERE, "build", "roteia_b3.json"))
mm = pcbnew.ToMM
M = pcbnew.FromMM

G = 0.05
X0, Y0, X1, Y1 = (float(v) for v in os.environ.get("R_WIN", "125,30,178,92").split(","))      # B3b: the window can be widened (R_WIN=x0,y0,x1,y1)
W, H = int(round((X1 - X0) / G)) + 1, int(round((Y1 - Y0) / G)) + 1
CLR = 0.127
EDGE = 0.25
HOLE = 0.25
WIDTHS = (0.127, 0.2, 0.24, 0.3, 0.63)      # 0.63 = the USB pair as one fat track (0.24 + 0.15 + 0.24), only for usb_b3.py
CX, CY = PLAN["centro"]
ZH = 8.5                    # escape zone, half side (6.0 body + 2.5)
FREE, HARD = -1, -2
POT = {"+3V3", "VDD_SOC", "DCDC_IN", "DCDC_LP", "VBUS", "VDD_SNVS_IN", "PSWITCH"}
PLANE = {"GND": "In2", "+3V3": "In1"}
SENS = ("XTAL", "RTC_XTAL", "FLASH_", "I2S_", "AUD_MCLK", "USB_", "OUT_R")     # nets that keep to B.Cu (the In2 reference under it)
VIA_COST = 5.0
TURN = {0: 0.0, 1: 0.1, 2: 0.4}
DIRS = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
LAYERS = [pcbnew.F_Cu, pcbnew.B_Cu]
HW = float(os.environ.get("R_HW", 1.6))
MAXEXP = int(os.environ.get("R_MAXEXP", 600_000))
RETRIES = int(os.environ.get("R_RETRIES", 2))


def width_of(net):
    if net == "USBPAIR":
        return 0.63
    return 0.24 if net.startswith("USB_D") else (0.3 if net in POT else (0.127 if os.environ.get("R_NECK") else 0.2))     # B3d: R_NECK=1 = 0.127 signals (rule minimum)


def in_zone(x, y):
    return abs(x - CX) < ZH and abs(y - CY) < ZH


class Grid:
    def __init__(self):
        xs = X0 + np.arange(W) * G
        ys = Y0 + np.arange(H) * G
        self.X, self.Y = np.meshgrid(xs, ys)
        self.T = {w: [np.full((H, W), FREE, np.int16) for _ in LAYERS] for w in WIDTHS}
        self.V = [np.full((H, W), FREE, np.int16) for _ in LAYERS]
        self.NOVIA = np.zeros((H, W), bool)
        self.IZ = (np.abs(self.X - CX) < ZH) & (np.abs(self.Y - CY) < ZH)

    def cell(self, x, y):
        return int(round((x - X0) / G)), int(round((y - Y0) / G))

    def win(self, x0, y0, x1, y1, r):
        ix0 = max(0, int((x0 - r - X0) / G))
        ix1 = min(W - 1, int((x1 + r - X0) / G) + 1)
        iy0 = max(0, int((y0 - r - Y0) / G))
        iy1 = min(H - 1, int((y1 + r - Y0) / G) + 1)
        return slice(iy0, iy1 + 1), slice(ix0, ix1 + 1)

    @staticmethod
    def claim(arr, win, mask, nid):
        cur = arr[win]
        new = np.where(mask & (cur == FREE), nid, cur)
        new = np.where(mask & (cur != FREE) & (cur != nid), HARD, new)
        arr[win] = new.astype(np.int16)

    def _claim_all(self, layers, win, d, nid, hole_extra=0.0):
        """d = distance from each cell centre to the item's copper edge."""
        for li in layers:
            for w in WIDTHS:
                self.claim(self.T[w][li], win, d < CLR + w / 2 + hole_extra, nid)
            self.claim(self.V[li], win, d < HOLE + 0.15 + hole_extra, nid)

    def rect(self, layers, x0, y0, x1, y1, nid, novia=0.0):
        win = self.win(x0, y0, x1, y1, 0.8)
        X, Y = self.X[win], self.Y[win]
        d = np.hypot(np.maximum(np.maximum(x0 - X, 0), X - x1), np.maximum(np.maximum(y0 - Y, 0), Y - y1))
        self._claim_all(layers, win, d, nid)
        if novia:
            self.NOVIA[win] |= d < novia

    def circle(self, layers, cx, cy, r0, nid, extra_via=0.0, novia=0.0):
        win = self.win(cx, cy, cx, cy, r0 + 0.8)
        d = np.hypot(self.X[win] - cx, self.Y[win] - cy) - r0
        self._claim_all(layers, win, d, nid)
        if novia:
            self.NOVIA[win] |= d < novia

    def segment(self, li, ax, ay, bx, by, w, nid):
        win = self.win(min(ax, bx), min(ay, by), max(ax, bx), max(ay, by), 0.8)
        X, Y = self.X[win], self.Y[win]
        dx, dy = bx - ax, by - ay
        L2 = dx * dx + dy * dy or 1e-12
        t = np.clip(((X - ax) * dx + (Y - ay) * dy) / L2, 0, 1)
        d = np.hypot(X - (ax + t * dx), Y - (ay + t * dy)) - w / 2
        self._claim_all([li], win, d, nid)

    def hard_line(self, ax, ay, bx, by, extra):
        """outline segment: copper-to-edge 0.25 for a track (+ half width) and for a via (+ radius)."""
        win = self.win(min(ax, bx), min(ay, by), max(ax, bx), max(ay, by), 0.9)
        X, Y = self.X[win], self.Y[win]
        dx, dy = bx - ax, by - ay
        L2 = dx * dx + dy * dy or 1e-12
        t = np.clip(((X - ax) * dx + (Y - ay) * dy) / L2, 0, 1)
        d = np.hypot(X - (ax + t * dx), Y - (ay + t * dy))
        for li in (0, 1):
            for w in WIDTHS:
                self.claim(self.T[w][li], win, d < EDGE + w / 2, HARD)
            self.claim(self.V[li], win, d < EDGE + 0.25, HARD)


def load():
    b = pcbnew.LoadBoard(SRC)
    nets = {}

    def nid(name):
        if name not in nets:
            nets[name] = len(nets)
        return nets[name]
    nid("")
    g = Grid()
    pads = []
    for fp in b.GetFootprints():
        for p in fp.Pads():
            q = p.GetPosition()
            bb = p.GetBoundingBox()
            r = (mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom()))
            if r[2] < X0 or r[0] > X1 or r[3] < Y0 or r[1] > Y1:
                continue
            if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
                hs = p.GetDrillSize()
                g.circle([0, 1], mm(q.x), mm(q.y), mm(hs.x) / 2, HARD, novia=mm(hs.x) / 2 + 0.6)
                continue
            n = p.GetNetname()
            lay = [i for i, L in enumerate(LAYERS) if p.IsOnLayer(L)]
            pads.append({"ref": fp.GetReference(), "num": p.GetNumber(), "net": n, "rect": r, "x": mm(q.x), "y": mm(q.y), "layers": lay, "pth": p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH})
            g.rect(lay, *r, nid(n), novia=0.3)
            if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
                hs = p.GetDrillSize()
                g.circle([0, 1], mm(q.x), mm(q.y), max(mm(hs.x), mm(hs.y)) / 2, nid(n), novia=max(mm(hs.x), mm(hs.y)) / 2 + 0.6)
    tr, vi = [], []
    for t in b.GetTracks():
        n = t.GetNetname()
        if t.GetClass() == "PCB_VIA":
            vi.append((n, mm(t.GetX()), mm(t.GetY()), mm(t.GetWidth(pcbnew.F_Cu)), mm(t.GetDrill())))
        else:
            tr.append((n, 0 if t.GetLayer() == pcbnew.F_Cu else 1, (mm(t.GetStart().x), mm(t.GetStart().y)), (mm(t.GetEnd().x), mm(t.GetEnd().y)), mm(t.GetWidth())))
    for n, li, a, c, w in tr:
        g.segment(li, a[0], a[1], c[0], c[1], w, nid(n))
    for n, x, y, d, dr in vi:
        g.circle([0, 1], x, y, d / 2, nid(n), novia=d / 2 + 0.35)
    # keep-outs and outline
    for z in b.Zones():
        if z.GetIsRuleArea() and z.GetDoNotAllowTracks():
            bb = z.GetBoundingBox()
            g.rect([0, 1], mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom()), HARD, novia=0.5)
    ol = pcbnew.SHAPE_POLY_SET()
    b.GetBoardPolygonOutlines(ol, True)
    for i in range(ol.OutlineCount()):
        for j in range(-1, ol.HoleCount(i)):
            ch = ol.Outline(i) if j < 0 else ol.Hole(i, j)
            n = ch.PointCount()
            for k in range(n):
                p0, p1 = ch.CPoint(k), ch.CPoint((k + 1) % n)
                a, c = (mm(p0.x), mm(p0.y)), (mm(p1.x), mm(p1.y))
                if max(a[0], c[0]) < X0 - 1 or min(a[0], c[0]) > X1 + 1 or max(a[1], c[1]) < Y0 - 1 or min(a[1], c[1]) > Y1 + 1:
                    continue
                g.hard_line(a[0], a[1], c[0], c[1], 0)
    # cells outside the board (outside the outline polygon): even-odd test on the window
    inside = np.zeros((H, W), bool)
    for i in range(ol.OutlineCount()):
        for j in range(-1, ol.HoleCount(i)):
            ch = ol.Outline(i) if j < 0 else ol.Hole(i, j)
            px = np.array([mm(ch.CPoint(k).x) for k in range(ch.PointCount())])
            py = np.array([mm(ch.CPoint(k).y) for k in range(ch.PointCount())])
            n = len(px)
            ins = np.zeros((H, W), bool)
            for k in range(n):
                xa, ya, xb, yb = px[k], py[k], px[(k + 1) % n], py[(k + 1) % n]
                if ya == yb:
                    continue
                cond = ((ya > g.Y) != (yb > g.Y)) & (g.X < (xb - xa) * (g.Y - ya) / (yb - ya) + xa)
                ins ^= cond
            inside ^= ins
    for li in (0, 1):
        for w in WIDTHS:
            g.T[w][li][~inside] = HARD
        g.V[li][~inside] = HARD
    return b, g, nets, nid, pads, tr, vi


class Router:
    def __init__(self, g, nets):
        self.g, self.nets = g, nets
        self.tracks, self.vias = [], []
        self.tree = {}                      # net -> set of (li, ix, iy)

    def allow(self, net):
        g = self.g
        nid = self.nets[net]
        w = width_of(net)
        out = []
        for li in (0, 1):
            wide = (g.T[w][li] == FREE) | (g.T[w][li] == nid)
            nw = 0.127 if os.environ.get("R_NECK") else 0.2
            narrow = (g.T[nw][li] == FREE) | (g.T[nw][li] == nid)
            out.append(np.where(g.IZ, narrow, wide))
        v = ((g.V[0] == FREE) | (g.V[0] == nid)) & ((g.V[1] == FREE) | (g.V[1] == nid)) & ~g.NOVIA & out[0] & out[1]
        return out, v

    def search(self, net, sources, targets, lc):
        g = self.g
        al, vm = self.allow(net)
        allow = [bytearray(a.ravel().astype(np.uint8).tobytes()) for a in al]
        via_ok = bytearray(vm.ravel().astype(np.uint8).tobytes())
        for li, ix, iy in list(sources) + list(targets):
            allow[li][iy * W + ix] = 1
        tset = {(li, iy * W + ix) for li, ix, iy in targets}
        tx = [t[1] % W for t in tset]
        ty = [t[1] // W for t in tset]
        bx0, bx1, by0, by1 = min(tx), max(tx), min(ty), max(ty)

        def h(ix, iy):
            dx = max(bx0 - ix, 0, ix - bx1)
            dy = max(by0 - iy, 0, iy - by1)
            return (max(dx, dy) + 0.4142 * min(dx, dy)) * G
        heap, gs, par = [], {}, {}
        for li, ix, iy in sources:
            s = (li, iy * W + ix, 8)
            gs[s] = 0.0
            par[s] = None
            heapq.heappush(heap, (HW * h(ix, iy), 0.0, s))
        n = 0
        while heap:
            f, gc, s = heapq.heappop(heap)
            if gc > gs.get(s, 1e18):
                continue
            li, idx, d = s
            if (li, idx) in tset:
                path = []
                while s is not None:
                    path.append(s)
                    s = par[s]
                return path[::-1], n
            n += 1
            if n > MAXEXP:
                return None, n
            ix, iy = idx % W, idx // W
            for nd, (dx, dy) in enumerate(DIRS):
                if d != 8:
                    t = min((nd - d) % 8, (d - nd) % 8)
                    if t > 2:
                        continue
                    tc = TURN[t]
                else:
                    tc = 0.0
                jx, jy = ix + dx, iy + dy
                if not (0 <= jx < W and 0 <= jy < H):
                    continue
                j = jy * W + jx
                if not allow[li][j]:
                    continue
                if dx and dy and not (allow[li][iy * W + jx] and allow[li][jy * W + ix]):
                    continue
                ng = gc + (1.41421 if dx and dy else 1.0) * G * lc[li] + tc
                ns = (li, j, nd)
                if ng < gs.get(ns, 1e18):
                    gs[ns] = ng
                    par[ns] = s
                    heapq.heappush(heap, (ng + HW * h(jx, jy), ng, ns))
            if via_ok[idx] and allow[1 - li][idx]:
                ns = (1 - li, idx, 8)
                ng = gc + VIA_COST
                if ng < gs.get(ns, 1e18):
                    gs[ns] = ng
                    par[ns] = s
                    heapq.heappush(heap, (ng + HW * h(ix, iy), ng, ns))
        return None, n

    def search_via(self, net, sources, lc):
        """plane pads: the shortest path from the pad to a cell where a via fits (the plane is under every cell)."""
        g = self.g
        al, vm = self.allow(net)
        allow = [bytearray(a.ravel().astype(np.uint8).tobytes()) for a in al]
        via_ok = bytearray(vm.ravel().astype(np.uint8).tobytes())
        for li, ix, iy in sources:
            allow[li][iy * W + ix] = 1
        heap, gs, par = [], {}, {}
        for li, ix, iy in sources:
            s = (li, iy * W + ix)
            gs[s] = 0.0
            par[s] = None
            heapq.heappush(heap, (0.0, s))
        src_idx = {s[1] for s in gs}
        n = 0
        while heap:
            gc, s = heapq.heappop(heap)
            if gc > gs.get(s, 1e18):
                continue
            li, idx = s
            if via_ok[idx] and idx not in src_idx:
                path = []
                while s is not None:
                    path.append(s)
                    s = par[s]
                return path[::-1], n
            n += 1
            if n > 60000:
                return None, n
            ix, iy = idx % W, idx // W
            for dx, dy in DIRS:
                jx, jy = ix + dx, iy + dy
                if not (0 <= jx < W and 0 <= jy < H):
                    continue
                j = jy * W + jx
                if not allow[li][j]:
                    continue
                if dx and dy and not (allow[li][iy * W + jx] and allow[li][jy * W + ix]):
                    continue
                ng = gc + (1.41421 if dx and dy else 1.0) * G * lc[li]
                ns = (li, j)
                if ng < gs.get(ns, 1e18):
                    gs[ns] = ng
                    par[ns] = s
                    heapq.heappush(heap, (ng, ns))
        return None, n

    def commit(self, net, path, p_src=None, p_tgt=None, via_at_end=False):
        g = self.g
        nid = self.nets[net]
        wn = width_of(net)
        pts = [(li, X0 + (idx % W) * G, Y0 + (idx // W) * G, idx % W, idx // W) for li, idx, *_ in path]
        runs = []
        for li, x, y, ix, iy in pts:
            if runs and runs[-1][0] == li:
                runs[-1][1].append((x, y))
            else:
                if runs:
                    self.add_via(net, x, y)
                runs.append((li, [(x, y)]))
            self.tree.setdefault(net, set()).add((li, ix, iy))
        for k, (li, run) in enumerate(runs):
            simple = [run[0]]
            for i in range(1, len(run) - 1):
                ax, ay = simple[-1]
                bx, by = run[i]
                cx, cy = run[i + 1]
                if abs((bx - ax) * (cy - by) - (by - ay) * (cx - bx)) > 1e-9:
                    simple.append(run[i])
            simple.append(run[-1])
            if p_src is not None and k == 0:
                simple.insert(0, (p_src["x"], p_src["y"]))
            if p_tgt is not None and k == len(runs) - 1:
                simple.append((p_tgt["x"], p_tgt["y"]))
            for a, c in zip(simple, simple[1:]):
                self.add_seg(net, li, a, c)
        if via_at_end:
            x, y = pts[-1][1], pts[-1][2]
            self.add_via(net, x, y)

    def add_seg(self, net, li, a, c):
        if abs(a[0] - c[0]) < 1e-9 and abs(a[1] - c[1]) < 1e-9:
            return
        wn = width_of(net)
        L = math.hypot(c[0] - a[0], c[1] - a[1])
        cuts = [0.0, 1.0]
        for ax in (0, 1):
            ce = (CX, CY)[ax]
            for e in (ce - ZH, ce + ZH, ce - 6.2, ce + 6.2):
                if abs(c[ax] - a[ax]) > 1e-9:
                    t = (e - a[ax]) / (c[ax] - a[ax])
                    if 1e-6 < t < 1 - 1e-6:
                        cuts.append(t)
        cuts.sort()
        for t0, t1 in zip(cuts, cuts[1:]):
            p = (a[0] + (c[0] - a[0]) * t0, a[1] + (c[1] - a[1]) * t0)
            q = (a[0] + (c[0] - a[0]) * t1, a[1] + (c[1] - a[1]) * t1)
            mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
            if abs(mx - CX) < 6.2 and abs(my - CY) < 6.2 and not net.startswith("USB_D"):
                w = 0.127          # inside the BGA shadow every track, on any layer, is 0.127 (rule "Sombra do BGA")
            else:
                w = min(0.2, wn) if (in_zone(mx, my) and not net.startswith("USB_D")) else wn
            self.tracks.append((net, li, p, q, w))
            self.g.segment(li, p[0], p[1], q[0], q[1], w, self.nets[net])
            n = max(1, int(round(max(abs(q[0] - p[0]), abs(q[1] - p[1])) / G)))
            for k in range(n + 1):
                self.tree.setdefault(net, set()).add((li, *self.g.cell(p[0] + (q[0] - p[0]) * k / n, p[1] + (q[1] - p[1]) * k / n)))

    def add_via(self, net, x, y):
        zi = in_zone(x, y) or bool(os.environ.get("R_VIA45"))     # B3c (a): R_VIA45=1 = the 0.45/0.20 via everywhere
        d, dr = (0.45, 0.2) if zi else (0.5, 0.3)
        self.vias.append((net, x, y, d, dr))
        self.g.circle([0, 1], x, y, d / 2, self.nets[net], novia=d / 2 + 0.35)
        ix, iy = self.g.cell(x, y)
        for li in (0, 1):
            self.tree.setdefault(net, set()).add((li, ix, iy))


def layer_cost(net, fcu):
    if net in fcu:
        return [1.0, 1.15]
    if net.startswith(SENS):
        return [3.0, 1.0]
    return [1.4, 1.0]


def run(order, ctx, log):
    b, g, nets, nid, pads, tr, vi = ctx["b"], ctx["g"], ctx["nets"], ctx["nid"], ctx["pads"], ctx["tr"], ctx["vi"]
    R = Router(g, nets)
    fcu = {s["rede"] for s in ESC["fcu"]}
    # the trees start where the escape stubs end
    src = {}
    for s in ESC["saidas"]:
        src.setdefault(s["rede"], []).append([(1, *g.cell(s["x"], s["y"]))])
    for s in ESC["fcu"]:
        ix, iy = g.cell(*s["via"])
        src.setdefault(s["rede"], []).append([(0, ix, iy), (1, ix, iy)])
    for n, x, y, d, dr in vi:
        if n == "VDD_SOC":
            ix, iy = g.cell(x, y)
            src.setdefault("VDD_SOC", []).append([(0, ix, iy), (1, ix, iy)])
    done, failed = [], []
    for net in order:
        if net not in src:
            continue
        npads = [p for p in pads if p["net"] == net and p["ref"] != "U101"]
        if not npads:
            continue
        tree = set()
        for grp in src[net]:
            tree.update(grp)
        R.tree[net] = set(tree)
        todo = list(npads)
        lc = layer_cost(net, fcu)
        ok = True
        while todo:
            def dist(p):
                best = 1e9
                for li, ix, iy in R.tree[net]:
                    best = min(best, math.hypot(X0 + ix * G - p["x"], Y0 + iy * G - p["y"]))
                return best
            todo.sort(key=dist)
            p = todo.pop(0)
            cells = [(li, *g.cell(p["x"], p["y"])) for li in p["layers"]]
            if any(c in R.tree[net] for c in cells):
                continue
            ts = time.time()
            path, n = R.search(net, cells, set(R.tree[net]), lc)
            print("  %s -> %s.%s: %s, %d exp, %.1fs" % (net, p["ref"], p["num"], "ok" if path else "FALHOU", n, time.time() - ts), flush=True)
            if path is None:
                failed.append((net, p["ref"], p["num"], n))
                ok = False
                break
            R.commit(net, path, p_src=p)
        done.append((net, ok))
    return R, failed, done


def plane_vias(ctx, R, log):
    g, pads, nets = ctx["g"], ctx["pads"], ctx["nets"]
    n_ok, n_fail = 0, []
    for p in sorted(pads, key=lambda q: (q["ref"], q["num"])):
        if p["net"] not in PLANE or p["ref"] == "U101":
            continue
        if math.hypot(p["x"] - CX, p["y"] - CY) > float(os.environ.get("R_PLANE_R", 18.0)) or p["pth"] and p["ref"].startswith("J"):      # B3c: R_PLANE_R=1e9 = every plane pad of the board (own fan-out, R35SL item 3)
            continue
        if math.hypot(p["x"] - CX, p["y"] - CY) < float(os.environ.get("R_PLANE_MIN", 0.0)):
            continue                                  # B3c: already served by the B3 run (radius 18)
        own = os.environ.get("R_OWN")                 # B3c: "x0,x1" = only the pads whose centre lies in this strip (windows overlap, pads are done once)
        if own and not (float(own.split(",")[0]) <= p["x"] < float(own.split(",")[1])):
            continue
        cells = [(li, *g.cell(p["x"], p["y"])) for li in p["layers"]]
        path, n = R.search_via(p["net"], cells, [1.0, 1.0])
        if path is None:
            n_fail.append((p["ref"], p["num"], p["net"]))
            continue
        R.commit(p["net"], path, p_src=p, via_at_end=True)
        n_ok += 1
    log["vias_de_plano"] = n_ok
    log["vias_de_plano_falhas"] = n_fail


def write(R):
    b = pcbnew.LoadBoard(SRC)
    for net, li, a, c, w in R.tracks:
        t = pcbnew.PCB_TRACK(b)
        t.SetStart(pcbnew.VECTOR2I(M(a[0]), M(a[1])))
        t.SetEnd(pcbnew.VECTOR2I(M(c[0]), M(c[1])))
        t.SetWidth(M(w))
        t.SetLayer(LAYERS[li])
        t.SetNet(b.FindNet(net))
        b.Add(t)
    for net, x, y, d, dr in R.vias:
        v = pcbnew.PCB_VIA(b)
        v.SetPosition(pcbnew.VECTOR2I(M(x), M(y)))
        v.SetViaType(pcbnew.VIATYPE_THROUGH)
        v.SetWidth(M(d))
        v.SetDrill(M(dr))
        v.SetNet(b.FindNet(net))
        b.Add(v)
    pcbnew.SaveBoard(DST, b)


def main():
    only = None
    for a in sys.argv[1:]:
        if a.startswith("--nets="):
            only = a.split("=", 1)[1].split(",")
    t0 = time.time()
    ctx = {}
    ctx["b"], ctx["g"], ctx["nets"], ctx["nid"], ctx["pads"], ctx["tr"], ctx["vi"] = load()
    print("grade e obstaculos: %.1fs" % (time.time() - t0), flush=True)
    names = sorted({s["rede"] for s in ESC["saidas"]} | {s["rede"] for s in ESC["fcu"]} | {"VDD_SOC"})
    names = [n for n in names if not n.startswith("USB_D")]
    # the immediate neighbours first (crystals, QSPI flash, MKL02, decoupling), the long nets last. (Tried and dropped: an order along each side of the BGA,
    # stub nearest the way out first, to avoid walls: 33 nets failed against 30 with this one.)
    crit = ["XTALI", "XTALO", "RTC_XTALI", "RTC_XTALO", "FLASH_CLK", "FLASH_CS", "FLASH_D0", "FLASH_D1", "FLASH_D2", "FLASH_D3",
            "BL_B013", "BL_BOOT0", "BL_EMC01", "BL_MOD", "BL_TCK", "BL_TDI", "BL_TDO", "BL_TMS", "POR_B", "PSWITCH",
            "VDD_HIGH_CAP", "VDD_USB_CAP", "NVCC_PLL", "VDD_SNVS_CAP", "VDD_SNVS_IN", "DCDC_IN", "DCDC_LP", "VDD_SOC"]
    order = [n for n in crit if n in names] + [n for n in names if n not in crit]
    if only:
        order = [n for n in order if n in only]
    log = {"tentativas": []}
    for k in range(RETRIES):
        ctx["b"], ctx["g"], ctx["nets"], ctx["nid"], ctx["pads"], ctx["tr"], ctx["vi"] = load() if k else (ctx["b"], ctx["g"], ctx["nets"], ctx["nid"], ctx["pads"], ctx["tr"], ctx["vi"])
        R, failed, done = run(order, ctx, log)
        log["tentativas"].append({"ordem": list(order), "falhas": failed, "segundos": round(time.time() - t0, 1)})
        print("tentativa %d: %d redes, %d falhas %s (%.1fs)" % (k + 1, len(done), len(failed), [f[0] for f in failed], time.time() - t0), flush=True)
        if not failed:
            break
        f = failed[0][0]
        order = [f] + [n for n in order if n != f]
    plane_vias(ctx, R, log)
    print("vias de plano: %d ok, %d falhas %s" % (log["vias_de_plano"], len(log["vias_de_plano_falhas"]), log["vias_de_plano_falhas"]), flush=True)
    write(R)
    log["falhas"] = failed
    log["trilhas"] = len(R.tracks)
    log["vias"] = len(R.vias)
    log["redes"] = {}
    for net, li, a, c, w in R.tracks:
        e = log["redes"].setdefault(net, {"mm": 0.0})
        e["mm"] = round(e["mm"] + math.hypot(c[0] - a[0], c[1] - a[1]), 2)
    log["segundos"] = round(time.time() - t0, 1)
    json.dump(log, open(LOG, "w"), indent=1)
    V.exige([DST, LOG], T0, "roteia_b3")
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
