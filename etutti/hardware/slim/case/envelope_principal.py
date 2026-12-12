"""eTutti Slim (R4SL): the Design's envelope for the MAIN board (what the electronics may use). CadQuery only through case.py's constants.

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/case/envelope_principal.py   -> case/envelope_principal.json

Frame = the instrument's (x right, y BACK, z up from the base's bottom).  The board hangs at z 6.4 (bottom face) .. 8.0 (C8: 1.6 mm), parts on the BOTTOM face only (JLCPCB).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import case as C  # noqa: E402
import layout_slim as L  # noqa: E402

STRIP_X0, STRIP_X1 = float(os.environ.get("SLIM_STRIP_X0", -66.3)), float(os.environ.get("SLIM_STRIP_X1", -36.3))          # the strip under the knobs (the bay's right wall ends at -58.8)
Y_FRONT, Y_BACK = -9.0, 68.1               # back: 0.5 mm from the wall's inner face (68.6)
TAB_X1, TAB_HALF = -26.75, 5.5             # tabs for rows 1 and 3: the FFC gap is the same 5.5 mm on the four rows
FOOT_X0, FOOT_Y0 = C.LEFT + 2.0 + 0.2, 37.5    # foot: from the left wall (0.2 gap) to the strip; R23SL: its front edge grows to y 37.5 (the bay's back wall ends at 37.4) to cover the knobs' pads (SRBV front pins y 38.1)
JACK_NOTCH = (-100.2, 37.4, 46.6)          # B3d (R37SL item 1): recess 0.6 deep in the left edge in front of the P2 mouth (x end, y from, y to) so the D8 plug collar does not touch the board; the A11 "ear" (y 36.2..37.5) is gone (R37SL item 4)
USB_TAB = (C.USB[0] - 6.1, C.USB[0] + 6.1, round(C.USB_MOUTH_Y - 0.05, 3))   # A15: the board ends AT the USB-C's mouth (0.05 short) over the cable over-mould's width (12.2 mm), so the plug's cover never meets the board
CORNER_CUT = (3.0, 2.8)                    # chamfer at the back-left corner (the wall's inner corner radius is 4)


def outline():
    r1, r3 = L.ROW_Y[0], L.ROW_Y[2]
    return [(STRIP_X0, Y_FRONT), (STRIP_X1, Y_FRONT), (STRIP_X1, r1 - TAB_HALF), (TAB_X1, r1 - TAB_HALF), (TAB_X1, r1 + TAB_HALF), (STRIP_X1, r1 + TAB_HALF),
            (STRIP_X1, r3 - TAB_HALF), (TAB_X1, r3 - TAB_HALF), (TAB_X1, r3 + TAB_HALF), (STRIP_X1, r3 + TAB_HALF), (STRIP_X1, Y_BACK),
            (USB_TAB[1], Y_BACK), (USB_TAB[1], USB_TAB[2]), (USB_TAB[0], USB_TAB[2]), (USB_TAB[0], Y_BACK),
            (FOOT_X0 + CORNER_CUT[0], Y_BACK), (FOOT_X0, Y_BACK - CORNER_CUT[1])] + [(FOOT_X0, JACK_NOTCH[2]), (JACK_NOTCH[0], JACK_NOTCH[2]), (JACK_NOTCH[0], FOOT_Y0)] + [(STRIP_X0, FOOT_Y0)]


def main():
    ffc = []
    for r in range(4):
        x_edge = TAB_X1 if r in (0, 2) else STRIP_X1
        x_ruler = L.ROW_X0[r] - L.U_KEY1
        ffc.append({"fileira": r + 1, "ref": "J60%d" % (r + 1), "y": round(L.ROW_Y[r], 3), "x_borda_placa": x_edge, "boca": "+x", "x_regua_esquerda": round(x_ruler, 3),
                    "folga_horizontal_mm": round(x_ruler - x_edge, 2), "z_regua_baixo": round(L.RULER_BOT[r], 2), "dz_ate_placa_mm": round(L.RULER_BOT[r] - C.BOARD_BOT, 2)})
    env = {"revisao": "R55SL/C8", "quadro": "instrumento: x direita, y TRAS, z de baixo da base; placa com a face de baixo em z 6,4 (1,6 mm desde C8), a de cima em z 8,0; pecas SMD SO na face de baixo",
           "placa": {"z_baixo": C.BOARD_BOT, "espessura": C.BOARD_T, "contorno": [(round(x, 3), round(y, 3)) for x, y in outline()],
                     "faixa": {"x": [STRIP_X0, STRIP_X1], "y": [Y_FRONT, Y_BACK]}, "pe": {"x": [FOOT_X0, STRIP_X0], "y": [FOOT_Y0, Y_BACK]},
                     "abas_ffc": {"x_ate": TAB_X1, "meia_largura": TAB_HALF, "fileiras": [1, 3]}},
           "paredes_internas": {"esquerda_x": C.LEFT + C.WALL, "tras_y": C.BACK - C.WALL, "frente_y": C.FRONT + C.WALL, "raio_canto_interno": 4.0},
           "folga_sob_a_placa_mm": {"geral": round(C.BOARD_BOT - C.FLOOR_TOP, 2), "nota_a18": "sem bolso sob o fone: o fone e soldado na face de CIMA (PJ-320A), a parede da caixa fecha o furo por baixo"},
           "pilares": {"d": 6.0, "pontos": C.POSTS, "so_apoio": [list(p_) for p_ in C.SUPPORT_ONLY], "tp": list(C.TP), "nota_a14": "R25SL: so 5 pilares tem parafuso e furo na placa (H5 = T+P, H7, (-75;64), H8, (-55,5;-7)); os de apoio (H2, (-40;63,5), H6) nao tem furo", "furo_placa_d": 2.2, "parafuso": "M2 por cima, autoatarraxante no pilar (piloto 1,75)", "proibido_sob_pilar": "peca na face de baixo num disco de 6,4 mm",
                       "novos": {"H6": list(C.NEW_POSTS[0]), "H7": list(C.NEW_POSTS[1]), "H8": list(C.NEW_POSTS[2]), "motivo": "R17SL item 5: flecha da placa com 10 N no eixo de cada knob <= 0,1 mm (FIT_CHECK A8.4)", "furo_placa_d": 2.2, "cabeca_m2_d": 3.8, "nota": "a Eletronica cobre os furos H6/H7 na placa; os pilares ja estao no modelo da base"}},
           "bateria": {"x": [round(C.BATT_X0, 3), round(C.BATT_X0 + C.BATT[0], 3)], "y": [round(C.BATT_Y0, 3), round(C.BATT_Y0 + C.BATT[1], 3)], "nome": "Cellevia LP803040", "dim": "%.1f x %.1f x %.1f" % tuple(C.BATT)},
           "baia_bateria": {"x": [C.BAY[0], C.BAY[2]], "y": [C.BAY[1], C.BAY[3]], "parede_direita_x": [C.BAY[2], C.BAY[2] + 1.2], "altura_parede_z": round(C.BOARD_BOT - 0.4, 2), "bateria": "VARTA 56457 201 016: 34,5 x 52,0 x 5,35 (STEP 5,36)",
                          "saida_dos_fios": {"x": [C.WIRE_SLOT[0], C.WIRE_SLOT[1]], "y": C.BAY[3], "z_de": C.WIRE_SLOT[2], "destino": "C5: os fios saem por CIMA da parede da baia e da placa ate J202 (JST PH vertical na face de cima, (-71; 57,7))"}},
           "knobs": {"revisao": "R17SL/A8: par no pe da placa, tampo PLANO; o sensor Hall e o ima sairam (R15SL)",
                     "led": {"eixo": list(C.LED_RING), "furo_d": C.LED_HOLE_D},
                     "registros": {"peca": "SW401 Alps SRBV170501 (C470375), de furo passante, face de cima", "eixo": list(C.REG), "corpo_z_topo": 15.5, "bucha": {"d": C.BUSH_D, "topo_z": C.BUSH_TOP},
                                   "furo_no_tampo_d": C.REG_HOLE_D, "eixo_cortado_ponta_z": C.SHAFT_TIP_Z, "knob": {"d": C.KNOB_D, "z": [C.KNOB_Z, C.KNOB_Z + C.KNOB_H]}},
                     "volume": {"peca": "RV401 Bourns PRS11R-415F-S103B1, de furo passante, face de cima, pinos para +x", "eixo": list(C.VOL), "corpo_z_topo": 15.45, "bucha": {"d": C.BUSH_D, "topo_z": C.BUSH_TOP - 0.05},
                                "furo_no_tampo_d": C.REG_HOLE_D, "eixo_cortado_ponta_z": C.SHAFT_TIP_Z, "knob": {"d": C.KNOB_D, "z": [C.KNOB_Z, C.KNOB_Z + C.KNOB_H]},
                                "anel_led": {"raio_interno": C.RING_ID / 2, "raio_externo": C.RING_OD / 2, "raio_central": C.RING_R, "arco_graus": 360 - C.BRIDGE_DEG, "ponte_no_lado": "-x (180 graus)",
                                             "led": "D401 em (%.2f; %.2f), 0805 bicolor, face de cima, soldado em casa, sob o anel no lado +x; tubo de luz D2,8 do LED ate a face de baixo do tampo" % C.LED_RING}},
                     "tampo": "PLANO nos dois knobs (sem platô, sem poco, sem plataforma); a frente-esquerda e lisa; o tampo na face de cima: z %.3f (registros), %.3f (volume); face de baixo: %.3f / %.3f" % (C.S(C.REG[1]), C.S(C.VOL[1]), C.S(C.REG[1]) - C.SKIN, C.S(C.VOL[1]) - C.SKIN),
                     "regra": "nada sobre a placa dentro de r 10,4 do eixo do volume alem do LED e do proprio pot; as abas de blindagem da USB-C saem na face de cima (pads SH x -70,32 / -61,68, y 61,08 / 65,26)"},
           "conectores": {"usb_c": {"x": C.USB[0], "parede": "tras", "z_centro": C.USB[1], "abertura": [C.USB[2], C.USB[3]], "boca_y": round(C.USB_MOUTH_Y, 3), "boca_atras_da_face_de_dentro_mm": C.USB_MOUTH_BEHIND}, "p2": {"y": C.P2[0], "parede": "esquerda", "z_centro": C.P2[1], "furo_d": C.P2[2], "peca": "J301 XKB PJ-320A (C2884926), face de CIMA, soldado em casa, boca para -x", "furo_fechado_por_baixo": True}},
           "ffc": ffc, "cabos_ffc": "4 cabos iguais, retos; a boca da placa olha +x, a da regua olha -x",
           "alturas": {"regra": "(a) peca mais baixa, (b) face de cima soldada em casa, (c) subir o conjunto", "limite_peca_sob_a_placa_mm": round(C.BOARD_BOT - C.FLOOR_TOP - 0.2, 2)},
           "avisos": ["a bateria (z 0,6-9,1) fica FORA da placa: a parede da baia (x -60..-58,8) toca a placa em z 7,0 > 6,8, por isso a faixa comeca em x -66,3 (R34SL: a parede da baia agora esta em x -68,0..-66,8, 0,5 mm de folga)",
                      "R17SL/A8: o LED do anel (D401) esta na face de CIMA da placa; o anel de luz do tampo e um arco de 300 graus (ponte de 60 graus no lado -x) com tubo de luz D2,8 ate o LED"]}
    saida = os.environ.get("SLIM_ENV_OUT") or os.path.join(HERE, "envelope_principal.json")   # SLIM_STRIP_X1 / SLIM_ENV_OUT: test hooks (a narrower strip, written elsewhere)
    json.dump(env, open(saida, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("envelope_principal.json", len(env["placa"]["contorno"]), "vertices")


if __name__ == "__main__":
    main()
