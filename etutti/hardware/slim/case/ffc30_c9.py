"""eTutti Slim (C9 step 2b, R57SL): the 30 mm Molex Premo-Flex FFC (15266-0073) between each ruler and the main board.  numpy + scipy + matplotlib.

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/case/ffc30_c9.py   -> case/out/ffc30_c9.json, case/renders/k2e_ffc30.png

Side view (x-z) per row.  Rigid ends: 8 mm stiffener (PS-15266-001: 8.00 +-2.00), INS mm of it inside each connector (KH connector, depth 2.9: 2.5 ASSUMED), so each end
leaves its mouth straight and horizontal for stiffener - INS.  The free part (30 - 2 x stiffener) is solved as an elastic strip (minimum bending energy, fixed ends and
tangents) that may not cross the floor, the main board (bottom face 6.4) or the through-hole leads under the knobs.
"""
import json
import math
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle
from scipy.optimize import minimize

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import layout_slim as L  # noqa: E402
import verificacao as V  # noqa: E402

T_BODY, INS, STIFF, LEN = 0.27, 2.5, 8.0, 30.0
C_T = 1.6                                    # board thickness
RMIN = 10 * T_BODY                           # no static radius in the Molex drawing / spec: 10 x T (the spec's flex-life test uses R 10, its cold coiling R 1.5)
FLOOR, BOT, TOP = 1.2, 6.4, 8.0
MOUTH_DZ = 0.5                               # cable axis below the mounting face (connector 1.0 high)
Z_MAIN = BOT - MOUTH_DZ
USE_RECESS = True
Z_R = [b - MOUTH_DZ for b in L.RULER_BOT]
X_R = [x0 - L.U_KEY1 + 0.3 for x0 in L.ROW_X0]            # ruler J1 mouth (origin u 2.2, mouth 1.9 towards -x)
EDGE_C8 = [-26.75, -36.3, -26.75, -36.3]
MOUTH_C8 = [-27.195, -36.745, -27.195, -36.745]           # J601..J604 mouths of the present placement (posicao_principal.json)
MOUTH_NEW = list(L.FFC_MOUTH_X)                            # chosen (option a): 22.7 mouth to mouth on every row
CABLES = {"15266-0073": 0.27, "15166-0073": 0.12}           # insulated thickness (PS-15266-001, PS-15166-001)
EDGE_NEW = [-36.3, -36.3, -36.3, L.FFC_EDGE_ROW4]          # board edge in each row's lane (row 4: a notch)
# through-hole leads that cross a cable lane: (x0, x1) per row
PINS = {1: [(-44.2, -41.2), (-60.2, -57.2)], 3: [(-44.55, -42.85), (-59.05, -57.35)]}   # row 2: SW401 lugs; row 4: RV401 pins


def solve(a, za, b, zb, F, floor=FLOOR, roof=None, N=40):
    """strip of length F from (a, za) to (b, zb), heading +x at both ends; roof(x) = highest z allowed (None: free). Returns (x, z, rmin, feasible)."""
    h = F / N

    def pts(th):
        t = np.concatenate([[0.0], th, [0.0]])
        mid = (t[:-1] + t[1:]) / 2
        x = a + np.concatenate([[0.0], np.cumsum(h * np.cos(mid))])
        z = za + np.concatenate([[0.0], np.cumsum(h * np.sin(mid))])
        return x, z

    def energy(th):
        t = np.concatenate([[0.0], th, [0.0]])
        return float(np.sum(np.diff(t) ** 2) / h)

    def eq(th):
        x, z = pts(th)
        return np.array([x[-1] - b, z[-1] - zb])

    def ineq(th):
        x, z = pts(th)
        out = [z - (floor + T_BODY / 2 + 0.005)]
        if roof is not None:
            out.append(np.array([roof(xi) for xi in x]) - z)
        return np.concatenate(out)

    s = np.linspace(0, 1, N + 1)[1:-1]
    best = None
    for amp in (-1.6, -0.8, 0.3, 0.8, -2.4):
        g = amp * np.sin(2 * math.pi * s) + math.atan2(zb - za, max(b - a, 1.0)) * np.sin(math.pi * s)
        r = minimize(energy, g, method="SLSQP", constraints=[{"type": "eq", "fun": eq}, {"type": "ineq", "fun": ineq}], options={"maxiter": 400, "ftol": 1e-9})
        ok = np.max(np.abs(eq(r.x))) < 1e-3 and np.min(ineq(r.x)) > -2e-2
        if ok and (best is None or r.fun < best.fun):
            best = r
    if best is None:
        return None
    x, z = pts(best.x)
    t = np.concatenate([[0.0], best.x, [0.0]])
    k = np.abs(np.diff(t)) / h
    return x, z, 1 / max(k.max(), 1e-9), True


def roof_for(row, edge, pin_drop):
    """pin_drop: how far the leads stick out under the board (mm)"""
    def roof(x):
        z = 99.0
        if x <= edge:
            z = BOT - T_BODY / 2 - 0.05
        for x0, x1 in PINS.get(row, []):
            if x0 <= x <= x1:
                z = min(z, BOT - pin_drop - T_BODY / 2 - 0.05)
        return z
    return roof


def floor_of(row):
    return FLOOR - (L.FFC_FLOOR_RECESS[3] if row == 0 and USE_RECESS else 0.0)


def case_row(row, mouth, edge, pin_drop, stiff=STIFF, length=LEN):
    floor = floor_of(row)
    s = stiff - INS
    F = length - 2 * stiff
    a, b = mouth + s, X_R[row] - s
    za, zb = Z_MAIN, Z_R[row]
    res = {"vao_boca_a_boca": round(X_R[row] - mouth, 2), "dz": round(zb - za, 2), "trecho_reto_por_boca": round(s, 2), "flexivel": round(F, 2), "trecho_flexivel_em_x": round(b - a, 2)}
    # the rigid ends must not hit the leads either
    hit = []
    for x0, x1 in PINS.get(row, []):
        if (a > x0 + 1e-6 and mouth < x1) and za + T_BODY / 2 > BOT - pin_drop:
            hit.append(round(za + T_BODY / 2 - (BOT - pin_drop), 2))
    res["ponta_rigida_sobre_pino_mm"] = max(hit) if hit else 0.0
    chord = math.hypot(b - a, zb - za)
    if F < chord:
        res.update(fecha=False, motivo="cabo curto: faltam %.2f mm" % (chord - F))
        return res, None
    roof = roof_for(row, edge, pin_drop)
    sol = solve(a, za, b, zb, F, floor=floor, roof=roof)
    if sol is None:
        res.update(fecha=False, motivo="sem forma que respeite piso, placa e pinos")
        return res, None
    x, z, rmin, _ = sol
    pin_gap = min([BOT - pin_drop - (np.interp(px, x, z) + T_BODY / 2) for x0, x1 in PINS.get(row, []) for px in np.linspace(x0, x1, 7) if a <= px <= b] or [9.9])
    res.update(fecha=True, raio_min=round(float(rmin), 2), z_min=round(float(z.min() - T_BODY / 2), 2), z_max=round(float(z.max() + T_BODY / 2), 2),
               folga_piso=round(float(z.min() - T_BODY / 2 - floor), 2), folga_pinos=None if pin_gap > 9 else round(float(pin_gap), 2))
    xs = np.concatenate([[mouth - INS], [mouth], x, [X_R[row]], [X_R[row] + INS]])
    zs = np.concatenate([[za], [za], z, [zb], [zb]])
    return res, (xs, zs)


def draw(ax, row, mouth, edge, curve, res, title, pin_drop):
    ax.add_patch(Rectangle((-64, TOP - 1.6), edge + 64, 1.6, fc="#2e7d4f", alpha=0.55))                          # main board
    ax.add_patch(Rectangle((-64, FLOOR - 1.6), 52, 1.6, fc="#c9b99a"))                                            # floor
    if row == 0 and USE_RECESS:
        rx0, rx1, _, rd = L.FFC_FLOOR_RECESS
        ax.add_patch(Rectangle((rx0, FLOOR - rd), rx1 - rx0, rd, fc="white"))                                            # tray floor
    ax.add_patch(Rectangle((mouth - 2.9, BOT - 1.0), 2.9, 1.0, fc="#e8d9a8", ec="#555555"))                       # main connector
    xl = X_R[row] - 0.3
    ax.add_patch(Rectangle((xl, L.RULER_BOT[row]), 20, 1.2, fc="#2f6b3a", alpha=0.7))                             # ruler
    ax.add_patch(Rectangle((X_R[row], L.RULER_BOT[row] - 1.0), 2.9, 1.0, fc="#e8d9a8", ec="#555555"))
    for x0, x1 in PINS.get(row, []):
        ax.add_patch(Rectangle((x0, BOT - pin_drop), x1 - x0, pin_drop, fc="#c9a04a"))
    s = STIFF - INS
    if curve is not None:
        ax.plot(curve[0], curve[1], color="#d50000", lw=1.6)
    else:
        ax.plot([mouth - INS, mouth + s], [Z_MAIN, Z_MAIN], color="#d50000", lw=1.6)
        ax.plot([X_R[row] - s, X_R[row] + INS], [Z_R[row], Z_R[row]], color="#8e0000", lw=1.6)
    ax.plot([mouth, mouth + s], [Z_MAIN + 0.35, Z_MAIN + 0.35], color="#1565c0", lw=3)
    ax.plot([X_R[row] - s, X_R[row]], [Z_R[row] + 0.35, Z_R[row] + 0.35], color="#1565c0", lw=3)
    ax.set_xlim(-62, -12)
    ax.set_ylim(-0.6, 13.5)
    ax.set_aspect("equal")
    ax.set_title(title, fontsize=9)


def main():
    global T_BODY
    T0 = V.inicio()
    out = {"cabo": "Molex 15266-0073", "comprimento": LEN, "reforco": STIFF, "insercao_suposta": INS, "raio_min_10T": RMIN, "fileiras": []}
    fig, axs = plt.subplots(4, 2, figsize=(17, 13), dpi=120)
    for row in range(4):
        rec = {"fileira": row + 1}
        hoje, ch = case_row(row, MOUTH_C8[row], EDGE_C8[row], 2.0)
        rec["conectores_de_hoje"] = hoje
        curves = None
        for pin in (2.0, 1.0, 0.7):
            res, cur = case_row(row, MOUTH_NEW[row], EDGE_NEW[row], pin)
            rec["opcao_a_pinos_%.1fmm" % pin] = res
            if res.get("fecha") and pin == (0.7 if row == 3 else 1.0):
                curves = (res, cur, pin)
        tol = {}
        for length in (28.0, 30.0, 32.0):
            for stiff in (6.0, 8.0, 10.0):
                r, _ = case_row(row, MOUTH_NEW[row], EDGE_NEW[row], 0.7, stiff, length)
                tol["L%.0f_reforco%.0f" % (length, stiff)] = {k: r.get(k) for k in ("fecha", "motivo", "raio_min", "folga_piso", "folga_pinos", "ponta_rigida_sobre_pino_mm") if k in r}
        rec["tolerancias_opcao_a_pinos_0.7mm"] = tol
        out["fileiras"].append(rec)
        print(json.dumps({k: v for k, v in rec.items() if not k.startswith("tol")}, ensure_ascii=False))
        print("  tolerancias:", {k: (v.get("raio_min") if v.get("fecha") else v.get("motivo")) for k, v in tol.items()}, flush=True)
        draw(axs[row][0], row, MOUTH_C8[row], EDGE_C8[row], None, hoje, "fileira %d, J60%d onde esta hoje: vao %.2f, pontas rigidas de %.1f se cruzam (nao fecha)" % (row + 1, row + 1, hoje["vao_boca_a_boca"], STIFF - INS), 2.0)
        if curves:
            res, cur, pin = curves
            draw(axs[row][1], row, MOUTH_NEW[row], EDGE_NEW[row], cur, res, "fileira %d, opcao (a): vao %.2f, dz %+.1f, raio %.2f, folga ao piso %.2f, terminais a %.1f mm" % (row + 1, res["vao_boca_a_boca"], res["dz"], res["raio_min"], res["folga_piso"], pin), pin)
    fig.suptitle("Slim C9 2b: FFC Molex 30 mm (vista de lado, x-z, mm). Vermelho = cabo; azul = trecho reforcado fora do conector (reto); dourado = terminais das pecas dos knobs", fontsize=11)
    fig.tight_layout()
    png = os.path.join(HERE, "renders", "k2e_ffc30.png")
    fig.savefig(png)
    out["cabo_15166"] = []
    T_BODY = CABLES["15166-0073"]
    for row in range(4):
        rec = {"fileira": row + 1, "raio_min_10T": round(10 * T_BODY, 2)}
        for length in (28.0, 30.0, 32.0):
            for stiff in (6.0, 8.0, 10.0):
                r, _ = case_row(row, MOUTH_NEW[row], EDGE_NEW[row], 0.7, stiff, length)
                rec["L%.0f_reforco%.0f" % (length, stiff)] = {k: r.get(k) for k in ("fecha", "motivo", "raio_min", "folga_piso", "folga_pinos") if k in r}
        out["cabo_15166"].append(rec)
        print("15166 fileira", row + 1, {k: (v.get("raio_min") if v.get("fecha") else "nao") for k, v in rec.items() if k.startswith("L")}, flush=True)
    T_BODY = CABLES["15266-0073"]
    # 5 N on a J60x of the new places (FR-4 1.6, E 22 GPa, effective strip b = 10): simply supported between the posts of row 4 (span 18) and a cantilever of 9.4 (rows 1 and 3)
    ei = 22000.0 * 10.0 * C_T ** 3 / 12
    out["rigidez_5N_mm"] = {"apoiada_vao_18": round(5 * 18.0 ** 3 / (48 * ei), 4), "balanco_9p4": round(5 * 9.4 ** 3 / (3 * ei), 4), "conferencia_balanco_L10": round(5 * 10.0 ** 3 / (3 * ei), 4)}
    out["conectores_J60x"] = [{"ref": "J60%d" % (i + 1), "boca_x": MOUTH_NEW[i], "origem": [round(MOUTH_NEW[i] - 1.9, 2), round(L.ROW_Y[i], 3)], "rot": -90, "face": "baixo", "vao_boca_a_boca": round(X_R[i] - MOUTH_NEW[i], 2)} for i in range(4)]
    print(out["rigidez_5N_mm"], out["conectores_J60x"])
    p = os.path.join(HERE, "out", "ffc30_c9.json")
    json.dump(out, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    V.exige([p, png], T0, "ffc30_c9")


if __name__ == "__main__":
    main()
