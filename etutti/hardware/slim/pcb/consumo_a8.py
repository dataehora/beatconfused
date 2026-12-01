"""eTutti Slim (R17SL / A8): current of the OFF sampler (TPL5111 + MCP6542, sheet I5) with the instrument OFF and ON, the wake threshold in % of the pot's travel, the wake latency.
Plain python (stdlib).  Every number comes from a datasheet line quoted in ELETRONICA.md A8 or from a component value of pcb/schematic.py; nothing is measured.

    python etutti/hardware/slim/pcb/consumo_a8.py

Model (pulse every tIP, VSNS = VBAT - 0.3 V (DRVn VOH at <= 100 uA, SNAS659B) - 0.2 V (D210, B5819W at ~70 uA)):
  OFF, knob in OFF (the usual case):   I = I_TPL + f * [ (I_pot + I_div + I_comp) * tp + q_Cs + q_Cd ] + leaks,  f = 1 / tIP
  OFF, knob out (after an automatic switch-off):  + f * (C253 * V_wiper_max + C259 * VSNS) + VSNS / R253 * tp * f
Comparator threshold: wake when wiper > THR;  wiper = x * VSNS * Rp / (Rp + Rs),  THR = VSNS * R284 / (R283 + R284)  ->  x_thr = (R284 / (R283 + R284)) * (Rp + Rs) / Rp
  worst case: Rp +-20 %, resistors +-1 %, comparator offset +-7 mV, hysteresis 3.3 mV typ (6.5 max) -> the knob must be above x_thr + hys to wake, below x_thr - hys to be in OFF.
"""
import json
import math
import os

# ---- components (pcb/schematic.py)
R_S, R_P, R283, R284, R_D, C_D = 47e3, 10e3, 1.0e6, 10e3, 100e3, 10e-9
C_S, C253, C259, C260, R253 = 4.7e-9, 100e-9, 4.7e-9, 10e-9, 1.0e6
I_TPL_TYP, I_TPL_MAX = 35e-9, 50e-9          # TPL5111, SNAS659B 6.5 (operation mode, DONE/EN at the rails)
I_COMP_TYP, I_COMP_MAX = 0.6e-6, 1.0e-6      # MCP6542 per comparator, DS21696F
VOS, HYS_TYP, HYS_MAX = 7e-3, 3.3e-3, 6.5e-3  # MCP6542 offset max, hysteresis
V_DROP = 0.3 + 0.2


def pulse_s(tol=1.0):
    return 1.204 * R_D * C_D * tol + 20e-6    # DONE at 0.7 VDD (1.204 tau) + the timer's own delay (< 20 us assumed)


def off_current(vbat, tip=0.3, knob_out=False, case="typ"):
    tol = 1.1 if case == "max" else 1.0
    vsns = vbat - V_DROP
    tp = pulse_s(tol)
    rp = R_P * (0.8 if case == "max" else 1.0)
    i_pot = vsns / (R_S + rp)
    i_div = vsns / (R283 + R284)
    i_comp = 2 * (I_COMP_MAX if case == "max" else I_COMP_TYP)
    q = C_S * vsns + C_D * 0.7 * (vbat - 0.3)
    f = 1.0 / tip
    i = (I_TPL_MAX if case == "max" else I_TPL_TYP) + f * ((i_pot + i_div + i_comp) * tp + q)
    i += 20e-9                                   # Q210 / Q211 / D213 leakage (an allowance; none of them is specified below ~1 uA at 24 V, typically pA at 3 V)
    if knob_out:
        vw = vsns * rp / (R_S + rp)
        i += f * (C253 * vw + (C259 + C260) * vsns) + (vsns / R253) * tp * f
    return i


def on_current(vbat):
    """Instrument ON: +3V3 holds VSNS and POT_T (D211/D212, ~0.25 V drop); the comparators are powered all the time."""
    v33 = 3.3 - 0.25
    i_pot = v33 / R_P                             # 10 k from POT_T to GND
    i_div = v33 / (R283 + R284)
    i_comp = 2 * I_COMP_TYP
    i_tpl = I_TPL_TYP + (1.0 / 0.3) * (C_D * 0.7 * (vbat - 0.3) + 0 * C_S) + 0.0      # the timer keeps pulsing: C_D charge per pulse
    return {"pot_uA": i_pot * 1e6, "divisor_uA": i_div * 1e6, "comparadores_uA": i_comp * 1e6, "timer_uA": i_tpl * 1e6, "total_uA": (i_pot + i_div + i_comp + i_tpl) * 1e6}


def thresholds():
    """x_thr in % of the travel: nominal and worst cases."""
    out = {}
    k = R284 / (R283 + R284)
    for name, (rp_f, rs_f, k_f, dv) in {
            "nominal": (1.0, 1.0, 1.0, 0.0),
            "acorda_minimo": (1.2, 1.01, 0.98, -(VOS + HYS_MAX / 2)),     # smallest wake position: pot +20 %, offset and hysteresis in favour of waking early
            "acorda_maximo": (0.8, 0.99, 1.02, +(VOS + HYS_MAX / 2))}.items():
        rp, rs = R_P * rp_f, R_S * rs_f
        vsns = 3.7 - V_DROP
        thr = vsns * k * k_f + dv
        x = thr / (vsns * rp / (rp + rs))
        out[name] = round(100 * x, 2)
    return out


def main():
    res = {"tIP_s": 0.3, "pulso_ms": round(pulse_s() * 1e3, 3)}
    for tip in (0.3, 0.2):
        for vb in (3.0, 3.7, 4.2):
            res["off_%dms_%.1fV_uA" % (tip * 1e3, vb)] = {"tip": round(off_current(vb, tip) * 1e6, 3), "max": round(off_current(vb, tip, case="max") * 1e6, 3),
                                                           "knob_fora": round(off_current(vb, tip, True) * 1e6, 3), "knob_fora_max": round(off_current(vb, tip, True, "max") * 1e6, 3)}
    res["on_uA"] = {("%.1fV" % vb): {k: round(v, 3) for k, v in on_current(vb).items()} for vb in (3.0, 3.7, 4.2)}
    res["limiar_pct_do_curso"] = thresholds()
    res["pico_pot_uA"] = round(((3.7 - V_DROP) / (R_S + R_P)) * 1e6, 1)
    res["latencia_ms"] = {"media": 150, "pior": 400, "nota": "tIP 300 ms +-100 ms (SNAS659B: precisao de +-100 ms abaixo de 1 s); mais o boot do RT1062 (nao medido)"}
    print(json.dumps(res, indent=1))
    return res


if __name__ == "__main__":
    main()
