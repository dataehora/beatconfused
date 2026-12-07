"""B4: a small two-layer grid router (A*, numpy rasters) for the Slim main board. Geometry: pads as rectangles (circles for round ones), tracks as capsules, vias as discs.

Grid(b, step) reads the board once; free(net, half) rasterises where the CENTRE of a track of half-width `half` of `net` may be on a layer; vfree(net) where a via may be.
route(...) joins sets of cells; the result is drawn with comum.Pen. Rule areas (keep-outs) that forbid tracks / vias are honoured.
"""
import heapq
import math

import numpy as np
import pcbnew

from comum import CLEAR, VIA, Pen

mm = pcbnew.ToMM
LAYERS = (pcbnew.B_Cu, pcbnew.F_Cu)
HOLE_CLEAR, EDGE_CLEAR, H2H = 0.25, 0.30, 0.25


class Grid:
    def __init__(self, b, step=0.1):
        self.b, self.step = b, step
        bb = b.GetBoardEdgesBoundingBox()
        self.x0, self.y0 = mm(bb.GetLeft()), mm(bb.GetTop())
        self.nx = int((mm(bb.GetRight()) - self.x0) / step) + 1
        self.ny = int((mm(bb.GetBottom()) - self.y0) / step) + 1
        self.X = self.x0 + np.arange(self.nx) * step
        self.Y = self.y0 + np.arange(self.ny) * step
        ol = pcbnew.SHAPE_POLY_SET()
        b.GetBoardPolygonOutlines(ol, True)
        ch = ol.Outline(0)
        poly = [(mm(ch.CPoint(i).x), mm(ch.CPoint(i).y)) for i in range(ch.PointCount())]
        gx, gy = np.meshgrid(self.X, self.Y)
        inside = np.zeros(gx.shape, bool)
        near = np.zeros(gx.shape, bool)
        self.edges = list(zip(poly, poly[1:] + poly[:1]))
        for (ax, ay), (cx, cy) in self.edges:
            cond = (ay > gy) != (cy > gy)
            with np.errstate(divide="ignore", invalid="ignore"):
                xi = ax + (gy - ay) * (cx - ax) / (cy - ay)
            inside ^= cond & (gx < xi)
        self.inside = inside
        self.edge_d = np.full(gx.shape, 9.0)
        for a, c in self.edges:
            self._cap(self.edge_d, a, c, 0.0, 2.0)
        self.pads, self.segs, self.vias = [], [], []
        for f in b.GetFootprints():
            for p in f.Pads():
                if p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD and not (p.IsOnLayer(pcbnew.F_Cu) or p.IsOnLayer(pcbnew.B_Cu)):
                    continue                                  # paste-only apertures
                bx = p.GetBoundingBox()
                npth = p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH
                self.pads.append({"ref": f.GetReference(), "n": p.GetNumber(), "net": "" if npth else p.GetNetname(), "npth": npth,
                                  "rect": (mm(bx.GetLeft()), mm(bx.GetTop()), mm(bx.GetRight()), mm(bx.GetBottom())),
                                  "c": (mm(p.GetPosition().x), mm(p.GetPosition().y)), "hole": mm(max(p.GetDrillSize().x, p.GetDrillSize().y)),
                                  "layers": [i for i, l in enumerate(LAYERS) if p.IsOnLayer(l) or p.HasHole()]})
        for t in b.GetTracks():
            self.add_item(t)
        self.keep = []
        for z in b.Zones():
            if z.GetIsRuleArea() and (z.GetDoNotAllowTracks() or z.GetDoNotAllowVias()):
                bx = z.GetBoundingBox()
                self.keep.append((mm(bx.GetLeft()), mm(bx.GetTop()), mm(bx.GetRight()), mm(bx.GetBottom()), z.GetDoNotAllowTracks(), z.GetDoNotAllowVias()))

    def add_item(self, t):
        if t.Type() == pcbnew.PCB_VIA_T:
            self.vias.append((t.GetNetname(), (mm(t.GetPosition().x), mm(t.GetPosition().y)), mm(t.GetWidth(pcbnew.F_Cu)), mm(t.GetDrillValue())))
        elif t.GetLayer() in LAYERS:
            self.segs.append((t.GetNetname(), LAYERS.index(t.GetLayer()), (mm(t.GetStart().x), mm(t.GetStart().y)), (mm(t.GetEnd().x), mm(t.GetEnd().y)), mm(t.GetWidth())))

    # ---- rasters
    def _win(self, x0, y0, x1, y1):
        i0 = max(0, int(math.floor((x0 - self.x0) / self.step)))
        i1 = min(self.nx, int(math.ceil((x1 - self.x0) / self.step)) + 1)
        j0 = max(0, int(math.floor((y0 - self.y0) / self.step)))
        j1 = min(self.ny, int(math.ceil((y1 - self.y0) / self.step)) + 1)
        return slice(j0, j1), slice(i0, i1)

    def _rect(self, m, r, grow):
        sy, sx = self._win(r[0] - grow, r[1] - grow, r[2] + grow, r[3] + grow)
        x, y = self.X[sx], self.Y[sy][:, None]
        dx = np.maximum(np.maximum(r[0] - x, x - r[2]), 0)
        dy = np.maximum(np.maximum(r[1] - y, y - r[3]), 0)
        m[sy, sx] |= (dx * dx + dy * dy) < (grow - 1e-4) ** 2

    def _cap(self, dmap, a, c, r, reach):
        """dmap = min distance to the capsule (a, c, radius r), within `reach`"""
        sy, sx = self._win(min(a[0], c[0]) - r - reach, min(a[1], c[1]) - r - reach, max(a[0], c[0]) + r + reach, max(a[1], c[1]) + r + reach)
        x, y = self.X[sx][None, :], self.Y[sy][:, None]
        vx, vy = c[0] - a[0], c[1] - a[1]
        L2 = vx * vx + vy * vy
        t = np.clip(((x - a[0]) * vx + (y - a[1]) * vy) / L2, 0, 1) if L2 > 1e-12 else 0
        d = np.hypot(x - a[0] - t * vx, y - a[1] - t * vy) - r
        dmap[sy, sx] = np.minimum(dmap[sy, sx], d)

    def _capm(self, m, a, c, r):
        sy, sx = self._win(min(a[0], c[0]) - r, min(a[1], c[1]) - r, max(a[0], c[0]) + r, max(a[1], c[1]) + r)
        x, y = self.X[sx][None, :], self.Y[sy][:, None]
        vx, vy = c[0] - a[0], c[1] - a[1]
        L2 = vx * vx + vy * vy
        t = np.clip(((x - a[0]) * vx + (y - a[1]) * vy) / L2, 0, 1) if L2 > 1e-12 else 0
        m[sy, sx] |= np.hypot(x - a[0] - t * vx, y - a[1] - t * vy) < r - 1e-4

    def free(self, net, half, clear=CLEAR + 0.003):
        blocked = [~self.inside | (self.edge_d < EDGE_CLEAR + half) for _ in LAYERS]
        for p in self.pads:
            if p["net"] == net and net:
                continue
            grow = half + (max(HOLE_CLEAR, clear) if p["npth"] else clear)
            for li in (p["layers"] if not p["npth"] else (0, 1)):
                self._rect(blocked[li], p["rect"], grow)
        for n, li, a, c, w in self.segs:
            if n != net:
                self._capm(blocked[li], a, c, w / 2 + half + clear)
        for n, c, d, drill in self.vias:
            if n != net:
                for li in (0, 1):
                    self._capm(blocked[li], c, c, max(d / 2 + clear, drill / 2 + HOLE_CLEAR) + half)
        for x0, y0, x1, y1, nt, nv in self.keep:
            if nt:
                for li in (0, 1):
                    self._rect(blocked[li], (x0, y0, x1, y1), half)
        return [~m for m in blocked]

    def vfree(self, net, d=VIA, drill=0.3, clear=CLEAR + 0.003):
        r = d / 2
        blocked = ~self.inside | (self.edge_d < EDGE_CLEAR + r)
        for p in self.pads:
            own = p["net"] == net and not p["npth"]
            if own and not p["hole"]:
                self._rect(blocked, p["rect"], r + 0.02)           # never a via on an SMD pad, not even of its own net
                continue
            self._rect(blocked, p["rect"], r + (HOLE_CLEAR if p["npth"] else clear) + 0.02)
            if p["hole"]:
                self._capm(blocked, p["c"], p["c"], p["hole"] / 2 + drill / 2 + H2H + 0.02)
        for n, li, a, c, w in self.segs:
            if n != net:
                self._capm(blocked, a, c, w / 2 + max(r + clear, drill / 2 + HOLE_CLEAR + 0.003))
        for n, c, vd, vdrill in self.vias:
            other = max(vd / 2 + r + clear, vdrill / 2 + HOLE_CLEAR + r + 0.003, drill / 2 + HOLE_CLEAR + vd / 2 + 0.003)
            self._capm(blocked, c, c, max(vdrill / 2 + drill / 2 + H2H + 0.01, other if n != net else 0))
        for x0, y0, x1, y1, nt, nv in self.keep:
            if nv:
                self._rect(blocked, (x0, y0, x1, y1), r)
        return ~blocked

    def cells(self, rect, layer):
        sy, sx = self._win(*rect)
        out = [(layer, j, i) for j in range(sy.start, sy.stop) for i in range(sx.start, sx.stop)
               if rect[0] - 1e-6 <= self.X[i] <= rect[2] + 1e-6 and rect[1] - 1e-6 <= self.Y[j] <= rect[3] + 1e-6]
        if not out:
            cx, cy = (rect[0] + rect[2]) / 2, (rect[1] + rect[3]) / 2
            out = [(layer, int(round((cy - self.y0) / self.step)), int(round((cx - self.x0) / self.step)))]
        return out

    def pad(self, name):
        ref, n = name.split(".")
        return [p for p in self.pads if p["ref"] == ref and p["n"] == n and not p["npth"]]

    # ---- A*
    def search(self, free, sources, targets, vfree=None, via_cost=12.0, layer_cost=(1.0, 1.0), via_goal=False, cost_map=None, limit=1500000, via_map=None):
        """path of cells from any source to any target (or, with via_goal, to a cell where a via fits). `free` per layer; None if there is none."""
        tg = set(targets)
        if targets:
            tj = sum(c[1] for c in targets) / len(targets)
            ti = sum(c[2] for c in targets) / len(targets)
            tr = max(max(abs(c[1] - tj), abs(c[2] - ti)) for c in targets)
        heur = (lambda j, i: max(0.0, max(abs(j - tj), abs(i - ti)) + 0.414 * min(abs(j - tj), abs(i - ti)) - 1.42 * tr)) if targets else (lambda j, i: 0.0)
        best, back, heap = {}, {}, []
        for c in sources:
            best[c] = 0.0
            heapq.heappush(heap, (heur(c[1], c[2]), 0.0, c, None))
        n = 0
        ny, nx = self.ny, self.nx
        while heap:
            _, g, c, d = heapq.heappop(heap)
            if g > best.get(c, 1e18):
                continue
            li, j, i = c
            if c in tg or (via_goal and vfree is not None and vfree[j, i] and c not in sources):
                path = [c]
                while c in back:
                    c = back[c]
                    path.append(c)
                return path[::-1]
            n += 1
            if n > limit:
                return None
            for k, (dj, di) in enumerate(((0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1), (-1, 0), (-1, 1))):
                a, b_ = j + dj, i + di
                if not (0 <= a < ny and 0 <= b_ < nx) or not free[li][a, b_]:
                    continue
                step = (1.4142 if dj and di else 1.0) * layer_cost[li]
                if d is not None and d != k:
                    step += 0.2
                if cost_map is not None:
                    step += cost_map[li][a, b_]
                m = (li, a, b_)
                v = g + step
                if v < best.get(m, 1e18):
                    best[m] = v
                    back[m] = c
                    heapq.heappush(heap, (v + heur(a, b_), v, m, k))
            if vfree is not None and not via_goal and vfree[j, i]:
                m = (1 - li, j, i)
                v = g + via_cost + (via_map[j, i] if via_map is not None else 0.0)
                if free[1 - li][j, i] and v < best.get(m, 1e18):
                    best[m] = v
                    back[m] = c
                    heapq.heappush(heap, (v + heur(j, i), v, m, None))
        return None

    def xy(self, c):
        return (round(self.x0 + c[2] * self.step, 4), round(self.y0 + c[1] * self.step, 4))

    def draw(self, net, path, w, start=None, end=None, via_end=False):
        """draws a path (merging collinear steps); start / end = exact pad centres to join with the first / last point"""
        pen = Pen(self.b)
        new = []
        runs, cur = [], [path[0]]
        for c in path[1:]:
            if c[0] != cur[-1][0]:
                runs.append(cur)
                cur = [c]
            else:
                cur.append(c)
        runs.append(cur)
        for k, run in enumerate(runs):
            pts = [self.xy(run[0])]
            for a, b_, c in zip(run, run[1:], run[2:]):
                if (b_[1] - a[1], b_[2] - a[2]) != (c[1] - b_[1], c[2] - b_[2]):
                    pts.append(self.xy(b_))
            if len(run) > 1:
                pts.append(self.xy(run[-1]))
            if k == 0 and start:
                pts = [start] + pts
            if k == len(runs) - 1 and end:
                pts = pts + [end]
            if len(pts) > 1:
                new += pen.track(net, pts, w, LAYERS[run[0][0]])
            if k:
                new.append(pen.via(net, self.xy(run[0])))
        if via_end:
            new.append(pen.via(net, self.xy(path[-1])))
        for t in new:
            self.add_item(t)
