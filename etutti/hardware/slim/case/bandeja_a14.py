"""eTutti Slim (SPEC R25SL item 5, A14 stage 4): bending of the TRAY without the shell's walls.  The tray hangs from the shell only by its 5 T screws and the T+P (the 0.15 mm gap round it holds nothing), and the
keys' force reaches it through the rulers.  Model: grillage of beams on a 2 mm mesh over the tray's plan, the floor (1.6 mm PA12, E 1700 N/mm2, no torsion) PLUS the ruler rails (1.5 mm wide ribs from the floor to each ruler's bottom face, two per row, between the two M2 axes: the rib alone, floor flange ignored) -- no rim, no FR-4 boards on top (they only stiffen it), supports = the 6 screws (pinned), 3 N at every key (32 buttons pressed at once is the worst case; a chord of 8 keys is also given).

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/rodar_verificado.py --arquivos etutti/hardware/slim/case/out/bandeja_a14.json -- "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/case/bandeja_a14.py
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

H, T, E = 2.0, L.FLOOR_T, 1700.0
NU = 0.40
TORSION = os.environ.get('BANDEJA_SEM_TORCAO') is None          # the floor is a plate: twisting a 2 mm strip of it is resisted (G = E / 2(1+nu), J = H T^3 / 3)
F_KEY = 3.0


def main():
    T0 = V.inicio()
    x0, x1 = C.LEFT + C.WALL + C.GAP, C.RIGHT - C.WALL - C.GAP
    y0, y1 = C.FRONT + C.WALL + C.GAP, C.BACK - C.WALL - C.GAP
    xs, ys = np.arange(x0, x1 + 1e-6, H), np.arange(y0, y1 + 1e-6, H)
    idx = {(i, j): j * len(xs) + i for j in range(len(ys)) for i in range(len(xs))}
    N = len(idx)
    pts = np.array([(xs[i], ys[j]) for (i, j) in idx])
    rows, cols, vals = [], [], []
    EI = E * H * T ** 3 / 12.0
    Lb = H
    kb = EI / Lb ** 3 * np.array([[12, 6 * Lb, -12, 6 * Lb], [6 * Lb, 4 * Lb * Lb, -6 * Lb, 2 * Lb * Lb], [-12, -6 * Lb, 12, -6 * Lb], [6 * Lb, 2 * Lb * Lb, -6 * Lb, 4 * Lb * Lb]])
    for (i, j), n in idx.items():
        for (di, dj, rot) in ((1, 0, 1), (0, 1, 2)):
            m = idx.get((i + di, j + dj))
            if m is not None:
                d = [3 * n, 3 * n + rot, 3 * m, 3 * m + rot]
                for a in range(4):
                    for b in range(4):
                        rows.append(d[a]); cols.append(d[b]); vals.append(kb[a, b])
                if TORSION:
                    kt = (E / (2 * (1 + NU))) * (H * T ** 3 / 3.0) / Lb
                    tr = 3 - rot                                # the other slope dof: an x-beam (rot 1) twists about x = slope in y (dof 2), and vice versa
                    for (a, b, v) in ((3 * n + tr, 3 * n + tr, kt), (3 * m + tr, 3 * m + tr, kt), (3 * n + tr, 3 * m + tr, -kt), (3 * m + tr, 3 * n + tr, -kt)):
                        rows.append(a); cols.append(b); vals.append(v)
    # ruler rails: x-beams on the mesh rows nearest to ROW_Y +- (6.0 + RAIL_W / 2), between the two M2 axes of each row
    rail_nodes = {}
    for r in range(4):
        x0r = L.ROW_X0[r] - L.U_KEY1
        xa, xb = x0r + L.M2_ENDS[0], x0r + L.M2_ENDS[1]
        hr = L.RULER_BOT[r] - L.FLOOR_T
        EIr = E * L.RAIL_W * hr ** 3 / 12.0
        kr = EIr / Lb ** 3 * np.array([[12, 6 * Lb, -12, 6 * Lb], [6 * Lb, 4 * Lb * Lb, -6 * Lb, 2 * Lb * Lb], [-12, -6 * Lb, 12, -6 * Lb], [6 * Lb, 2 * Lb * Lb, -6 * Lb, 4 * Lb * Lb]])
        for sgn in (-1, 1):
            yy = L.ROW_Y[r] + sgn * (6.0 + L.RAIL_W / 2)
            j = int(np.argmin(np.abs(ys - yy)))
            rail_nodes.setdefault(r, []).append(j)
            for i in range(len(xs) - 1):
                if xa - 1e-6 <= xs[i] and xs[i + 1] <= xb + 1e-6:
                    n, m = idx[(i, j)], idx[(i + 1, j)]
                    d = [3 * n, 3 * n + 1, 3 * m, 3 * m + 1]
                    for a in range(4):
                        for b in range(4):
                            rows.append(d[a]); cols.append(d[b]); vals.append(kr[a, b])
    # optional study: cross ribs along y (BANDEJA_NERVURAS="passo_mm,altura_mm"), 1.5 mm wide, full depth of the tray
    nerv = os.environ.get("BANDEJA_NERVURAS")
    if nerv:
        step, hh = (float(v) for v in nerv.split(","))
        EIc = E * 1.5 * hh ** 3 / 12.0
        kc = EIc / Lb ** 3 * np.array([[12, 6 * Lb, -12, 6 * Lb], [6 * Lb, 4 * Lb * Lb, -6 * Lb, 2 * Lb * Lb], [-12, -6 * Lb, 12, -6 * Lb], [6 * Lb, 2 * Lb * Lb, -6 * Lb, 4 * Lb * Lb]])
        for xc in np.arange(xs[0] + step / 2, xs[-1], step):
            i = int(np.argmin(np.abs(xs - xc)))
            for j in range(len(ys) - 1):
                n, m = idx[(i, j)], idx[(i, j + 1)]
                d = [3 * n, 3 * n + 2, 3 * m, 3 * m + 2]
                for a in range(4):
                    for b in range(4):
                        rows.append(d[a]); cols.append(d[b]); vals.append(kc[a, b])
    K = sp.csr_matrix((vals, (rows, cols)), shape=(3 * N, 3 * N))
    node = lambda p: int(np.argmin((pts[:, 0] - p[0]) ** 2 + (pts[:, 1] - p[1]) ** 2))
    sup = sorted({3 * node(p) for p in list(C.T_SCREWS) + [C.TP]})
    free = np.setdiff1d(np.arange(3 * N), sup)
    lu = spl.splu(sp.csc_matrix(K[free][:, free]))
    keys = [(x, y, r) for r, k, x, y in C.key_xy()]

    def run(lst):
        f = np.zeros(3 * N)
        for (kx, ky, r) in lst:
            i = int(np.argmin(np.abs(xs - kx)))
            for j in rail_nodes[r]:
                f[3 * idx[(i, j)]] -= F_KEY / 2            # the ruler hands the key's force to its two rails
        u = np.zeros(3 * N)
        u[free] = lu.solve(f[free])
        w = u[0::3]
        k = int(np.argmin(w))
        return float(-w.min()), [round(float(pts[k][0]), 1), round(float(pts[k][1]), 1)], float(np.mean([-w[node((p[0], p[1]))] for p in lst]))

    res = {"torcao_incluida": TORSION, "nervuras_transversais": nerv, "modelo": "piso 1,6 mm PA12 E 1700 + trilhos (nervuras 1,5 mm do piso a face da regua, entre os dois M2), sem aro, sem as placas FR-4 por cima: limite superior", "n_nos": N, "parafusos": [list(p) for p in list(C.T_SCREWS) + [C.TP]]}
    wmax, at, wmean = run(keys)
    res["32_botoes_3N"] = {"flecha_max_mm": round(wmax, 2), "onde_xy": at, "flecha_media_sob_os_botoes_mm": round(wmean, 2)}
    rng = np.random.default_rng(14)
    worst = 0.0
    wat = None
    for _ in range(200):
        sel = [keys[i] for i in rng.choice(len(keys), 8, replace=False)]
        w, a, _m = run(sel)
        if w > worst:
            worst, wat = w, a
    res["acorde_de_8_botoes_3N_pior_de_200"] = {"flecha_max_mm": round(worst, 2), "onde_xy": wat}
    # one single key 3 N at the worst spot
    one = max(run([k])[0] for k in keys[::3])
    res["uma_tecla_3N_pior_ponto_mm"] = round(one, 3)
    for k, v in res.items():
        print(k, v, flush=True)
    V.forcar("bandeja_a14")
    json.dump(res, open(os.path.join(HERE, "out", "bandeja_a14.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    V.exige([os.path.join(HERE, "out", "bandeja_a14.json")], T0, "bandeja_a14")


if __name__ == "__main__":
    main()
