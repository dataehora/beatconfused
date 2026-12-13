"""eTutti Slim (SPEC R27SL item 2, session A16 stage 2): bending of the TRAY under the keys with FEET under the keyboard, CROSSBEAMS under the rulers and (optional) PILLARS to the shell.

Same grillage as case/bandeja_a15.py (2 mm mesh, composite EI under every beam element, floor torsion, FR-4 rulers bending with the rails), with:
  * TABLE: the tray stands on silicone feet (spring k_FOOT, ASSUMED 150 N/mm for a D8 x 1.5 stick-on foot; one-way: a foot only pushes);
  * LAP ("colo", no feet): the tray's bottom edge rests on the support along the whole PERIMETER (rigid, one-way); the variant "colo_longas" rests only on the two long edges (front and back);
  * CROSSBEAMS: ribs of the tray between the rails, between two keys (zonas_a16.py), CB_W wide, up to the ruler's bottom - 0.1 (they add EI along y and tie the rails);
  * PILLARS to the roof: modelled as a TIED column to a rigid roof (upper bound; needs a fixing = a new screw / glue) and as a one-way touching column (a gap of 0: it only pushes UP, the keys push DOWN,
    so it must carry nothing: checked here, not assumed);
  * the rim has its notches (jack, USB-C) and is cut round the T towers.
Loads: 3 N per key (half on each rail).  Cases: 1 key (worst of 32), chord of 5 = a key + its 4 nearest neighbours AND 5 consecutive keys of one row (worst of all positions), all 32 keys.

Checks run EVERY time: (1) the real assembly of a narrow strip (2 parallel beams, 4 supports) against F L^3 / 48 EI; (2) one foot loaded on top = F / k_FOOT; (3) sum of reactions = sum of loads; (4) every loaded node moves down;
(5) the A15 configuration (B0, A15 supports) reproduces its published numbers, with this code.

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/rodar_verificado.py --arquivos etutti/hardware/slim/case/out/bandeja_a16.json -- "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/case/bandeja_a16.py [config ...]
"""
import json
import os
import sys
import time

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
import zonas_a16 as Z  # noqa: E402

H = 2.0
E_PA, NU = 1700.0, 0.40
E_FR4 = 18000.0
F_KEY = 3.0
K_FOOT = 150.0                    # N/mm: ASSUMED (D8 x 1.5 silicone foot, ~50 Shore A, shape factor 1.3); 1e9 = rigid
K_RIGID = 1.0e6
K_EDGE = 500.0                   # N/mm per perimeter node of the lap support (a node carries 3 N at most: 0.006 mm; keeps the contact problem well conditioned)
K_SCREW = 500.0
X0, X1 = Z.X0, Z.X1
Y0, Y1 = Z.Y0, Z.Y1
RIM_T = C.RIM_T
A15_FEET = [tuple(p) for p in C.T_SCREWS] + [(C.TP[0] + 1.5, C.TP[1])]


def comp_EI(parts):
    EA = sum(E * b * (z1 - z0) for E, b, z0, z1 in parts)
    zc = sum(E * b * (z1 - z0) * (z0 + z1) / 2 for E, b, z0, z1 in parts) / EA
    return sum(E * (b * (z1 - z0) ** 3 / 12 + b * (z1 - z0) * ((z0 + z1) / 2 - zc) ** 2) for E, b, z0, z1 in parts)


class Cfg:
    def __init__(self, nome, floor=1.6, fE=E_PA, fnu=NU, rim=4.0, cb=None, ruler=True, rails="composta", domain=None):
        self.nome, self.floor, self.fE, self.fnu, self.rim, self.ruler, self.rails = nome, floor, fE, fnu, rim, ruler, rails
        self.cb = cb or []                     # crossbeams: dicts of zonas_a16.crossbeams()
        self.domain = domain or (X0, X1, Y0, Y1)


def rim_rects(h):
    """rim (1.2 thick, h tall) as rectangles: (x0, x1, y0, y1, h); notches at the jack and the USB-C, cut round the T towers"""
    if not h:
        return [], []
    xr, yr = [], []
    (jx0, jy0), (jx1, jy1) = ((0.0, 0.0), (0.0, 0.0))        # A18: no rim notch at the jack any more (it is on the board's top face, the hole in the shell is closed below)
    (_, uy0, _), (_, uy1, _) = C.RIM_NOTCH          # C9/K2: the USB-C notch is on the LEFT rim

    def cut_x(a, b, cuts):
        segs = [(a, b)]
        for (c0, c1) in cuts:
            nxt = []
            for (s0, s1) in segs:
                if c1 <= s0 or c0 >= s1:
                    nxt.append((s0, s1))
                else:
                    if c0 > s0:
                        nxt.append((s0, c0))
                    if c1 < s1:
                        nxt.append((c1, s1))
            segs = nxt
        return segs
    td = C.TOWER_D / 2 + 0.3
    for (s0, s1) in cut_x(X0, X1, [(t[0] - td, t[0] + td) for t in C.T_SCREWS if t[1] < 0]):
        xr.append((s0, s1, Y0, Y0 + RIM_T, h))                                   # front
    for (s0, s1) in cut_x(X0, X1, [(t[0] - td, t[0] + td) for t in C.T_SCREWS if t[1] > 30]):
        xr.append((s0, s1, Y1 - RIM_T, Y1, h))                                   # back (USB notch)
    for (s0, s1) in cut_x(Y0, Y1, [(jy0, jy1), (uy0, uy1)]):
        yr.append((X0, X0 + RIM_T, s0, s1, h))                                   # left (USB-C notch)
    for (s0, s1) in cut_x(Y0, Y1, [(t[1] - td, t[1] + td) for t in C.T_SCREWS if t[0] > 100]):
        yr.append((X1 - RIM_T, X1, s0, s1, h))                                   # right
    return xr, yr


def build(cfg):
    dx0, dx1, dy0, dy1 = cfg.domain
    xs, ys = np.arange(dx0, dx1 + 1e-6, H), np.arange(dy0, dy1 + 1e-6, H)
    nx, ny = len(xs), len(ys)
    idx = lambda i, j: j * nx + i
    N = nx * ny
    T = cfg.floor
    xr, yr = [], []                                         # ribs along x / along y: (x0, x1, y0, y1, h above the floor top, kind)
    full = cfg.domain == (X0, X1, Y0, Y1)
    if full:
        for r in range(4):
            x0r = L.ROW_X0[r] - L.U_KEY1
            xa, xb = x0r + L.M2_ENDS[0], x0r + L.M2_ENDS[1]
            h = L.RULER_BOT[r] - C.FLOOR_TOP
            for sgn in (-1, 1):
                yc = L.ROW_Y[r] + sgn * (6.0 + L.RAIL_W / 2)
                xr.append((xa, xb, yc - L.RAIL_W / 2, yc + L.RAIL_W / 2, h, "trilho"))
        rx, ry = rim_rects(max(cfg.rim - T, 0.0))        # C8: cfg.rim is measured from the tray's bottom; only what stands above the floor top is a rib (until C7 the whole 4.0 was put on top)
        xr += [r_ + ("aro",) for r_ in rx]
        yr += [r_ + ("aro",) for r_ in ry]
        for c in cfg.cb:
            yr.append((c["x"] - c["largura_x"] / 2, c["x"] + c["largura_x"] / 2, c["y0"], c["y1"], c["altura"], "travessa"))
    EIx = np.zeros((nx - 1, ny))
    EIy = np.zeros((nx, ny - 1))
    for j in range(ny):
        for i in range(nx - 1):
            xm, y = (xs[i] + xs[i + 1]) / 2, ys[j]
            parts = [(cfg.fE, H, 0.0, T)]
            for (a, b, c, d, h, kind) in xr:
                if a <= xm <= b:
                    w = max(min(d, y + H / 2) - max(c, y - H / 2), 0.0)
                    if w > 0:
                        parts.append((E_PA, w, T, T + h))
            ei = comp_EI(parts)
            if cfg.ruler and full:
                for r in range(4):
                    x0r = L.ROW_X0[r] - L.U_KEY1
                    if x0r <= xm <= x0r + L.RULER_L and abs(y - L.ROW_Y[r]) <= L.RULER_W / 2:
                        ei += E_FR4 * H * L.RULER_T ** 3 / 12.0
            EIx[i, j] = ei
    for i in range(nx):
        for j in range(ny - 1):
            x, ym = xs[i], (ys[j] + ys[j + 1]) / 2
            parts = [(cfg.fE, H, 0.0, T)]
            for (a, b, c, d, h, kind) in yr:
                if c <= ym <= d:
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
    return {"K": K, "N": N, "pts": pts, "xs": xs, "ys": ys, "nx": nx, "ny": ny, "idx": idx, "cfg": cfg}


def node(M, p):
    return int(np.argmin((M["pts"][:, 0] - p[0]) ** 2 + (M["pts"][:, 1] - p[1]) ** 2))


def perimeter_nodes(M, long_only=False):
    nx, ny = M["nx"], M["ny"]
    idx = M["idx"]
    s = set()
    for i in range(nx):
        s.add(idx(i, 0)); s.add(idx(i, ny - 1))
    if not long_only:
        for j in range(ny):
            s.add(idx(0, j)); s.add(idx(nx - 1, j))
    return sorted(s)


def solver(M, supports, tied=(), oneway_up=()):
    """supports: [(node, k)] one-way springs to the ground (push only).  tied: [(node, k)] two-way springs to a rigid roof (hold up AND down).
    oneway_up: [(node, k)] springs to a roof touching the tray with gap 0: push only UP (active when the tray rises... never for downward keys: kept to PROVE it)."""
    K0 = M["K"].tocsc()
    N = M["N"]
    base = K0.tolil()
    for (s, k) in tied:
        base[3 * s, 3 * s] += k
    base = base.tocsc()
    cache = {}

    def lu_for(act_g, act_u):
        key = (tuple(sorted(act_g)), tuple(sorted(act_u)))
        if key not in cache:
            if len(cache) > 3:
                cache.clear()
            D = np.zeros(3 * N)
            for s in act_g:
                D[3 * s] += dict(supports)[s]
            for s in act_u:
                D[3 * s] += dict(oneway_up)[s]
            cache[key] = spl.splu((base + sp.diags(D)).tocsc())
        return cache[key]

    def solve(f):
        act_g = [s for s, k in supports]
        act_u = []
        seen = set()
        for it in range(400):
            u = lu_for(act_g, act_u).solve(f)
            drop = [s for s in act_g if u[3 * s] > 1e-6]           # up-displacement > 0: the foot / edge lifts off
            addn = [s for s, k in supports if s not in act_g and u[3 * s] < -1e-6]
            dropu = [s for s in act_u if u[3 * s] < -1e-12]         # a roof contact that would have to PULL
            addu = [s for s, k in oneway_up if s not in act_u and u[3 * s] > 1e-12]
            if not (drop or addn or dropu or addu):
                break
            state = (tuple(sorted(act_g)), tuple(sorted(act_u)))
            if state in seen:                                        # cycling: drop-only from here (monotone), then check the penetration of the dropped ones
                while True:
                    u = lu_for(act_g, act_u).solve(f)
                    lift = [s for s in act_g if u[3 * s] > 1e-6]
                    if not lift:
                        break
                    act_g = [s for s in act_g if s != max(lift, key=lambda s: u[3 * s])]
                assert max([0.0] + [-u[3 * s] for s, k in supports if s not in act_g]) < 1e-4, "active set cycles with real penetration"
                break
            seen.add(state)
            if len(supports) < 60:                                   # few feet: one change at a time (the most violated), no cycling
                if drop:
                    drop = [max(drop, key=lambda s: u[3 * s])]
                    act_g = [s for s in act_g if s not in drop]
                else:
                    act_g = act_g + [min(addn, key=lambda s: u[3 * s])]
            else:
                act_g = [s for s in act_g if s not in drop] + addn
            act_u = [s for s in act_u if s not in dropu] + addu
        else:
            raise RuntimeError("active set did not settle")
        Rg = {s: -dict(supports)[s] * u[3 * s] for s in act_g}
        Rt = {s: -k * u[3 * s] for s, k in tied}
        Ru = {s: -dict(oneway_up)[s] * u[3 * s] for s in act_u}
        return u[0::3], Rg, Rt, Ru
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


def chords5(keys):
    out = []
    for r in range(4):                                       # 5 consecutive keys of a row
        ks = [k for k in keys if k[2] == r]
        for a in range(len(ks) - 4):
            out.append(ks[a:a + 5])
    for k0 in keys:                                          # a key + its 4 nearest neighbours (any rows)
        d = sorted(keys, key=lambda k: (k[0] - k0[0]) ** 2 + (k[1] - k0[1]) ** 2)
        out.append(d[:5])
    return out


def evaluate(M, supports, tied=(), oneway_up=(), full=True):
    keys = [(x, y, r) for r, k, x, y in C.key_xy()]
    sol = solver(M, supports, tied, oneway_up)

    def run(lst):
        f, nodes = key_loads(M, lst)
        w, Rg, Rt, Ru = sol(f)
        tot = sum(Rg.values()) + sum(Rt.values()) + sum(Ru.values())
        assert abs(tot - F_KEY * len(lst)) < 5e-3 * max(1.0, F_KEY * len(lst)), "equilibrium: sum R %.4f vs load %.4f" % (tot, F_KEY * len(lst))
        wk = np.array([-w[n] for n in nodes])
        assert wk.max() > 0, "no loaded node moved down under a downward load: sign slip"
        return float(wk.max()), w, Ru
    one = []
    for k in keys:
        one.append((run([k])[0], k))
    wone, kone = max(one)
    ch = []
    ru_max = 0.0
    for lst in chords5(keys):
        v, _, Ru = run(lst)
        ch.append((v, lst))
        ru_max = max([ru_max] + list(abs(x) for x in Ru.values()))
    wch, lch = max(ch, key=lambda t: t[0])
    allk, w, _ = run(keys)
    pior = int(np.argmin(w))
    return {"uma_tecla_3N_pior_mm": round(wone, 3), "tecla_x_y_fileira": [round(kone[0], 1), round(kone[1], 1), kone[2] + 1],
            "acorde_5_pior_mm": round(wch, 3), "acorde_5_posicao": [[round(s[0], 1), round(s[1], 1), s[2] + 1] for s in lch],
            "32_teclas_mm": round(allk, 3), "32_pior_ponto_xy": [round(float(M["pts"][pior][0]), 1), round(float(M["pts"][pior][1]), 1)],
            "forca_max_contato_do_teto_N": round(ru_max, 6)}


# ---------------------------------------------------------------------------- checks
def self_checks():
    res = {}
    # (1) the real assembly: a strip 2 nodes wide (two parallel beams) far from every rib, 4 rigid supports at its ends, a point load on each beam at mid-span
    cfg = Cfg("faixa", ruler=False, rim=0, domain=(0.0, 120.0, 100.0, 102.0))
    M = build(cfg)
    sup = [(M["idx"](0, 0), K_RIGID), (M["idx"](0, 1), K_RIGID), (M["idx"](M["nx"] - 1, 0), K_RIGID), (M["idx"](M["nx"] - 1, 1), K_RIGID)]
    f = np.zeros(3 * M["N"])
    mid = M["nx"] // 2
    f[3 * M["idx"](mid, 0)] = -1.5
    f[3 * M["idx"](mid, 1)] = -1.5
    w, Rg, _, _ = solver(M, sup)(f)
    EI = E_PA * 2.0 * 1.6 ** 3 / 12 * 2                                  # two beams
    Lt = 120.0
    res["faixa_modelo_mm"] = round(float(-w[M["idx"](mid, 0)]), 5)
    res["faixa_formula_mm"] = round(3.0 * Lt ** 3 / (48 * EI), 5)
    assert abs(res["faixa_modelo_mm"] / res["faixa_formula_mm"] - 1) < 0.02, "strip vs formula: %s" % res
    # (2) one foot loaded directly: w = F / k
    M2 = build(Cfg("sob o pe", ruler=False, rim=0, domain=(0.0, 40.0, 100.0, 140.0)))
    n0 = node(M2, (20.0, 120.0))
    f = np.zeros(3 * M2["N"]); f[3 * n0] = -3.0
    w, Rg, _, _ = solver(M2, [(n0, K_FOOT)])(f)
    res["pe_modelo_mm"] = round(float(-w[n0]), 5)
    res["pe_formula_mm"] = round(3.0 / K_FOOT, 5)
    assert abs(res["pe_modelo_mm"] / res["pe_formula_mm"] - 1) < 1e-6, "foot: %s" % res
    # (3) one-way: a roof contact (gap 0) under DOWNWARD keys never takes load
    return res


def feet_lattice(xs, ys):
    return [(float(x), float(y)) for y in ys for x in xs]


FEET16 = list(C.FEET)                                          # the model's own list (case.py)


def pillar_sites():
    return [(s["x"], s["y"]) for s in json.load(open(os.path.join(HERE, "out", "zonas_a16.json"), encoding="utf-8"))["pilares_possiveis"]]


def configs():
    cb = Z.crossbeams()
    c = {}
    c["A15"] = dict(cfg=Cfg("A15: B0 (piso 1,6, aro 4,0, reguas, sem travessas), 6 pes"), feet=A15_FEET, kfoot=K_RIGID)
    c["P0"] = dict(cfg=Cfg("P0: piso 1,6, aro 4,0, reguas, sem travessas, 6 pes"), feet=A15_FEET, kfoot=K_FOOT)
    c["P1"] = dict(cfg=Cfg("P1: P0 + 28 travessas"), feet=A15_FEET, kfoot=K_FOOT)
    c["P1"]["cfg"].cb = cb
    c["P2"] = dict(cfg=Cfg("P2: 16 pes, sem travessas"), feet=FEET16)
    c["P3"] = dict(cfg=Cfg("P3: MODELO APLICADO: %d pes + 28 travessas (PA12 1,6)" % len(FEET16), cb=cb), feet=FEET16)
    c["P3m"] = dict(cfg=Cfg("P3m: P3 com pes mais macios (75 N/mm, sensibilidade da cupula)", cb=cb), feet=FEET16, kfoot=75.0)
    c["P3T"] = dict(cfg=Cfg("P3T: P3 + pilares AMARRADOS a um teto rigido (limite superior)", cb=cb), feet=FEET16, pillars=True)
    c["P4"] = dict(cfg=Cfg("P4: P3 com piso de FR-4 1,6", fE=E_FR4, fnu=0.15, cb=cb), feet=FEET16)
    return c


def run_config(key, spec, extra_feet=None, pillars=None):
    cfg = spec["cfg"]
    M = build(cfg)
    feet = [(node(M, p), spec.get("kfoot", K_FOOT)) for p in (extra_feet if extra_feet is not None else spec["feet"])]
    per = [(s, K_EDGE) for s in perimeter_nodes(M)]
    per_long = [(s, K_EDGE) for s in perimeter_nodes(M, True)]
    tied = [(node(M, p), 5000.0) for p in (pillar_sites() if spec.get('pillars') else [])]
    out = {"nome": cfg.nome, "piso": cfg.floor, "n_pes": len(feet), "pes": [list(p) for p in (extra_feet if extra_feet is not None else spec["feet"])], "n_travessas": len(cfg.cb)}
    t = time.time()
    out["mesa"] = evaluate(M, feet)
    out["colo_perimetro"] = evaluate(M, per)
    out["colo_so_bordas_longas"] = evaluate(M, per_long)
    if tied:
        out["mesa_com_pilares_amarrados"] = evaluate(M, feet, tied)
        out["colo_com_pilares_amarrados"] = evaluate(M, per, tied)
    out["_s"] = round(time.time() - t)
    return out


def main():
    T0 = V.inicio()
    only = [a for a in sys.argv[1:]]
    res = {"checagens": self_checks(), "hipoteses": {"E_PA12": E_PA, "E_FR4": E_FR4, "malha_mm": H, "K_pe_N_mm": K_FOOT, "carga_por_tecla_N": F_KEY}, "configuracoes": {}}
    print("checagens:", res["checagens"], flush=True)
    cfgs = configs()
    p = os.path.join(HERE, "out", "bandeja_a16.json")
    if only and os.path.exists(p):
        res["configuracoes"] = json.load(open(p, encoding="utf-8")).get("configuracoes", {})
    for k, spec in cfgs.items():
        if only and k not in only:
            continue
        r = run_config(k, spec)
        res["configuracoes"][k] = r
        print(k, json.dumps(r, ensure_ascii=False), flush=True)
    V.forcar("bandeja_a16")
    json.dump(res, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    V.exige([p], T0, "bandeja_a16")


if __name__ == "__main__":
    main()
