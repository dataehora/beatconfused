"""eTutti Slim (SPEC R58SL §8.39 item 5, session C9): fit check of EVERY pair of the K2 assembly. CadQuery venv (CadQuery + PyVista/VTK).

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/case/fit_check.py     (after case.py and posiciona_principal.py)  -> case/out/fit_check.json

Models: the printed shell / tray / knobs / button heads (their STLs), the main board at the SAVED placement (pcb/principal/posicao_principal.json) with the makers' / EasyEDA STEPs
(cena_principal.py; USB-C, jack, J202, RV401 through confere_k2.py's mapping), module + standoff + screw, battery, the four rulers with their parts, grades, KS-33D switches,
spacers, M2 screws and nuts, the 17 feet, the 6 case screws, the 4 board screws and the four computed 30 mm FFC cables.  D401 has no STEP (volume from its datasheet outline).

Method: every item's surface is sampled every 0.35 mm; a sample of A INSIDE a closed body of B (ray test) deeper than 0.08 mm is an interference, both directions, for every
pair whose boxes overlap.  Contacts (nut in its pocket, board on its pillar, peg in its hole) sit at ~0 and do not count.  Pairs excluded by construction: a part and the board it
is soldered on (courtyard / hole rules are the board's DRC); an FFC cable and the three connectors it plugs into; a button head at the bottom of its stroke and its switch (the stem
moves with it, the switch model is static).  EXPLAINED (listed apart, not failures): screw threads biting their pilots (M2 in D1.75); the button's socket on the switch stem.
Sweeps: the shell comes down VERTICALLY over the tray with everything already in it (0.5 mm steps), and the board / rulers / battery drop into the tray with its tongues.
Also measured: the RV401 switch pins WITHOUT the trim the J still has to authorise.
"""
import json
import math
import os
import sys

import cadquery as cq
import numpy as np
import pyvista as pv
import vtk
from vtk.util.numpy_support import numpy_to_vtk, vtk_to_numpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..")))
import case as C  # noqa: E402
import cena_principal as CP  # noqa: E402
import cena_regua as CR  # noqa: E402
import confere_k2 as K  # noqa: E402
import layout_slim as L  # noqa: E402
import verificacao as V  # noqa: E402

DEPTH = 0.08
STEP = 0.35
THREAD = 0.25
OUT = os.path.join(HERE, "out", "fit_check.json")
RNG = np.random.default_rng(1)


def sample(m, step):
    """vertices + area-weighted random points on the triangles (one per step^2)"""
    t = m.triangulate()
    p = np.array(t.points)
    f = t.faces.reshape(-1, 4)[:, 1:]
    a, b, c = p[f[:, 0]], p[f[:, 1]], p[f[:, 2]]
    area = 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1)
    n = RNG.poisson(area / (step * step))
    i = np.repeat(np.arange(len(f)), n)
    r1, r2 = np.sqrt(RNG.random(len(i))), RNG.random(len(i))
    q = a[i] * (1 - r1)[:, None] + b[i] * (r1 * (1 - r2))[:, None] + c[i] * (r1 * r2)[:, None]
    return np.vstack([p, q]).astype(float)


class Body:
    def __init__(self, mesh):
        self.m = mesh.triangulate().compute_normals(cell_normals=True, point_normals=True, consistent_normals=True, auto_orient_normals=True, split_vertices=False)
        self.b = np.array(self.m.bounds)
        self.closed = self.m.n_open_edges == 0
        self.sel = None
        self.dist = None

    def inside(self, pts):
        """depth (> 0) of the points inside this closed body, 0 elsewhere"""
        out = np.zeros(len(pts))
        lo, hi = self.b[0::2], self.b[1::2]
        cand = np.nonzero(np.all((pts > lo) & (pts < hi), axis=1))[0]
        if not len(cand):
            return out
        if self.sel is None:
            self.sel = vtk.vtkSelectEnclosedPoints()
            self.sel.SetSurfaceData(self.m)
            self.sel.SetTolerance(1e-7)          # the default (1e-3 of the box diagonal, 0.26 mm on the shell) gives false "inside"
            self.dist = vtk.vtkImplicitPolyDataDistance()
            self.dist.SetInput(self.m)
        cloud = vtk.vtkPolyData()
        vp = vtk.vtkPoints()
        vp.SetData(numpy_to_vtk(pts[cand], deep=True))
        cloud.SetPoints(vp)
        self.sel.SetInputData(cloud)
        self.sel.Update()
        flag = vtk_to_numpy(self.sel.GetOutput().GetPointData().GetArray("SelectedPoints")).astype(bool)
        for k in cand[flag]:
            v = self.dist.EvaluateFunction(float(pts[k][0]), float(pts[k][1]), float(pts[k][2]))
            out[k] = -v if v < 0 else 0.0        # BOTH tests must agree: ray (inside) and signed distance (negative)
        return out


class Item:
    def __init__(self, name, group, meshes, step=STEP):
        self.name, self.group = name, group
        self.mesh = pv.merge([m.triangulate() for m in meshes], merge_points=False) if len(meshes) > 1 else meshes[0].triangulate()
        self.b = np.array(self.mesh.bounds)
        self._bodies = None
        self._pts = None
        self.step = step

    @property
    def bodies(self):
        if self._bodies is None:
            cl = self.mesh.extract_surface(algorithm="dataset_surface").clean(tolerance=1e-5, absolute=True)
            parts = cl.split_bodies()
            self._bodies = [Body(p.extract_surface(algorithm="dataset_surface")) for p in parts]
        return self._bodies

    @property
    def pts(self):
        if self._pts is None:
            self._pts = sample(self.mesh, self.step)
        return self._pts


def overlap(a, b, grow=0.0):
    return bool(np.all(a[0::2] - grow < b[1::2]) and np.all(b[0::2] - grow < a[1::2]))


def penetration(a, b):
    """(points of a deeper than DEPTH inside b, the deepest)"""
    p = a.pts
    lo, hi = b.b[0::2], b.b[1::2]
    p = p[np.all((p > lo) & (p < hi), axis=1)]
    if not len(p):
        return 0, 0.0
    d = np.zeros(len(p))
    for body in b.bodies:
        if body.closed and overlap(a.b, body.b):
            d = np.maximum(d, body.inside(p))
    return int((d > DEPTH).sum()), float(d.max())


def solid_mesh(solids, name):
    return [CR.stl_mesh(s, "fc_%s_%d" % (name, i)) for i, s in enumerate(solids)]


def build_items(trim=True):
    items = []
    lid = Item("casca", "casca", [pv.read(os.path.join(C.OUT, "tampo.stl"))], step=0.6)
    tray = Item("bandeja", "bandeja", [pv.read(os.path.join(C.OUT, "base.stl"))], step=0.6)
    items += [lid, tray]
    one = C.foot_solid()
    for i, (x, y) in enumerate(C.FEET):
        s = one.translate((x, y, C.Z_BOT + (0.0 if (x, y) in C.FEET_FLAT else C.FOOT_RECESS[1])))
        items.append(Item("pe%02d" % (i + 1), "pe", [CR.stl_mesh(s, "fc_pe%d" % i)]))
    for i, ((sx, sy), pn) in enumerate([(q, "SIK-M2-8-A2") for q in C.T_SCREWS] + [(C.TP, "SIK-M2-14-A2")]):
        m = CR.step_mesh(os.path.join(CR.ACCU, pn + ".stp"), pn.lower().replace("-", "_")).copy()
        p = np.array(m.points)
        m.points = np.column_stack([sx + p[:, 0], sy - p[:, 1], C.SEAT_Z - p[:, 2]])
        items.append(Item("parafuso_case%d" % (i + 1), "parafuso_case", [m]))
    # ---- everything cena_principal builds on the saved placement
    own = {"J201", "J301", "J202", "D401", "RV401"}
    seen = {}
    knobs, module, buckets = {}, [], []
    ruler_refs = set(CR.POS["pecas"].keys())
    pecas = CP.POS["pecas"]
    hw_i = ks_i = 0
    for m, col, op, nm in CP.build():
        if nm in ("base", "tampo", "anel_led", "luz_led", "plugue_bateria") or nm in own:
            continue
        if nm.startswith(("VBAT", "GND", "emenda", "fio", "termo")) or nm.upper().startswith(("VBAT", "GND")):
            continue                                  # the battery's two wires: not modelled for K2
        if nm.startswith("regua") and nm[5:].isdigit():
            items.append(Item("regua%s" % (int(nm[5:]) + 1), "regua%s" % nm[5:], [m]))
        elif nm.startswith("grade"):
            items.append(Item("grade%s" % (int(nm[5:]) + 1), "regua%s" % nm[5:], [m]))
        elif nm == "ferragem":
            r = hw_i // 6
            hw_i += 1
            items.append(Item("ferragem_r%d_%d" % (r + 1, hw_i % 6), "regua%d" % r, [m]))
        elif nm == "ks33d":
            items.append(Item("switch%02d" % (ks_i + 1), "switch", [m]))
            ks_i += 1
        elif nm in ruler_refs and nm not in pecas:     # ruler parts: CP.build lists them row by row
            r = sum(1 for it in items if it.name.startswith(nm + "_r"))
            items.append(Item("%s_r%d" % (nm, r + 1), "regua%d" % r, [m]))
        elif nm.startswith("knob_"):
            knobs.setdefault(nm, []).append(m)
        elif nm.startswith("modulo"):
            buckets.append((nm, m))
        elif nm == "eixo":
            items.append(Item("eixo_SW401", "placa_pecas", [m]))
        elif nm == "placa":
            items.append(Item("placa", "placa", [m], step=0.6))
        elif nm == "bateria":
            items.append(Item("bateria", "bateria", [m], step=0.6))
        elif nm == "parafuso_placa":
            seen[nm] = seen.get(nm, 0) + 1
            items.append(Item("parafuso_placa%d" % seen[nm], "parafuso_placa", [m]))
        else:
            items.append(Item(nm, "placa_pecas", [m]))
    mm = [m for n, m in buckets if n == "modulo"]
    items.append(Item("modulo_cartao", "placa_pecas", mm))
    for n, m in buckets:
        if n != "modulo":
            items.append(Item(n, "placa_pecas", [m]))
    for n, ms in knobs.items():
        items.append(Item(n, "knob", [ms[0]]))        # the second mesh is the painted line (inside its own slot)
    # ---- confere_k2's mapped makers' STEPs
    P = K.parts()
    items.append(Item("J201", "placa_pecas", solid_mesh(P["J201 USB-C"], "j201")))
    items.append(Item("J301", "placa_pecas", solid_mesh(P["J301 fone"], "j301")))
    items.append(Item("J202", "placa_pecas", solid_mesh(P["J202"], "j202")))
    items.append(Item("J202_plugue", "placa_pecas", solid_mesh(P["J202 plugue"], "j202p")))
    items.append(Item("D401", "placa_pecas", solid_mesh(P["D401 LED (cotas)"], "d401")))
    pot = P["RV401"]
    if trim:                                          # RV401's switch pins cut 0.7 under the board (needs J's OK)
        cut = K.bx(C.VOL[0] + 4.9, C.VOL[1] - 8, 0.0, C.VOL[0] + 10.0, C.VOL[1] + 8, C.BOARD_BOT - 0.7)
        pot = [s.cut(cut) for s in pot]
    items.append(Item("RV401", "placa_pecas", solid_mesh([s for s in pot if s.Volume() > 1e-3], "rv401%d" % trim)))
    cab = P["cabos FFC"]
    for r in range(4):
        rows = [s for s in cab if abs(s.Center().y - L.ROW_Y[r]) < 4.0]
        ms = solid_mesh(rows, "ffc%d" % r)
        cabo = Item("ffc%d" % (r + 1), "cabo%d" % r, ms)
        cabo._bodies = [Body(m) for m in ms]          # every prism of the ribbon is its own closed body
        items.append(cabo)
    # ---- button heads at rest and at the bottom of the stroke
    btn = pv.read(os.path.join(HERE, "..", "estudos", "botao", "botao.stl"))
    btnt = pv.read(os.path.join(HERE, "..", "estudos", "botao", "botao_textura.stl"))
    env = json.load(open(os.path.join(HERE, "envelope_regua.json"), encoding="utf-8"))
    n = 0
    for r in range(4):
        for k in env["fileiras"][r]["keys"]:
            tex = k["note"][:-1] in ("C", "F")
            for state, drop in (("", 0.0), ("_apertado", L.BTN_TRAVEL)):
                items.append(Item("botao%02d%s" % (n + 1, state), "botao" + state, [(btnt if tex else btn).translate((k["x"], k["y"], L.BTN_BASE[r] - drop), inplace=False)], step=0.45))
            n += 1
    for m_ in [i for i in items if i.name.startswith("knob_volume")]:
        items.append(Item("knob_volume_apertado", "knob_apertado", [m_.mesh.translate((0, 0, -0.9), inplace=False)]))
    return items


def excluded(a, b):
    pair = {a.group, b.group}
    names = {a.name, b.name}
    if pair == {"placa", "placa_pecas"}:
        return "peca soldada na placa principal"
    if "J101" in names and names & {"modulo_cartao"}:
        return "cartao encaixado no conector M.2"
    for x, y in ((a, b), (b, a)):
        if x.name.startswith("regua") and y.group == x.group and not y.name.startswith(("grade", "ferragem")):
            return "peca soldada na regua"
        if x.group.startswith("cabo") and y.name in ("J60%d" % (int(x.group[4:]) + 1), "J1_r%d" % (int(x.group[4:]) + 1)):
            return "cabo FFC dentro do seu conector"
        if x.group == "botao_apertado" and y.group in ("botao", "switch"):
            return "botao apertado x switch parado (a haste desce junto)"
        if x.group == "knob_apertado" and (y.group == "knob" or y.name == "RV401"):
            return "o mesmo knob apertado (o eixo do potenciometro desce junto)"
    return None


def explained(a, b, depth):
    ga = {a.group, b.group}
    names = {a.name, b.name}
    if "parafuso_case" in ga and ga & {"casca", "bandeja"} and depth <= THREAD:
        return "rosca do M2 no piloto 1,75"
    if "parafuso_placa" in ga and "bandeja" in ga and depth <= THREAD:
        return "rosca do M2 no piloto 1,75"
    if all(n.startswith("ferragem") for n in names) and depth <= 0.15:
        return "rosca do M2 na porca (STEPs Accu)"
    if names == {"modulo_parafuso", "modulo_espacador"} and depth <= 0.35:
        return "rosca M2,5 no espacador H101"
    if "switch" in ga and "botao" in ga and depth <= 0.6:
        return "soquete do botao na haste (STEP da Gateron de revisao antiga, sem a cruz do desenho)"
    if names == {"eixo_SW401", "SW401"} and depth <= 0.5:
        return "o eixo desenhado continua o corpo do SW401 (mesma peca)"
    return None


def sweep(items, target, moving_dir, zmax, step_pts=0.8, dz=0.5):
    """the target moves vertically onto the items: moving_dir +1 = target comes from above (test p - d), -1 = items come from above (test p + d)"""
    bad = []
    body = max(target.bodies, key=lambda b: len(b.m.points))
    for it in items:
        if not (it.b[0] < target.b[1] and it.b[1] > target.b[0] and it.b[2] < target.b[3] and it.b[3] > target.b[2]):
            continue
        p = sample(it.mesh, step_pts)
        worst, nworst, at = 0.0, 0, 0.0
        for d in np.arange(dz, zmax + 1e-6, dz):
            q = p - np.array([0.0, 0.0, moving_dir * d])
            sel = (q[:, 2] > body.b[4]) & (q[:, 2] < body.b[5])
            if not sel.any():
                continue
            depth = body.inside(q[sel])
            if depth.max() > max(DEPTH, worst):
                worst, nworst, at = float(depth.max()), int((depth > DEPTH).sum()), float(d)
        if worst > DEPTH:
            bad.append({"peca": it.name, "penetracao_max_mm": round(worst, 3), "pontos": nworst, "deslocamento_mm": round(at, 1)})
            print("  varredura: %s %.3f mm a %.1f" % (it.name, worst, at), flush=True)
    return bad


def main():
    T0 = V.inicio()
    items = build_items()
    test = os.environ.get("SLIM_FIT_DESLOCA", "")             # test hook: "J201:0,0,3" moves an item to prove that the check FAILS
    if test:
        nm, v = test.split(":")
        for it in items:
            if it.name == nm:
                it.mesh.translate([float(x) for x in v.split(",")], inplace=True)
                it.b = np.array(it.mesh.bounds)
    print("itens:", len(items), flush=True)
    bad, expl, excl = [], [], {}
    n_pairs = n_broad = 0
    for i, a in enumerate(items):
        for b in items[i + 1:]:
            n_pairs += 1
            why = excluded(a, b)
            if why:
                excl[why] = excl.get(why, 0) + 1
                continue
            if not overlap(a.b, b.b):
                continue
            n_broad += 1
            c1, d1 = penetration(a, b)
            c2, d2 = penetration(b, a)
            if c1 + c2:
                depth = max(d1, d2)
                row = {"a": a.name, "b": b.name, "pontos": c1 + c2, "penetracao_max_mm": round(depth, 3)}
                e = explained(a, b, depth)
                if e:
                    row["explicacao"] = e
                    expl.append(row)
                else:
                    bad.append(row)
                    print("INTERFERENCIA", row, flush=True)
    print("pares: %d, com caixas sobrepostas: %d, interferencias: %d, explicadas: %d" % (n_pairs, n_broad, len(bad), len(expl)), flush=True)
    by = {it.name: it for it in items}
    lid, tray = by["casca"], by["bandeja"]
    under_shell = [it for it in items if it.group not in ("casca", "knob", "knob_apertado", "botao", "botao_apertado", "pe", "parafuso_case")]
    print("varredura: casca descendo sobre %d itens" % len(under_shell), flush=True)
    fast = bool(os.environ.get("SLIM_FIT_SEM_VARREDURA"))       # test hook only (with SLIM_FIT_DESLOCA)
    s_lid = [] if fast else sweep(under_shell, lid, +1, 40.0)
    drop = [it for it in items if it.group in ("placa", "placa_pecas", "bateria") or it.group.startswith("regua") or it.group == "switch"]
    print("varredura: %d itens entrando na bandeja" % len(drop), flush=True)
    s_tray = [] if fast else sweep(drop, tray, -1, 20.0)
    # smallest gaps to shell and tray (sampled; contacts excluded)
    gaps = {}
    for side in (lid, tray):
        body = max(side.bodies, key=lambda b: len(b.m.points))
        body.inside(side.pts[:1])
        dist = vtk.vtkImplicitPolyDataDistance()
        dist.SetInput(body.m)
        rows = []
        for it in items:
            if it.group in ("casca", "bandeja", "botao_apertado", "knob_apertado", "pe", "parafuso_case", "parafuso_placa") or not overlap(it.b, side.b, 1.0):
                continue
            p = it.pts
            p = p[:: max(1, len(p) // 6000)]
            d = np.array([abs(dist.EvaluateFunction(float(x), float(y), float(z))) for x, y, z in p])
            rows.append((round(float(d.min()), 3), it.name))
        rows.sort()
        gaps[side.name] = [r for r in rows if r[0] > 0.02][:14]
        gaps[side.name + "_contatos"] = [r[1] for r in rows if r[0] <= 0.02]
    # the RV401 pins as delivered (no trim)
    pot = Item("RV401_sem_corte", "placa_pecas", solid_mesh(K.parts()["RV401"], "rv401_nt"))
    c1, d1 = penetration(pot, by["ffc4"])
    c2, d2 = penetration(by["ffc4"], pot)
    no_trim = {"pontos": c1 + c2, "penetracao_max_mm": round(max(d1, d2), 3), "pinos_z_min": round(float(pot.b[4]), 2)}
    openb = sorted({it.name for it in items for b in it.bodies if not b.closed})
    res = {"revisao": "R58SL/C9 (K2)", "amostragem_mm": STEP, "profundidade_limite_mm": DEPTH, "itens": len(items), "pares": n_pairs, "pares_testados_por_pontos": n_broad,
           "excluidos_por_construcao": excl, "interferencias": bad, "explicadas": expl, "casca_descendo": s_lid, "entrando_na_bandeja": s_tray,
           "menores_folgas_mm": gaps, "rv401_sem_cortar_os_terminais_x_ffc4": no_trim,
           "itens_com_corpos_nao_fechados_so_testados_como_pontos": openb, "caixas_sem_step": json.load(open(os.path.join(C.OUT, "cena_principal.json"), encoding="utf-8"))["caixas"]}
    V.forcar("fit_check")
    out_path = OUT.replace(".json", "_teste.json") if (test or fast) else OUT
    json.dump(res, open(out_path, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(json.dumps({"menores_folgas": gaps, "sem_corte": no_trim, "nao_fechados": openb}, ensure_ascii=False), flush=True)
    V.exige([out_path], T0, "fit_check")
    if bad or s_lid or s_tray:
        V.falha("%d interferencias, %d na descida da casca, %d na bandeja" % (len(bad), len(s_lid), len(s_tray)))


if __name__ == "__main__":
    main()
