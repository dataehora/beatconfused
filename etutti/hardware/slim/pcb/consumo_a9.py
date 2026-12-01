"""eTutti Slim (R18SL / A9): current of the power chain with the PUSH switch: OFF, ON, and while the switch is pressed.  Plain python (stdlib).  Nothing measured: every number is a component value
of pcb/schematic.py, a datasheet line quoted in ELETRONICA.md A9 or the SPICE of pcb/spice/latch_push.py (which gave 3.80 uA OFF at 3.8 V).

    python etutti/hardware/slim/pcb/consumo_a9.py

OFF  : the cross-coupled latch (Q203/Q204) always has ONE side on: its pull-up (1 M, R251 or R252) conducts VBAT / 1 M.  The switch is open (0 A), Q212 / Q205 gates float to GND through
       R287 / R253 (no source), the TPL5111 / MCP6542 / divider / memory of the A8 sampler are gone.  Leakage allowance: AO3400A IGSS (gate leakage) on the 4 gates held by the latch and the
       two SET/KILL gates: 6 x 10 nA typical (datasheet maximum 100 nA each at 12 V, 0 at 0 V gate-source).
ON   : what the A9 hardware adds on the knob side: the pot (10 k +-20 % from +3V3 to GND) = 330 uA; the latch's own 1 M pull-up (3.3 uA); nothing else.
PRESSED: R286 220 ohm + switch 0.1 ohm + (R287 1 M || Q212 gate) = VBAT / 220 ohm, only while the switch is down (the Alps switch asks for >= 10 mA).
"""
import json
import os

R_LATCH, R_POT, R286 = 1.0e6, 10e3, 220.0


def main():
    res = {"revisao": "R18SL/A9", "desligado_uA": {}, "ligado_lado_do_knob_uA": {}, "apertado_mA": {}}
    for vb in (3.0, 3.7, 3.8, 4.2):
        typ = vb / R_LATCH * 1e6
        res["desligado_uA"]["%.1f V" % vb] = {"tipico": round(typ + 0.06, 2), "pior_caso": round(typ * 1.02 + 0.6, 2), "so_o_latch": round(typ, 2)}
    for vb in (3.0, 3.7, 4.2):
        res["apertado_mA"]["%.1f V" % vb] = round(vb / (R286 + 0.1) * 1e3, 2)
    res["ligado_lado_do_knob_uA"] = {"pot_10k_tipico": round(3.3 / R_POT * 1e6, 1), "pot_10k_mais_20pct": round(3.3 / (0.8 * R_POT) * 1e6, 1), "pot_10k_menos_20pct": round(3.3 / (1.2 * R_POT) * 1e6, 1),
                                     "latch": round(3.7 / R_LATCH * 1e6, 2), "total_tipico": round(3.3 / R_POT * 1e6 + 3.7 / R_LATCH * 1e6, 1)}
    res["a8_para_comparar"] = {"desligado_uA_tipico": 5.1, "ligado_lado_do_knob_uA": 310.0, "nota": "A8: TPL5111 + MCP6542 + divisor + memoria (consumo_a8.py); o A9 tira tudo isso"}
    res["pecas"] = {"sairam": ["U501 TPL5111", "U502 MCP6542", "D210", "D211", "D212", "D213", "Q210", "Q211", "R280", "R281", "R282", "R283", "R284", "R285", "C255", "C256", "C257", "C258", "C259"],
                    "entraram": ["R286 220 ohm", "R287 1 M", "Q212 AO3400A"], "mudaram": ["RV401: RK09L1140A2U -> Alps RK117 com chave de empurrar", "C260: ponto de ligacao (PUSH_G -> SETG)", "R253: SETG"]}
    print(json.dumps(res, indent=1, ensure_ascii=False))
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "consumo_a9.json")
    json.dump(res, open(path, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("consumo_a9.json")


if __name__ == "__main__":
    main()
