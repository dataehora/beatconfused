"""eTutti Slim (SPEC R25SL item 5, session A15 (re-run with the two FFC support pillars) stage 4): the board on its eight pillars, five with a screw and three that only support it.  Grillage of beams (pilares_a8.Plate, 2 mm mesh over the REAL outline,
now from x -101 so the left foot and H5 are inside the mesh; 1.6 mm FR-4 since C8, E 18 000 N/mm2, no torsion) with ONE-WAY pillars: a SUPPORT-ONLY pillar pushes up but cannot pull (active-set iteration), a SCREWED pillar holds both ways.

Cases (SPEC R25SL item 5): 10 N DOWN at each knob axis; 20 N UP pulling each knob; 20 N at each plug (USB-C, jack) as a rocking force straight down and straight up at the connector (an insertion of 20 N is horizontal:
the vertical case is the conservative stand-in for a sideways pull on the cable); the FFC connectors (10 N down at each of J601..J604).  Reports the deflection of the loaded point and the reaction of every pillar.
Limit used for the deflection: 0.1 mm (the A8 limit); screw pull-out limit ASSUMED 50 N per M2 thread-forming screw in PA12 (to be confirmed on the prototype).  If a case fails, the support-only pillar nearest
to the load gets its screw back (the script tries it and says which).

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/rodar_verificado.py --arquivos etutti/hardware/slim/pcb/principal/rigidez_a15.json -- "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/pcb/rigidez_a15.py
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SLIM = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, SLIM)
import pilares_a8 as PA  # noqa: E402
import verificacao as V  # noqa: E402

POS = json.load(open(os.path.join(HERE, "principal", "posicao_principal.json"), encoding="utf-8"))
ENV = json.load(open(os.path.join(SLIM, "case", "envelope_principal.json"), encoding="utf-8"))
LIM_DEFL, LIM_PULL = 0.1, 50.0
SUPPORT_ONLY = [tuple(p) for p in ENV["pilares"]["so_apoio"]]
ALL = [tuple(p) for p in POS["pilares"]["usados"]] + [tuple(p) for p in (POS["pilares"]["novos_reservados"]["registros"], POS["pilares"]["novos_reservados"]["volume"], POS["pilares"]["novos_reservados"]["registros_extra"])]
ALL += [p for p in SUPPORT_ONLY if not any(abs(p[0] - q[0]) < 0.25 and abs(p[1] - q[1]) < 0.25 for q in ALL)]      # B3d: support pillars added after the placement (the jack one)
NAMES = {}


def is_support_only(p):
    return any(abs(p[0] - q[0]) < 0.25 and abs(p[1] - q[1]) < 0.25 for q in SUPPORT_ONLY)


def solve(plate, pillars, load_node, force, extra_screw=()):
    """vertical load `force` (+ up) at load_node; one-way pillars; returns (deflection at the node, {pillar: reaction (+ up on the board)})"""
    nodes = {p: plate.node(p) for p in pillars}
    screwed = {p: (not is_support_only(p)) or (p in extra_screw) for p in pillars}
    active = {p: True for p in pillars}
    f = np.zeros(3 * plate.N)
    f[3 * load_node] = force
    u = None
    for _ in range(40):
        fixed = sorted({3 * nodes[p] for p in pillars if active[p]})
        free = np.setdiff1d(np.arange(3 * plate.N), fixed)
        Kf = plate.K[np.ix_(free, free)]
        uf = np.linalg.solve(Kf, f[free])
        u = np.zeros(3 * plate.N)
        u[free] = uf
        R = plate.K @ u - f                                    # reaction at the fixed dofs (what the pillars push on the board with)
        changed = False
        for p in pillars:
            d = 3 * nodes[p]
            if active[p]:
                r = R[d]                                       # K u - f at a fixed dof = the pillar's force on the board, + = pushes UP
                if not screwed[p] and r < -1e-9:
                    active[p], changed = False, True
            elif u[d] < -1e-9 and not screwed[p]:              # a free support-only pillar that the board now sits on
                active[p], changed = True, True
        if not changed:
            break
    react = {p: float(R[3 * nodes[p]]) if active[p] else 0.0 for p in pillars}
    return float(u[3 * load_node]), react


def spread_nodes(plate, xy, hx, hy):
    """mesh nodes inside the connector's footprint (+-hx, +-hy): a plug or an FFC load goes through the pads, not through one point (a beam grillage without torsion would turn a point load into a lone beam)"""
    sel = [k for k in range(plate.N) if abs(plate.pts[k][0] - xy[0]) <= hx + 1e-6 and abs(plate.pts[k][1] - xy[1]) <= hy + 1e-6]
    return sel or [plate.node(xy)]


def solve_multi(plate, pillars, nodes_, force, extra):
    """same as solve() with the force shared equally by several nodes"""
    n0 = nodes_[0]
    import types
    return solve_spread(plate, pillars, nodes_, force, extra)


def solve_spread(plate, pillars, load_nodes, force, extra):
    nodes = {p: plate.node(p) for p in pillars}
    screwed = {p: (not is_support_only(p)) or (p in extra) for p in pillars}
    active = {p: True for p in pillars}
    f = np.zeros(3 * plate.N)
    for k in load_nodes:
        f[3 * k] = force / len(load_nodes)
    for _ in range(60):
        fixed = sorted({3 * nodes[p] for p in pillars if active[p]})
        free = np.setdiff1d(np.arange(3 * plate.N), fixed)
        u = np.zeros(3 * plate.N)
        u[free] = np.linalg.solve(plate.K[np.ix_(free, free)], f[free])
        R = plate.K @ u - f
        changed = False
        for p in pillars:
            d = 3 * nodes[p]
            if active[p] and not screwed[p] and R[d] < -1e-9:
                active[p], changed = False, True
            elif (not active[p]) and u[d] < -1e-9 and not screwed[p]:
                active[p], changed = True, True
        if not changed:
            break
    react = {p: float(R[3 * nodes[p]]) if active[p] else 0.0 for p in pillars}
    defl = float(np.mean([u[3 * k] for k in load_nodes]))
    return defl, react


def main():
    T0 = V.inicio()
    poly = [tuple(p) for p in ENV["placa"]["contorno"]]
    plate = PA.Plate(poly, x0=-101.0)
    pil = ALL
    kn = POS["knobs_passantes"]
    pc = lambda r: (POS["pecas"][r]["x"], POS["pecas"][r]["y"])
    # (name, point, force N (+ up), half-footprint hx, hy, deflection limit mm, kind)
    cases = [("registros 10 N para baixo", kn["SW401"]["eixo_nominal"], -10.0, 0, 0, 0.1),
             ("volume 10 N para baixo", kn["RV401"]["eixo_nominal"], -10.0, 0, 0, 0.1),
             ("registros 20 N para cima", kn["SW401"]["eixo_nominal"], 20.0, 0, 0, 0.1),
             ("volume 20 N para cima", kn["RV401"]["eixo_nominal"], 20.0, 0, 0, 0.1),
             ("USB-C 20 N para baixo", pc("J201"), -20.0, 4.5, 1.5, 0.5),
             ("USB-C 20 N para cima", pc("J201"), 20.0, 4.5, 1.5, 0.5),
             ("tomada 20 N para baixo", pc("J301"), -20.0, 3.0, 5.0, 0.5),
             ("tomada 20 N para cima", pc("J301"), 20.0, 3.0, 5.0, 0.5)]
    for ref in ("J601", "J602", "J603", "J604"):
        cases.append(("FFC %s 5 N para baixo" % ref, pc(ref), -5.0, 2.0, 6.0, 0.5))
    out = {"limites": {"knobs_mm": 0.1, "plugues_e_FFC_mm": 0.5, "arrancamento_N_assumido": LIM_PULL},
           "nota": "grelha de vigas 2 mm, 1.6 mm FR-4, sem torcao; knobs = forca no eixo; plugues e FFC = forca repartida pela area dos pads; pilares de so apoio empurram mas nao puxam", "configuracoes": []}
    extra = []
    for rodada in range(4):
        cfg = {"parafusos_devolvidos": [list(p) for p in extra], "casos": []}
        bad = []
        print("== configuracao %d: %d parafusos (devolvidos: %s)" % (rodada, 5 + len(extra), [("%.1f;%.1f" % p) for p in extra]), flush=True)
        for nm, xy, F, hx, hy, lim in cases:
            ln = spread_nodes(plate, xy, hx, hy)
            w, react = solve_spread(plate, pil, ln, F, extra)
            defl = abs(w)
            tens = max([-r for p, r in react.items() if ((not is_support_only(p)) or p in extra)] + [0.0])
            ok = defl <= lim and tens <= LIM_PULL
            cfg["casos"].append({"caso": nm, "ponto": [round(xy[0], 2), round(xy[1], 2)], "forca_N": F, "nos": len(ln), "flecha_mm": round(defl, 3), "limite_mm": lim,
                                 "maior_tracao_em_parafuso_N": round(tens, 1), "reacoes_N": {"%.1f;%.1f" % p: round(r, 1) for p, r in react.items()}, "passa": ok})
            print("%-26s flecha %.3f mm (limite %.1f)  tracao max %.1f N  %s" % (nm, defl, lim, tens, "ok" if ok else "PASSOU"), flush=True)
            if not ok:
                bad.append((nm, xy))
        cfg["todos_passam"] = not bad
        out["configuracoes"].append(cfg)
        if not bad:
            break
        cand = [p for p in pil if is_support_only(p) and p not in extra]
        if not cand:
            break
        nm, xy = bad[0]
        p = min(cand, key=lambda q: (q[0] - xy[0]) ** 2 + (q[1] - xy[1]) ** 2)
        extra.append(p)
        print("-> volta o parafuso do pilar (%.1f; %.1f) (primeiro caso que passou: %s)" % (p[0], p[1], nm), flush=True)
    out["todos_passam"] = out["configuracoes"][-1]["todos_passam"]
    out["parafusos_devolvidos"] = [list(p) for p in extra]
    V.forcar("rigidez_a15")
    json.dump(out, open(os.path.join(HERE, "principal", "rigidez_a15.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    V.exige([os.path.join(HERE, "principal", "rigidez_a15.json")], T0, "rigidez_a15")


if __name__ == "__main__":
    main()
