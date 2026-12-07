"""eTutti Slim (SPEC R47SL §8.35 item 5, session C5): displacement when the volume knob is PRESSED (on/off = held for 3 s), with the tray on its 15 feet.

Force: Bourns PRS11R datasheet (https://www.bourns.com/docs/Product-Datasheets/prs11r.pdf), "Switch Actuation Force 600 +/- 300 gf", travel 0.5 +/- 0.4 mm: 5.9 N typical, 8.8 N worst.
Two parts in series: (1) the main board bending between its pillars (pcb/rigidez_a15.py's grillage and one-way pillars); (2) the tray on the feet, loaded at the pillar positions with the
reactions of (1) (case/bandeja_a16.py's grillage, configuration P3 = the applied model; also with 75 N/mm feet and resting on the lap).  Total at the knob = (1) + the largest tray
displacement under a loaded pillar (upper bound).  The tray is modelled ALONE: the shell, tied to it by the T / T+P screws, is not counted, so the real figure is smaller.  Criterion proposed: the keys' one (tray <= 0.1 mm with one key) and the knobs' board limit already used (<= 0.1 mm).

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/rodar_verificado.py --arquivos etutti/hardware/slim/case/out/rigidez_knob_c5.json -- "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/case/rigidez_knob_c5.py
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SL = os.path.dirname(HERE)
sys.path[:0] = [HERE, SL, os.path.join(SL, "pcb")]
import bandeja_a16 as B  # noqa: E402
import rigidez_a15 as R  # noqa: E402
import verificacao as V  # noqa: E402

FORCES = {"tipica_600gf": 600 * 9.80665e-3, "maxima_900gf": 900 * 9.80665e-3}
LIM_BOARD, LIM_TRAY = 0.1, 0.1


def main():
    T0 = V.inicio()
    axis = R.POS["knobs_passantes"]["RV401"]["eixo_nominal"]
    plate = R.PA.Plate([tuple(p) for p in R.ENV["placa"]["contorno"]], x0=-101.0)
    spec = B.configs()["P3"]
    M = B.build(spec["cfg"])
    nfeet = len(spec["feet"])
    if nfeet != 15:
        V.falha("o modelo tem %d pes, nao 15" % nfeet)
    supports = {
        "mesa_15_pes": [(B.node(M, p), B.K_FOOT) for p in spec["feet"]],
        "mesa_15_pes_macios_75": [(B.node(M, p), 75.0) for p in spec["feet"]],
        "colo_perimetro": [(s, B.K_EDGE) for s in B.perimeter_nodes(M)],
    }
    solvers = {k: B.solver(M, v) for k, v in supports.items()}
    out = {"forca_fonte": "Bourns PRS11R: Switch Actuation Force 600 +/- 300 gf, travel 0.5 +/- 0.4 mm", "eixo_do_volume": [round(v, 2) for v in axis],
           "n_pes": nfeet, "nota": "limite superior: bandeja sozinha, sem a casca presa pelos parafusos", "limites_mm": {"placa": LIM_BOARD, "bandeja": LIM_TRAY}, "casos": {}}
    for name, F in FORCES.items():
        w, react = R.solve_spread(plate, R.ALL, [plate.node(axis)], -F, [])
        board = abs(w)
        total_r = sum(react.values())
        if abs(total_r - F) > 1e-3 * F:
            V.falha("equilibrio da placa: %.4f x %.4f" % (total_r, F))
        f = np.zeros(3 * M["N"])
        loaded = []
        for p, r in react.items():
            if abs(r) < 1e-6:
                continue
            n = B.node(M, p)
            if np.hypot(*(M["pts"][n] - np.array(p))) > B.H:
                V.falha("pilar fora da malha da bandeja: %s" % (p,))
            f[3 * n] -= r
            loaded.append(n)
        tray = {}
        for k, sol in solvers.items():
            wt = sol(f)[0]
            tray[k] = round(float(max(-wt[n] for n in loaded)), 4)
        worst_tray = max(tray.values())
        out["casos"][name] = {"forca_N": round(F, 2), "placa_no_eixo_mm": round(board, 4), "bandeja_nos_pilares_mm": tray,
                              "total_pior_mm": round(board + worst_tray, 4), "total_mesa_mm": round(board + tray["mesa_15_pes"], 4),
                              "passa": bool(board <= LIM_BOARD and worst_tray <= LIM_TRAY)}
        print(name, json.dumps(out["casos"][name]), flush=True)
        if name == "maxima_900gf":                 # options (NOT applied): extra feet under the pillars that carry the push
            big = sorted(react, key=lambda p: -react[p])[:2]
            out["opcoes_NAO_aplicadas_900gf"] = {}
            for lab, extra in (("1_pe_no_eixo_do_volume", [tuple(axis)]), ("2_pes_sob_os_2_pilares_mais_carregados", big)):
                res = {}
                for k, kf in (("mesa_mm", B.K_FOOT), ("mesa_pes_75_mm", 75.0)):
                    wt = B.solver(M, [(B.node(M, p), kf) for p in list(spec["feet"]) + extra])(f)[0]
                    res[k] = round(float(max(-wt[n] for n in loaded)), 4)
                res["pontos"] = [[round(a, 2), round(b, 2)] for a, b in extra]
                out["opcoes_NAO_aplicadas_900gf"][lab] = res
                print(lab, json.dumps(res), flush=True)
    V.forcar("rigidez_knob_c5")
    p = os.path.join(HERE, "out", "rigidez_knob_c5.json")
    json.dump(out, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    V.exige([p], T0, "rigidez_knob_c5")


if __name__ == "__main__":
    main()
