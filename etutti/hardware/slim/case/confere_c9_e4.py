"""eTutti Slim C9 step 4 (SPEC 8.39): checks of the K2 case against the PLACED main board (electronics' pcb/principal/posicao_principal.json). CadQuery.

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/case/confere_c9_e4.py     (after case.py and posiciona_principal.py)  -> case/out/confere_c9_e4.json

Sources of each number: maker's STEPs (USB-C, PJ-320A, J202, PRS11R, Wurth standoff), the datasheet's outline (D401: no 3D), the board's placement (positions, holes,
courtyards) with electronics' part heights (altura_mm: the parts other than the above are boxes courtyard x height, so their gaps are lower bounds).  Lead protrusion under
the board: 2.0 mm assumed (RV401 switch pins: 0.7 after the trim that waits for J's OK); lead section: the drill diameter (upper bound).
"""
import json
import os
import sys

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import case as C  # noqa: E402
import confere_k2 as K  # noqa: E402
import layout_slim as L  # noqa: E402
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..")))
import verificacao as V  # noqa: E402

OUT = os.path.join(HERE, "out", "confere_c9_e4.json")
PL = json.load(open(os.path.join(HERE, "..", "pcb", "principal", "posicao_principal.json"), encoding="utf-8"))
TOP = C.BOARD_BOT + C.BOARD_T
LEAD = 2.0


def dist(a, b):
    return float(a.distance(b))


def nose():
    """the PJ-320A's nose read from the STEP: cylinders on the jack's axis (instrument x) in front of the body face"""
    s = K.P_JACK
    bb = s.BoundingBox()
    cyl = []
    for f in s.Faces():
        if f.geomType() != "CYLINDER":
            continue
        g = f._geomAdaptor().Cylinder()
        ax = g.Axis().Direction()
        o = g.Location()
        fb = f.BoundingBox()
        if abs(ax.X()) > 0.99 and abs(o.Y() - L.K2_JACK_Y) < 0.05 and abs(o.Z() - C.JACK_AXIS_Z) < 0.05 and fb.xmin < C.MOUTH_X + L.K2_JACK_ORIGIN - 0.05:
            cyl.append((round(2 * g.Radius(), 3), round(fb.xmin, 3), round(fb.xmax, 3)))
    front = s.intersect(K.bx(bb.xmin - 1, L.K2_JACK_Y - 10, TOP - 1, C.MOUTH_X + L.K2_JACK_ORIGIN - 0.02, L.K2_JACK_Y + 10, TOP + 10))
    fbb = cq.Compound.makeCompound(front.Solids()).BoundingBox()
    return {"cilindros_no_eixo_d_x0_x1": sorted(set(cyl)), "frente_do_step_x": round(bb.xmin, 3), "bico_saliencia_mm": round(C.MOUTH_X + L.K2_JACK_ORIGIN - bb.xmin, 3),
            "bico_d_maximo_mm": round(max(fbb.ylen, fbb.zlen), 3), "atras_da_face_de_fora_mm": round(bb.xmin - C.LEFT, 3)}


def main():
    t0 = V.inicio()
    lid = cq.importers.importStep(os.path.join(HERE, "out", "tampo.step")).val()
    tray = cq.importers.importStep(os.path.join(HERE, "out", "base.step")).val()
    b0, b1 = lid.BoundingBox(), tray.BoundingBox()          # no mirroring in this project: file frame = instrument frame
    res = {"quadro_solidos": {"tampo_y": [round(b0.ymin, 2), round(b0.ymax, 2)], "base_y": [round(b1.ymin, 2), round(b1.ymax, 2)]}}
    P = K.parts()
    K.P_JACK = cq.Compound.makeCompound(P["J301 fone"])
    res["bico"] = nose()
    res["moldura_fone_d"] = C.JACK_D
    res["bico_folga_radial_mm"] = round((C.JACK_D - res["bico"]["bico_d_maximo_mm"]) / 2, 3)
    ub = cq.Compound.makeCompound(P["J201 USB-C"]).BoundingBox()
    f = C.USB_FRAME
    res["usb"] = {"step_boca_x": round(ub.xmin, 3), "atras_da_face_de_fora_mm": round(ub.xmin - C.LEFT, 3), "step_largura_y": round(ub.ylen, 3), "moldura_y": round(f["y1"] - f["y0"], 3),
                  "moldura_z": round(f["z1"] - f["z0"], 3)}
    # catalogue plugs against the mouths: overmold 10 x 5 (USB-C), collar D8 x 14 (3.5 mm)
    cap = K.bx(C.LEFT - 25, L.K2_USB_Y - 5, C.USB_Z0 + L.K2_USB_H / 2 - 2.5, C.LEFT, L.K2_USB_Y + 5, C.USB_Z0 + L.K2_USB_H / 2 + 2.5)
    col = cq.Solid.makeCylinder(4.0, 14.0, cq.Vector(C.LEFT - 14.0, L.K2_JACK_Y, C.JACK_AXIS_Z), cq.Vector(1, 0, 0))
    led_face = cq.Solid.makeCylinder(L.K2_LED_D / 2, 25.0, cq.Vector(C.LEFT - 25.0, L.K2_LED_Y, C.LED_AXIS_Z), cq.Vector(1, 0, 0))
    res["plugues"] = {"capa_10x5_x_casca_mm3": round(K.vol(cap, lid) + K.vol(cap, tray), 3), "colar_d8_x_casca_mm3": round(K.vol(col, lid) + K.vol(col, tray), 3),
                      "capa_a_colar_mm": round(dist(cap, col), 3), "capa_a_linha_de_luz_do_LED_mm": round(dist(cap, led_face), 3), "colar_a_linha_de_luz_do_LED_mm": round(dist(col, led_face), 3),
                      "mesa_z": -1.9, "capa_a_mesa_mm": round(cap.BoundingBox().zmin + 1.9, 2), "colar_a_mesa_mm": round(col.BoundingBox().zmin + 1.9, 2),
                      "recuo_da_boca_usb_mm": round(ub.xmin - C.LEFT, 3), "recuo_do_bico_mm": res["bico"]["atras_da_face_de_fora_mm"]}
    # through-hole leads under the board
    leads = []
    for p in PL["pads"]:
        v = PL["pecas"].get(p["ref"])
        if not p["furo"] or not v or v["lado"] != "cima" or p["ref"].startswith("H"):     # H*: the board's screw holes, not leads
            continue
        ln = 0.7 if p["ref"] == "RV401" and p["n"].startswith("S") else LEAD
        leads.append((p["ref"], p["n"], cq.Solid.makeCylinder(p["furo"] / 2, ln, cq.Vector(p["x"], p["y"], C.BOARD_BOT - ln), cq.Vector(0, 0, 1))))
    mod = cq.Compound.makeCompound(P["modulo"])
    cab = cq.Compound.makeCompound(P["cabos FFC"])
    bat = cq.Compound.makeCompound(P["bateria"])

    def nearest(obj):
        d = sorted((round(dist(s, obj), 3), r, n) for r, n, s in leads)
        return d[:3]

    res["pinos_passantes"] = {"quantos": len(leads), "a_bandeja": nearest(tray), "ao_modulo": nearest(mod), "aos_cabos_ffc": nearest(cab), "a_bateria": nearest(bat),
                              "z_mais_baixo": round(min(s.BoundingBox().zmin for _, _, s in leads), 2)}
    jk = [s for r, _, s in leads if r == "J301"]
    jbody = K.P_JACK
    res["modulo_x_fone"] = {"modulo_ao_corpo_do_fone_mm": round(dist(mod, jbody), 3), "modulo_ao_pino_do_fone_mm": round(min(dist(mod, s) for s in jk), 3)}
    # J202 and LED as placed
    j2 = PL["pecas"]["J202"]
    j2s = cq.Compound.makeCompound(P["J202"] + P["J202 plugue"])
    res["j202"] = {"pos": [j2["x"], j2["y"]], "plugue_ao_tampo_mm": round(dist(j2s, lid), 3), "a_bandeja_mm": round(dist(j2s, tray), 3), "a_bateria_mm": round(dist(j2s, bat), 3),
                   "fios_bateria": "saem por cima da parede da baia (z 6,0); nao modelados"}
    lp = sorted((p["n"], p["x"], p["y"]) for p in PL["pads"] if p["ref"] == "D401")
    led = cq.Compound.makeCompound(P["D401 LED (cotas)"])
    res["led"] = {"furos_no_posicionado": lp, "frente_x": round(led.BoundingBox().xmin, 3), "face_de_fora_x": C.LEFT, "frente_atras_da_face_mm": round(led.BoundingBox().xmin - C.LEFT, 3),
                  "ao_tampo_mm": round(dist(led, lid), 3), "a_bandeja_mm": round(dist(led, tray), 3)}
    # every part at its placed position: heights against the lid and the tray
    top, bot, cabs = [], [], []
    for ref, v in PL["pecas"].items():
        x0, y0, x1, y1 = v["patio"]
        if ref in ("J201", "J301", "D401", "RV401", "SW401", "J202"):
            continue                                        # real STEP / outline, done above or by confere_k2
        if ref == "H101":
            s = cq.Solid.makeCylinder(2.55, L_H101, cq.Vector(v["x"], v["y"], C.BOARD_BOT - L_H101), cq.Vector(0, 0, 1))
        elif v["lado"] == "baixo":
            s = K.bx(x0, y0, C.BOARD_BOT - v["altura_mm"], x1, y1, C.BOARD_BOT)
        else:
            if not v["altura_mm"]:
                continue
            s = K.bx(x0, y0, TOP, x1, y1, TOP + v["altura_mm"])
        side = tray if v["lado"] == "baixo" else lid
        if v["lado"] == "baixo" and not ref.startswith("J60"):
            cabs.append((round(dist(s, cab), 3), ref, v["fp"]))
        item = (round(dist(s, side), 3), ref, v["fp"], v["altura_mm"], round(K.vol(s, side), 3))
        (bot if v["lado"] == "baixo" else top).append(item)
    for ref, key in (("J201", "J201 USB-C"), ("J301", "J301 fone"), ("D401", "D401 LED (cotas)"), ("J202", "J202"), ("SW401", "SW401"), ("RV401", "RV401"), ("modulo J101+H101+cartao", "modulo")):
        s = cq.Compound.makeCompound(P[key])
        bot_side = key in ("J201 USB-C", "modulo")
        for name, side, lst in (("tampo", lid, top), ("base", tray, bot)):
            d = round(dist(s, side), 3)
            lst.append((d, ref, "STEP/cotas", s.BoundingBox().zmax if name == "tampo" else s.BoundingBox().zmin, round(K.vol(s, side), 3)))
    top.sort(key=lambda t: t[0])
    bot.sort(key=lambda t: t[0])
    res["folga_ao_tampo_menores_mm"] = top[:8]
    res["folga_a_base_menores_mm"] = bot[:8]
    res["pecas_de_baixo_aos_cabos_ffc_menores_mm"] = sorted(cabs)[:4]
    res["teto_por_dentro_z"] = K.ENV["tampo"]["teto_por_dentro_z"]
    res["interferencias"] = [t for t in top + bot if t[4] > 0.01]
    res["placa"] = {"a_bandeja_mm": round(dist(P["placa"][0], tray), 3), "x_bandeja_mm3": round(K.vol(P["placa"][0], tray), 3), "x_tampo_mm3": round(K.vol(P["placa"][0], lid), 3),
                    "parede_da_baia_topo_z": C.BOARD_BOT - 0.4, "folga_vertical_sobre_a_parede_mm": 0.4, "sobreposicao_em_planta_mm": round(C.BAY[3] + 1.2 - K.ENV["placa"]["pe"]["y"][0], 2),
                    "pino_J301_a_parede_em_y_mm": round(min(p["y"] - p["furo"] / 2 for p in PL["pads"] if p["ref"] == "J301" and p["furo"]) - (C.BAY[3] + 1.2), 3),
                    "H101_a_parede_em_y_mm": round(PL["pecas"]["H101"]["y"] - 2.55 - (C.BAY[3] + 1.2), 3)}
    json.dump(res, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(json.dumps(res, ensure_ascii=False, indent=1))
    V.exige([OUT], t0, "confere_c9_e4")


L_H101 = 2.5

if __name__ == "__main__":
    main()
