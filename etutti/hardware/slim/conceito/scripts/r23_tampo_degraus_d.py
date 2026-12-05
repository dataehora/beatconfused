"""eTutti Slim — R23SL concept, round 4 (Chat), J's decisions of 5 Dec 2026 (12:58):
  * neck option (c) with a D6 neck: the switch stem top stays UNDER the lid; lid hole D7 (0.5 radial, as today);
  * the floors rise so that the lid's underside is 0.2 above the stem top at rest: floors 16.05 / 18.05 / 20.05 / 23.05 (+2.04);
  * buttons lowered to exactly 2.0 mm above the floor at the end of the stroke: head base = floor + 5.5 (21.55 ... 28.55),
    top 25.35 ... 32.35; one button for the four rows (neck D6 x 7.2 from the stem top, pin D5.4 x 3.0);
  * under each key the lid keeps a D12 pocket over the stem (9.4 x 6.5, diagonal 11.4) up to 0.2 above it;
  * walls as round 3 (rule: floors to the end of the keyboard area, vertical wall up to the upper plane), R0.5 edges noted only.
Knobs: as passed in KNOBS (default = round 3), lifted to clear the plane.

    python etutti/hardware/slim/conceito/scripts/r23_tampo_degraus_d.py [vol_x reg_x led_x [tag [led_y]]]

Writes conceito/img/r23d[_tag]_{iso,iso_sem,perto,corte}.png and r23d[_tag].json.  Concept only.
"""
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import r23_tampo_degraus as D  # noqa: E402
import r23_tampo_degraus_b as B  # noqa: E402
import r23_tampo_degraus_c as RC  # noqa: E402
import r23_pescoco as PZ  # noqa: E402

C, L, MB, cq = D.C, D.L, D.MB, D.cq
OUT = D.OUT
RAISE = round(PZ.STEM_REST + 0.2 + D.SKIN - D.TREAD[0], 2)       # 2.04
for i in range(4):
    D.TREAD[i] = round(D.TREAD[i] + RAISE, 2)                    # shared list: B.P, RC and D follow
TREAD = D.TREAD
NECK, HOLE, POCKET = 6.0, 7.0, 12.0
GAP, TRAVEL = 2.0, 3.5
HEAD_BASE = [t + GAP + TRAVEL for t in TREAD]
SHANK = round(HEAD_BASE[0] - PZ.STEM_REST, 2)                     # 7.2
P = B.P


def knobs_from_argv():
    if len(sys.argv) >= 4:
        vx, rx, lx = (float(a) for a in sys.argv[1:4])
        ly = float(sys.argv[5]) if len(sys.argv) > 5 else L.ROW_Y[3]
        return (vx, L.ROW_Y[3]), (rx, L.ROW_Y[3]), (lx, ly), (sys.argv[4] if len(sys.argv) > 4 else "")
    return B.VOL, B.REG, B.LED, ""


def build_lid(vol, reg, led):
    D.R = P
    C.VOL, C.REG, C.LED_RING = vol, reg, led
    C.S = P
    sk = D.SKIN
    lid = C.profile_solid(P, C.SPLIT).cut(C.profile_solid(lambda y: P(y) - sk, C.SPLIT, inset=C.WALL))
    lid = lid.cut(C.plan(0, -1, C.SPLIT + 1))
    under = C.profile_solid(P, 0.0)
    bands = D.bands()
    for r, (ya, yb) in enumerate(bands):
        lid = lid.cut(D.well_rect(0, TREAD[r], 60).intersect(C.box(-200, ya, 0, 300, yb, 80)))
    for r, (ya, yb) in enumerate(bands):
        band = C.box(-200, ya, 0, 300, yb, 80)
        lid = lid.union(D.well_rect(0, TREAD[r] - sk, TREAD[r]).intersect(band))
        ring = D.well_rect(sk, TREAD[r] - sk, 60).cut(D.well_rect(0, TREAD[r] - sk - 1, 61))
        lid = lid.union(ring.intersect(band).intersect(under))
    for r in range(3):
        lid = lid.union(D.well_rect(0, TREAD[r] - sk, TREAD[r + 1]).intersect(C.box(-200, D.RISER_Y[r] - sk, 0, 300, D.RISER_Y[r], 80)))
    for r, k, x, y in C.key_xy():                                   # per-key ceiling down to the housing + 0.3, with a pocket over the stem
        lid = lid.union(C.cyl(x, y, L.HOUSING_TOP[r] + 0.3, TREAD[r] - sk + 0.05, 20.0))
    for r, k, x, y in C.key_xy():
        lid = lid.cut(C.cyl(x, y, L.HOUSING_TOP[r] - 1.0, L.HOUSING_TOP[r] + PZ.BT.STEM_ABOVE + 0.2, POCKET))
        lid = lid.cut(C.cyl(x, y, L.HOUSING_TOP[r] - 1.0, TREAD[r] + 3, HOLE))
    for c, d in ((reg, C.REG_HOLE_D), (vol, C.VOL_HOLE_D), (led, C.LED_HOLE_D)):
        lid = lid.cut(C.cyl(c[0], c[1], C.SPLIT - 0.5, P(c[1]) + 5, d))
    for (tx0, ty0, tx1, ty1, tw, ang) in C.marks():
        zt = P((ty0 + ty1) / 2)
        ln = ((tx1 - tx0) ** 2 + (ty1 - ty0) ** 2) ** 0.5
        tk = C.box(-ln / 2, -tw / 2, zt - C.MARK_DEPTH, ln / 2, tw / 2, zt + 1.0).rotate((0, 0, 0), (0, 0, 1), ang).translate(((tx0 + tx1) / 2, (ty0 + ty1) / 2, 0))
        lid = lid.cut(tk)
    return lid


def buttons():
    plain = D.tomesh(PZ.cap(NECK, 0, SHANK, False), "capd0")
    tex = D.tomesh(PZ.cap(NECK, 0, SHANK, True), "capd1")
    out = []
    for i, row in enumerate(json.load(open(os.path.join(D.SLIM, "case", "envelope_regua.json"), encoding="utf-8"))["fileiras"]):
        for k in row["keys"]:
            n = k["note"]
            m = (tex if n[0] in "CF" and "#" not in n else plain).translate((k["x"], k["y"], HEAD_BASE[i]), inplace=False)
            out.append((m, MB.BLACK if "#" in n else MB.WHITE))
    return out


def scene(lid_m, dark_m, pipe_m, vol, reg, led, lift, with_buttons=True):
    import trimesh
    sc = trimesh.load(MB.GLB, file_type="gltf", force="scene")
    old = {"vol": (-80.0, 55.5), "reg": (-51.5, 55.5), "led": (-38.5, 55.5)}
    new = {"vol": vol, "reg": reg, "led": led}
    groups = {"vol": ["mesh283", "mesh284", "mesh122"], "reg": ["mesh281", "mesh282", "mesh123", "mesh138"], "led": ["mesh57"]}
    lifted = {"mesh281", "mesh282", "mesh283", "mesh284", "mesh138"}
    shift = {n: (new[k][0] - old[k][0], new[k][1] - old[k][1], lift if n in lifted else 0.0) for k, ns in groups.items() for n in ns}
    out = [(lid_m, "rgb"), (dark_m, D.RISER_COL), (pipe_m, (0.95, 0.85, 0.40))]
    for name in sc.graph.nodes_geometry:
        if name in ("mesh279", "mesh280"):
            continue
        T, gname = sc.graph[name]
        g = sc.geometry[gname].copy()
        g.apply_transform(T)
        v = np.asarray(g.vertices)
        g.vertices = np.column_stack([v[:, 2], v[:, 0], v[:, 1]]) + np.array(shift.get(name, (0, 0, 0)))
        try:
            c = np.asarray(g.visual.material.baseColorFactor[:3], dtype=float)
            col = tuple(c / 255.0 if c.max() > 1.0 else c)
        except Exception:  # noqa: BLE001
            col = (0.8, 0.8, 0.8)
        out.append((MB.to_pv(g), col))
    return out + (buttons() if with_buttons else [])


def main():
    t0 = time.time()
    vol, reg, led, tag = knobs_from_argv()
    B.VOL, B.REG, B.LED = vol, reg, led
    sfx = "_" + tag if tag else ""
    lid = build_lid(vol, reg, led)
    ok, n = lid.val().isValid(), len(lid.val().Solids())
    lid_m = RC.coloured(D.tomesh(lid, "lidd" + tag))
    dark_m = D.tomesh(D.risers_dark(), "darkd")
    pipe_m = D.tomesh(C.cyl(led[0], led[1], C.BOARD_BOT + C.BOARD_T + 1.0, P(led[1]) - 0.05, 2.9), "piped" + tag)
    lift = max(0.0, max(P(vol[1]), P(reg[1])) + 0.5 - C.KNOB_Z)
    iso = [(-175, -150, 165), (30, 28, 8), (0, 0, 1)]
    lab = "R23SL rodada 4: pescoco D6, pisos +%.2f, botoes 2,0 acima do piso no fim do curso%s" % (RAISE, (" | knobs " + tag) if tag else "")
    files = []
    for nm, wb, cam in (("iso", True, iso), ("iso_sem", False, iso), ("perto", True, [(-20, -95, 72), (10, 25, 17), (0, 0, 1)]),
                       ("interface", True, [(-55, -40, 140), (-50, 40, 20), (0, 0, 1)])):
        f = os.path.join(OUT, "r23d%s_%s.png" % (sfx, nm))
        RC.shot(scene(lid_m, dark_m, pipe_m, vol, reg, led, lift, wb), f, cam, lab)
        files.append(f)
    if not tag:
        f = os.path.join(OUT, "r23d_corte.png")
        RC.figure(f, zb={i + 1: HEAD_BASE[i] for i in range(4)}, neck=NECK, title="eTutti Slim R23SL rodada 4: pisos +%.2f, pescoco D6, botoes 2,0 mm acima do piso no fim do curso" % RAISE)
        files.append(f)
    nums = {"pisos_z": TREAD, "subida_pisos": RAISE, "cabeca_base_repouso": HEAD_BASE, "botao_topo_repouso": [round(h + PZ.BT.HEAD_H, 2) for h in HEAD_BASE],
            "botao_topo_A11": [24.0, 26.0, 28.0, 31.0], "pescoco_d": NECK, "haste_comprimento": SHANK, "furo_tampo_d": HOLE, "bolso_sob_o_tampo_d": POCKET,
            "plano": {"frente": round(P(D.WELL[1]), 2), "horizontal": round(P(D.WELL[3]), 2)}, "knobs": {"volume": vol, "registros": reg, "led": led, "sobem": round(lift, 2),
            "topo": round(C.KNOB_Z + lift + 7.5, 2)}, "tampo_valido": ok, "tampo_solidos": n}
    json.dump(nums, open(os.path.join(OUT, "r23d%s.json" % sfx), "w"), indent=1)
    print(json.dumps(nums))
    for f in files:
        print("gravado", f, os.path.getmtime(f) >= t0)
    return 0 if ok and n == 1 else 2


if __name__ == "__main__":
    sys.exit(main())
