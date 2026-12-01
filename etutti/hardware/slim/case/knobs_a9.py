"""eTutti Slim (R18SL / A9, item 4): the Design's numbers for the LINE of the two knobs and the LED.  CadQuery venv python (imports case.py).

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/case/knobs_a9.py   -> case/knobs_a9.json  (read by pcb/posiciona_principal.py)

Definitions (all measured on the model, nothing by eye):
  * HIGHEST BAND of the lid: the y range where the lid's top S(y) is within BAND_DZ (0.3 mm) of its maximum; centre = the middle of that range.
  * INTERFACE AREA: in x from the left wall's INNER face to the leftmost point of the row-4 key discs (the lid's D20 disc under every key, the first thing the knobs meet);
    centre = the middle of that range.
  * The group (volume, registers, LED) is centred when the middle of its two extreme AXES equals the interface centre, and its line is the band centre when the placement allows it
    (the report says how far it ends).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..")))
import case as C  # noqa: E402
import layout_slim as L  # noqa: E402
import verificacao as V  # noqa: E402

BAND_DZ = 0.3
KNOB_D = 16.0


def main():
    T0 = V.inicio()
    ys = [C.FRONT + i * 0.05 for i in range(int((C.BACK - C.FRONT) / 0.05) + 1)]
    z = [C.S(y) for y in ys]
    zmax = max(z)
    ymax = ys[z.index(zmax)]
    sel = [y for y, v in zip(ys, z) if v >= zmax - BAND_DZ]
    y0, y1 = min(sel), max(sel)
    x_wall = C.LEFT + C.WALL
    x_disc = min(L.ROW_X0[r] - 10.0 for r in range(4))              # leftmost key disc (D20) over all rows (row 4 / row 2: first key centre -7.75)
    out = {"revisao": "R18SL/A9",
           "faixa_alta": {"criterio": "S(y) >= max - %.1f mm" % BAND_DZ, "z_max": round(zmax, 3), "y_do_maximo": round(ymax, 2), "y": [round(y0, 2), round(y1, 2)],
                          "centro_y": round((y0 + y1) / 2, 2), "z_na_borda_da_faixa": round(zmax - BAND_DZ, 3)},
           "interface": {"x": [x_wall, round(x_disc, 3)], "centro_x": round((x_wall + x_disc) / 2, 3),
                         "conta": "(%.1f + (%.2f)) / 2 = %.3f; %.2f = primeiro centro de tecla das fileiras 2 e 4 (%.2f) menos o raio do disco D20 sob a tecla (10,0)" % (x_wall, x_disc, (x_wall + x_disc) / 2, x_disc, min(L.ROW_X0))},
           "knob": {"d": KNOB_D}, "espacamento_min_eixos_knobs": KNOB_D + 4.0,
           "led": {"janela_d": 3.0, "dist_min_ao_eixo_knob": KNOB_D / 2 + 2.0 + 1.5}}
    V.forcar("knobs_a9")
    json.dump(out, open(os.path.join(HERE, "knobs_a9.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(json.dumps(out, indent=1, ensure_ascii=False))
    V.exige([os.path.join(HERE, "knobs_a9.json")], T0, "knobs_a9")


if __name__ == "__main__":
    main()
