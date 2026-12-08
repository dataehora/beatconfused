"""eTutti Slim (R12SL): interference check of the whole assembly (the 7-step model of montagem.py + the lid). CadQuery + PyVista.

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/case/fit_check.py   -> case/out/fit_check.json (+ prints the pairs)

Method: the vertices of every moving or fixed component (densified) are tested against the CLOSED solids of the base, the lid, the four ruler boards, the four grades and
the main board with `compute_implicit_distance`; a vertex deeper than 0.08 mm inside a solid it does not belong to is an interference.  Contacts (a nut in its pocket,
a ruler on its guide, a peg in its hole) sit at distance ~0 and do not count.  Pairs that are SUPPOSED to overlap (a screw through its own grade/ruler holes: 0.1 mm
clearance) are tested too: they pass because the holes are cut in the models.
"""
import json
import os
import sys

import numpy as np
import pyvista as pv

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import montagem as M  # noqa: E402
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..")))
import verificacao as V  # noqa: E402

DEPTH = 0.08
PT = os.environ.get("SLIM_PARAFUSO") == "pt"          # C6: thread-forming 2.2 screws in the same D1.75 pilot (0.22 mm of thread)


def dens(m, n=40000):
    """vertices of the mesh, plus the midpoints of its edges when the mesh is coarse"""
    pts = np.array(m.points)
    if len(pts) < n // 4:
        try:
            e = m.extract_all_edges()
            pairs = e.lines.reshape(-1, 3)[:, 1:]
            mid = (np.array(e.points)[pairs[:, 0]] + np.array(e.points)[pairs[:, 1]]) / 2
            pts = np.vstack([pts, mid])
        except Exception:  # noqa: BLE001
            pass
    return pts


def inside_count(points, solid):
    cloud = pv.PolyData(points)
    d = cloud.compute_implicit_distance(solid, inplace=False)["implicit_distance"]
    return int(np.sum(d < -DEPTH)), float(d.min())


def desloca(G):
    """test hook: SLIM_FIT_DESLOCA="regua0:0,0,8" moves the mesh named so, to prove that the check FAILS on an interference"""
    s = os.environ.get("SLIM_FIT_DESLOCA", "")
    if not s:
        return
    nome, v = s.split(":")
    dx, dy, dz = [float(a) for a in v.split(",")]
    for g in G.values():
        for m, col, op, nm in g:
            if nm == nome:
                m.translate((dx, dy, dz), inplace=True)


def main():
    T0 = V.inicio()
    G, cables = M.build_groups()
    desloca(G)
    VAR = os.environ.get("SLIM_TAMPO", "")                       # "" = official lid (exterior unchanged); "_A6" = the A6 proposal (raised registers platform)
    lid = pv.read(os.path.join(M.OUT, "tampo%s.stl" % VAR))
    solids = {"base": [m for m in G[1] if m[3] == "base"][0][0], "tampo": lid}
    for r in range(4):
        grp = G[3 + r]
        solids["regua%d" % r] = [m for m in grp if m[3] == "regua%d" % r][0][0]
        solids["grade%d" % r] = [m for m in grp if m[3] == "grade%d" % r][0][0]
    solids["placa"] = [m for m in G[2] if m[3] == "placa"][0][0]
    for m, col, op, nm in M.CP.knobs():            # A8: the two knobs are solids too (the cut shafts and the bushings must not touch them)
        if col == "#1a1a1a":
            solids[nm] = m
    comps = []                                    # (name, mesh, own solids that do not count)
    for m, col, op, nm in G[2]:
        if nm not in ("placa",):
            comps.append((nm, m, {"placa"}))
    for r in range(4):
        for m, col, op, nm in G[3 + r]:
            own = {"regua%d" % r, "grade%d" % r}
            if nm in ("regua%d" % r, "grade%d" % r):
                comps.append((nm, m, own))
            elif nm == "ferragem":
                comps.append(("ferragem%d" % r, m, own))      # holes are cut in the models: kept in the test
            else:
                comps.append((nm, m, own))
    for m, col, op, nm in G[7]:
        r = int(nm.rsplit("_", 1)[-1])
        comps.append((nm, m, {"regua%d" % r, "grade%d" % r}))
    for m, col, op, nm in G[1]:
        if nm.startswith("porca"):
            comps.append((nm, m, {"base"}))
    for m, col, op, nm in M.CP.knobs():                    # A8: each knob (body and white inlay) must not touch the lid, the bushings, the shafts
        comps.append((nm + ("_linha" if col != "#1a1a1a" else ""), m, set()))
    for m, col, op, nm in M.CP.led_ring():                 # A8: the LED ring + light pipe sit in the lid's slot (contact, not interference)
        comps.append((nm, m, set()))
    pes = [m for m in G[8] if m[3] == "pes"][0][0]          # R46SL: the feet are solids too (the case screw heads must stay under them)
    solids["pes"] = pes
    for m, col, op, nm in G[8]:
        if nm == "parafuso_T":
            comps.append((nm, m, set()))
    comps.append(("pes", pes, set()))
    bad = []
    n_tests = 0
    for nm, m, own in comps:
        pts = dens(m) if nm != "luz_led" else np.array(m.points)       # A8: a long triangle diagonal across the C-shaped ring's opening has its midpoint in the lid's bridge (not on the part)
        bb = np.array(m.bounds)
        for sn, sol in solids.items():
            if sn in own or sn == nm:
                continue
            sb = np.array(sol.bounds)
            if np.any(bb[0::2] > sb[1::2]) or np.any(bb[1::2] < sb[0::2]):
                continue
            n_tests += 1
            c, dmin = inside_count(pts, sol)
            if c and ((nm == "parafuso_placa" and sn == "base") or (nm == "parafuso_T" and sn == "tampo")) and -dmin <= (0.25 if PT and nm == "parafuso_T" else 0.15):      # C3/C4: M2 thread (D2) in the D1.75 pilot, by design
                continue
            if c:
                bad.append({"peca": nm, "dentro_de": sn, "pontos": c, "penetracao_max_mm": round(-dmin, 3)})
    V.forcar("fit_check")
    json.dump({"revisao": "R49SL/C7", "rosca_no_piloto_aceita": "parafuso_placa na base e parafuso_T no tampo ate 0,15 mm (M2 em piloto 1,75)", "tampo": "tampo%s" % VAR, "pares_testados": n_tests, "profundidade_limite_mm": DEPTH, "interferencias": bad}, open(os.path.join(M.OUT, "fit_check%s.json" % (VAR + ("_pt" if PT else ""))), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    V.exige([os.path.join(M.OUT, "fit_check%s.json" % (VAR + ("_pt" if PT else "")))], T0, "fit_check")
    print("pares testados:", n_tests, "interferencias:", len(bad))
    for b in bad[:40]:
        print(b)
    if bad:
        V.falha("%d interferencias (ver acima)" % len(bad))


if __name__ == "__main__":
    main()
