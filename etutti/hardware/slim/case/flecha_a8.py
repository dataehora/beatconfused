"""eTutti Slim (R17SL item 5 / A8): sag of the main board under 10 N at each knob's axis, with the Design's own refined model.  CadQuery venv python (numpy + scipy).

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/case/flecha_a8.py   -> case/out/flecha_a8.json

Model (the family of case/estudo_a7.py and pcb/pilares_a8.py): grillage of beams over the REAL outline (pcb/principal/posicao_principal.json), 1.2 mm FR-4, E = 18 000 N/mm2, no torsional
stiffness (conservative: the screws also hold the rotation), the posts are pinned points (vertical displacement fixed, rotations free), the FFC tabs hold nothing.
Differences from the electronics' file: (1) the load is spread over the 4 nodes round the axis (bilinear) and the sag is read the same way, so a mesh node need not sit on the axis;
(2) sparse solve, so the mesh can be 0.5 mm; (3) mesh size and mesh origin are varied (sensitivity).  The two new posts are NEW_POSTS of case.py.
"""
import json
import math
import os
import sys

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spl

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..")))
import case as C  # noqa: E402
import verificacao as V  # noqa: E402

HW = os.path.normpath(os.path.join(HERE, ".."))
POS = json.load(open(os.path.join(HW, "pcb", "principal", "posicao_principal.json"), encoding="utf-8"))
POLY = [tuple(p) for p in POS["placa"]["contorno"]]
T_PCB, E_PCB, F = 1.2, 18000.0, 10.0
EI0 = E_PCB * T_PCB ** 3 / 12.0


def inside(pt, poly):
    x, y = pt
    c = False
    for i in range(len(poly)):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % len(poly)]
        if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
            c = not c
    return c


def dist_edge(pt, poly):
    best = 1e9
    for i in range(len(poly)):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % len(poly)]
        dx, dy = x1 - x0, y1 - y0
        t = max(0.0, min(1.0, ((pt[0] - x0) * dx + (pt[1] - y0) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(pt[0] - (x0 + t * dx), pt[1] - (y0 + t * dy)))
    return best


class Grid:
    def __init__(self, h, ox, oy):
        self.h = h
        xs = np.arange(-96.0 + ox, -26.0, h)
        ys = np.arange(-9.0 + oy, 69.0, h)
        self.xs, self.ys = xs, ys
        self.idx = {}
        for j, y in enumerate(ys):
            for i, x in enumerate(xs):
                if inside((x, y), POLY) or dist_edge((x, y), POLY) < 1e-6:
                    self.idx[(i, j)] = len(self.idx)
        self.N = len(self.idx)
        rows, cols, vals = [], [], []
        k4 = lambda L: EI0 / L ** 3 * np.array([[12, 6 * L, -12, 6 * L], [6 * L, 4 * L * L, -6 * L, 2 * L * L], [-12, -6 * L, 12, -6 * L], [6 * L, 2 * L * L, -6 * L, 4 * L * L]])   # noqa: E731
        kk = k4(h) * h                                   # beam of length h carries a strip of width h
        for (i, j), n in self.idx.items():
            for (di, dj, rot) in ((1, 0, 1), (0, 1, 2)):
                m = self.idx.get((i + di, j + dj))
                if m is None:
                    continue
                d = [3 * n, 3 * n + rot, 3 * m, 3 * m + rot]
                for a in range(4):
                    for b in range(4):
                        rows.append(d[a])
                        cols.append(d[b])
                        vals.append(kk[a, b])
        self.K = sp.coo_matrix((vals, (rows, cols)), shape=(3 * self.N, 3 * self.N)).tocsc()

    def node(self, p):
        i = int(round((p[0] - self.xs[0]) / self.h))
        j = int(round((p[1] - self.ys[0]) / self.h))
        best = None
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                n = self.idx.get((i + di, j + dj))
                if n is not None:
                    d = (self.xs[i + di] - p[0]) ** 2 + (self.ys[j + dj] - p[1]) ** 2
                    if best is None or d < best[0]:
                        best = (d, n)
        return best[1]

    def bilinear(self, p):
        fx = (p[0] - self.xs[0]) / self.h
        fy = (p[1] - self.ys[0]) / self.h
        i0, j0 = int(math.floor(fx)), int(math.floor(fy))
        tx, ty = fx - i0, fy - j0
        out = []
        for di, dj, w in ((0, 0, (1 - tx) * (1 - ty)), (1, 0, tx * (1 - ty)), (0, 1, (1 - tx) * ty), (1, 1, tx * ty)):
            n = self.idx.get((i0 + di, j0 + dj))
            if n is None:
                return [(self.node(p), 1.0)]
            out.append((n, w))
        return out

    def sag(self, supports, p):
        fixed = sorted({3 * self.node(s) for s in supports})
        free = np.setdiff1d(np.arange(3 * self.N), fixed)
        Kf = self.K[free][:, free].tocsc()
        f = np.zeros(3 * self.N)
        sh = self.bilinear(p)
        for n, w in sh:
            f[3 * n] += F * w
        w_ = spl.spsolve(Kf, f[free])
        full = np.zeros(3 * self.N)
        full[free] = w_
        return sum(w * full[3 * n] for n, w in sh)


def main():
    T0 = V.inicio()
    base = list(C.POSTS)
    h6, h7 = C.NEW_POSTS
    cases = {"sem_pilar_novo": base, "com_H6": base + [h6], "com_H7": base + [h7], "com_H6_H7": base + [h6, h7]}
    knobs = {"registros": C.REG, "volume": C.VOL}
    out = {"modelo": "grelha de vigas, FR-4 1,2 mm E=18000 MPa, sem torcao, apoios articulados nos pilares, carga de 10 N espalhada em 4 nos (bilinear)", "malhas": {}}
    runs = [(2.0, 0.0, 0.0), (2.0, 1.0, 1.0), (1.0, 0.0, 0.0), (1.0, 0.5, 0.5), (0.5, 0.0, 0.0), (0.5, 0.25, 0.25)]
    for h, ox, oy in runs:
        g = Grid(h, ox, oy)
        res = {}
        for cn, sup in cases.items():
            for kn, p in knobs.items():
                res["%s|%s" % (cn, kn)] = round(g.sag(sup, p), 4)
        out["malhas"]["h%.2f_o%.2f" % (h, ox)] = {"nos": g.N, **res}
        print("h %.2f origem +%.2f: %d nos" % (h, ox, g.N), {k: v for k, v in res.items()})
    # a different load point (+- 1 mm round the axis) at the finest mesh, to show how local the number is
    g = Grid(0.5, 0.0, 0.0)
    around = {}
    for kn, p in knobs.items():
        vals = []
        for dx in (-1.0, 0.0, 1.0):
            for dy in (-1.0, 0.0, 1.0):
                vals.append(g.sag(cases["com_H6_H7"], (p[0] + dx, p[1] + dy)))
        around[kn] = [round(min(vals), 4), round(max(vals), 4)]
    out["ao_redor_do_eixo_1mm_com_H6_H7"] = around
    # all candidates for the volume's post: the electronics list says the reserved spot is the only free one
    V.forcar("flecha_a8")
    json.dump(out, open(os.path.join(HERE, "out", "flecha_a8.json"), "w", encoding="utf-8"), indent=1)
    V.exige([os.path.join(HERE, "out", "flecha_a8.json")], T0, "flecha_a8")


if __name__ == "__main__":
    main()
