"""B4: repair / finish a routed board with our grid router, ripping up what is in the way (never the copper of 30_planos).  KiCad python.  repara.py <src_tag> <tag>

1. removes the router's items that the DRC names (errors, dangling ends);
2. joins every open net with grade.Grid; a connection may cross router copper at a price: what it crosses is taken out and its net goes back to the queue (the price of that place goes up each time);
3. repeats until the DRC has nothing left or nothing changes.
"""
import math
import sys
import time

import numpy as np
import pcbnew

from comum import CLEAR, V, board_path, drc, save
from grade import HOLE_CLEAR, Grid
from grade_resto import SKIP, clusters, widths
from planos import encher
from pos import chave, fecha

mm = pcbnew.ToMM


def pdist(p, s, e):
    vx, vy = e[0] - s[0], e[1] - s[1]
    L = vx * vx + vy * vy
    t = max(0, min(1, ((p[0] - s[0]) * vx + (p[1] - s[1]) * vy) / L)) if L else 0
    return math.hypot(p[0] - s[0] - t * vx, p[1] - s[1] - t * vy)


def segd(a, b, c, d):
    def o(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    if o(a, b, c) * o(a, b, d) < 0 and o(c, d, a) * o(c, d, b) < 0:
        return 0.0
    return min(pdist(a, c, d), pdist(b, c, d), pdist(c, a, b), pdist(d, a, b))


def shape(t):
    if t.Type() == pcbnew.PCB_VIA_T:
        p = (mm(t.GetPosition().x), mm(t.GetPosition().y))
        return (None, p, p, mm(t.GetWidth(pcbnew.F_Cu)), mm(t.GetDrillValue()))
    return (t.GetLayer(), (mm(t.GetStart().x), mm(t.GetStart().y)), (mm(t.GetEnd().x), mm(t.GetEnd().y)), mm(t.GetWidth()), 0.0)


def clash(a, b):
    la, s, e, wa, da = a
    lb, c, d, wb, db = b
    if la is not None and lb is not None and la != lb:
        return False
    dist = segd(s, e, c, d)
    need = (wa + wb) / 2 + CLEAR
    if da:
        need = max(need, da / 2 + HOLE_CLEAR + wb / 2)
    if db:
        need = max(need, db / 2 + HOLE_CLEAR + wa / 2)
    if da and db:
        need = max(need, (da + db) / 2 + 0.25)
    return dist < need - 0.0005


class Rep:
    def __init__(self, src):
        self.b = pcbnew.LoadBoard(board_path(src))
        base = pcbnew.LoadBoard(board_path("30_planos"))
        self.locked = {chave(t) for t in base.GetTracks()}
        self.gl = Grid(base, 0.1)
        self.grave = []
        self.hist = np.zeros((2, self.gl.ny, self.gl.nx))

    def free_items(self):
        return [t for t in self.b.GetTracks() if chave(t) not in self.locked]

    def remove(self, items):
        for t in items:
            self.b.Remove(t)
            self.grave.append(t)

    def prune(self, net):
        """takes out the router's loose ends of a net (what a rip-up leaves behind), until every end touches something"""
        pads = [p for p in self.gl.pads if p["net"] == net]
        total = 0
        while True:
            items = [t for t in self.b.GetTracks() if t.GetNetname() == net]
            sh = [shape(t) for t in items]
            free = {i for i, t in enumerate(items) if chave(t) not in self.locked}

            def layers_at(p, skip):
                got = set()
                for k, (la, s, e, w, dr) in enumerate(sh):
                    tol = 0.02 if la is not None else 0.05
                    if k != skip and min(s[0], e[0]) - tol <= p[0] <= max(s[0], e[0]) + tol and min(s[1], e[1]) - tol <= p[1] <= max(s[1], e[1]) + tol and pdist(p, s, e) < tol:
                        got |= {la} if la is not None else {pcbnew.B_Cu, pcbnew.F_Cu, "via"}
                for q in pads:
                    x0, y0, x1, y1 = q["rect"]
                    if x0 - 0.005 <= p[0] <= x1 + 0.005 and y0 - 0.005 <= p[1] <= y1 + 0.005:
                        got |= {(pcbnew.B_Cu, pcbnew.F_Cu)[li] for li in q["layers"]}
                return got
            out = []
            for i in free:
                la, s, e, w, dr = sh[i]
                if la is None:
                    on = set()
                    for k, (lb, c, d, _, _) in enumerate(sh):
                        if k != i and lb is not None and pdist(s, c, d) < 0.05:
                            on.add(lb)
                    if len(on) < 2:
                        out.append(items[i])
                elif la not in layers_at(s, i) or la not in layers_at(e, i):
                    out.append(items[i])
            if not out:
                return total
            total += len(out)
            self.remove(out)

    def grid(self):
        return Grid(self.b, 0.1)

    def join(self, g, net, a, b):
        for w in widths(net):
            hard = self.gl.free(net, w / 2)
            soft = g.free(net, w / 2)
            vh = self.gl.vfree(net)
            vs = g.vfree(net)
            cost = [np.where(hard[li] & ~soft[li], 6.0 + self.hist[li], 0.0) for li in (0, 1)]
            vmap = np.where(vh & ~vs, 60.0 + 4 * (self.hist[0] + self.hist[1]), 0.0)
            # the ends count too: a track of this width must be allowed to sit where it starts
            sa = [c for c in a if hard[c[0]][c[1], c[2]]]
            sb = [c for c in b if hard[c[0]][c[1], c[2]]]
            if not sa or not sb:
                continue
            path = g.search(hard, sa, sb, vfree=vh, via_cost=15.0, cost_map=cost, via_map=vmap, limit=900000)
            if path:
                return w, path
        return None, None

    def route_net(self, net, queue):
        ripped = 0
        self.prune(net)
        while True:
            g = self.grid()
            cl = clusters(g, net)
            if len(cl) < 2:
                return True, ripped

            def centre(c):
                return (sum(x[1] for x in c) / len(c), sum(x[2] for x in c) / len(c))
            i, j = min(((i, j) for i in range(len(cl)) for j in range(i + 1, len(cl))), key=lambda p: math.dist(centre(cl[p[0]]), centre(cl[p[1]])))
            w, path = self.join(g, net, cl[i], cl[j])
            if not path:
                return False, ripped
            before = {chave(t) for t in self.b.GetTracks()}
            g.draw(net, path, w)
            new = [shape(t) for t in self.b.GetTracks() if chave(t) not in before]
            if not new:
                return False, ripped
            out = []
            for t in self.free_items():
                if t.GetNetname() != net:
                    s = shape(t)
                    if any(clash(n, s) for n in new):
                        out.append(t)
            for t in out:
                if t.GetNetname() not in queue:
                    queue.append(t.GetNetname())
                la, p, q = shape(t)[:3]
                for li, layer in enumerate((pcbnew.B_Cu, pcbnew.F_Cu)):
                    if la in (None, layer):
                        m = np.zeros(self.hist[li].shape, bool)
                        g._capm(m, p, q, 0.25)
                        self.hist[li][m] += 2.0
            ripped += len(out)
            self.remove(out)
            for n in {t.GetNetname() for t in out}:
                self.prune(n)


def main():
    T0 = V.inicio()
    src, tag = sys.argv[1], sys.argv[2]
    R = Rep(src)
    t0 = time.time()
    for rodada in range(8):
        tmp = board_path(tag + "_tmp")
        encher(R.b)
        save(R.b, tmp)
        res, d = drc(tmp, tag + "_tmp")
        bad = {i["uuid"] for v in d["violations"] if v["type"] != "starved_thermal" for i in v["items"]}
        out = [t for t in R.free_items() if t.m_Uuid.AsString() in bad]
        queue = [t.GetNetname() for t in out]
        queue += [u["items"][0]["description"].split("[")[1].split("]")[0] for u in d["unconnected_items"]]
        R.remove(out)
        queue = list(dict.fromkeys(n for n in queue if n not in SKIP))
        print("rodada %d: %s | arrancados %d | redes na fila %d (%.0f s)" % (rodada, res, len(out), len(queue), time.time() - t0), flush=True)
        if not out and not queue:
            break
        for n in {t.GetNetname() for t in R.free_items()}:
            R.prune(n)
        failed, n = [], 0
        while queue and n < 600 and time.time() - t0 < 3000:
            net = queue.pop(0)
            if net in SKIP:
                continue
            ok, ripped = R.route_net(net, queue)
            n += 1
            if not ok:
                failed.append(net)
        print("   rotas %d, sem caminho %s, restam %d" % (n, failed, len(queue)), flush=True)
    out, res, d = fecha(R.b, tag, round(time.time() - t0))
    abertas = [u["items"][0]["description"] for u in d["unconnected_items"]]
    print("abertas:", abertas)
    V.exige([out], T0, "repara")


if __name__ == "__main__":
    main()
