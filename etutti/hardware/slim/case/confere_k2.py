"""eTutti Slim (C9 step 2 / K2): checks of the ENVELOPE (shell + tray against the parts whose place the envelope fixes). CadQuery.

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/case/confere_k2.py     (after case.py)  -> case/out/confere_k2.json

This is NOT the fit check of step 5: the small SMD parts and the FFC cables do not exist yet on a K2 board.  It checks: connectors (maker's STEPs), knob parts, J202, module,
battery, board outline and rulers against shell and tray (static), the vertical descent of the shell and the drop of the board into the tray, the plugs against the table, and
the pillars against the through-hole pads.
"""
import json
import math
import os
import sys

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import case as C  # noqa: E402
import ffc30_c9 as F  # noqa: E402
import layout_slim as L  # noqa: E402
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..")))
import verificacao as V  # noqa: E402

M = os.path.join(HERE, "..", "modelos")
ENV = json.load(open(os.path.join(HERE, "envelope_principal.json"), encoding="utf-8"))
TOL = 0.01                                   # mm3


def step(path):
    s = cq.importers.importStep(os.path.join(M, path)).solids().vals()
    return cq.Compound.makeCompound(s)


def mapped(shape, rows, t):
    """p' = rows . p + t (a proper rotation)"""
    from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
    from OCP.gp import gp_Trsf
    tr = gp_Trsf()
    tr.SetValues(rows[0][0], rows[0][1], rows[0][2], t[0], rows[1][0], rows[1][1], rows[1][2], t[1], rows[2][0], rows[2][1], rows[2][2], t[2])
    return cq.Shape.cast(BRepBuilderAPI_Transform(shape.wrapped, tr, True).Shape())


def bx(x0, y0, z0, x1, y1, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))


def cy(x, y, z0, z1, d):
    return cq.Solid.makeCylinder(d / 2, z1 - z0, cq.Vector(x, y, z0), cq.Vector(0, 0, 1))


def vol(a, b):
    r = a.intersect(b)
    return sum(s.Volume() for s in r.Solids())


def parts():
    """name -> list of solids"""
    P = {}
    poly = [tuple(p) for p in ENV["placa"]["contorno"]]
    board = cq.Workplane("XY").workplane(offset=C.BOARD_BOT).polyline(poly).close().extrude(C.BOARD_T).val()
    P["placa"] = [board]
    P["J201 USB-C"] = list(mapped(step("baixados/usbc_TYPE-C-31-M-12_C165948.step"), [[0, -1, 0], [-1, 0, 0], [0, 0, -1]], (C.MOUTH_X + 2.6, L.K2_USB_Y, C.BOARD_BOT)).Solids())
    P["J301 fone"] = list(mapped(step("baixados/jack_PJ-320A_XKB_C2884926.step"), [[0, 1, 0], [-1, 0, 0], [0, 0, 1]], (C.MOUTH_X + 7.1, L.K2_JACK_Y, C.JACK_AXIS_Z)).Solids())
    jx0, jy0, jx1, jy1 = L.K2_J202
    cx, cyy = (jx0 + jx1) / 2, (jy0 + jy1) / 2
    P["J202"] = list(mapped(step("baixados/jst_B2B-PH-K_J202_C131337.step"), [[0, -1, 0], [1, 0, 0], [0, 0, 1]], (cx - 0.6, cyy + 1.0, C.BOARD_BOT + C.BOARD_T)).Solids())
    P["J202 plugue"] = [bx(cx - 2.6, cyy - 4.0, C.BOARD_BOT + C.BOARD_T + 6.0, cx + 2.6, cyy + 4.0, C.BOARD_BOT + C.BOARD_T + 8.0)]
    zt = C.BOARD_BOT + C.BOARD_T
    rx, ry = C.REG
    P["SW401"] = [bx(rx - 8.1, ry - 8.0, zt, rx + 8.1, ry + 10.5, zt + 7.5), cy(rx, ry, zt + 7.5, C.BUSH_TOP, 9.0), cy(rx, ry, C.BUSH_TOP, C.SHAFT_TIP_Z, 6.0)]
    vx, vy = C.VOL
    pot = mapped(step("bourns_PRS11R/PRS11R-415F-Sxxxx.stp"), [[0, 1, 0], [-1, 0, 0], [0, 0, 1]], (vx, vy, zt + 6.8))
    cut = bx(vx - 20, vy - 20, C.SHAFT_TIP_Z, vx + 20, vy + 20, C.SHAFT_TIP_Z + 20)
    P["RV401"] = [s.cut(cut) if s.BoundingBox().zmax > C.SHAFT_TIP_Z else s for s in pot.Solids()]
    mx, my = L.K2_MOD
    hx, hy = mx + 4.0, my - 20.0
    P["modulo"] = [bx(mx - 11.35, my - 3.39, 2.2, mx + 11.34, my + 6.39, C.BOARD_BOT), bx(mx - 11.0, my - 20.0, 2.0, mx + 11.0, my + 2.0, 3.9),
                   cy(hx, hy, 3.9, C.BOARD_BOT, 4.0), cy(hx, hy, 1.25, 2.0, 4.5)]
    P["bateria"] = [bx(C.BATT_X0, C.BATT_Y0, C.FLOOR_TOP - C.RECESS[4], C.BATT_X0 + C.BATT[0], C.BATT_Y0 + C.BATT[1], C.FLOOR_TOP - C.RECESS[4] + C.BATT[2])]
    rul = []
    for r in range(4):
        x0 = L.ROW_X0[r] - L.U_KEY1
        rul.append(bx(x0, L.ROW_Y[r] - L.RULER_W / 2, L.RULER_BOT[r], x0 + L.RULER_L, L.ROW_Y[r] + L.RULER_W / 2, L.PCB_TOP[r]))
        rul.append(bx(x0 + L.GRADE_U0, L.ROW_Y[r] - L.GRADE_W / 2, L.GRADE_BOT[r], x0 + L.GRADE_U1, L.ROW_Y[r] + L.GRADE_W / 2, L.GRADE_BOT[r] + L.GRADE_T))
    P["reguas e grades"] = rul
    # D401: NOT a 3D model (none downloaded): a check volume from the datasheet's outline (dome, flange, formed leads)
    lx, ly, lz = C.MOUTH_X, L.K2_LED_Y, C.LED_AXIS_Z
    fx = lx + L.K2_LED_LEN
    dx = cq.Vector(1, 0, 0)
    led = [cq.Solid.makeCylinder(L.K2_LED_D / 2, L.K2_LED_LEN - L.K2_LED_FLANGE_T, cq.Vector(lx, ly, lz), dx),
           cq.Solid.makeCylinder(L.K2_LED_FLANGE_D / 2, L.K2_LED_FLANGE_T, cq.Vector(fx - L.K2_LED_FLANGE_T, ly, lz), dx)]
    for k in (-1, 0, 1):
        yk = ly + k * L.K2_LED_PITCH
        led += [bx(fx, yk - 0.25, lz - 0.25, fx + L.K2_LED_BEND + 0.25, yk + 0.25, lz + 0.25), bx(fx + L.K2_LED_BEND - 0.25, yk - 0.25, C.BOARD_BOT + C.BOARD_T, fx + L.K2_LED_BEND + 0.25, yk + 0.25, lz)]
    P["D401 LED (cotas)"] = led
    P["J601-J604"] = [bx(m - 2.9, y - 3.0, C.BOARD_BOT - 1.0, m, y + 3.0, C.BOARD_BOT) for m, y in zip(L.FFC_MOUTH_X, L.ROW_Y)]
    cabos = []
    for r in range(4):
        res, cur = F.case_row(r, L.FFC_MOUTH_X[r], F.EDGE_NEW[r], 0.7 if r == 3 else 1.0)
        if not res.get("fecha"):
            V.falha("cabo da fileira %d nao fecha: %s" % (r + 1, res.get("motivo")))
        pts = [(float(x), float(z)) for x, z in zip(*cur)]
        pts = [p for i, p in enumerate(pts) if i == 0 or math.dist(p, pts[i - 1]) > 1e-3]
        h = F.T_BODY / 2
        for (xa, za), (xb, zb) in zip(pts, pts[1:]):
            ln = math.hypot(xb - xa, zb - za)
            nx, nz = -(zb - za) / ln * h, (xb - xa) / ln * h
            quad = [(xa + nx, za + nz), (xb + nx, zb + nz), (xb - nx, zb - nz), (xa - nx, za - nz)]
            cabos.append(cq.Workplane("XZ").workplane(offset=-(L.ROW_Y[r] + 2.25)).polyline(quad).close().extrude(4.5).val())
    P["cabos FFC"] = cabos
    return P


def column(solid, up):
    """the space a part crosses when the other side moves vertically onto it: the part plus its bounding box from mid height down (shell coming from above) or up (part dropped in)"""
    b = solid.BoundingBox()
    zc = (b.zmin + b.zmax) / 2
    if up:
        return [solid, bx(b.xmin, b.ymin, zc, b.xmax, b.ymax, 60.0)]
    return [solid, bx(b.xmin, b.ymin, -3.0, b.xmax, b.ymax, zc)]


def usb_column(up):
    """the USB-C shell is rounded: its own section swept vertically (rounded rectangle), not its box"""
    f = C.USB_FRAME
    w, h, r = L.K2_USB_W / 2, L.K2_USB_H, L.K2_USB_R
    x0, x1 = C.MOUTH_X, C.MOUTH_X + 7.3
    y = L.K2_USB_Y
    rr = C.xprism_round(y - w, y + w, C.USB_Z0, C.USB_Z0 + h, r, x0, x1).val()
    zc = C.USB_Z0 + h / 2
    return [rr, bx(x0, y - w, zc, x1, y + w, 60.0) if up else bx(x0, y - w, -3.0, x1, y + w, zc)]


def poly_column(z0, z1):
    """the board's own outline swept vertically (not its bounding box)"""
    poly = [tuple(p) for p in ENV["placa"]["contorno"]]
    return [cq.Workplane("XY").workplane(offset=z0).polyline(poly).close().extrude(z1 - z0).val()]


def jack_column(up):
    """the jack is a box body plus a D5 nose: each swept on its own"""
    jx = C.MOUTH_X + L.K2_JACK_ORIGIN
    y, z = L.K2_JACK_Y, C.JACK_AXIS_Z
    w, ln, h = L.K2_JACK_BODY
    nose = cq.Solid.makeCylinder(L.K2_JACK_NOSE_D / 2, L.K2_JACK_NOSE_L, cq.Vector(C.MOUTH_X, y, z), cq.Vector(1, 0, 0))
    a, b = (z, 60.0) if up else (-3.0, z)
    return [nose, bx(jx - L.K2_JACK_NOSE_L, y - L.K2_JACK_NOSE_D / 2, a, jx, y + L.K2_JACK_NOSE_D / 2, b),
            bx(jx, y - w / 2, C.BOARD_BOT + C.BOARD_T, jx + ln, y + w / 2, 60.0) if up else bx(jx, y - w / 2, -3.0, jx + ln, y + w / 2, C.BOARD_BOT + C.BOARD_T + h)]


def sweep(name, sl, up):
    if name == "J201 USB-C":
        return usb_column(up)
    if name == "J301 fone":
        return jack_column(up)
    if name == "placa":
        return poly_column(C.BOARD_BOT, 60.0) if up else poly_column(-3.0, C.BOARD_BOT + C.BOARD_T)
    return [c for s in sl for c in column(s, up)]


def pads():
    """through-hole pads that stick out under the board: (ref, x, y, half x, half y)"""
    out = []
    rx, ry = C.REG
    for dx in (-5, -2.5, 0, 2.5, 5):
        for dy in (-9.15, 9.15):
            out.append(("SW401", rx + dx, ry + dy, 0.8, 0.8))
    out += [("SW401", rx - 8, ry + 1.1, 1.5, 1.5), ("SW401", rx + 8, ry + 1.1, 1.5, 1.5)]
    vx, vy = C.VOL
    out += [("RV401", vx - 7.5, vy + d, 0.85, 0.85) for d in (-2.5, 0, 2.5)] + [("RV401", vx + 7.0, vy + d, 0.85, 0.85) for d in (-2.5, 2.5)]
    out += [("RV401", vx, vy + d, 1.8, 1.4) for d in (-4.65, 4.65)]
    jx = C.MOUTH_X + L.K2_JACK_ORIGIN
    out += [("J301", jx + u, L.K2_JACK_Y + v, 1.1, 0.6) for u, v in ((3.2, 2.4), (3.2, -2.4), (6.2, 2.4), (6.2, -2.4), (10.2, 2.4), (10.2, -2.4), (11.2, 2.4), (11.2, -2.4))]
    out += [("D401", C.MOUTH_X + L.K2_LED_LEN + L.K2_LED_BEND, L.K2_LED_Y + k * L.K2_LED_PITCH, 0.8, 0.9) for k in (-1, 0, 1)]
    jx0, jy0, jx1, jy1 = L.K2_J202
    out += [("J202", (jx0 + jx1) / 2, (jy0 + jy1) / 2 + d, 0.9, 0.9) for d in (-1.0, 1.0)]
    ux = C.MOUTH_X + L.K2_USB_ORIGIN
    out += [("J201", ux - 1.05, L.K2_USB_Y + d, 0.8, 0.5) for d in (-4.32, 4.32)] + [("J201", ux + 3.13, L.K2_USB_Y + d, 1.05, 0.5) for d in (-4.32, 4.32)]
    return out


def main():
    T0 = V.inicio()
    shell = cq.importers.importStep(os.path.join(C.OUT, "tampo.step")).val()
    tray = cq.importers.importStep(os.path.join(C.OUT, "base.step")).val()
    P = parts()
    res = {"interferencia_estatica_mm3": {}, "descida_da_casca_mm3": {}, "placa_entrando_na_bandeja_mm3": {}, "folga_minima_mm": {}}
    bad = []
    res["casca_x_bandeja_mm3"] = round(vol(shell, tray), 4)
    if res["casca_x_bandeja_mm3"] > TOL:
        bad.append("casca x bandeja %.3f" % res["casca_x_bandeja_mm3"])
    for name, sl in P.items():
        a = sum(vol(shell, s) for s in sl)
        b = sum(vol(tray, s) for s in sl)
        res["interferencia_estatica_mm3"][name] = {"casca": round(a, 4), "bandeja": round(b, 4)}
        if a > TOL or b > TOL:
            bad.append("%s: casca %.3f bandeja %.3f" % (name, a, b))
        cols_d = [] if name == "cabos FFC" else sweep(name, sl, False)      # the cables hang from the connectors before the shell comes down
        d = sum(vol(shell, c) for c in cols_d)
        res["descida_da_casca_mm3"][name] = round(d, 4)
        if d > TOL:
            bad.append("descida da casca sobre %s: %.3f mm3" % (name, d))
        if name not in ("bateria", "reguas e grades", "SW401", "RV401", "J202 plugue", "cabos FFC"):
            cols_u = sweep(name, sl, True)
            u = sum(vol(tray, c) for c in cols_u)
            res["placa_entrando_na_bandeja_mm3"][name] = round(u, 4)
            if u > TOL:
                bad.append("%s nao entra na bandeja: %.3f mm3" % (name, u))
        res["folga_minima_mm"][name] = {"casca": round(min(shell.distance(s) for s in sl), 3), "bandeja": round(min(tray.distance(s) for s in sl), 3)}
        print("%-16s estatica %s | descida %.4f | folga %s" % (name, res["interferencia_estatica_mm3"][name], d, res["folga_minima_mm"][name]), flush=True)
    feet_z = C.Z_BOT + C.FOOT_RECESS[1] - C.TUNE_FOOT_H
    res["mesa_z"] = round(feet_z, 2)
    res["plugue_usb_capa_10x5_a_mesa_mm"] = round((C.USB_Z0 + C.USB_Z1) / 2 - 2.5 - feet_z, 2)
    res["colar_fone_d8_a_mesa_mm"] = round(C.JACK_AXIS_Z - 4.0 - feet_z, 2)
    res["plugues_y"] = {"usb_capa": [L.K2_USB_Y - 5, L.K2_USB_Y + 5], "fone_colar": [L.K2_JACK_Y - 4, L.K2_JACK_Y + 4], "parede_plana_ate_y": C.BACK - C.CORNER_R,
                        "led_moldura": [L.K2_LED_Y - C.LED_HOLE_D / 2, L.K2_LED_Y + C.LED_HOLE_D / 2]}
    dz = (C.JACK_AXIS_Z - (C.USB_Z0 + C.USB_Z1) / 2) - 2.5
    res["colar_fone_a_capa_usb_mm"] = round(math.hypot(max(abs(L.K2_USB_Y - L.K2_JACK_Y) - 5.0, 0), max(dz, 0)) - 4.0, 2)
    res["parede_entre_molduras_mm"] = round(C.USB_FRAME["y0"] - (L.K2_JACK_Y + C.JACK_D / 2), 2)
    res["parede_entre_alivio_usb_e_furo_fone_mm"] = round(L.K2_USB_Y - C.USB_POCKET_HALF - (L.K2_JACK_Y + C.JACK_D / 2), 2)
    res["moldura_led_a_moldura_usb_mm"] = round(L.K2_LED_Y - C.LED_HOLE_D / 2 - C.USB_FRAME["y1"], 2)
    res["capa_usb_a_moldura_led_mm"] = round(L.K2_LED_Y - C.LED_HOLE_D / 2 - (L.K2_USB_Y + 5.0), 2)
    res["led_frente_atras_da_face_mm"] = round(C.MOUTH_X - C.LEFT, 2)
    res["fone_corpo_a_parede_da_baia_mm"] = round(L.K2_JACK_Y - L.K2_JACK_BODY[0] / 2 - (C.BAY[3] + 1.2), 2)
    if res["colar_fone_a_capa_usb_mm"] < 0.5 or res["parede_entre_alivio_usb_e_furo_fone_mm"] < 0.7:
        bad.append("plugues ou molduras apertados: %s / %s" % (res["colar_fone_a_capa_usb_mm"], res["parede_entre_alivio_usb_e_furo_fone_mm"]))
    worst = []
    D = {(p[0], p[1]): p[2] for p in ENV["pilares"]["d_por_ponto"]}
    for (px, py), d in D.items():
        for ref, x, y, hx, hy in pads():
            gap = math.hypot(max(abs(px - x) - hx, 0), max(abs(py - y) - hy, 0)) - d / 2
            worst.append((round(gap, 2), ref, [px, py]))
    worst.sort(key=lambda t: t[0])
    res["pilar_a_pad_passante_mm_menores"] = worst[:6]
    if worst[0][0] < 0.3:
        bad.append("pilar perto demais de pad passante: %s" % (worst[0],))
    mx, my = L.K2_MOD
    card = (mx - 11.0, my - 20.0, mx + 11.0, my + 2.0)
    jc = (mx - 11.35, my - 3.39, mx + 11.34, my + 6.39)
    tht = [(ref, x, y, hx, hy) for ref, x, y, hx, hy in pads()]
    res["pads_passantes_sob_modulo"] = [t[0] for t in tht for r in (card, jc) if r[0] - t[3] < t[1] < r[2] + t[3] and r[1] - t[4] < t[2] < r[3] + t[4]]
    res["modulo_a_fone_corpo_mm"] = round(jc[0] - (C.MOUTH_X + L.K2_JACK_ORIGIN + L.K2_JACK_BODY[1]), 2)
    res["modulo_a_usb_corpo_mm"] = round(jc[0] - (C.MOUTH_X + 7.3), 2)
    res["pilar_a_modulo_mm"] = round(min(math.hypot(max(r[0] - px, px - r[2], 0), max(r[1] - py, py - r[3], 0)) - d / 2 for (px, py), d in D.items() for r in (card, jc)), 2)
    if res["pads_passantes_sob_modulo"] or res["pilar_a_modulo_mm"] < 0.0:
        bad.append("modulo em conflito: %s, pilar %.2f" % (res["pads_passantes_sob_modulo"], res["pilar_a_modulo_mm"]))
    res["problemas"] = bad
    out = os.path.join(C.OUT, "confere_k2.json")
    json.dump(res, open(out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    for k in ("casca_x_bandeja_mm3", "placa_entrando_na_bandeja_mm3", "mesa_z", "plugue_usb_capa_10x5_a_mesa_mm", "colar_fone_d8_a_mesa_mm", "pilar_a_pad_passante_mm_menores",
              "pads_passantes_sob_modulo", "colar_fone_a_capa_usb_mm", "parede_entre_molduras_mm", "parede_entre_alivio_usb_e_furo_fone_mm", "moldura_led_a_moldura_usb_mm", "capa_usb_a_moldura_led_mm", "led_frente_atras_da_face_mm", "fone_corpo_a_parede_da_baia_mm", "modulo_a_fone_corpo_mm", "modulo_a_usb_corpo_mm", "pilar_a_modulo_mm"):
        print(k, res[k])
    print("PROBLEMAS:", bad or "nenhum")
    V.exige([out], T0, "confere_k2")
    if bad:
        sys.exit(1)


if __name__ == "__main__":
    main()
