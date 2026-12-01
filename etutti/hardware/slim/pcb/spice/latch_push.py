"""eTutti Slim (R18SL / A9, item 8): SPICE of the power latch with the volume knob's PUSH switch.  ngspice (the DLL that ships with KiCad), plain CPython.

    python etutti/hardware/slim/pcb/spice/latch_push.py       -> pcb/spice/latch_push.json + latch_push.md ; exit != 0 if any case fails

Circuit = sheet E4 + I5 of pcb/schematic.py, part by part (AO3400A as a level-1 MOSFET with the datasheet's Vth range, Ciss ~ 0.63 nF):
  latch Q203/Q204 (cross-coupled, pull-ups R251/R252 1 M), Q201 (ARM -> SYSOFF; the BQ24075's SYSOFF has an internal ~5 M pull-up to VBAT), Q208 (USB present -> SYSOFF low),
  Q206 SET (firmware), Q207 KILL (firmware), R254/R255 100 k, Q205 (gate SETG, drain ARMB), C260 10 nF PUSH_G -> SETG, R253 1 M SETG -> GND, R286 220 ohm VBAT -> switch,
  R287 1 M PUSH_G -> GND, Q212 (PUSH_G -> PUSH_N).  The switch = Alps RK117: 100 mohm closed (datasheet), open = 1e12; bounce 5 ms on press and release (3 bounces).
  "ON" = SYSOFF below 0.5 V (battery connected to OUT).  The firmware's KILL is a behavioural source: 3.3 V for 50 ms at the time given, only while the instrument is ON.
The KILL pulse is time-gated only (the firmware is alive then: battery cases are ON, the USB case runs from the cable).  Cases: click with bounce (Vth 0.7 and 1.4 V), 1 ms tap, hold 3 s then KILL with the switch still held (must NOT come back), battery 3.0 / 2.8 / 4.2 V, USB present, OFF leakage.
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from roda_ngspice import run  # noqa: E402

HW = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HW)
import verificacao as V  # noqa: E402


def pwl_press(t_close, t_open, bounce=0.005, nb=3):
    """Control voltage of the switch (1 = closed) as a PWL: closes with nb bounces of `bounce` s, opens with the same."""
    pts, t = [(0.0, 0)], t_close
    for i in range(nb):
        pts += [(t, 0), (t + 1e-5, 1), (t + bounce / 2, 1), (t + bounce / 2 + 1e-5, 0)]
        t += bounce
    pts += [(t, 0), (t + 1e-5, 1)]
    t = t_open
    for i in range(nb):
        pts += [(t, 1), (t + 1e-5, 0), (t + bounce / 2, 0), (t + bounce / 2 + 1e-5, 1)]
        t += bounce
    pts += [(t, 1), (t + 1e-5, 0)]
    pts = sorted(set(pts))
    return " ".join("%.6f %d" % p for p in pts)


def deck(vbat, vth, press, kill_t=None, usb=False, tstop=2.0):
    sw = pwl_press(*press) if press else "0 0 1 0"
    if kill_t:
        kill = "B_KILL kill 0 V = 3.3 * u(time - %.4f) * u(%.4f - time)" % (kill_t, kill_t + 0.05)
    else:
        kill = "V_KILL kill 0 0"
    return """* latch + push switch, R18SL/A9
.model AO3400 NMOS (LEVEL=1 VTO=%.2f KP=6 LAMBDA=0.02 GAMMA=0 PHI=0.6)
VBAT vbat 0 %.2f
VBUS vbus 0 %s
R251 vbat arm 1MEG
R252 vbat armb 1MEG
M203 arm armb 0 0 AO3400
Cg203 armb 0 0.6n
M204 armb arm 0 0 AO3400
Cg204 arm 0 0.6n
RSYSOFF vbat sysoff 5MEG
M201 sysoff arm 0 0 AO3400
R256 vbus vbusg 100k
R257 vbusg 0 100k
M208 sysoff vbusg 0 0 AO3400
R254 set 0 100k
V_SET set 0 0
M206 armb set 0 0 AO3400
R255 kill 0 100k
%s
M207 arm kill 0 0 AO3400
R286 vbat pushv 220
S1 pushv pushg swcn 0 SWM
.model SWM SW (RON=0.1 ROFF=1e12 VT=0.5 VH=0.1)
V_SWCTL swcn 0 PWL(%s)
R287 pushg 0 1MEG
C260 pushg setg 10n
R253 setg 0 1MEG
M205 armb setg 0 0 AO3400
Cg205 setg 0 0.5n
M212 pushn pushg 0 0 AO3400
Cg212 pushg 0 0.5n
RPU pushn v33 50k
B_V33 v33 0 V = (v(sysoff) < 0.5) * 3.3
.ic v(arm)=0 v(armb)=%.2f v(sysoff)=%.2f
.tran 50u %.3f 0 %s uic
.end
""" % (vth, vbat, "5" if usb else "0", kill, sw, vbat, vbat, tstop, "200u" if tstop < 3 else "2m")


def at(res, name, t):
    ts = res["time"]
    i = min(range(len(ts)), key=lambda k: abs(ts[k] - t))
    return res[name][i]


def case(name, vbat, vth, press, checks, kill_t=None, usb=False, tstop=2.0):
    res = run(deck(vbat, vth, press, kill_t, usb, tstop), ["v(arm)", "v(armb)", "v(sysoff)", "v(pushn)", "i(vbat)", "v(setg)"])
    out = {"caso": name, "vbat": vbat, "vth": vth, "usb": usb, "resultados": []}
    ok = True
    for desc, fn in checks:
        val, passed = fn(res)
        out["resultados"].append({"verifica": desc, "valor": val, "ok": bool(passed)})
        ok &= bool(passed)
    out["ok"] = ok
    print("  case done:", name, out["ok"], flush=True)
    return out


def main():
    T0 = V.inicio()
    cases = []

    def lo(t, lim=0.5):
        return lambda r: (round(at(r, "v(sysoff)", t), 3), at(r, "v(sysoff)", t) < lim)

    def hi(t, lim=2.5):
        return lambda r: (round(at(r, "v(sysoff)", t), 3), at(r, "v(sysoff)", t) > lim)

    for vth in (0.7, 1.4):
        cases.append(case("clique com repique, 3,8 V, Vth %.1f V" % vth, 3.8, vth, (0.10, 0.50), [
            ("SYSOFF baixo (ligado) durante o clique, t = 0,2 s", lo(0.2)),
            ("continua ligado depois de soltar a chave, t = 1,5 s", lo(1.5)),
            ("PUSH_N (pino 25) < 0,5 V com a chave apertada, t = 0,3 s", lambda r: (round(at(r, "v(pushn)", 0.3), 3), at(r, "v(pushn)", 0.3) < 0.5)),
        ]))
    cases.append(case("toque de 1 ms (so a borda), 3,8 V, Vth 1,4 V", 3.8, 1.4, (0.10, 0.101, 0.0005, 1), [("liga mesmo com toque curtissimo, t = 1,0 s", lo(1.0))], tstop=1.2))
    for vb in (3.0, 2.8, 4.2):
        cases.append(case("clique, bateria %.1f V, Vth 1,4 V" % vb, vb, 1.4, (0.10, 0.50), [("liga, t = 1,5 s", lo(1.5, 0.5 * max(1.0, vb / 3.0)))]))
    cases.append(case("ligado, segurar 3 s, KILL do firmware com a chave ainda apertada", 3.8, 1.0, (0.10, 4.3), [
        ("ligou no primeiro clique, t = 0,6 s", lo(0.6)),
        ("desligou depois do KILL (SYSOFF alto), t = 3,6 s", hi(3.6)),
        ("NAO religou com a chave ainda apertada, t = 4,0 s", hi(4.0)),
        ("continua desligado depois de soltar, t = 5,5 s", hi(5.5)),
    ], kill_t=3.3, tstop=5.6))
    cases.append(case("USB presente: clique e KILL", 3.8, 1.0, (0.10, 0.50), [
        ("ligado pela USB antes do clique, t = 0,05 s", lo(0.05)),
        ("o clique arma o latch: ARM alto, t = 1,5 s", lambda r: (round(at(r, "v(arm)", 1.5), 3), at(r, "v(arm)", 1.5) > 2.5)),
        ("depois do KILL (t = 2,5 s) o latch cai e a USB mantem o SYSOFF baixo", lambda r: ((round(at(r, "v(arm)", 2.5), 3), round(at(r, "v(sysoff)", 2.5), 3)), at(r, "v(arm)", 2.5) < 0.5 and at(r, "v(sysoff)", 2.5) < 0.5)),
    ], kill_t=2.0, usb=True, tstop=2.6))
    cases.append(case("desligado, sem clique: corrente da bateria", 3.8, 1.0, None, [
        ("SYSOFF alto (desligado), t = 1,5 s", hi(1.5, 3.0)),
        ("corrente da bateria < 5 uA (so o pull-up de 1 M do latch), uA", lambda r: (round(-at(r, "i(vbat)", 1.5) * 1e6, 3), -at(r, "i(vbat)", 1.5) * 1e6 < 5.0)),
    ], tstop=1.6))
    cases.append(case("ligado, segundo clique (nao desliga)", 3.8, 1.0, (0.10, 0.60), [
        ("ligado antes, t = 0,9 s", lo(0.9)), ("ainda ligado depois de soltar e repicar, t = 1,8 s", lo(1.8))], tstop=1.9))
    print("cases run", len(cases), flush=True)
    allok = all(c["ok"] for c in cases)
    V.forcar("latch_push")
    json.dump({"revisao": "R18SL/A9", "quando": time.strftime("%Y-%m-%d %H:%M:%S"), "todos_ok": allok, "casos": cases},
              open(os.path.join(HERE, "latch_push.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    md = ["# SPICE do latch com a chave de empurrar (R18SL / A9)", "", "Gerado por `pcb/spice/latch_push.py` (ngspice.dll do KiCad). Modelo descrito no cabecalho do script.", "",
          "| Caso | Verificacao | Valor | Resultado |", "|---|---|---|---|"]
    for c in cases:
        for q in c["resultados"]:
            md.append("| %s | %s | %s | %s |" % (c["caso"], q["verifica"], q["valor"], "OK" if q["ok"] else "**FALHOU**"))
    open(os.path.join(HERE, "latch_push.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    for c in cases:
        print(("OK    " if c["ok"] else "FALHA ") + c["caso"], [q["valor"] for q in c["resultados"]])
    V.exige([os.path.join(HERE, "latch_push.json"), os.path.join(HERE, "latch_push.md")], T0, "latch_push")
    if not allok:
        V.falha("algum caso do latch falhou", 1)


if __name__ == "__main__":
    main()
