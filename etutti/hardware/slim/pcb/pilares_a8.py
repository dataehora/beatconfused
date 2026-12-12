"""eTutti Slim (R17SL / A8): where would a NEW pillar near each knob lower the board's sag the most? KiCad python (numpy) or any python with numpy.

    "C:/Program Files/KiCad/10.0/bin/python.exe" etutti/hardware/slim/pcb/pilares_a8.py        # self-test: reproduces the A7 numbers (FIT_CHECK A7.4)

The model is the one of the A7 study (case/estudo_a7.py, `grillage`) and of `etutti/hardware/mechanics.py`'s family: a grillage of beams on a 2 mm mesh over the REAL outline, 1.6 mm FR-4 (1.2 before C8) with
E = 18 000 N/mm2, no torsional stiffness (conservative: the screws also hold the rotation), the pillars are pinned points (vertical displacement fixed, rotation free), the FFC tabs hold nothing.
10 N at the axis of ONE knob at a time.  The sag with one more pillar at d is exact (rank-one update of the compliance matrix): G'(j, j) = G(j, j) - G(j, d)^2 / G(d, d).
The Design owns the final number (it recomputes with its own model); this file only RANKS the candidate spots the placement can offer.
"""
import math

import numpy as np

H = 2.0
T_PCB = 1.6                                  # R52SL/C8: the main board is 1.6 mm FR-4 (was 1.2)
E_PCB = 18000.0
F = 10.0


def inside(pt, poly):
    x, y = pt
    c = False
    n = len(poly)
    for i in range(n):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % n]
        if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
            c = not c
    return c


def dist_edge(pt, poly):
    best = 1e9
    x, y = pt
    n = len(poly)
    for i in range(n):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % n]
        dx, dy = x1 - x0, y1 - y0
        t = max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(x - (x0 + t * dx), y - (y0 + t * dy)))
    return best


def ring_points(center, r0, r1, step):
    """Grid points (step mm) with r0 <= distance to center <= r1."""
    out = []
    n = int(r1 / step) + 1
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            x, y = center[0] + i * step, center[1] + j * step
            if r0 <= math.hypot(x - center[0], y - center[1]) <= r1:
                out.append((round(x, 3), round(y, 3)))
    return out


class Plate:
    def __init__(self, poly, h=H, x0=-96.0):
        self.poly, self.h = poly, h
        x1, y1 = max(p[0] for p in poly), max(p[1] for p in poly)
        self.xs = np.arange(x0, x1 + 1e-6, h)          # the A7 mesh (case/estudo_a7.py): x from -96, y from -9, so the numbers can be compared
        self.ys = np.arange(-9.0, y1 + 1e-6, h)
        self.idx = {}
        for j, y in enumerate(self.ys):
            for i, x in enumerate(self.xs):
                if inside((x, y), poly) or dist_edge((x, y), poly) < 0.01:
                    self.idx[(i, j)] = len(self.idx)
        self.N = len(self.idx)
        self.pts = np.zeros((self.N, 2))
        for (i, j), n in self.idx.items():
            self.pts[n] = (self.xs[i], self.ys[j])
        K = np.zeros((3 * self.N, 3 * self.N))
        EI = E_PCB * h * T_PCB ** 3 / 12.0

        def beam(a, b, rot):
            L = h
            k = EI / L ** 3 * np.array([[12, 6 * L, -12, 6 * L], [6 * L, 4 * L * L, -6 * L, 2 * L * L], [-12, -6 * L, 12, -6 * L], [6 * L, 2 * L * L, -6 * L, 4 * L * L]])
            d = [3 * a, 3 * a + rot, 3 * b, 3 * b + rot]
            K[np.ix_(d, d)] += k
        for (i, j), n in self.idx.items():
            if (i + 1, j) in self.idx:
                beam(n, self.idx[(i + 1, j)], 1)
            if (i, j + 1) in self.idx:
                beam(n, self.idx[(i, j + 1)], 2)
        self.K = K

    def node(self, p):
        return int(np.argmin((self.pts[:, 0] - p[0]) ** 2 + (self.pts[:, 1] - p[1]) ** 2))

    def compliance(self, supports):
        """Full-size compliance matrix of the vertical DOFs only (rows/cols of the free vertical DOFs; a support's row is zero)."""
        fixed = sorted({3 * self.node(p) for p in supports})
        free = np.setdiff1d(np.arange(3 * self.N), fixed)
        Kf = self.K[np.ix_(free, free)]
        Finv = np.linalg.inv(Kf)
        pos = {d: n for n, d in enumerate(free)}
        w = [3 * n for n in range(self.N)]
        G = np.zeros((self.N, self.N))
        cols = [pos[d] for d in w if d in pos]
        rows_n = [n for n, d in enumerate(w) if d in pos]
        G[np.ix_(rows_n, rows_n)] = Finv[np.ix_(cols, cols)]
        return G


def sag(G, p, plate):
    return F * G[plate.node(p), plate.node(p)]


def add_support(G, d):
    return G - np.outer(G[:, d], G[d, :]) / G[d, d]


class Ranker:
    """Built once per set of posts (the mesh and the inverse are the slow part); rank() is then cheap."""

    def __init__(self, poly, posts):
        self.plate = Plate(poly)
        self.G0 = self.plate.compliance(posts)
        self.free = {n for n in range(self.plate.N) if self.G0[n, n] > 0}

    def _best(self, G, load_node, cands, avoid=()):
        pl = self.plate
        res = []
        for c in cands:
            d = pl.node(c)
            if d not in self.free or G[d, d] <= 1e-12:
                continue
            if any(math.hypot(c[0] - a[0], c[1] - a[1]) < 6.0 for a in avoid):
                continue
            res.append((F * (G[load_node, load_node] - G[load_node, d] ** 2 / G[d, d]), c))
        res.sort()
        return res

    def rank(self, ax_s, ax_r, cand_s, cand_r, keep=6):
        """Best new pillar for each knob: the registers' with none for the volume, then the volume's with the registers' in place, then the registers' again. -> dict."""
        pl, G0 = self.plate, self.G0
        ns, nr = pl.node(ax_s), pl.node(ax_r)
        r_s = self._best(G0, ns, cand_s)
        ps = r_s[0][1] if r_s else None
        Gs = add_support(G0, pl.node(ps)) if ps else G0
        r_r = self._best(Gs, nr, cand_r, avoid=[ps] if ps else [])
        pr = r_r[0][1] if r_r else None
        if pr:
            r_s = self._best(add_support(G0, pl.node(pr)), ns, cand_s, avoid=[pr])
            ps = r_s[0][1] if r_s else ps
        if ps and pr:
            Gb = add_support(add_support(G0, pl.node(ps)), pl.node(pr))
            com_s, com_r = F * Gb[ns, ns], F * Gb[nr, nr]
        else:
            com_s = com_r = float("nan")
        return {"registros": {"sem": F * G0[ns, ns], "com": com_s, "melhor": ps, "alternativas": [(round(v, 4), c) for v, c in r_s[:keep]]},
                "volume": {"sem": F * G0[nr, nr], "com": com_r, "melhor": pr, "alternativas": [(round(v, 4), c) for v, c in r_r[:keep]]}}


def rank_pillars(poly, posts, ax_s, ax_r, cand_s, cand_r, keep=6):
    return Ranker(poly, posts).rank(ax_s, ax_r, cand_s, cand_r, keep)


def sag_with(poly, posts, loads):
    plate = Plate(poly)
    G = plate.compliance(posts)
    return [F * G[plate.node(p), plate.node(p)] for p in loads]


if __name__ == "__main__":
    import json
    import os
    env = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "case", "envelope_principal.json"), encoding="utf-8"))
    poly = [tuple(p) for p in env["placa"]["contorno"]]
    posts = [(-55.5, -7.0), (-44.0, 14.25), (-40.0, 63.5), (-93.0, 52.0), (-75.0, 64.0)]       # the A7 posts (H2 moved)
    a = sag_with(poly, posts, [(-45.25, 1.5), (-46.0, 48.064)])
    print("self-test (A7 FIT_CHECK A7.4: registers 0.665, volume 0.362 mm at 10 N):", ["%.3f" % v for v in a])
