"""eTutti Slim (C9 step 6 / K2): assembly sequence, one image per step, from the one K2 scene (cena_k2.py, fit-check positions). CadQuery + PyVista.

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/case/montagem.py
    -> case/renders/c9_montagem_p<n>_{iso,esq,dir}.png (+ p2a_solda / p2b_modulo_antes / p2b_modulo_depois / p2c_cabos / p3a_ligar), case/montagem/{base.step, conjunto.glb, placa_principal_enig.glb, montagem.json}

Steps (order fixed by the gate P review: the J60x are under the board, 7.4 to 16.7 mm in from its edge and about 5 mm over the floor, so the cables go in BEFORE the board):
  1   the tray with the 8 nuts in their pockets
  2a  soldered at home (fornecimento/EM_CASA.md): H101 (bottom face), then D401 (leads bent 90 degrees first), J301, J202, RV401 (switch leads cut only with J's OK), SW401 (top face)
  2b  the MicroMod module into J101, screwed (M2.5) to H101
  2c  the 4 FFC cables into J601..J604 and locked, board upside down on the bench
  2d  the battery into its bay, the board comes down with the 4 cables lying towards the keyboard, 4 M2 x 5 from above, PHR-2 plug into J202
  3   ruler of row 1: 3a the ruler held on end (J1 faces the keyboard side), its cable into J1 and locked; 3b laid on its guides, screwed (M2 x 6 through the grade, spacer, ruler into the nut)
  4..6  rulers of rows 2, 3, 4, the same way
  7   the 32 KS-33D switches
  8   the shell comes down vertically over the tray (the tray's tongues close the three openings of the left wall), 6 M2 from below, 17 feet
  9   the 32 button heads and the 2 knobs
NOT maker's models (drawn from dimensions): the FFC cables (30 mm, drawing SD-15266-001), D401 (data-sheet outline), the battery wires, grades, rulers, spacers.
The cable shapes of 2c..3a are geometric (straight out of the connector; a quarter circle of 14 mm up to the standing ruler), not a simulation of the ribbon.
"""
import json
import math
import os
import shutil
import sys

import cadquery as cq
import numpy as np
import pyvista as pv

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cena_k2 as S  # noqa: E402
import cena_principal as CP  # noqa: E402
import cena_regua as CR  # noqa: E402
import layout_slim as L  # noqa: E402
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..")))
import verificacao as V  # noqa: E402

REN, OUT = CR.REN, CR.OUT
MONT = os.path.join(HERE, "montagem")
os.makedirs(MONT, exist_ok=True)
ENV = CR.ENV
HW = os.path.normpath(os.path.join(HERE, ".."))
import case as _C  # noqa: E402
C_T_SCREWS, C_TP = _C.T_SCREWS, _C.TP
import ffc30_c9 as FF  # noqa: E402

# the cable at the bench and while the board goes in: straight out of J60x (30 long, FF.INS inside the connector)
CAB_W, CAB_COL, STIFF_COL = 4.5, "#e8a020", "#1565c0"
FREE = FF.LEN - 2 * FF.STIFF                          # 14.0 between the two stiffeners
OUT_STR = FF.STIFF - FF.INS                           # 5.5 of stiffener outside each mouth


def strip(row, pts):
    """ribbon through (x, z) points in the plane of row: [(mesh, colour, 1.0, name)]"""
    y = L.ROW_Y[row]
    out = []
    lens = [0.0]
    for a, b in zip(pts, pts[1:]):
        lens.append(lens[-1] + math.dist(a, b))
    for k, ((xa, za), (xb, zb)) in enumerate(zip(pts, pts[1:])):
        d = math.dist((xa, za), (xb, zb))
        nx, nz = -(zb - za) / d * FF.T_BODY / 2, (xb - xa) / d * FF.T_BODY / 2
        p = [(xa + nx, za + nz), (xb + nx, zb + nz), (xb - nx, zb - nz), (xa - nx, za - nz)]
        v = np.array([[x, y + s * CAB_W / 2, z] for s in (-1, 1) for x, z in p])
        f = [4, 0, 1, 2, 3, 4, 7, 6, 5, 4, 4, 0, 4, 5, 1, 4, 1, 5, 6, 2, 4, 2, 6, 7, 3, 4, 3, 7, 4, 0]
        mid = (lens[k] + lens[k + 1]) / 2
        col = STIFF_COL if mid < FF.STIFF or mid > lens[-1] - FF.STIFF else CAB_COL
        out.append((pv.PolyData(v, np.array(f)), col, 1.0, "cabo_montagem%d" % row))
    return out


def straight_cable(row):
    m = FF.MOUTH_NEW[row]
    x = [m - FF.INS, m, m + OUT_STR, m + OUT_STR + FREE, m + FF.LEN - FF.INS]
    return strip(row, [(a, FF.Z_MAIN) for a in x])


def standing_pose(row):
    """the ruler on end: (J1 mouth point, cable points). The free 14 mm make a quarter circle from the horizontal at the board to the vertical into J1."""
    m = FF.MOUTH_NEW[row]
    ax, az = m + OUT_STR, FF.Z_MAIN
    r = FREE / (math.pi / 2)
    arc = [(ax + r * math.sin(t), az + r * (1 - math.cos(t))) for t in np.linspace(0, math.pi / 2, 25)]
    p = (ax + r, az + r + OUT_STR)
    return p, [(m - FF.INS, az), (m, az)] + arc + [p, (p[0], p[1] + FF.INS)]


def stand_ruler(G, row):
    """the ruler PCB of `row` with its parts, turned 90 degrees about its J1 mouth (right end up, bottom face towards +x)"""
    p, cab = standing_pose(row)
    y = L.ROW_Y[row]
    src = np.array([FF.X_R[row], y, FF.Z_R[row]])
    dst = np.array([p[0], y, p[1]])
    out = []
    for m, col, op, nm in G[3 + row]:
        if nm == "Regua %d" % (row + 1) or nm.startswith("Regua %d - " % (row + 1)):
            q = np.array(m.points) - src
            m2 = m.copy()
            m2.points = np.column_stack([-q[:, 2], q[:, 1], q[:, 0]]) + dst
            out.append((m2, col, op, nm))
    return out, strip(row, cab), p


def checks(G):
    """numbers for the two new moves: board down with the cables hanging, ruler plugged while standing on end"""
    import cadquery as cq
    tray = cq.importers.importStep(os.path.join(OUT, "base.step")).val()
    res = {"placa_desce_com_cabos": [], "regua_em_pe": []}
    D = {(q[0], q[1]): q[2] for q in ENV_P["pilares"]["d_por_ponto"]}
    for r in range(4):
        m, y = FF.MOUTH_NEW[r], L.ROW_Y[r]
        x0, x1 = m, m + FF.LEN - FF.INS
        col = cq.Solid.makeBox(x1 - x0, CAB_W, 46.0 - (FF.Z_MAIN - FF.T_BODY / 2), cq.Vector(x0, y - CAB_W / 2, FF.Z_MAIN - FF.T_BODY / 2))
        vol = sum(s.Volume() for s in col.intersect(tray).Solids())
        pil = min(math.hypot(max(x0 - px, px - x1, 0), max(abs(py - y) - CAB_W / 2, 0)) - d / 2 for (px, py), d in D.items())
        res["placa_desce_com_cabos"].append({"fileira": r + 1, "cabo_reto_de_x": round(x0, 2), "ate_x": round(x1, 2), "coluna_x_bandeja_mm3": round(vol, 4), "pilar_mais_perto_da_faixa_do_cabo_mm": round(pil, 2)})
        ruler, cab, p = stand_ruler(G, r)
        others = [it for i in range(1, 3 + r) for it in G[i]] + [c for k in range(r + 1, 4) for c in straight_cable(k)]
        hits, below = [], 1e9
        for mr, _, _, nr in ruler:
            a = mr.bounds
            for mo, _, _, no in others:
                b = mo.bounds
                if a[0] < b[1] and b[0] < a[1] and a[2] < b[3] - 0.05 and b[2] < a[3] - 0.05:
                    gap = a[4] - b[5]
                    below = min(below, gap)
                    if gap < 0:
                        hits.append("%s x %s %.2f" % (nr, no, gap))
        res["regua_em_pe"].append({"fileira": r + 1, "boca_J1_x": round(p[0], 2), "boca_J1_z": round(p[1], 2), "raio_do_quarto_de_circulo": round(FREE / (math.pi / 2), 2),
                                   "altura_livre_sob_J1_mm": round(p[1] - 1.2, 1), "menor_folga_vertical_ao_que_ja_esta_montado_mm": None if below > 1e8 else round(below, 2), "sobreposicoes": sorted(set(hits))})
    return res


def build_groups():
    """G[1..9] = what each step adds, from the one K2 scene (cena_k2.py)."""
    items = S.build()
    G = {n: [] for n in range(1, 10)}
    step_of = {"bandeja": 1, "porca": 1, "placa": 2, "placa_pecas": 2, "modulo": 2, "parafuso_placa": 2, "bateria": 2, "plugue": 2, "switch": 7, "casca": 8, "parafuso_case": 8, "pe": 8, "botao": 9, "knob": 9}
    name_of = {"bandeja": "base", "casca": "tampo", "parafuso_case": "parafuso_T", "pe": "pes", "modulo": "modulo", "bateria": "bateria", "switch": "ks33d"}
    for it in items:
        g = it["grupo"]
        if g.startswith(("regua", "cabo")):
            n = 3 + int(g[-1])
        else:
            n = step_of[g]
        for m, col in it["partes"]:
            G[n].append((m, col, 1.0, name_of.get(g, it["nome"])))
    return G, items


def scene_upto(G, n):
    out = []
    for i in range(1, n + 1):
        out += G[i]
    if 2 <= n < 6:                       # cables already on the board, their rulers not yet in place
        for r in range(max(n - 2, 0), 4):
            out += straight_cable(r)
    return out


def shot(meshes, name, cam, size=(1800, 1000), scale=None, labels=None, keys=False, font=15):
    pl = pv.Plotter(off_screen=True, window_size=size)
    pl.set_background("white")
    for m, col, op, nm in meshes:
        pl.add_mesh(m, color=col, opacity=op, smooth_shading=False, show_edges=False)
    if labels and keys:                 # note names on the button heads: white on the black keys
        S.add_labels(pl, labels, size=font)
    elif labels:
        pts = np.array([p for p, _ in labels])
        pl.add_point_labels(pts, [t for _, t in labels], font_size=font, shape=None, text_color="black", always_visible=True, show_points=False)
    pl.camera_position = cam
    if scale == "fit":                 # C6: the whole scene inside the picture, never a cut end
        pts = np.vstack([np.array(m.points) for m, *_ in meshes])
        d = np.array(cam[1], float) - np.array(cam[0], float)
        d /= np.linalg.norm(d)
        right = np.cross(d, np.array(cam[2], float))
        right /= np.linalg.norm(right)
        up = np.cross(right, d)
        u, v = pts @ right, pts @ up
        mid = (u.max() + u.min()) / 2 * right + (v.max() + v.min()) / 2 * up + (np.array(cam[1], float) @ d) * d
        pl.camera_position = [tuple(mid - d * 600), tuple(mid), cam[2]]
        pl.camera.parallel_projection = True
        pl.camera.parallel_scale = 1.06 * max((v.max() - v.min()) / 2, (u.max() - u.min()) / 2 * size[1] / size[0])
        pl.reset_camera_clipping_range()
    elif scale:
        pl.camera.parallel_projection = True
        pl.camera.parallel_scale = scale
    pl.show(screenshot=os.path.join(REN, name + ".png"))
    pl.close()
    print(name)


def details(n):
    """focal points of the two detail views of step n"""
    if n == 1:
        r = ENV["fileiras"][0]
        return (r["x_left"] + L.M2_ENDS[0], r["y"], 3.0), (r["x_left"] + L.M2_ENDS[1], r["y"], 3.0), 14
    if n == 2:
        return (-66.0, 27.0, 13.0), (-84.0, 14.0, 8.0), 26      # K2: left = the PHR-2 plug in J202 with the two wires, right = the battery in its recessed bay
    if n == 8:
        return (_C.TP[0], _C.TP[1], 6.0), (_C.T_SCREWS[1][0], _C.T_SCREWS[1][1], 6.0), 22      # left = the T+P (through the board), right = a front T (tray boss, tower)
    if n == 9:
        p = (L.K2_X, 32.0, 30.0)
        return p, p, 34
    r = ENV["fileiras"][n - 3] if n <= 6 else ENV["fileiras"][0]
    zt = r["z_top"] + 1.5
    return (r["x_left"] - 6.0, r["y"], zt - 4.0), (r["x_left"] + L.M2_ENDS[1] - 4.0, r["y"], zt), 17


def export_glb(meshes, path):
    pl = pv.Plotter(off_screen=True)
    for m, col, op, nm in meshes:
        if m.n_cells > 6000 and nm not in ("base", "tampo"):      # decimate the heavy parts (the 32 switches, the battery's text); R54SL: never the two PRINTED case parts, so that the GLB shows them as they are
            m = m.triangulate().decimate(0.75)
        pl.add_mesh(m, color=col, opacity=op)
    try:
        pl.export_gltf(path)
        ok = True
    except Exception as e:  # noqa: BLE001
        print("glb:", e)
        ok = False
    pl.close()
    return ok


ENV_P = json.load(open(os.path.join(HERE, "envelope_principal.json"), encoding="utf-8"))
PREF = "c9_montagem_"


def main():
    T0 = V.inicio()
    G, items = build_groups()
    V.forcar("montagem")
    notes = []
    for r in range(4):
        ri = ENV["fileiras"][r]
        for k in ri["keys"]:
            notes.append(((k["x"], k["y"], ri["z_top"] + 6.5), k["note"]))
    iso = [(-175, -150, 165), (30, 28, 8), (0, 0, 1)]
    chk = checks(G)
    print(json.dumps(chk, ensure_ascii=False), flush=True)
    for n in range(1, 10):
        ms = scene_upto(G, n)
        lab = notes if n == 7 else (S.labels() if n == 9 else None)
        shot(ms, PREF + "p%d_iso" % n, iso, labels=lab, scale="fit", keys=(n == 9))
        a, b, sc = details(n)
        for tag, p in (("esq", a), ("dir", b)):
            if n == 9 and tag == "dir":
                continue
            cam = [(p[0] - 38, p[1] - 52, p[2] + 40), p, (0, 0, 1)]
            shot(ms, PREF + "p%d_%s" % (n, tag), cam, size=(1400, 900), scale=sc, labels=([q for q in notes if abs(q[0][0] - p[0]) < 30 and abs(q[0][1] - p[1]) < 14] if n == 7 else None))
    # step 2a: the module goes into the board at the bench (the board seen from below; first apart, then screwed)
    board = [m for m in G[2] if m[3] not in ("bateria", "modulo") and not m[3].startswith(("Fio", "Plugue", "H101", "SHCL", "SPP-M2-5"))]
    cam = [(-175, -70, -105), (-68, 32, 4), (0, 0, -1)]
    shot(board + CP.module(drop=7.0), PREF + "p2b_modulo_antes", cam, size=(1600, 1100), scale="fit")
    shot(board + CP.module(), PREF + "p2b_modulo_depois", cam, size=(1600, 1100), scale="fit")
    # step 2c: the four cables locked into J601..J604, board still upside down
    cabs = [c for r in range(4) for c in straight_cable(r)]
    labs = [((FF.MOUTH_NEW[r] - 1.4, L.ROW_Y[r], 4.0), "J60%d" % (r + 1)) for r in range(4)]
    shot(board + CP.module() + cabs, PREF + "p2c_cabos", [(-20, -75, -130), (-55, 28, 5), (0, 0, -1)], size=(1600, 1100), scale="fit", labels=labs, font=24)
    # step 3a: ruler of row 1 on end, cable into its J1
    ruler, cab, p = stand_ruler(G, 0)
    base = scene_upto(G, 2)
    base = [m for m in base if m[3] != "cabo_montagem0"]
    cam3 = [(p[0] + 120, -130, 95), (p[0] - 8, 14, 24), (0, 0, 1)]
    shot(base + ruler + cab, PREF + "p3a_ligar", cam3, size=(1600, 1100), scale=52, labels=[((p[0] + 6, L.ROW_Y[0], p[1] - 1.0), "J1 da regua 1"), ((FF.MOUTH_NEW[0] + 9, L.ROW_Y[0] - 6, 6.0), "cabo FFC")], font=24)
    # step 2a: the five parts soldered at home on the board's top face (highlighted); H101 is on the other face
    home = {"J301 ": "J301 fone", "D401 ": "D401 LED", "RV401 ": "RV401 volume", "SW401 ": "SW401 registros", "J202 ": "J202 bateria"}
    top, labs = [], []
    for it in items:
        if it["grupo"] == "placa" or it["grupo"] == "placa_pecas" and not it["nome"].startswith(("H101", "SHCL")):
            tag = next((v for k, v in home.items() if it["nome"].startswith(k)), None)
            for m, col in it["partes"]:
                top.append((m, "#d9480f" if tag and it["grupo"] != "placa" else col, 1.0, it["nome"]))
            if tag:
                bb = np.array([m.bounds for m, _ in it["partes"]])
                labs.append(((bb[:, 0].min() / 2 + bb[:, 1].max() / 2, bb[:, 2].min() / 2 + bb[:, 3].max() / 2, bb[:, 5].max() + 3.0), tag))
    shot(top, PREF + "p2a_solda", [(-150, -90, 130), (-68, 30, 8), (0, 0, 1)], size=(1600, 1100), scale="fit", labels=labs, font=24)
    allm = scene_upto(G, 9)
    ok = export_glb(allm, os.path.join(MONT, "conjunto.glb"))
    shutil.copy(os.path.join(OUT, "base.step"), os.path.join(MONT, "base.step"))
    cables = {f["fileira"]: {"cabo_mm": 30, "vao_boca_a_boca_mm": f["vao_boca_a_boca_mm"], "dz_ate_placa_mm": f["dz_ate_placa_mm"]} for f in ENV_P["ffc"]}
    json.dump({"passos": 9, "glb": ok, "revisao": "R58SL/C9 (K2)", "cabos": cables, "conferencias": chk}, open(os.path.join(MONT, "montagem.json"), "w", encoding="utf-8"), indent=1)
    V.exige([os.path.join(REN, PREF + "%s.png" % t) for t in ("p2a_solda", "p2b_modulo_antes", "p2b_modulo_depois", "p2c_cabos", "p3a_ligar")] + [os.path.join(REN, PREF + "p%d_%s.png" % (n, t)) for n in range(1, 10) for t in ("iso", "esq", "dir") if not (n == 9 and t == "dir")] + [os.path.join(MONT, "conjunto.glb"), os.path.join(MONT, "base.step"), os.path.join(MONT, "montagem.json")], T0, "montagem")
    if not ok:
        V.falha("o GLB nao foi exportado")
    bad = [c for c in chk["placa_desce_com_cabos"] if c["coluna_x_bandeja_mm3"] > 0.01] + [c for c in chk["regua_em_pe"] if c["sobreposicoes"]]
    if bad:
        V.falha("montagem dos cabos nao passa: %s" % bad)


if __name__ == "__main__":
    main()
