"""eTutti Slim (R5SL item 4, redone in C8): the free part of the 20 mm FFC between each ruler and the main board. numpy + scipy.
    python etutti/hardware/slim/case/ffc_s.py -> case/out/ffc_s.json
Per row: (a) the tightest case, a pure S of two equal tangent arcs spanning the gap (shortest free length); (b) the S shape with the cable's real free length
(20 - 2 x 3.4 = 13.2 mm, the slack bulging up), the radius of the three-arc curve that uses it; (c) the minimum radius of the curve drawn by case/montagem.py.
Cable 0.3 thick; minimum static bend radius taken as 10 x T = 3.0 mm (an ESTIMATE, no cable datasheet: 5 x T = 1.5 mm is the usual lower limit).
dz = ruler's mounting face - main board's bottom face: with the 1.6 mm board (bottom face 0.4 lower) every row's dz is 0.4 more than in C7."""
import json
import math
import os
import sys

import numpy as np
from scipy.optimize import fsolve

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import verificacao as V  # noqa: E402

T, INS, L_CABO = 0.3, 3.4, 20.0
FREE = L_CABO - 2 * INS
GAPS = (5.5, 5.8, 5.5, 5.8)
DZ = (-2.6, -0.6, 1.4, 4.4)          # C7: (-3.0, -1.0, 1.0, 4.0)


def duas(H, dz):
    th = 2 * math.atan(abs(dz) / H)
    R = H / (2 * math.sin(th))
    return R, 2 * R * th


def tres(H, dz):
    """arcs of the same radius R: up by a, down by a + c, up by c; end at (H, dz) heading +x, total length FREE."""
    def fim(v):
        R, a, c = v
        b = a + c
        x = R * (math.sin(a) + (math.sin(a) - math.sin(a - b)) + (0 - math.sin(a - b)))
        z = R * ((1 - math.cos(a)) + (math.cos(a - b) - math.cos(a)) + (math.cos(a - b) - 1))
        return [x - H, z - dz, R * (a + b + c) - FREE]
    best = None
    for R0 in (1.5, 2.0, 3.0, 4.0):
        for a0 in (0.6, 1.2, 2.0, 2.6):
            for c0 in (0.3, 0.8, 1.5, 2.2):
                v, _, ok, _ = fsolve(fim, [R0, a0, c0], full_output=True)
                R, a, c = v
                if ok == 1 and R > 0.3 and 0 <= a < math.pi and 0 <= c < math.pi and max(map(abs, fim(v))) < 1e-7 and (best is None or R > best[0]):
                    best = (R, a, c)
    return best


def montagem(H, dz):
    """the curve of case/montagem.py cable_mesh(): smoothstep plus a sine-squared bulge of the length FREE."""
    ts = np.linspace(0, 1, 2001)
    s = ts * ts * (3 - 2 * ts)

    def curve(a):
        return H * ts, dz * s + a * np.sin(np.pi * ts) ** 2
    lo, hi = 0.0, 12.0
    for _ in range(60):
        m = (lo + hi) / 2
        x, z = curve(m)
        lo, hi = (m, hi) if np.hypot(np.diff(x), np.diff(z)).sum() < FREE else (lo, m)
    x, z = curve(lo)
    dx, dzz = np.gradient(x), np.gradient(z)
    k = np.abs(dx * np.gradient(dzz) - dzz * np.gradient(dx)) / np.hypot(dx, dzz) ** 3
    return lo, 1 / k[2:-2].max()


T0 = V.inicio()
out = {"comprimento_cabo": L_CABO, "insercao_por_ponta": INS, "livre": round(FREE, 2), "raio_minimo_regra_10T": 10 * T, "fileiras": []}
for r, (H, dz) in enumerate(zip(GAPS, DZ), 1):
    R2, L2 = duas(H, dz)
    R3 = tres(H, dz)
    bulge, Rm = montagem(H, dz)
    out["fileiras"].append({"fileira": r, "vao": H, "dz": dz, "S_curto_raio": round(R2, 2), "S_curto_comprimento": round(L2, 2), "sobra": round(FREE - L2, 2),
                            "tres_arcos_raio": round(R3[0], 2) if R3 else None, "tres_arcos_a_c": [float(R3[1]), float(R3[2])] if R3 else None, "curva_do_modelo_raio_min": round(float(Rm), 2), "barriga_do_modelo": round(float(bulge), 2),
                            "S_curto_raio_vao_menos_0_2": round(duas(H - 0.2, dz)[0], 2)})
    print(out["fileiras"][-1])
p = os.path.join(HERE, "out", "ffc_s.json")
json.dump(out, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
V.exige([p], T0, "ffc_s")
