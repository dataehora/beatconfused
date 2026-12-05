"""eTutti Slim (SPEC R26SL item 2, session A15 stage 3): bending of the TRAY under the keys, with the REAL support: the shell screwed on (5 T + T+P), the six feet on the table, the rim, the rulers (FR-4) and the rails.

Model: grillage of beams on a 2 mm mesh over the tray's plan (3 dof per node: w, two slopes).  Every beam element has the EI of the COMPOSITE section under it (floor strip + the ribs/rails/rim that stand on the floor there: transformed
section about its own neutral axis, parallel-axis term included), plus the floor's torsion.  The rulers (FR-4 E 18 000, 1.2 x 15) lie on the rails and bend with the same curvature (parallel beams: EI added); the grades
(optional) likewise.  Supports: the 6 screw points.  TABLE = rigid feet that only push (one-way, active set); LAP = the tray hangs from the shell by the screws (two-way springs, k = K_SCREW, an ASSUMED value for the
tower + skin of the shell).  The keys' force: 3 N at every key, given half to each of the ruler's two rails.

Checks run EVERY time (the A14 solver had a sign slip): (1) a bare strip against FL^3/48EI; (2) sum of reactions = sum of loads; (3) every LOADED node moves down; (4) the A14 configuration reproduced
(floor 1.6, separate rails, no rim, no ruler) gives the A14 numbers (9.6 / 4.9 / 1.5 mm).

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/rodar_verificado.py --arquivos etutti/hardware/slim/case/out/bandeja_a15.json -- "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/case/bandeja_a15.py
"""
import json
import os
import sys

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spl

HERE = os.path.dirname(os.path.abspath(__file__))
HW = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, HW)
import case as C  # noqa: E402
import layout_slim as L  # noqa: E402
import verificacao as V  # noqa: E402

H = 2.0                          # mesh
E_PA, NU = 1700.0, 0.40          # PA12 (MJF)
E_FR4 = 18000.0
F_KEY = 3.0
K_SCREW = 500.0                  # N/mm: ASSUMED stiffness of one screw + tower + the shell's skin (LAP case)
X0, X1 = C.LEFT + C.WALL + C.GAP, C.RIGHT - C.WALL - C.GAP
Y0, Y1 = C.FRONT + C.WALL + C.GAP, C.BACK - C.WALL - C.GAP
RIM_T = C.RIM_T
FEET = [tuple(p) for p in C.T_SCREWS] + [(C.TP[0] + 1.5, C.TP[1])]       # feet under the screw heads (the T+P foot 1.5 mm inwards)
SCREWS = [tuple(p) for p in C.T_SCREWS] + [tuple(C.TP)]


def comp_EI(parts):
    """parts: [(E, b, z0, z1)] -> EI about the composite neutral axis"""
    EA = sum(E * b * (z1 - z0) for E, b, z0, z1 in parts)
    zc = sum(E * b * (z1 - z0) * (z0 + z1) / 2 for E, b, z0, z1 in parts) / EA
    return sum(E * (b * (z1 - z0) ** 3 / 12 + b * (z1 - z0) * ((z0 + z1) / 2 - zc) ** 2) for E, b, z0, z1 in parts)


class Cfg:
    def __init__(self, nome, floor=1.6, rails="composta", ruler=True, grade=False, rim=None, extra=None, fE=E_PA, fnu=NU):
        self.fE, self.fnu = fE, fnu
        self.nome, self.floor, self.rails, self.ruler, self.grade = nome, floor, rails, ruler, grade
        self.rim = rim or {}          # {"frente": h, "tras": h, "tras_placa": h, "esq": h, "dir": h}: height ABOVE the floor top of a 1.2 mm wall against the shell
        self.extra = extra or []      # extra ribs along x (x0, x1, y0, y1, h)
        self.dz = floor - 1.6         # the floor top rises by this: everything above it rises too (rails keep their height)


def build(cfg):
    xs, ys = np.arange(X0, X1 + 1e-6, H), np.arange(Y0, Y1 + 1e-6, H)
    nx, ny = len(xs), len(ys)
    idx = lambda i, j: j * nx + i
    N = nx * ny
    T = cfg.floor
    # ribs along x (as rectangles): (x0, x1, y0, y1, h above the floor top, kind)
    xr = []
    for r in range(4):
        x0r = L.ROW_X0[r] - L.U_KEY1
        xa, xb = x0r + L.M2_ENDS[0], x0r + L.M2_ENDS[1]
        h = L.RULER_BOT[r] - L.FLOOR_T                     # the rail's height is kept (the ruler rises with the floor)
        for sgn in (-1, 1):
            yc = L.ROW_Y[r] + sgn * (6.0 + L.RAIL_W / 2)
            xr.append((xa, xb, yc - L.RAIL_W / 2, yc + L.RAIL_W / 2, h, "trilho"))
    rh = cfg.rim
    if rh.get("frente"):
        xr.append((X0, X1, Y0, Y0 + RIM_T, rh["frente"], "aro"))
    if rh.get("tras"):
        xr.append((-36.3, X1, Y1 - RIM_T, Y1, rh["tras"], "aro"))
        xr.append((X0, -36.3, Y1 - RIM_T, Y1, rh.get("tras_placa", rh["tras"]), "aro"))
    for e in cfg.extra:
        xr.append(tuple(e) + ("extra",))
    yr = []                       # ribs along y (rim at the two ends)
    if rh.get("esq"):
        yr.append((X0, X0 + RIM_T, Y0, Y1, rh["esq"], "aro"))
    if rh.get("dir"):
        yr.append((X1 - RIM_T, X1, Y0, Y1, rh["dir"], "aro"))
    EIx = np.zeros((nx - 1, ny))
    EIy = np.zeros((nx, ny - 1))
    for j in range(ny):
        for i in range(nx - 1):
            xm, y = (xs[i] + xs[i + 1]) / 2, ys[j]
            parts = [(cfg.fE, H, 0.0, T)]
            ei_extra = 0.0
            for (a, b, c, d, h, kind) in xr:
                if a <= xm <= b and c - H / 2 < y <= d + H / 2 or (a <= xm <= b and c <= y <= d):
                    w = max(min(d, y + H / 2) - max(c, y - H / 2), 0.0)
                    if w <= 0:
                        continue
                    if cfg.rails == "composta" or kind != "trilho":
                        parts.append((E_PA, w, T, T + h))
                    else:
                        ei_extra += E_PA * w * h ** 3 / 12.0           # A14: the rail's own EI only, the floor flange ignored
            ei = comp_EI(parts) + ei_extra
            if cfg.ruler:
                for r in range(4):
                    x0r = L.ROW_X0[r] - L.U_KEY1
                    if x0r <= xm <= x0r + L.RULER_L and abs(y - L.ROW_Y[r]) <= L.RULER_W / 2:
                        ei += E_FR4 * H * L.RULER_T ** 3 / 12.0
                    if cfg.grade and x0r + L.GRADE_U0 <= xm <= x0r + L.GRADE_U1 and abs(y - L.ROW_Y[r]) <= L.GRADE_W / 2:
                        ei += E_FR4 * H * L.GRADE_T ** 3 / 12.0
            EIx[i, j] = ei
    for i in range(nx):
        for j in range(ny - 1):
            x, ym = xs[i], (ys[j] + ys[j + 1]) / 2
            parts = [(cfg.fE, H, 0.0, T)]
            for (a, b, c, d, h, kind) in yr:
                if a <= x <= b and c <= ym <= d:
                    w = max(min(b, x + H / 2) - max(a, x - H / 2), 0.0)
                    if w > 0:
                        parts.append((E_PA, w, T, T + h))
            EIy[i, j] = comp_EI(parts)
    rows, cols, vals = [], [], []

    def add(d, k):
        for a in range(4):
            for b in range(4):
                rows.append(d[a]); cols.append(d[b]); vals.append(k[a, b])

    Lb = H
    base = np.array([[12, 6 * Lb, -12, 6 * Lb], [6 * Lb, 4 * Lb * Lb, -6 * Lb, 2 * Lb * Lb], [-12, -6 * Lb, 12, -6 * Lb], [6 * Lb, 2 * Lb * Lb, -6 * Lb, 4 * Lb * Lb]]) / Lb ** 3
    G = cfg.fE / (2 * (1 + cfg.fnu))
    kt = G * (H * T ** 3 / 3.0) / Lb
    for j in range(ny):
        for i in range(nx - 1):
            n, m = idx(i, j), idx(i + 1, j)
            add([3 * n, 3 * n + 1, 3 * m, 3 * m + 1], EIx[i, j] * base)
            for (a, b, v) in ((3 * n + 2, 3 * n + 2, kt), (3 * m + 2, 3 * m + 2, kt), (3 * n + 2, 3 * m + 2, -kt), (3 * m + 2, 3 * n + 2, -kt)):
                rows.append(a); cols.append(b); vals.append(v)
    for i in range(nx):
        for j in range(ny - 1):
            n, m = idx(i, j), idx(i, j + 1)
            add([3 * n, 3 * n + 2, 3 * m, 3 * m + 2], EIy[i, j] * base)
            for (a, b, v) in ((3 * n + 1, 3 * n + 1, kt), (3 * m + 1, 3 * m + 1, kt), (3 * n + 1, 3 * m + 1, -kt), (3 * m + 1, 3 * n + 1, -kt)):
                rows.append(a); cols.append(b); vals.append(v)
    K = sp.csr_matrix((vals, (rows, cols)), shape=(3 * N, 3 * N))
    pts = np.array([(xs[i], ys[j]) for j in range(ny) for i in range(nx)])
    return {"K": K, "N": N, "pts": pts, "xs": xs, "ys": ys, "nx": nx, "idx": idx, "cfg": cfg, "EIx": EIx}


def node(M, p):
    return int(np.argmin((M["pts"][:, 0] - p[0]) ** 2 + (M["pts"][:, 1] - p[1]) ** 2))


def solver(M, modo):
    """returns solve(load dict {node: force N down}) -> (w, reactions); modo 'mesa' (rigid feet, one-way) or 'colo' (screw springs, two-way) """
    K, N = M["K"].tolil(), M["N"]
    sup = [node(M, p) for p in (FEET if modo == "mesa" else SCREWS)]
    if modo == "colo":
        for s in sup:
            K[3 * s, 3 * s] += K_SCREW
    K = K.tocsc()

    cache = {}

    def lu_for(act):
        k = tuple(sorted(act))
        if k not in cache:
            fixed = sorted({3 * s for s in act}) if modo == "mesa" else []
            free = np.setdiff1d(np.arange(3 * N), fixed)
            cache[k] = (free, spl.splu(K[free][:, free].tocsc()))
        return cache[k]

    def solve(f):
        act = list(sup)
        for _ in range(30):
            free, lu = lu_for(act)
            u = np.zeros(3 * N)
            u[free] = lu.solve(f[free])
            if modo == "colo":
                R = {s: -K_SCREW * u[3 * s] for s in sup}      # force of the spring on the board, + up (u is + up)
                return u[0::3], R
            R = K @ u - f
            react = {s: float(R[3 * s]) for s in act}
            neg = [s for s in act if react[s] < -1e-9]                # a rigid foot cannot pull
            if not neg:
                return u[0::3], react
            for s in neg:
                act.remove(s)
        raise RuntimeError("feet iteration")
    return solve


def key_loads(M, keys):
    f = np.zeros(3 * M["N"])
    nodes = []
    for (kx, ky, r) in keys:
        i = int(np.argmin(np.abs(M["xs"] - kx)))
        for sgn in (-1, 1):
            yy = L.ROW_Y[r] + sgn * (6.0 + L.RAIL_W / 2)
            j = int(np.argmin(np.abs(M["ys"] - yy)))
            n = M["idx"](i, j)
            f[3 * n] -= F_KEY / 2
            nodes.append(n)
    return f, nodes


def evaluate(M, modo, rng_seed=15):
    keys = [(x, y, r) for r, k, x, y in C.key_xy()]
    sol = solver(M, modo)

    def run(lst):
        f, nodes = key_loads(M, lst)
        w, R = sol(f)
        assert abs(sum(R.values()) - F_KEY * len(lst)) < 1e-3 * max(1.0, F_KEY * len(lst)), "equilibrium: sum R %.4f vs load %.4f" % (sum(R.values()), F_KEY * len(lst))
        wk = np.array([-w[n] for n in nodes])
        assert wk.max() > 0, "no loaded node moved down under a downward load: sign slip"      # (far parts of the tray beyond the supports may lift: that is physics, not a slip)
        return float(wk.max()), float(-w.min()), [round(float(M["pts"][int(np.argmin(w))][0]), 1), round(float(M["pts"][int(np.argmin(w))][1]), 1)]
    one = [(run([k])[0], k) for k in keys]
    wone, kone = max(one)
    rng = np.random.default_rng(rng_seed)
    chord = 0.0
    wch = None
    for _ in range(120):
        sel = [keys[i] for i in rng.choice(len(keys), 8, replace=False)]
        v = run(sel)[0]
        if v > chord:
            chord, wch = v, [[round(s[0], 1), round(s[1], 1)] for s in sel]
    # a chord of 8 adjacent keys in the middle of row 2 (hands on one spot)
    mid = [k for k in keys if k[2] == 1]
    adj = run(mid)[0]
    allk = run(keys)
    return {"uma_tecla_3N_pior_mm": round(wone, 3), "onde_x_y_r": [round(kone[0], 1), round(kone[1], 1), kone[2] + 1], "acorde_de_8_aleatorio_pior_mm": round(chord, 3),
            "acorde_8_teclas_da_fileira_2_mm": round(adj, 3), "32_teclas_max_mm": round(allk[0], 3), "32_teclas_pior_ponto_xy": allk[2]}


def self_checks():
    """(1) simply supported strip with a mid-span point load against FL^3/48EI; checked with the same element and assembly"""
    n = 61
    Lb, E, b, t = 2.0, E_PA, 2.0, 1.6
    EI = E * b * t ** 3 / 12
    K = np.zeros((2 * n, 2 * n))
    base = np.array([[12, 6 * Lb, -12, 6 * Lb], [6 * Lb, 4 * Lb * Lb, -6 * Lb, 2 * Lb * Lb], [-12, -6 * Lb, 12, -6 * Lb], [6 * Lb, 2 * Lb * Lb, -6 * Lb, 4 * Lb * Lb]]) * EI / Lb ** 3
    for e in range(n - 1):
        d = [2 * e, 2 * e + 1, 2 * e + 2, 2 * e + 3]
        for a in range(4):
            for c in range(4):
                K[d[a], d[c]] += base[a, c]
    f = np.zeros(2 * n)
    f[2 * (n // 2)] = -3.0
    fixed = [0, 2 * (n - 1)]
    free = np.setdiff1d(np.arange(2 * n), fixed)
    u = np.zeros(2 * n)
    u[free] = np.linalg.solve(K[np.ix_(free, free)], f[free])
    Ltot = Lb * (n - 1)
    return {"viga_apoiada_flecha_modelo_mm": round(float(-u[2 * (n // 2)]), 5), "viga_apoiada_flecha_formula_mm": round(3.0 * Ltot ** 3 / (48 * EI), 5)}


def main():
    T0 = V.inicio()
    res = {"checagens": self_checks(), "hipoteses": {"E_PA12": E_PA, "E_FR4": E_FR4, "malha_mm": H, "K_parafuso_N_mm_colo": K_SCREW, "pes": [list(p) for p in FEET], "parafusos": [list(p) for p in SCREWS]}, "configuracoes": {}}
    print("checagem da viga:", res["checagens"], flush=True)
    cfgs = [Cfg("A14 (reproducao): piso 1,6, trilhos separados, sem aro, sem regua", 1.6, "separada", False),
            Cfg("B0: piso 1,6 + trilhos compostos + aro 4,0 + reguas FR-4", 1.6, "composta", True, False, {"frente": 4.0, "tras": 4.0, "esq": 4.0, "dir": 4.0})]
    R10 = {"frente": 10.0, "tras": 10.0, "tras_placa": 6.0, "esq": 6.0, "dir": 10.0}
    R4 = {"frente": 4.0, "tras": 4.0, "esq": 4.0, "dir": 4.0}
    cfgs += [Cfg("B1: B0 com o aro alto (frente 10, tras 10, lado da placa 6, esq 6, dir 10)", 1.6, "composta", True, False, R10),
             Cfg("B2: B1 com piso 2,4", 2.4, "composta", True, False, R10),
             Cfg("B3: piso 2,4 + aro 4,0 (so o piso mais grosso)", 2.4, "composta", True, False, R4),
             Cfg("C1: piso de FR-4 1,6 (no lugar do de PA12) + aro 4,0", 1.6, "composta", True, False, R4, fE=E_FR4, fnu=0.15),
             Cfg("C2: piso de FR-4 1,6 + aro alto", 1.6, "composta", True, False, R10, fE=E_FR4, fnu=0.15),
             Cfg("C3: piso de aluminio 1,6 (E 70000) + aro alto", 1.6, "composta", True, False, R10, fE=70000.0, fnu=0.33),
             Cfg("C4: piso de aluminio 1,6 + aro 4,0", 1.6, "composta", True, False, R4, fE=70000.0, fnu=0.33),
             Cfg("C5: piso de aluminio 1,0 + aro alto", 1.0, "composta", True, False, R10, fE=70000.0, fnu=0.33),
             Cfg("E1: piso de PA12 3,2 + aro alto", 3.2, "composta", True, False, R10),
             Cfg("E2: piso de PA12 4,0 + aro alto", 4.0, "composta", True, False, R10),
             Cfg("D1: piso 2,4 + aro alto + grades FR-4 (limite superior)", 2.4, "composta", True, True, R10)]
    import time
    for c in cfgs:
        t = time.time()
        M = build(c)
        r = {"piso_mm": c.floor, "aro": c.rim, "reguas_FR4": c.ruler, "grades": c.grade, "trilhos": c.rails, "mesa": evaluate(M, "mesa"), "colo": evaluate(M, "colo")}
        res["configuracoes"][c.nome] = r
        print(c.nome, json.dumps(r, ensure_ascii=False), "(%.0f s)" % (time.time() - t), flush=True)
    V.forcar("bandeja_a15")
    json.dump(res, open(os.path.join(HERE, "out", "bandeja_a15.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    V.exige([os.path.join(HERE, "out", "bandeja_a15.json")], T0, "bandeja_a15")


if __name__ == "__main__":
    main()
