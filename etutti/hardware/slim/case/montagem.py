"""eTutti Slim (C9 step 6 / K2): assembly sequence, one image per step, from the one K2 scene (cena_k2.py, fit-check positions). CadQuery + PyVista.

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/case/montagem.py
    -> case/renders/c9_montagem_p<n>_{iso,esq,dir}.png (+ p2a_antes / p2a_depois / p2b_casa), case/montagem/{base.step, conjunto.glb, placa_principal_enig.glb, montagem.json}

Steps:
  1  the tray with the 8 nuts in their pockets
  2  2b at the bench: the five home parts soldered on the board's top face (J301 jack, D401 side LED, RV401 volume, SW401 registers, J202 battery header); H101 is under the board (JLC)
     2a the MicroMod module into J101, screwed (M2.5) to H101; then the battery into its bay, the board on its posts with the 4 M2 x 5 and the PHR-2 plug into J202
  3..6  ruler of row 1, 2, 3, 4: its 30 mm FFC cable plugged into the ruler's J1 and into the board's connector, the ruler on its guides, screwed (M2 x 6 through the grade, spacer, ruler into the nut)
  7  the 32 KS-33D switches
  8  the shell comes down vertically over the tray (the tray's tongues close the three openings of the left wall), 6 M2 from below, 17 feet
  9  the 32 button heads and the 2 knobs
NOT maker's models (drawn from dimensions): the FFC cables (30 mm, drawing SD-15266-001), D401 (data-sheet outline), the battery wires, grades, rulers, spacers.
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
    shot(board + CP.module(drop=7.0), PREF + "p2a_antes", cam, size=(1600, 1100), scale="fit")
    shot(board + CP.module(), PREF + "p2a_depois", cam, size=(1600, 1100), scale="fit")
    # step 2b: the five parts soldered at home, on the board's top face (highlighted), before the module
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
    shot(top, PREF + "p2b_casa", [(-150, -90, 130), (-68, 30, 8), (0, 0, 1)], size=(1600, 1100), scale="fit", labels=labs, font=24)
    allm = scene_upto(G, 9)
    ok = export_glb(allm, os.path.join(MONT, "conjunto.glb"))
    shutil.copy(os.path.join(OUT, "base.step"), os.path.join(MONT, "base.step"))
    cables = {f["fileira"]: {"cabo_mm": 30, "vao_boca_a_boca_mm": f["vao_boca_a_boca_mm"], "dz_ate_placa_mm": f["dz_ate_placa_mm"]} for f in ENV_P["ffc"]}
    json.dump({"passos": 9, "glb": ok, "revisao": "R58SL/C9 (K2)", "cabos": cables}, open(os.path.join(MONT, "montagem.json"), "w", encoding="utf-8"), indent=1)
    V.exige([os.path.join(REN, PREF + "p2%s.png" % t) for t in ("a_antes", "a_depois", "b_casa")] + [os.path.join(REN, PREF + "p%d_%s.png" % (n, t)) for n in range(1, 10) for t in ("iso", "esq", "dir") if not (n == 9 and t == "dir")] + [os.path.join(MONT, "conjunto.glb"), os.path.join(MONT, "base.step"), os.path.join(MONT, "montagem.json")], T0, "montagem")
    if not ok:
        V.falha("o GLB nao foi exportado")


if __name__ == "__main__":
    main()
