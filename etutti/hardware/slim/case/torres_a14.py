"""eTutti Slim (A14 stage 2): where the five T screws (towers D5 of the shell, countersunk M2 from below through the tray) can go.  Starts from the Chat's nominal spots and looks for the NEAREST
spot where (1) the column of the tower (D5 + 0.5 mm all round, from the tray's boss to the lid's underside) touches no component (rulers, grades, switches, board and its parts, battery, posts, rails,
guides, nuts), (2) the floor is a full 1.6 mm over the countersink and the boss disc is free of other tray features, (3) it keeps 0.3 mm from the shell's inner wall and clears the tray's rim,
(4) it keeps 12.5 mm from every key centre (the lid's D20 ceiling discs and D12 pockets).  Writes case/out/torres_a14.json (nominal -> chosen, displacement) and prints them.

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/rodar_verificado.py --arquivos etutti/hardware/slim/case/out/torres_a14.json -- "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/case/torres_a14.py
Then copy the printed spots into case.T_SCREWS and run case.py again.
"""
import json
import math
import os
import sys

import numpy as np
import pyvista as pv

HERE = os.path.dirname(os.path.abspath(__file__))
HW = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, HW)
import case as C  # noqa: E402
import layout_slim as L  # noqa: E402
import cena_principal as CP  # noqa: E402
import verificacao as V  # noqa: E402

OUT = os.path.join(HERE, "out")
NOMINAL = [(-62.0, -14.0), (60.0, -14.0), (145.0, -14.0), (145.0, 65.0), (60.0, 64.0)]
R_COL = C.TOWER_D / 2 + 0.5
KEYS = [(x, y) for r, k, x, y in C.key_xy()]


def inset_ok(x, y, need):
    """distance to the plan's outline >= need (the plan is a rounded rectangle)"""
    cx, cy = x, y
    dx = min(cx - C.LEFT, C.RIGHT - cx)
    dy = min(cy - C.FRONT, C.BACK - cy)
    if dx < need or dy < need:
        return False
    # corners (R6): distance to the corner circle centre
    for (qx, qy) in ((C.LEFT + C.CORNER_R, C.FRONT + C.CORNER_R), (C.RIGHT - C.CORNER_R, C.FRONT + C.CORNER_R), (C.LEFT + C.CORNER_R, C.BACK - C.CORNER_R), (C.RIGHT - C.CORNER_R, C.BACK - C.CORNER_R)):
        if (cx < C.LEFT + C.CORNER_R or cx > C.RIGHT - C.CORNER_R) and (cy < C.FRONT + C.CORNER_R or cy > C.BACK - C.CORNER_R):
            if abs(cx - qx) < C.CORNER_R and abs(cy - qy) < C.CORNER_R and math.hypot(cx - qx, cy - qy) > C.CORNER_R - need:
                return False
    return True


def main():
    T0 = V.inicio()
    wp = C.build_tray(screws=False, rim_on=False)
    f = os.path.join(OUT, "tmp", "tray_sem_parafusos.stl")
    os.makedirs(os.path.dirname(f), exist_ok=True)
    import cadquery as cq
    cq.exporters.export(wp, f, tolerance=0.05, angularTolerance=0.1)
    tray = pv.read(f)
    comps = [(m, nm) for m, col, op, nm in CP.build() if nm not in ("base", "tampo", "luz_led", "knob_registros", "knob_volume", "eixo")]
    comps.append((tray, "bandeja"))
    boxes = [m.bounds for m, nm in comps]
    print("componentes:", len(comps))

    def hits(pts):
        """indices of points that are inside (or within 0.4 mm of) a component"""
        bad = np.zeros(len(pts), bool)
        for (m, nm), b in zip(comps, boxes):
            sel = np.where((pts[:, 0] > b[0] - 0.6) & (pts[:, 0] < b[1] + 0.6) & (pts[:, 1] > b[2] - 0.6) & (pts[:, 1] < b[3] + 0.6) & (pts[:, 2] > b[4] - 0.6) & (pts[:, 2] < b[5] + 0.6))[0]
            if not len(sel):
                continue
            d = pv.PolyData(pts[sel]).compute_implicit_distance(m, inplace=False)["implicit_distance"]
            bad[sel] |= (np.abs(d) < 0.4) | ((d < 0) & m.is_manifold)
        return bad

    def column_points(x, y):
        z_top = C.S(y) - C.SKIN - 0.2
        zs = np.arange(L.FLOOR_T + C.BOSS_H + 0.1, z_top, 1.0)
        ring = [(0.0, 0.0)] + [(r * math.cos(a), r * math.sin(a)) for r in (1.5, 3.0) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)]
        return np.array([(x + dx, y + dy, z) for z in zs for dx, dy in ring])

    def floor_points(x, y):
        """the countersink disc must sit in a full 1.6 mm floor and the boss disc must be free of tray features above the floor"""
        a = np.array([(x + r * math.cos(t), y + r * math.sin(t), z) for z in (0.3, 1.0, 1.5) for r in (0.0, 1.5, 2.3) for t in np.linspace(0, 2 * math.pi, 8, endpoint=False)])
        b = np.array([(x + r * math.cos(t), y + r * math.sin(t), z) for z in (1.95, 2.3, 2.7) for r in (0.0, 1.5, 3.4) for t in np.linspace(0, 2 * math.pi, 8, endpoint=False)])
        return a, b

    res = {}
    for nx, ny in NOMINAL:
        cands = []
        for dx in np.arange(-14, 14.1, 1.0):
            for dy in np.arange(-14, 14.1, 1.0):
                x, y = nx + dx, ny + dy
                if not inset_ok(x, y, 5.4):
                    continue
                if min(math.hypot(x - kx, y - ky) for kx, ky in KEYS) < 12.5:
                    continue
                cands.append((math.hypot(dx, dy), x, y))
        cands.sort()
        chosen = None
        for dist, x, y in cands[:120]:
            hb = hits(column_points(x, y))
            if hb.any():
                if os.environ.get("TORRES_DEBUG"):
                    print("  col", round(x, 1), round(y, 1), "bate", int(hb.sum()), flush=True)
                continue
            fa, fb = floor_points(x, y)
            m_in = pv.PolyData(fa).compute_implicit_distance(tray, inplace=False)["implicit_distance"]
            if os.environ.get("TORRES_DEBUG"):
                print("  floor", round(x, 1), round(y, 1), int((m_in > -0.05).sum()), flush=True)
            if (m_in > -0.05).any():                                # a point of the floor disc is NOT inside the tray: the floor is thinner there
                continue
            m_out = pv.PolyData(fb).compute_implicit_distance(tray, inplace=False)["implicit_distance"]
            if (m_out < 0.2).any():
                continue
            chosen = (x, y, dist)
            break
        res["%.1f,%.1f" % (nx, ny)] = {"nominal": [nx, ny], "escolhido": [chosen[0], chosen[1]] if chosen else None, "deslocamento_mm": round(chosen[2], 2) if chosen else None, "candidatos_testados": len(cands)}
        print(nx, ny, "->", chosen, "(%d candidatos)" % len(cands), flush=True)
    V.forcar("torres_a14")
    json.dump(res, open(os.path.join(OUT, "torres_a14.json"), "w", encoding="utf-8"), indent=1)
    V.exige([os.path.join(OUT, "torres_a14.json")], T0, "torres_a14")
    if any(v["escolhido"] is None for v in res.values()):
        V.falha("uma torre T nao achou lugar ate 14 mm do ponto nominal")


if __name__ == "__main__":
    main()
