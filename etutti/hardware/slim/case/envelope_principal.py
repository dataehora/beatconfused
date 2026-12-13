"""eTutti Slim (C9 / K2): the Design's envelope for the MAIN board (what the electronics may use). CadQuery only through case.py's constants.

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/case/envelope_principal.py   -> case/envelope_principal.json

Frame = the instrument's (x right, y BACK, z up).  Board z 6.4 (bottom face) .. 8.0 (top face).  SMD parts on the BOTTOM face (JLCPCB); soldered at home on the TOP face: J301,
SW401, RV401, J202 and D401 (the side LED).

K2 keys that changed from the earlier envelopes (on purpose, so that an old script stops instead of placing things in the old spots): conectores.usb_c and conectores.p2 no longer
have "x" / "boca_y" (both mouths are on the LEFT wall); knobs has no "led" / "anel_led"; "modulo" gives the fixed pose of J101; "pilares" lists every post ("novos" is empty).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import case as C  # noqa: E402
import layout_slim as L  # noqa: E402
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..")))
import verificacao as V  # noqa: E402

STRIP_X0, STRIP_X1 = float(os.environ.get("SLIM_STRIP_X0", -66.3)), float(os.environ.get("SLIM_STRIP_X1", -36.3))          # the strip under the knobs
Y_FRONT, Y_BACK = -9.0, 68.1               # back: 0.5 mm from the wall's inner face (68.6)
FOOT_X0, FOOT_Y0 = C.LEFT + 2.0 + 0.2, 37.0    # foot: from the left wall (0.2 gap) to the strip; 37.0 (electronics, C9: H101 / J301 pads): 0.4 over the bay's back wall in plan, 0.4 above it in z
JACK_EAR = (-92.5, 32.5)                   # (x end, y front): the foot comes 3.7 mm forward beside the left wall to sit on the jack's support post (-96; 36)
CORNER_CUT = (3.0, 2.8)                    # chamfer at the back-left corner (the wall's inner corner radius is 4)


def usb_tab():
    return (C.USB_TAB_END, L.K2_USB_Y - C.USB_TAB_HALF, L.K2_USB_Y + C.USB_TAB_HALF)


def outline():
    r4, h, xn = L.ROW_Y[3], L.FFC_LANE_HALF, L.FFC_EDGE_ROW4
    xt, ya, yb = usb_tab()
    return [(STRIP_X0, Y_FRONT), (STRIP_X1, Y_FRONT), (STRIP_X1, r4 - h), (xn, r4 - h), (xn, r4 + h), (STRIP_X1, r4 + h), (STRIP_X1, Y_BACK),
            (FOOT_X0 + CORNER_CUT[0], Y_BACK), (FOOT_X0, Y_BACK - CORNER_CUT[1]),
            (FOOT_X0, yb), (xt, yb), (xt, ya), (FOOT_X0, ya),
            (FOOT_X0, JACK_EAR[1]), (JACK_EAR[0], JACK_EAR[1]), (JACK_EAR[0], FOOT_Y0), (STRIP_X0, FOOT_Y0)]


def led_pin_x():
    """the LED's lead holes: flange back + the bend"""
    return C.MOUTH_X + L.K2_LED_LEN + L.K2_LED_BEND


def connectors():
    jx = C.MOUTH_X + L.K2_JACK_ORIGIN
    ux = C.MOUTH_X + L.K2_USB_ORIGIN
    return {
        "parede": "esquerda (x %.1f de fora, %.1f de dentro); bocas em x %.2f, %.1f atras da face de fora, voltadas para -x" % (C.LEFT, C.LEFT + C.WALL, C.MOUTH_X, L.K2_MOUTH_BEHIND),
        "usb_c": {"ref": "J201", "peca": "HRO TYPE-C-31-M-12 (C165948), face de BAIXO", "parede": "esquerda", "y": L.K2_USB_Y, "boca_x": round(C.MOUTH_X, 3), "boca": "-x",
                  "origem_footprint": [round(ux, 3), L.K2_USB_Y], "nota_origem": "boca = origem + 3,65 (fim do corpo F.Fab do footprint KiCad = STEP y 2,6 + 1,05)",
                  "corpo": {"x": [round(C.MOUTH_X, 3), round(C.MOUTH_X + 7.3, 3)], "y": [L.K2_USB_Y - L.K2_USB_W / 2, L.K2_USB_Y + L.K2_USB_W / 2], "z": [round(C.USB_Z0, 2), C.BOARD_BOT]},
                  "moldura": {"y": [round(C.USB_FRAME["y0"], 2), round(C.USB_FRAME["y1"], 2)], "z": [round(C.USB_FRAME["z0"], 2), round(C.USB_FRAME["z1"], 2)], "raio": C.USB_FRAME["r"]},
                  "aba_da_placa": {"x_borda": round(C.USB_TAB_END, 2), "y": [round(usb_tab()[1], 2), round(usb_tab()[2], 2)], "atras_da_face_de_fora": round(C.USB_TAB_END - C.LEFT, 2)}},
        "p2": {"ref": "J301", "peca": "XKB PJ-320A (C2884926), face de CIMA, soldado em casa", "parede": "esquerda", "y": L.K2_JACK_Y, "z_eixo": C.JACK_AXIS_Z, "boca_x": round(C.MOUTH_X, 3), "boca": "-x",
               "origem_footprint": [round(jx, 3), L.K2_JACK_Y], "bico": {"d": L.K2_JACK_NOSE_D, "comprimento": L.K2_JACK_NOSE_L},
               "corpo": {"x": [round(jx, 3), round(jx + L.K2_JACK_BODY[1], 3)], "y": [L.K2_JACK_Y - L.K2_JACK_BODY[0] / 2, L.K2_JACK_Y + L.K2_JACK_BODY[0] / 2], "z": [C.BOARD_BOT + C.BOARD_T, C.BOARD_BOT + C.BOARD_T + L.K2_JACK_BODY[2]]},
               "moldura": {"d": C.JACK_D}},
        "bateria_j202": {"ref": "J202", "peca": "JST B2B-PH-K-S, face de CIMA, soldado em casa", "patio": list(L.K2_J202), "plugue_topo_z": C.BOARD_BOT + C.BOARD_T + 8.0},
        "led_lateral": {"ref": "D401", "peca": "XINGLIGHT XL-B324SURSYGW (LCSC C2895561), 3 mm vermelho / verde-amarelado, ANODO COMUM, furo passante, face de CIMA, soldado em casa", "parede": "esquerda", "y": L.K2_LED_Y,
                        "z_eixo": C.LED_AXIS_Z, "frente_x": round(C.MOUTH_X, 3), "moldura": {"d": C.LED_HOLE_D},
                        "corpo": {"x": [round(C.MOUTH_X, 3), round(C.MOUTH_X + L.K2_LED_LEN, 3)], "d": L.K2_LED_D, "aba_d": L.K2_LED_FLANGE_D},
                        "dobra": "terminais dobrados 90 graus para baixo %.1f atras da aba; eixo %.1f acima da face de cima" % (L.K2_LED_BEND, L.K2_LED_H),
                        "footprint": {"origem_pino3": [round(led_pin_x(), 3), L.K2_LED_Y], "furos_x": round(led_pin_x(), 3), "broca_d": 0.9, "pad": [1.6, 1.8], "rot": "tres furos em linha ao longo de y",
                                      "pinos": [{"n": 1, "funcao": "catodo VERDE", "rede": "LED_G_K", "y": round(L.K2_LED_Y - L.K2_LED_PITCH, 3)},
                                                {"n": 3, "funcao": "ANODO comum", "rede": "+3V3", "y": L.K2_LED_Y},
                                                {"n": 2, "funcao": "catodo VERMELHO", "rede": "LED_R_K", "y": round(L.K2_LED_Y + L.K2_LED_PITCH, 3)}]},
                        "resistores": {"R409 (vermelho)": "820 ohm (era 330)", "R410 (verde)": "270 ohm (era 33)"}},
    }


def main():
    T0 = V.inicio()
    ffc, lanes = [], []
    for r in range(4):
        mouth = L.FFC_MOUTH_X[r]
        x_edge = L.FFC_EDGE_ROW4 if r == 3 else STRIP_X1
        x_ruler = L.ROW_X0[r] - L.U_KEY1
        x_j1 = x_ruler + 0.3
        ffc.append({"fileira": r + 1, "ref": "J60%d" % (r + 1), "origem_footprint": [round(mouth - 1.9, 3), round(L.ROW_Y[r], 3)], "rot": -90, "face": "baixo", "boca": "+x", "boca_x": mouth,
                    "boca_j1_regua_x": round(x_j1, 3), "vao_boca_a_boca_mm": round(x_j1 - mouth, 2), "x_borda_placa": x_edge, "x_regua_esquerda": round(x_ruler, 3),
                    "z_regua_baixo": round(L.RULER_BOT[r], 2), "dz_ate_placa_mm": round(L.RULER_BOT[r] - C.BOARD_BOT, 2)})
        lanes.append({"fileira": r + 1, "x": [mouth, x_edge], "y": [round(L.ROW_Y[r] - L.FFC_LANE_HALF, 3), round(L.ROW_Y[r] + L.FFC_LANE_HALF, 3)], "face": "baixo", "regra": "nenhuma peca nem pad passante; o cabo passa aqui"})
    mx, my = L.K2_MOD
    env = {"revisao": "R58SL/C9 K2", "quadro": "instrumento: x direita, y TRAS, z para cima; placa com a face de baixo em z 6,4 (1,6 mm), a de cima em z 8,0; pecas SMD na face de baixo",
           "placa": {"z_baixo": C.BOARD_BOT, "espessura": C.BOARD_T, "contorno": [(round(x, 3), round(y, 3)) for x, y in outline()],
                     "faixa": {"x": [STRIP_X0, STRIP_X1], "y": [Y_FRONT, Y_BACK]}, "pe": {"x": [FOOT_X0, STRIP_X0], "y": [FOOT_Y0, Y_BACK]},
                     "recorte_fileira_4": {"x_ate": L.FFC_EDGE_ROW4, "meia_largura": L.FFC_LANE_HALF}},
           "paredes_internas": {"esquerda_x": C.LEFT + C.WALL, "tras_y": C.BACK - C.WALL, "frente_y": C.FRONT + C.WALL, "raio_canto_interno": 4.0},
           "folga_sob_a_placa_mm": {"geral": round(C.BOARD_BOT - C.FLOOR_TOP, 2)},
           "tampo": {"z_interface": round(C.PLANE_Z1, 2), "plano_ate_x": C.X0, "teto_por_dentro_z": round(C.PLANE_Z1 - C.SKIN, 2), "transicao": "face plana a 45 graus de x -36,3 ate x -29,3 (na frente), some em y 40,05"},
           "modulo": {"j101": [mx, my], "rot": 0, "face": "baixo", "standoff_h101": [mx + 4.0, my - 20.0], "cartao": [mx - 11.0, my - 20.0, mx + 11.0, my + 2.0], "patio_j101": [round(mx - 11.35, 2), round(my - 3.39, 2), round(mx + 11.34, 2), round(my + 6.39, 2)],
                      "rebaixo_no_piso": list(C.MOD_RECESS)},
           "knobs": {"revisao": "C9 K2: os dois em coluna em x -50,7, iguais, tampo plano; posicoes FIXAS (nao procurar)",
                     "registros": {"peca": "SW401 Alps SRBV170501 (C470375), furo passante, face de cima", "eixo": list(C.REG), "rot": 0, "corpo": [C.REG[0] - 8.1, C.REG[1] - 8.0, C.REG[0] + 8.1, C.REG[1] + 10.5],
                                   "pinos_y": [round(C.REG[1] - 9.15, 2), round(C.REG[1] + 9.15, 2)], "abas": [[C.REG[0] - 8.0, round(C.REG[1] + 1.1, 2)], [C.REG[0] + 8.0, round(C.REG[1] + 1.1, 2)]], "bucha_topo_z": C.BUSH_TOP},
                     "volume": {"peca": "RV401 Bourns PRS11R-415F-S103B1, furo passante, face de cima, pinos para -x", "eixo": list(C.VOL), "rot": -90, "corpo": [C.VOL[0] - 8.35, C.VOL[1] - 5.85, C.VOL[0] + 7.5, C.VOL[1] + 5.85],
                                "pinos_x": round(C.VOL[0] - 7.5, 2), "suportes_x": round(C.VOL[0] + 7.0, 2), "abas_y": [round(C.VOL[1] - 4.65, 2), round(C.VOL[1] + 4.65, 2)], "bucha_topo_z": C.VOL_BUSH_TOP},
                     "knob": {"d": C.KNOB_D, "z": [C.KNOB_Z, C.KNOB_Z + C.KNOB_H]}},
           "pilares": {"d": 6.0, "pontos": C.POSTS, "d_por_ponto": [[p[0], p[1], C.POST_D.get(p, 6.0)] for p in C.POSTS], "so_apoio": [list(p) for p in C.SUPPORT_ONLY], "tp": list(C.TP),
                       "parafusados_por_cima": [list(p) for p in C.BOARD_SCREWS], "furo_placa_d": 2.2, "parafuso": "M2 por cima, autoatarraxante no pilar (piloto 1,75)",
                       "proibido_sob_pilar": "peca na face de baixo num disco de D + 0,4", "novos": {}},
           "bateria": {"x": [round(C.BATT_X0, 3), round(C.BATT_X0 + C.BATT[0], 3)], "y": [round(C.BATT_Y0, 3), round(C.BATT_Y0 + C.BATT[1], 3)], "nome": "Cellevia LP803040", "dim": "%.1f x %.1f x %.1f" % tuple(C.BATT)},
           "baia_bateria": {"x": [C.BAY[0], C.BAY[2]], "y": [C.BAY[1], C.BAY[3]], "parede_direita_x": [C.BAY[2], C.BAY[2] + 1.2], "altura_parede_z": round(C.BOARD_BOT - 0.4, 2),
                            "saida_dos_fios": "da ponta +y da bateria (topo z 9,1) por cima da parede direita ate o plugue PHR-2 no J202 (sem rasgo)"},
           "conectores": connectors(),
           "ffc": ffc, "cabos_ffc": {"peca": "Molex Premo-Flex 15266-0073 (0,5 mm, 8 vias, 30 mm, Tipo A)", "comprimento_mm": 30, "reforco_por_ponta_mm": 8, "insercao_suposta_mm": 2.5, "corredores_sob_a_placa": lanes,
                         "terminais_a_cortar": "RV401 e SW401: terminais sob a placa com no maximo 1,0 mm (fileira 4: o cabo passa sob os terminais da chave do RV401; sem corte o cabo apoia neles; PRECISA DO OK DO J)"},
           "alturas": {"limite_peca_sob_a_placa_mm": round(C.BOARD_BOT - C.FLOOR_TOP - 0.2, 2)},
           "avisos": ["a placa NAO pode passar de x %.1f na parede esquerda fora da aba da USB-C: a casca desce na vertical" % FOOT_X0,
                      "os pinos passantes de SW401 / RV401 / J301 / J202 / D401 saem por baixo (ate ~2 mm): nenhuma peca da face de baixo nem cabo FFC ali"]}
    saida = os.environ.get("SLIM_ENV_OUT") or os.path.join(HERE, "envelope_principal.json")   # SLIM_STRIP_X1 / SLIM_ENV_OUT: test hooks
    V.forcar("envelope_principal")
    json.dump(env, open(saida, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("envelope_principal.json", len(env["placa"]["contorno"]), "vertices")
    V.exige([saida], T0, "envelope_principal")


if __name__ == "__main__":
    main()
