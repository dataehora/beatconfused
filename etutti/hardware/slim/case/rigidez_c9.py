"""eTutti Slim (SPEC R58SL §8.39 item 5, session C9): the stiffness criteria on the K2 layout, with the placed board.

  * keys: 3 N on one key <= 0.1 mm and a chord of 5 <= 0.3 mm, on the table (17 feet): case/bandeja_a16.py's tray grillage (configuration P3 = the applied model);
  * volume push (on/off), 5.9 N typical / 8.8 N worst (Bourns PRS11R 600 +/- 300 gf): board on its pillars (pcb/rigidez_a14.py's solver, one-way supports) and the tray under
    the loaded pillars (rigidez_c8's method); limit 0.1 mm each;
  * plugs pulled with 20 N (USB-C, headphone), up and down, limit 0.5 mm; FFC connectors with 5 N, limit 0.5 mm.  Board alone: the 0.2 frames of the wall are not counted.
Formula checks, every run: the board's grillage against F L^3 / 48 E I on a simply supported strip; the tray's own checks (strip, one foot = F / k, sum of reactions).

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/case/rigidez_c9.py     -> case/out/rigidez_c9.json
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SL = os.path.dirname(HERE)
sys.path[:0] = [HERE, SL, os.path.join(SL, "pcb")]
import bandeja_a16 as B  # noqa: E402
import pilares_a8 as PA  # noqa: E402
import rigidez_a14 as R  # noqa: E402
import verificacao as V  # noqa: E402

POS, ENV = R.POS, R.ENV
OUT = os.path.join(HERE, "out", "rigidez_c9.json")


def board_formula_check():
    L_, h = 40.0, 2.0
    pl = PA.Plate([(0.0, -9.0), (L_, -9.0), (L_, -7.0), (0.0, -7.0)], x0=0.0)
    ends = [pl.node((x, y)) for x in (0.0, L_) for y in (-9.0, -7.0)]
    mids = [pl.node((L_ / 2, y)) for y in (-9.0, -7.0)]
    f = np.zeros(3 * pl.N)
    for n in mids:
        f[3 * n] = -5.0
    free = np.setdiff1d(np.arange(3 * pl.N), [3 * n for n in ends])
    u = np.zeros(3 * pl.N)
    u[free] = np.linalg.solve(pl.K[np.ix_(free, free)], f[free])
    react = sum((pl.K @ u - f)[3 * n] for n in ends)
    model = -float(u[3 * mids[0]])
    formula = 10.0 * L_ ** 3 / (48 * PA.E_PCB * 2 * (h * PA.T_PCB ** 3 / 12))
    if abs(model / formula - 1) > 0.01 or abs(react - 10.0) > 1e-6:
        V.falha("placa x formula: %.4f x %.4f, reacoes %.3f" % (model, formula, react))
    return {"caso": "viga biapoiada 40 mm, 10 N no meio (2 vigas de 2 x 1,6 FR-4)", "modelo_mm": round(model, 4), "formula_FL3_48EI_mm": round(formula, 4), "soma_reacoes_N": round(float(react), 4)}


def pad_nodes(plate, ref):
    return sorted({plate.node((p["x"], p["y"])) for p in POS["pads"] if p["ref"] == ref})


def main():
    T0 = V.inicio()
    out = {"revisao": "R58SL/C9 (K2)", "placa_formula": board_formula_check(), "bandeja_formulas": B.self_checks()}
    print(json.dumps({k: out[k] for k in ("placa_formula", "bandeja_formulas")}), flush=True)
    pil = [tuple(p) for p in POS["pilares"]["usados"]]
    plate = PA.Plate([tuple(p) for p in POS["placa"]["contorno"]], x0=-104.0)
    for p in pil:
        if np.hypot(*(plate.pts[plate.node(p)] - np.array(p))) > 2.0:
            V.falha("pilar fora da malha da placa: %s" % (p,))
    vol = tuple(POS["knobs_passantes"]["RV401"]["eixo_nominal"])
    reg = tuple(POS["knobs_passantes"]["SW401"]["eixo_nominal"])
    cases = [("volume 5,9 N para baixo", [plate.node(vol)], -600 * 9.80665e-3, 0.1), ("volume 8,8 N para baixo", [plate.node(vol)], -900 * 9.80665e-3, 0.1),
             ("registros 10 N para baixo (extra)", [plate.node(reg)], -10.0, 0.1)]
    for ref, nome in (("J201", "USB-C"), ("J301", "fone")):
        for s, d in ((-1, "baixo"), (1, "cima")):
            cases.append(("%s 20 N para %s" % (nome, d), pad_nodes(plate, ref), s * 20.0, 0.5))
    for ref in ("J601", "J602", "J603", "J604"):
        cases.append(("FFC %s 5 N para baixo" % ref, pad_nodes(plate, ref), -5.0, 0.5))
    out["placa"] = []
    reactions = {}
    for nome, nodes, F, lim in cases:
        w, react = R.solve_spread(plate, pil, nodes, F, [])
        if abs(sum(react.values()) + F) > 1e-3 * abs(F):
            V.falha("%s: equilibrio %.4f x %.4f" % (nome, sum(react.values()), F))
        if F < 0 and w >= 0 or F > 0 and w <= 0:
            V.falha("%s: o ponto carregado anda contra a forca (%.4f): erro de sinal" % (nome, w))
        tens = max([-r for p, r in react.items() if not R.is_support_only(p)] + [0.0])
        reactions[nome] = react
        row = {"caso": nome, "forca_N": round(F, 2), "nos": len(nodes), "flecha_mm": round(abs(w), 3), "limite_mm": lim, "maior_tracao_em_parafuso_N": round(tens, 1),
               "passa": bool(abs(w) <= lim)}
        out["placa"].append(row)
        print(row, flush=True)
    # tray: keys (P3 = the applied model)
    spec = B.configs()["P3"]
    M = B.build(spec["cfg"])
    if len(spec["feet"]) != 17:
        V.falha("o modelo tem %d pes, nao 17" % len(spec["feet"]))
    out["teclas_3N"] = {}
    for k in ("P3", "P3m"):
        r = B.run_config(k, B.configs()[k])
        out["teclas_3N"][k] = r
        print(k, json.dumps(r, ensure_ascii=False), flush=True)
    # tray under the pillars loaded by the volume push
    sup = {"mesa_17_pes": [(B.node(M, p), B.K_FOOT) for p in spec["feet"]], "mesa_pes_macios_75": [(B.node(M, p), 75.0) for p in spec["feet"]],
           "colo_perimetro": [(s, B.K_EDGE) for s in B.perimeter_nodes(M)]}
    solvers = {k: B.solver(M, v) for k, v in sup.items()}
    out["aperto_do_volume"] = {}
    for nome in ("volume 5,9 N para baixo", "volume 8,8 N para baixo"):
        f = np.zeros(3 * M["N"])
        loaded = []
        for p, r in reactions[nome].items():
            if abs(r) < 1e-6:
                continue
            n = B.node(M, p)
            if np.hypot(*(M["pts"][n] - np.array(p))) > B.H:
                V.falha("pilar fora da malha da bandeja: %s" % (p,))
            f[3 * n] -= r
            loaded.append((n, p, r))
        tray = {}
        for k, sol in solvers.items():
            wt = sol(f)[0]
            tray[k] = round(float(max(-wt[n] for n, _, _ in loaded)), 4)
        board = [c for c in out["placa"] if c["caso"] == nome][0]["flecha_mm"]
        out["aperto_do_volume"][nome] = {"placa_mm": board, "bandeja_nos_pilares_mm": tray, "pilares": {"%.1f;%.1f" % p: round(r, 2) for _, p, r in loaded},
                                         "soma_no_knob_mesa_mm": round(board + tray["mesa_17_pes"], 4), "passa": bool(board <= 0.1 and max(tray["mesa_17_pes"], tray["mesa_pes_macios_75"]) <= 0.1)}
        print(nome, out["aperto_do_volume"][nome], flush=True)
    V.forcar("rigidez_c9")
    json.dump(out, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    V.exige([OUT], T0, "rigidez_c9")


if __name__ == "__main__":
    main()
