"""eTutti Slim (B4, step 2): local bending of the tray floor under the module (option a2). Kirchhoff plate by finite differences (numpy), PA12.

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/case/rigidez_rebaixo_b4.py   -> case/out/rigidez_rebaixo_b4.json

The recess rectangle is taken ALONE, with its edges simply supported (softer than reality) or clamped (stiffer); the floor around is 1.6 mm with walls and pillars.
Load: F spread on the D8 foot at (-60; 24) (the foot's reaction pushes the floor UP, towards the module). The solver is checked against the textbook square plate
(simply supported, central point load: w = 0.01160 F a^2 / D) on every run.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import case as C  # noqa: E402
import verificacao as V  # noqa: E402

E, NU = 1700.0, 0.4          # MPa, PA12 (MJF)


def solve(a, b, t, px, py, r, F, clamped, h=0.5):
    nx, ny = int(round(a / h)), int(round(b / h))
    hx, hy = a / nx, b / ny
    mx, my = nx - 1, ny - 1

    def d2(m, hh):
        return (np.eye(m, k=1) + np.eye(m, k=-1) - 2 * np.eye(m)) / hh ** 2

    def d4(m, hh):
        M = d2(m, hh) @ d2(m, hh)            # simply supported (w = 0, w'' = 0)
        if clamped:                          # w' = 0: the ghost node mirrors the first one
            M[0, 0] += 2 / hh ** 4
            M[-1, -1] += 2 / hh ** 4
        return M

    Ix, Iy = np.eye(mx), np.eye(my)
    L = np.kron(Iy, d4(mx, hx)) + np.kron(d4(my, hy), Ix) + 2 * np.kron(d2(my, hy), d2(mx, hx))
    D = E * t ** 3 / (12 * (1 - NU ** 2))
    X, Y = np.meshgrid(np.arange(1, nx) * hx, np.arange(1, ny) * hy)
    sel = np.hypot(X - px, Y - py) <= max(r, 0.6 * hx)
    q = np.where(sel, F / (sel.sum() * hx * hy), 0.0)
    w = np.linalg.solve(L, q.ravel() / D).reshape(my, mx)
    wxx = (d2(mx, hx) @ w.T).T
    wyy = d2(my, hy) @ w
    sig = 6 * D * np.maximum(np.abs(wxx + NU * wyy), np.abs(wyy + NU * wxx)) / t ** 2
    return float(w.max()), float(sig.max()), D


def main():
    T0 = V.inicio()
    w, _, D = solve(20.0, 20.0, 1.1, 10.0, 10.0, 0.0, 5.0, False)
    teo = 0.01160 * 5.0 * 400 / D
    if abs(w - teo) / teo > 0.04:
        V.falha("plate solver check: %.4f vs %.4f" % (w, teo))
    print("check: square plate %.4f mm, textbook %.4f mm" % (w, teo))
    x0, y0, x1, y1 = C.MOD_RECESS[:4]
    fx, fy = (-60.0, 24.0)          # historical (B4): this foot was removed in C4 (R46SL)
    out = {"recesso": list(C.MOD_RECESS), "E_MPa": E, "verificacao_solver": [w, teo], "casos": []}
    for t, nome in ((1.1, "aplicado (piso 1,1)"), (1.6, "sem rebaixo (piso 1,6)"), (0.6, "recusado: os dois rebaixos somados (piso 0,6)")):
        for cl in (False, True):
            ww, s, _ = solve(x1 - x0, y1 - y0, t, fx - x0, fy - y0, C.TUNE_FOOT_D / 2, 5.0, cl)
            out["casos"].append({"nome": nome, "t": t, "borda": "engastada" if cl else "apoiada", "flecha_mm_5N": round(ww, 4), "tensao_MPa": round(s, 2)})
            print("%-48s %-9s w %.4f mm  sigma %.2f MPa" % (nome, "engastada" if cl else "apoiada", ww, s))
    p = os.path.join(HERE, "out", "rigidez_rebaixo_b4.json")
    json.dump(out, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    V.exige([p], T0, "rigidez_rebaixo_b4")


if __name__ == "__main__":
    main()
