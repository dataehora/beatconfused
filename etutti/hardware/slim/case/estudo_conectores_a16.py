"""eTutti Slim (SPEC R27SL items 2 and 3, session A16 stage 3): the stepped jack hole D8.6 and the USB-C opening 10.6 x 5.6 R1.0, with the J's plugs (jack collar D8.0 x 14, USB-C cover 10 x 5).  Pure numbers from case.py
(no model is changed here): where the holes fall against the shell's bottom edge, the tray, the board, the battery bay.

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/rodar_verificado.py --arquivos etutti/hardware/slim/case/out/estudo_conectores_a16.json -- "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/case/estudo_conectores_a16.py
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HW = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, HW)
import case as C  # noqa: E402
import verificacao as V  # noqa: E402

OUT = os.path.join(HERE, "out")
COLLAR_D, COLLAR_L, HOLE_D = 8.0, 14.0, 8.6
MOUTH_DEPTH = 2.4                                    # from the outside face to the jack's mouth (SPEC R27SL item 2)
USB_HOLE = (10.6, 5.6, 1.0)
USB_CAP = (10.0, 5.0)
USB_CONN_Z = (3.55, 7.65)                            # connector z range (estudo_conectores_a15.json)


def chord(r, dz):
    return 2 * math.sqrt(max(r * r - dz * dz, 0.0))


def fillet_inset(z, R=C.R_BOT):
    """how far the shell's OUTER face is pulled in at height z by the R1.5 bottom edge"""
    return 0.0 if z >= R else R - math.sqrt(R * R - (R - z) ** 2)


def main():
    T0 = V.inicio()
    zc, yc = C.P2[1], C.P2[0]                       # jack axis: z 4.0, y 42.0
    r = HOLE_D / 2
    jack = {"eixo_z": zc, "eixo_y": yc, "furo_d": HOLE_D, "profundidade_do_furo_mm": MOUTH_DEPTH,
            "furo_z": [round(zc - r, 2), round(zc + r, 2)], "colar_z": [round(zc - COLLAR_D / 2, 2), round(zc + COLLAR_D / 2, 2)],
            "furo_passa_da_borda_de_baixo_mm": round(max(0.0, -(zc - r)), 2),
            "abertura_na_borda_de_baixo_z0_largura_mm": round(chord(r, zc), 2),
            "espessura_de_parede_sob_o_furo_mm": round(zc - r, 2),
            "furo_y": [round(yc - r, 2), round(yc + r, 2)], "entalhe_do_aro_y": [C.NOTCHES[0][0][1], C.NOTCHES[0][1][1]],
            "folga_furo_ao_fundo_da_baia_da_bateria_y_mm": round((yc - r) - (C.BAY[3] + 1.2), 2),
            "colar_dentro_do_furo_mm": MOUTH_DEPTH, "colar_fora_mm": round(COLLAR_L - MOUTH_DEPTH, 2),
            "boca_x": round(C.LEFT + MOUTH_DEPTH, 2), "face_de_dentro_da_parede_x": round(C.LEFT + C.WALL, 2), "borda_interna_da_bandeja_x": round(C.LEFT + C.WALL + C.GAP, 2),
            "colar_invade_o_piso_da_bandeja": "sim: o colar vai de z %.1f a %.1f e o piso da bandeja (topo z 1,6; 1,0 sob o bolso) comeca em x %.2f, a boca esta em x %.2f: %.2f mm de piso a recortar, %.1f mm de largura"
                                              % (zc - COLLAR_D / 2, zc + COLLAR_D / 2, C.LEFT + C.WALL + C.GAP, C.LEFT + MOUTH_DEPTH, MOUTH_DEPTH - C.WALL - C.GAP, COLLAR_D)}
    # options, in numbers
    opcoes = {}
    for dz in (0.0, 0.5, 0.9, 1.0):
        zc2 = zc + dz
        opcoes["subir_a_tomada_%.1f" % dz] = {"eixo_z": zc2, "furo_z_min": round(zc2 - r, 2), "parede_sob_o_furo": round(zc2 - r, 2), "borda_de_baixo_intacta": zc2 - r >= 0.6,
                                               "placa_z_baixo": round(C.BOARD_BOT + dz, 2), "topo_da_bucha_z": round(C.BUSH_TOP + dz, 2), "topo_do_knob_z": round(C.KNOB_Z + C.KNOB_H + dz, 2),
                                               "limite_topo_do_knob_z": 31.0}
    for cd in (8.0, 7.0, 6.2):
        opcoes["colar_%.1f" % cd] = {"furo_d": round(cd + 0.6, 2), "furo_z_min": round(zc - (cd + 0.6) / 2, 2), "borda_de_baixo_intacta": zc - (cd + 0.6) / 2 >= 0.6}
    jack["opcoes"] = opcoes
    # USB-C
    uz = (USB_CONN_Z[0] + USB_CONN_Z[1]) / 2
    w, h, rr = USB_HOLE
    usb = {"conector_z": list(USB_CONN_Z), "centro_do_conector_z": uz, "centro_atual_da_abertura_z": C.USB[1], "abertura": [w, h, rr], "abertura_z": [round(uz - h / 2, 2), round(uz + h / 2, 2)],
           "abertura_x": [round(C.USB[0] - w / 2, 2), round(C.USB[0] + w / 2, 2)], "capa": list(USB_CAP), "capa_z": [round(uz - USB_CAP[1] / 2, 2), round(uz + USB_CAP[1] / 2, 2)],
           "folga_capa_abertura_lateral_mm": round((w - USB_CAP[0]) / 2, 2), "folga_capa_abertura_vertical_mm": round((h - USB_CAP[1]) / 2, 2),
           "folga_da_abertura_ao_piso_da_bandeja_mm": round((uz - h / 2) - C.L.FLOOR_T, 2), "folga_da_capa_ao_piso_da_bandeja_mm": round((uz - USB_CAP[1] / 2) - C.L.FLOOR_T, 2),
           "borda_de_baixo_da_casca_z": 0.0, "parede_sob_a_abertura_mm": round(uz - h / 2, 2),
           "capa_entra_mm": round(C.WALL + C.USB_MOUTH_BEHIND, 2), "boca_atras_da_face_de_dentro_mm": C.USB_MOUTH_BEHIND,
           "capa_topo_z": round(uz + USB_CAP[1] / 2, 2), "placa_z_baixo": C.BOARD_BOT,
           "obs": "o topo da capa (z %.2f) passa da face de baixo da placa (z %.1f), mas a placa termina 0,05 mm antes da boca (dente de 12,2 mm): a capa para na boca, 0,055 mm da borda da placa (A15)" % (uz + USB_CAP[1] / 2, C.BOARD_BOT),
           "entalhe_do_aro_x": [C.NOTCHES[1][0][0], C.NOTCHES[1][1][0]], "entalhe_do_aro_cobre_a_abertura": C.NOTCHES[1][0][0] <= C.USB[0] - w / 2 and C.NOTCHES[1][1][0] >= C.USB[0] + w / 2}
    res = {"fone": jack, "usb": usb}
    V.forcar("estudo_conectores_a16")
    json.dump(res, open(os.path.join(OUT, "estudo_conectores_a16.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(json.dumps(res, indent=1, ensure_ascii=False))
    V.exige([os.path.join(OUT, "estudo_conectores_a16.json")], T0, "estudo_conectores_a16")


if __name__ == "__main__":
    main()
