"""eTutti Slim C5 item 6a: numbers and sections of the light pipe over D401.  CadQuery venv python, after case.py.  -> case/out/guia_luz_c5.json, case/renders/c5_guia_luz_{corte,conjunto}.png"""
import json
import math
import os
import sys

import numpy as np
import pyvista as pv

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import case as C  # noqa: E402
import cena_principal as CP  # noqa: E402
import verificacao as V  # noqa: E402

T0 = V.inicio()
x, y = C.LED_RING
top = C.S(y)
led_top = C.BOARD_BOT + C.BOARD_T + 0.76
end = top - C.LP_SINK - C.LP_HEAD_H - C.LP_SHAFT
gap = end - led_top
half = math.atan((2.84 / 2 - 0.5) / gap)
res = {"peca": "VCC LFB050CTP", "topo_da_casca_z": round(top, 3), "cabeca_afundada_mm": C.LP_SINK, "fim_do_guia_z": round(end, 3), "topo_do_D401_z": round(led_top, 3),
       "distancia_ao_LED_mm": round(gap, 3), "distancia_com_tolerancia_de_comprimento_0254": [round(gap - 0.254, 3), round(gap + 0.254, 3)], "maximo_do_fabricante_mm": 0.508,
       "luz_captada_fracao_estimada": round(math.sin(half) ** 2, 2), "assento": {"rebaixo_d": C.LP_CB_D, "furo_d": C.LED_HOLE_D, "painel_mm": C.LP_PANEL, "ressalto_d": C.LP_BOSS_D,
       "parede_ate_o_rebaixo_do_volume_mm": round(math.hypot(x - C.VOL[0], y - C.VOL[1]) - C.LP_CB_D / 2 - C.VOL_RECESS[0] / 2, 2)}}
if not 0 < gap <= 0.508:
    V.falha("distancia ao LED fora do recomendado: %.3f" % gap)
print(json.dumps(res, indent=1))
allm = CP.build()
keep = [m for m in allm if m[3] in ("tampo", "luz_led", "placa", "D401", "base", "RV401", "knob_volume", "J202", "plugue_bateria")]
names = {m[3] for m in keep}
for need in ("tampo", "luz_led", "D401"):
    if need not in names:
        V.falha("peca ausente na cena: " + need)
V.forcar("guia_luz_c5")
shots = [os.path.join(CP.REN, n + ".png") for n in ("c5_guia_luz_corte", "c5_guia_luz_conjunto")]
col = {"tampo": "#cbbd9c", "luz_led": "#7fd4f0", "D401": "#e0a000"}
pl = pv.Plotter(off_screen=True, window_size=(1600, 1100))
pl.set_background("white")
for m, c, op, nm in keep:
    k = m.triangulate().clip(normal=(0, -1, 0), origin=(0, y, 0), invert=True)
    if k.n_points:
        pl.add_mesh(k, color=col.get(nm, c))
        pl.add_mesh(k.extract_feature_edges(40), color="#33302a", line_width=1)
pl.add_point_labels(np.array([(x, y, top - C.LP_SINK), (x, y, end), (x + 1.0, y, led_top), (x + 1.85, y, top)], float),
                    ["cabeça do LFB050CTP, 1,0 abaixo do topo", "fim do guia (%.2f acima do LED)" % gap, "D401", "rebaixo D3,7 / furo D3,0"], font_size=20, text_color="black",
                    shape_color="white", always_visible=True, point_color="#c43c00", point_size=8)
pl.add_text("Corte em y = %.2f pelo guia de luz" % y, font_size=11, color="black")
pl.camera_position = [(x, y - 120, 16.0), (x, y, 16.0), (0, 0, 1)]
pl.camera.parallel_projection = True
pl.camera.parallel_scale = 10
pl.show(screenshot=shots[0])
pl = pv.Plotter(off_screen=True, window_size=(1600, 1100))
pl.set_background("white")
for m, c, op, nm in keep:
    if nm not in ("knob_volume",):
        pl.add_mesh(m, color=col.get(nm, c), opacity=0.3 if nm == "tampo" else 1.0)
pl.add_text("Guia de luz no tampo (transparente), sobre o D401", font_size=11, color="black")
pl.camera_position = [(x + 45, y - 60, 70), (x, y, 15), (0, 0, 1)]
pl.camera.parallel_projection = True
pl.camera.parallel_scale = 16
pl.show(screenshot=shots[1])
p = os.path.join(HERE, "out", "guia_luz_c5.json")
json.dump(res, open(p, "w", encoding="utf-8"), indent=1)
V.exige(shots + [p], T0, "guia_luz_c5")
