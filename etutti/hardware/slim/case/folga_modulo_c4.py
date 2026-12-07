"""C4 step 2 (CadQuery venv): clearance of the MicroMod screw head (pan head M2.5 x 3, R45SL (a)) to the floor of the recess under the module.
Head dimensions from Accu's page of SPP-M2.5-3-A2 (read 7 Dec 2026): D5.0 +0/-0.3, H 2.12 +0/-0.24 (DIN 7985Z / ISO 7045).  -> case/out/folga_modulo_c4.json"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..")))
import case as C  # noqa: E402
import verificacao as V  # noqa: E402

STANDOFF_H, LIMIT = 2.5, 0.3
T0 = V.inicio()
floor = C.L.FLOOR_T - C.MOD_RECESS[4]
pos = json.load(open(os.path.join(HERE, "..", "pcb", "principal", "posicao_principal.json"), encoding="utf-8"))["pecas"]["H101"]
heads = {"SHCL-M2.5-3-A2 H max 1,85 (APLICADO, R46SL)": 1.85, "SHCL H min 1,71": 1.71, "pan DIN 7985 H max 2,12": 2.12, "pan DIN 7985 H min 1,88": 1.88, "SIK escareado (anterior, 0,6 abaixo do cartao)": 0.6}
rows = {n: {"cartao_%.1f" % t: round(C.BOARD_BOT - STANDOFF_H - t - h - floor, 2) for t in (0.7, 0.8)} for n, h in heads.items()}
rep = {"piso_do_rebaixo_z": round(floor, 2), "face_de_baixo_da_placa_z": C.BOARD_BOT, "espacador_mm": STANDOFF_H, "limite_mm": LIMIT, "folgas_mm": rows,
       "altura_maxima_de_cabeca_para_0_3_mm_cartao_0_8": round(C.BOARD_BOT - STANDOFF_H - 0.8 - floor - LIMIT, 2),
       "piso_sob_o_rebaixo_mm": round(floor, 2), "H101_xy": [pos["x"], pos["y"]], "pes_perto": [list(f) for f in C.FEET if abs(f[0] - pos["x"]) < 8 and abs(f[1] - pos["y"]) < 8]}
V.forcar("folga_modulo_c4")
out = os.path.join(HERE, "out", "folga_modulo_c4.json")
json.dump(rep, open(out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(json.dumps(rep, indent=1, ensure_ascii=False))
V.exige([out], T0, "folga_modulo_c4")
