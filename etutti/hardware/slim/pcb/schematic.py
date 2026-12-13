"""Write the eTutti Slim main-board schematic (SPEC R1SL, stage 1), run ERC, check the netlist.

    python etutti/hardware/slim/pcb/schematic.py

Plain CPython (stdlib only); it calls KiCad 10's kicad-cli for ERC and for the netlist that is checked back against the nets
declared here. Independent of the Student V4 (the writer machinery was copied, not imported). The circuit is data: one PARTS
list per sheet (P MicroMod Teensy socket (chip-down version: git, commit f383f48), E power, F headphone codec, I interface, R ruler connectors). Nothing is placed or routed.

Writes (under etutti/hardware/slim/pcb/): kicad/slim.kicad_pro, slim.kicad_sch (root) + slim_<S>.kicad_sch, slim.kicad_sym,
sym-lib-table, fp-lib-table, slim.pretty/; build/slim_erc.json, slim_netlist.net; bom_esquema.csv.
Exits non-zero on an ERC error or a netlist mismatch.
"""
import csv
import json
import os
import re
import subprocess
import sys
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sexpr as S  # noqa: E402
import footprints  # noqa: E402

KICAD = "C:/Program Files/KiCad/10.0"
KICAD_SYM = KICAD + "/share/kicad/symbols"
KICAD_FP = KICAD + "/share/kicad/footprints"
KICAD_CLI = KICAD + "/bin/kicad-cli.exe"
KDIR = os.path.join(HERE, "kicad")
BUILD = os.path.join(HERE, "build")
PROJECT = "slim"
LIB = "slim"
DATE = "2026-12-13"
REV = "Slim R58SL C9"

NS = uuid.UUID("a4c1e7d2-5b93-4f08-8d6a-31b7c9e0f5d4")


def uid(*key):
    return str(uuid.uuid5(NS, "/".join(str(k) for k in key)))


# ====================================================================== symbols
_libs = {}


def _lib(name):
    if name not in _libs:
        root = S.parse(open(os.path.join(KICAD_SYM, name + ".kicad_sym"), encoding="utf-8").read())
        _libs[name] = {s[1]: s for s in S.find(root, "symbol")}
    return _libs[name]


def _rename(sym, new):
    old = sym[1]
    sym[1] = S.Q(new)
    for sub in S.find(sym, "symbol"):
        sub[1] = S.Q(new + sub[1][len(old):])
    return sym


def _copy(n):
    return [_copy(x) for x in n] if isinstance(n, list) else n


def kicad_symbol(lib, name):
    """A KiCad library symbol, with 'extends' flattened."""
    s = _copy(_lib(lib)[name])
    ext = S.first(s, "extends")
    if not ext:
        return s
    parent = _rename(kicad_symbol(lib, ext[1]), name)
    own = {p[1]: p for p in S.find(s, "property")}
    out = ["symbol", S.Q(name)]
    for item in parent[2:]:
        if isinstance(item, list) and item[0] == "property" and item[1] in own:
            out.append(own.pop(item[1]))
        elif isinstance(item, list) and item[0] == "symbol":
            continue
        else:
            out.append(item)
    out += list(own.values())
    out += S.find(parent, "symbol")
    return out


def _pin(num, name, etype, x, y, ang):
    return ["pin", etype, "line", ["at", str(x), str(y), str(ang)], ["length", "2.54"],
            ["name", S.Q(name), ["effects", ["font", ["size", "1.27", "1.27"]]]],
            ["number", S.Q(num), ["effects", ["font", ["size", "1.27", "1.27"]]]]]


def _prop(key, val, x, y, hide=False):
    p = ["property", S.Q(key), S.Q(val), ["at", str(x), str(y), "0"]]
    if hide:
        p.append(["hide", "yes"])
    p.append(["effects", ["font", ["size", "1.27", "1.27"]]])
    return p


def box_symbol(name, ref, units, description=""):
    """A plain box symbol: units = [(left_pins, right_pins)], pin = (num, name, type)."""
    sym = ["symbol", S.Q(name), ["pin_names", ["offset", "1.016"]], ["exclude_from_sim", "no"],
           ["in_bom", "yes"], ["on_board", "yes"]]
    maxlen = max(len(p[1]) for lp, rp in units for p in lp + rp)
    half = max(5.08, round(((maxlen * 1.27 + 2.0) / 2.54) + 0.5) * 2.54)
    tallest = max(max(len(lp), len(rp)) for lp, rp in units)
    top = (tallest + 1) * 2.54 / 2
    sym += [_prop("Reference", ref, 0, round(top + 3.81, 2)), _prop("Value", name, 0, round(-top - 3.81, 2)),
            _prop("Footprint", "", 0, 0, True), _prop("Datasheet", "", 0, 0, True),
            _prop("Description", description, 0, 0, True)]
    for u, (lp, rp) in enumerate(units, 1):
        n = max(len(lp), len(rp))
        y0 = round(((n - 1) // 2) * 2.54, 2)
        body = ["symbol", S.Q("%s_%d_1" % (name, u)),
                ["rectangle", ["start", str(-half), str(round(y0 + 2.54, 2))],
                 ["end", str(half), str(round(y0 - n * 2.54, 2))],
                 ["stroke", ["width", "0.254"], ["type", "default"]], ["fill", ["type", "background"]]]]
        for side, pins in ((-1, lp), (1, rp)):
            for i, p in enumerate(pins):
                if p is None:
                    continue
                x = round(side * (half + 2.54), 2)
                body.append(_pin(p[0], p[1], p[2], x, round(y0 - i * 2.54, 2), 0 if side < 0 else 180))
        sym.append(body)
    return sym


# MicroMod M.2 Key E pads, as the SparkFun MicroMod Teensy wires them
# (Hardware/MicroMod-Teensy.sch, J1 "MICROMOD-2222"): pad -> (MicroMod name, Teensy pin or role).
# Pads 13, 15, 21, 23 are not connected on the Teensy module.
MM_PADS = {
    1: ("GND", "GND"), 2: ("3.3V", "3V3"), 3: ("USB_D+", "USB1 D+"), 4: ("3.3V_EN", "28"),
    5: ("USB_D-", "USB1 D-"), 6: ("RESET#", "ONOFF"), 7: ("GND", "GND"), 8: ("G11", "27/A13"),
    9: ("USB_VIN", "VUSB"), 10: ("D0", "4"), 11: ("BOOT#", "PROGRAM"), 12: ("I2C_SDA", "18/A4"),
    13: ("RTS1", "-"), 14: ("I2C_SCL", "19/A5"), 15: ("CTS1", "-"), 16: ("I2C_INT#", "29"),
    17: ("TX1", "1"), 18: ("D1", "5"), 19: ("RX1", "0"), 20: ("RX2", "16/A2"), 21: ("SWDCK", "-"),
    22: ("TX2", "17/A3"), 23: ("SWDIO", "-"),
    32: ("PWM0", "3"), 33: ("GND", "GND"), 34: ("A0", "14/A0"), 35: ("USBHOST_D+", "USB2 D+"),
    36: ("GND", "GND"), 37: ("USBHOST_D-", "USB2 D-"), 38: ("A1", "15/A1"), 39: ("GND", "GND"),
    40: ("G0", "40"), 41: ("CAN_RX", "30"), 42: ("G1", "41"), 43: ("CAN_TX", "31"), 44: ("G2", "42"),
    45: ("GND", "GND"), 46: ("G3", "43"), 47: ("PWM1", "2"), 48: ("G4", "44"),
    49: ("BATT_VIN/3", "22/A8"), 50: ("AUD_BCLK", "21/A7"), 51: ("I2C_SDA1", "25/A11"),
    52: ("AUD_LRCLK", "20/A6"), 53: ("I2C_SCL1", "24/A10"), 54: ("AUD_IN", "8"), 55: ("SPI_CS#", "10"),
    56: ("AUD_OUT", "7"), 57: ("SPI_SCK", "13"), 58: ("AUD_MCLK", "23/A9"), 59: ("SPI_SDO", "11"),
    60: ("SDIO_SCK", "36"), 61: ("SPI_SDI", "12"), 62: ("SDIO_CMD", "37"), 63: ("G10", "33"),
    64: ("SDIO_DATA0", "35"), 65: ("G9", "32"), 66: ("SDIO_DATA1", "34"), 67: ("G8", "26/A12"),
    68: ("SDIO_DATA2", "39"), 69: ("G7", "9"), 70: ("SDIO_DATA3", "38"), 71: ("G6", "6"),
    72: ("RTC_3V", "VBAT SNVS"), 73: ("G5", "45"), 74: ("3.3V", "3V3"), 75: ("GND", "GND"),
}


def micromod_symbol():
    """M.2 Key E socket with the MicroMod Teensy's pad names: 'MicroMod name / Teensy pin'."""
    def pin(n):
        nm, role = MM_PADS[n]
        if nm == "GND":
            return (str(n), "GND", "power_in")
        if nm == "3.3V":
            return (str(n), "3.3V", "power_in")
        if nm == "USB_VIN":
            return (str(n), "USB_VIN", "input")
        label = nm if role in ("-", "GND", "3V3") or nm == role else "%s (%s)" % (nm, role)
        return (str(n), label, "passive" if role in ("-", "USB1 D+", "USB1 D-", "USB2 D+", "USB2 D-", "VBAT SNVS")
                else "bidirectional")
    power = [1, 7, 33, 36, 39, 45, 75, 2, 74, 9, 4, 6, 11, 72]
    rest = [n for n in sorted(MM_PADS) if n not in power]
    h = (len(rest) + 1) // 2
    unit1 = ([pin(n) for n in power] + [("MP", "MP", "passive")], [])
    unit2 = ([pin(n) for n in rest[:h]], [pin(n) for n in rest[h:]])
    return box_symbol("MicroMod_M.2_E", "J", [unit1, unit2],
                      "M.2 Key E socket (67 pins) for a SparkFun MicroMod processor; pin names = MicroMod name "
                      "(Teensy MicroMod pin)")


def jack_symbol():
    return box_symbol("PJ-327A", "J", [([("1", "S", "passive"), ("2", "S", "passive")],
                                        [("4", "T", "passive"), ("5", "TN", "passive"), ("3", "R", "passive")])],
                      "3.5 mm stereo jack, tip switch (5 NC against 4)")


def led_pins(s):
    """LED_Dual_AAKK renumbered to the 1615 part's pads: A1 = 1 (red), K1 = 2, A2 = 3 (green), K2 = 4."""
    new = {"A1": "1", "K1": "2", "A2": "3", "K2": "4"}

    def walk(n):
        for x in n:
            if isinstance(x, list) and x and x[0] == "pin":
                nm = S.first(x, "name")[1]
                S.first(x, "number")[1] = S.Q(new[nm])
            elif isinstance(x, list):
                walk(x)
    walk(s)


def jack_symbol():
    return box_symbol("PJ-320A", "J", [([("2", "R2", "passive")],
                                        [("4", "T", "passive"), ("5", "S", "passive"), ("3", "R1", "passive")])],
                      "3.5 mm 4-pole (TRRS) jack XKB PJ-320A, no tip switch: 4 tip (L), 3 ring1 (R), 2 ring2 (virtual ground), 5 sleeve (not connected)")


def led_pins3(s):
    """LED_Dual_KAK (common anode) renumbered to the XL-B324SURSYGW leads (data sheet p.7): 1 = green (yellow-green) cathode, 3 = common anode, 2 = red cathode."""
    new = {"K1": "1", "A": "3", "K2": "2"}

    def walk(n):
        for x in n:
            if isinstance(x, list) and x and x[0] == "pin":
                nm = S.first(x, "name")[1]
                S.first(x, "number")[1] = S.Q(new[nm])
            elif isinstance(x, list):
                walk(x)
    walk(s)


def tmag_symbol():
    return box_symbol("TMAG5253BA3", "U", [([("1", "VCC", "power_in"), ("3", "EN", "input")],
                                            [("4", "OUT", "output"), ("2", "GND", "power_in"),
                                             ("5", "EP", "passive")])],
                      "TI TMAG5253 linear Hall sensor with enable, X2SON-4")


SYMBOLS = {}       # name -> sexpr (top-level name = name)


def sym(name, lib=None, base=None, fix=None):
    """Register a symbol under our library name `name`."""
    if name in SYMBOLS:
        return name
    if lib == "custom":
        s = base()
    else:
        s = _rename(kicad_symbol(lib, base or name), name)
    def walk(n):   # unspecified pins only warn in ERC; ours are all passive in fact
        for x in n:
            if isinstance(x, list) and x and x[0] == "pin" and x[1] == "unspecified":
                x[1] = "passive"
            elif isinstance(x, list):
                walk(x)
    walk(s)
    if fix:
        fix(s)
    SYMBOLS[name] = s
    return name


def pin_table(name):
    """{(unit): [(num, name, type, x, y, ang)]}; unit 0 = shared by all units."""
    out = {}
    for sub in S.find(SYMBOLS[name], "symbol"):
        m = re.match(r".*_(\d+)_(\d+)$", sub[1])
        unit = int(m.group(1))
        if m.group(2) != "1" and unit != 0:   # De Morgan alternates
            continue
        for p in S.find(sub, "pin"):
            at = S.first(p, "at")
            out.setdefault(unit, []).append((S.first(p, "number")[1], S.first(p, "name")[1], p[1],
                                             float(at[1]), float(at[2]), int(float(at[3]))))
    return out


# ====================================================================== parts
FP = {
    "0402R": "Resistor_SMD:R_0402_1005Metric", "0402C": "Capacitor_SMD:C_0402_1005Metric",
    "0603C": "Capacitor_SMD:C_0603_1608Metric", "0805C": "Capacitor_SMD:C_0805_2012Metric",
    "0603L": "Inductor_SMD:L_0603_1608Metric", "0805L": "Inductor_SMD:L_0805_2012Metric",
    "SOT23": "Package_TO_SOT_SMD:SOT-23", "SOT235": "Package_TO_SOT_SMD:SOT-23-5",
    "SOT236": "Package_TO_SOT_SMD:SOT-23-6",
}

# (lcsc, class, est. unit price USD, status). Prices are estimates (LCSC/JLCPCB pages
# give no price to a script); class "basica"/"estendida"; status final/conferir.
PASSIVES = {
    ("C", "100nF", "0402"): ("C1525", "basica", 0.001, "final"),
    ("C", "10nF", "0402"): ("C15195", "basica", 0.001, "final"),
    ("C", "4.7nF", "0402"): ("C1538", "basica", 0.001, "final"),
    ("C", "220nF", "0402"): ("C16772", "basica", 0.002, "conferir"),
    ("C", "150nF", "0402"): ("", "estendida", 0.003, "conferir"),
    ("C", "1uF", "0402"): ("C52923", "basica", 0.002, "final"),
    ("C", "2.2uF", "0402"): ("C12530", "basica", 0.003, "conferir"),
    ("C", "4.7uF", "0603"): ("C19666", "basica", 0.004, "final"),
    ("C", "4.7uF", "0402"): ("C23733", "basica", 0.003, "conferir"),
    ("C", "10uF", "0402"): ("C15525", "basica", 0.004, "conferir"),
    ("C", "10uF", "0603"): ("C19702", "basica", 0.005, "final"),
    ("C", "10uF", "0805"): ("C15850", "basica", 0.008, "final"),
    ("C", "12pF", "0402"): ("C1547", "basica", 0.001, "conferir"),
    ("C", "20pF", "0402"): ("C1554", "basica", 0.001, "conferir"),
    ("R", "100", "0402"): ("C25076", "basica", 0.001, "final"),
    ("R", "33", "0402"): ("C25105", "basica", 0.001, "final"),                 # A11: the 47 ohm C25118 is EXTENDED on the JLCPCB (conferir_bom_slim.py, 1 dez 2026)
    ("R", "220", "0402"): ("C25091", "basica", 0.001, "final"),                # A11: the 270 ohm C25190 is a 0603 EXTENDED part; 220 ohm 0402 is Basic
    ("R", "270", "0402"): ("C25099", "estendida", 0.001, "final"),           # C9: LED lateral verde (C25099 conferido na biblioteca da JLCPCB, 13 dez 2026)
    ("R", "330", "0402"): ("C25104", "basica", 0.001, "conferir"),
    ("R", "470", "0402"): ("C25117", "basica", 0.001, "conferir"),
    ("R", "820", "0402"): ("C25135", "estendida", 0.001, "final"),           # C9: LED lateral vermelho (idem)
    ("R", "1k", "0402"): ("C11702", "basica", 0.001, "final"),
    ("R", "1.5k", "0402"): ("C25867", "basica", 0.001, "conferir"),
    ("R", "1.8k", "0402"): ("C25811", "basica", 0.001, "conferir"),
    ("R", "2.2k", "0402"): ("C25879", "basica", 0.001, "conferir"),
    ("R", "5.1k", "0402"): ("C25905", "basica", 0.001, "final"),
    ("R", "10k", "0402"): ("C25744", "basica", 0.001, "final"),
    ("R", "100k", "0402"): ("C25741", "basica", 0.001, "final"),
    ("R", "680k", "0402"): ("", "estendida", 0.002, "conferir"),
    ("R", "1M", "0402"): ("C26083", "basica", 0.001, "final"),
    ("R", "2.2M", "0402"): ("", "estendida", 0.002, "conferir"),
}

SHEETS = [("P", "Processador"), ("E", "Energia"), ("F", "Fone"), ("I", "Interface"),
          ("A", "Alto-falante"), ("T", "Teclas")]
PARTS = {s: [] for s, _ in SHEETS}
CUR = ["P"]


def part(ref, symbol, value, nets, code, fp="", lcsc="", cls="", price=None, mount="JLC", status="conferir",
         note="", dnp=False, rot=0, nc_rest=False, datasheet=""):
    PARTS[CUR[0]].append(dict(ref=ref, sym=symbol, value=value, nets=nets, code=code, fp=fp, lcsc=lcsc, cls=cls,
                              price=price, mount=mount, status=status, note=note, dnp=dnp, rot=rot,
                              nc_rest=nc_rest, datasheet=datasheet, sheet=CUR[0]))


def RC(kind, ref, value, a, b, code, size="0402", note="", dnp=False):
    lc, cls, price, st = PASSIVES[(kind, value, size)]
    fp = FP[size + kind]
    part(ref, sym("R", "Device") if kind == "R" else sym("C", "Device"), value, {"1": a, "2": b}, code, fp=fp,
         lcsc=lc, cls=cls, price=price, status=st, note=note, dnp=dnp, rot=90,
         mount="nao montar" if dnp else "JLC")


R = lambda *a, **k: RC("R", *a, **k)   # noqa: E731
C = lambda *a, **k: RC("C", *a, **k)   # noqa: E731


def bat54c(ref, a1, a2, k, code, note=""):
    part(ref, sym("BAT54C", "Diode"), "BAT54C", {"1": a1, "2": a2, "3": k}, code, fp=FP["SOT23"],
         lcsc="C134405", cls="estendida", price=0.02, status="final", note=note,
         datasheet="https://www.diodes.com/assets/Datasheets/ds11005.pdf")


def pmos(ref, g, s, d, code, note=""):
    part(ref, sym("AO3401A", "Transistor_FET"), "AO3401A", {"1": g, "2": s, "3": d}, code, fp=FP["SOT23"],
         lcsc="C15127", cls="basica", price=0.01, status="final", note=note,
         datasheet="https://www.aosmd.com/res/datasheets/AO3401A.pdf")


def nmos(ref, g, s, d, code, note=""):
    part(ref, sym("AO3400A", "Transistor_FET"), "AO3400A", {"1": g, "2": s, "3": d}, code, fp=FP["SOT23"],
         lcsc="C20917", cls="basica", price=0.01, status="final", note=note,
         datasheet="https://www.aosmd.com/res/datasheets/AO3400A.pdf")


def gate(ref, kind, a, b, y, vcc, code, note=""):
    if kind == "04":
        nets = {"1": "NC", "2": a, "3": "GND", "4": y, "5": vcc}
        lc = "C7827"
    else:
        nets = {"1": a, "2": b, "3": "GND", "4": y, "5": vcc}
        lc = "C7666"
    part(ref, sym("74LVC1G" + kind, "74xGxx"), "74LVC1G" + kind, nets, code, fp=FP["SOT235"], lcsc=lc,
         cls="estendida", price=0.03, status="final", note=note,
         datasheet="https://www.ti.com/lit/ds/symlink/sn74lvc1g%s.pdf" % kind)


PASSIVES.update({
    ("R", "4.7k", "0402"): ("C25900", "basica", 0.001, "final"),
    ("R", "22k", "0402"): ("C25768", "basica", 0.001, "final"),
    ("R", "47k", "0402"): ("C25792", "basica", 0.001, "final"),
    ("R", "2.2M", "0402"): ("C11490", "estendida", 0.002, "final"),
    ("R", "1.5k", "0402"): ("C25867", "basica", 0.001, "conferir"),
    ("R", "1.8k", "0402"): ("C25871", "estendida", 0.001, "conferir"),
    ("C", "150nF", "0402"): ("C162182", "estendida", 0.0135, "final"),
})
SHEETS[:] = [("P", "Processador"), ("E", "Energia"), ("F", "Fone"), ("I", "Interface"), ("R", "Reguas")]
PARTS.clear()
PARTS.update({s: [] for s, _ in SHEETS})


def bav70(ref, a1, a2, k, code, note=""):
    """Basic common-cathode pair (SOT-23: 1 A1, 2 A2, 3 K); the symbol is the BAT54C's."""
    part(ref, sym("BAT54C", "Diode"), "BAV70", {"1": a1, "2": a2, "3": k}, code, fp=FP["SOT23"],
         lcsc="C68978", cls="basica", price=0.015, status="final", note=note,
         datasheet="https://www.lcsc.com/product-detail/C68978.html")


def diode(ref, kind, anode, cathode, code, note=""):
    """Single SOD-123 diode (KiCad Device:D / D_Schottky: pin 1 = K, 2 = A; Diode_SMD:D_SOD-123 pad 1 = K, 2 = A). kind 'S' = B5819W SL (Basic, Schottky), 'D' = 1N4148W (Basic, silicon)."""
    if kind == "S":
        part(ref, sym("D_Schottky", "Device"), "B5819W SL", {"1": cathode, "2": anode}, code, fp="Diode_SMD:D_SOD-123", lcsc="C8598", cls="basica", price=0.01, status="final", note=note,
             datasheet="https://www.lcsc.com/product-detail/C8598.html")
    else:
        part(ref, sym("D", "Device"), "1N4148W", {"1": cathode, "2": anode}, code, fp="Diode_SMD:D_SOD-123", lcsc="C81598", cls="basica", price=0.005, status="final", note=note,
             datasheet="https://www.lcsc.com/product-detail/C81598.html")


def pot_symbol():
    """Alps RK117 11 mm vertical 10 k pot with momentary push switch: 1 / 3 track ends, 2 wiper, S1/S2 switch, MP = the 2 metal lugs (R18SL)."""
    return box_symbol("RK117_POT", "RV", [([("1", "END1", "passive"), ("2", "WIPER", "passive"), ("3", "END3", "passive")], [("S1", "SW_A", "passive"), ("S2", "SW_B", "passive"), ("MP", "MP", "passive")])],
                      "Alps RK117 11 mm vertical pot, 10 k linear (1B), 0.5 mm momentary push switch: 1-3 track, 2 wiper, S1/S2 switch, MP lugs")


def tpl5111_symbol():
    """TI TPL5111 nano-power timer, SOT-23-6 (TSOT-23-6 DDC): 1 VDD, 2 GND, 3 DELAY/M_DRV, 4 DONE, 5 DRVn, 6 EN/ONE_SHOT (datasheet SNAS659B, figure 'Pin Configuration')."""
    return box_symbol("TPL5111", "U", [([("1", "VDD", "passive"), ("6", "EN/ONE_SHOT", "passive"), ("3", "DELAY/M_DRV", "passive")],
                                       [("5", "DRVn", "passive"), ("4", "DONE", "passive"), ("2", "GND", "passive")])],
                      "TI TPL5111 nano-power system timer (35 nA): DRVn pulse every tIP, shortened by DONE")


def mcp6542_symbol():
    """Microchip MCP6542 dual push-pull nano-power comparator with hysteresis, SOIC-8 (DS21696): 1 OUTA, 2 VINA-, 3 VINA+, 4 VSS, 5 VINB+, 6 VINB-, 7 OUTB, 8 VDD."""
    return box_symbol("MCP6542", "U", [([("2", "INA-", "passive"), ("3", "INA+", "passive"), ("6", "INB-", "passive"), ("5", "INB+", "passive"), ("8", "VDD", "passive")],
                                       [("1", "OUTA", "passive"), ("7", "OUTB", "passive"), ("4", "VSS", "passive")])],
                      "Microchip MCP6542 dual comparator, push-pull, 0.6 uA per comparator, 3.3 mV hysteresis, 1.6-5.5 V")


def rotary7_symbol():
    """Alps SRBV170701: 7 positions (contacts 2..8, 9 virtual), 1 and 10 common, MP = the 2 metal lugs."""
    left = [("1", "C1", "passive"), ("10", "C2", "passive")] + [(str(i), "P%d" % (i - 1), "passive") for i in range(2, 9)]
    right = [("9", "NC9", "passive"), ("MP", "MP", "passive")]
    return box_symbol("SRBV_7P", "SW", [(left, right)], "Alps SRBV170701 7-position non-shorting rotary switch, 30 deg, vertical, 10 pins (1 and 10 common, 2..8 positions, 9 virtual)")


# ---------------------------------------------------------------- P: processor (SparkFun MicroMod Teensy, R40SL / A19)
CUR[0] = "P"
sym("MicroMod_M.2_E", "custom", micromod_symbol)

# Teensy MicroMod pin -> net (same Teensy numbers as the chip-down Slim, except LED_R: pin 13 -> 9, because the module has its own blue LED on pin 13). Pin map in pcb/PINOS.md
TEENSY_NETS = {
    "0": "CHG_STAT", "1": "PGOOD_N", "2": "SCAN_DATA_P", "3": "SCAN_CLK_P", "4": "SCAN_LATCH_P", "5": "LED_G", "6": "SET",
    "7": "I2S_TX", "9": "LED_R", "10": "KILL", "14/A0": "OUT_R1", "15/A1": "OUT_R2", "16/A2": "VBAT_S", "17/A3": "VOL_ADC",
    "18/A4": "I2C_SDA", "19/A5": "I2C_SCL", "20/A6": "I2S_LRCLK", "21/A7": "I2S_BCLK", "22/A8": "REG_ADC", "23/A9": "AUD_MCLK_P",
    "25/A11": "PUSH_N", "26/A12": "OUT_R3", "27/A13": "OUT_R4",
}


def p1_nets():
    nets = {"MP": "GND"}
    for n, (nm, role) in MM_PADS.items():
        if nm == "GND":
            nets[str(n)] = "GND"
        elif nm == "3.3V":
            nets[str(n)] = "+3V3"
        elif nm == "USB_VIN":
            nets[str(n)] = "VBUS"
        elif role == "USB1 D+":
            nets[str(n)] = "USB_DP"
        elif role == "USB1 D-":
            nets[str(n)] = "USB_DN"
        elif role == "PROGRAM":
            nets[str(n)] = "PROG"
        elif role in TEENSY_NETS:
            nets[str(n)] = TEENSY_NETS[role]
        else:
            nets[str(n)] = "NC"        # incl. 3.3V_EN (pad 4: the 3V3 is never switched by the module), RESET#/ONOFF (pad 6), RTC_3V (pad 72)
    missing = set(TEENSY_NETS) - {r for _, r in MM_PADS.values()}
    if missing:
        raise SystemExit("Teensy pins not on the MicroMod connector: %s" % sorted(missing))
    return nets


part("J101", "MicroMod_M.2_E", "91302-42-067RCE", p1_nets(), "P1", fp="slim:%s" % footprints.M2_NAME, lcsc="C48985906",
     cls="estendida", price=1.26, status="conferir",
     note="UMAX M.2 Key E 67 pinos, 0,5 mm, 4,2 mm; footprint da Viaggio MicroMod (desenho UMAX C-91302-42 rev C); face de baixo, montado pela JLCPCB; "
          "modulo SparkFun MicroMod Teensy DEV-16402 (comprado a parte) encaixado em casa. O modulo NAO tem regulador: recebe 3,3 V nos pads 2 e 74 (esquema da SparkFun v13)",
     datasheet="https://datasheet.lcsc.com/datasheet/pdf/fa57621554b717c54a395d0658cff748.pdf?productCode=C48985906")
part("H101", sym("MountingHole_Pad", "Mechanical"), "9774025151R", {"1": "GND"}, "P1", fp="slim:Standoff_SMD_M2.5_H2.5", lcsc="C7496631",
     cls="fora da JLCPCB", price=0.60, status="conferir", mount="casa (face de baixo, SMD, ferro)",
     note="espacador SMD M2.5 x 2,5 mm Wurth WA-SMSI (o da SparkFun), a (+4,0; -20,0) do J101 no footprint; parafuso M2.5 x 3 cabeca chata em casa. "
          "R41SL (P2 -> i): SOLDADO EM CASA, fora do CPL/BOM da JLCPCB (a montagem fica Economic); instrucao em fornecimento/EM_CASA.md",
     datasheet="https://www.we-online.com/components/products/datasheet/9774025151R.pdf")
C("C101", "10uF", "+3V3", "GND", "P1", "0805", note="reservatorio do 3,3 V do modulo, junto do pad 2 do J101 (o modulo nao tem capacitor no trilho dos pads)")
C("C102", "100nF", "+3V3", "GND", "P1", note="desacoplamento do pad 2 do J101 (3,3 V)")
C("C103", "100nF", "+3V3", "GND", "P1", note="desacoplamento do pad 74 do J101 (3,3 V)")
R("R105", "100", "AUD_MCLK_P", "AUD_MCLK", "P1", note="MCLK 11,3 MHz: em serie, junto do pad 58 do J101")
R("R106", "100k", "CHG_STAT", "+3V3", "P1", note="pull-up do ~CHG do BQ24075 (dreno aberto)")
R("R107", "100k", "PGOOD_N", "+3V3", "P1", note="pull-up do ~PGOOD do BQ24075 (USB presente = 0)")

# ---------------------------------------------------------------- E: power
CUR[0] = "E"
part("J201", sym("USB_C_Receptacle_USB2.0_16P", "Connector"), "TYPE-C-31-M-12",
     {"A1": "GND", "A12": "GND", "B1": "GND", "B12": "GND", "SH": "GND", "A4": "VBUS", "A9": "VBUS",
      "B4": "VBUS", "B9": "VBUS", "A5": "CC1", "B5": "CC2", "A6": "USB_DP", "B6": "USB_DP", "A7": "USB_DN",
      "B7": "USB_DN", "A8": "NC", "B8": "NC"}, "E1", fp="Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12",
     lcsc="C165948", cls="estendida", price=0.15, status="final",
     note="HRO TYPE-C-31-M-12 (a mesma da V4), face de baixo, borda da placa, montada pela JLCPCB; STEP: 8,94 x 7,9 x 4,1 mm, z -0,85...3,25")
R("R201", "5.1k", "CC1", "GND", "E1")
R("R202", "5.1k", "CC2", "GND", "E1")
part("U201", sym("USBLC6-2SC6", "Power_Protection"), "USBLC6-2SC6",
     {"1": "USB_DP", "6": "USB_DP", "3": "USB_DN", "4": "USB_DN", "5": "VBUS", "2": "GND"}, "E2",
     fp=FP["SOT236"], lcsc="C7519", cls="estendida", price=0.05, status="conferir",
     datasheet="https://www.st.com/resource/en/datasheet/usblc6-2.pdf")
C("C212", "100nF", "VBUS", "GND", "E2", note="R40SL: 100 nF no pino VBUS (5) do USBLC6-2SC6, como a ST recomenda")
part("U202", sym("BQ24075RGT", "Battery_Management"), "BQ24075RGTR",
     {"1": "BAT_NTC", "2": "VBAT", "3": "VBAT", "4": "GND", "5": "GND", "6": "CHG_EN1", "7": "PGOOD_N", "8": "GND",
      "9": "CHG_STAT", "10": "VSYS", "11": "VSYS", "12": "CHG_ILIM", "13": "VBUS", "14": "NC", "15": "SYSOFF",
      "16": "CHG_ISET", "17": "GND"}, "E3", fp="slim:VQFN-16_EP1.6_Paste_C2",
     lcsc="C15464", cls="estendida", price=0.9, status="final",
     note="USB500 (EN2=0, EN1=1), ICHG 0,4 A, TS = NTC da bateria, TMR aberto (timers de fabrica 0,5 h / 5 h); OUT regulado a 5,5 V com USB; "
          "SYSOFF tem pull-up interno de ~5 Mohm no VBAT: sem acionamento externo a bateria fica DESLIGADA do OUT (e nao carrega com adaptador)",
     datasheet="https://www.ti.com/lit/ds/symlink/bq24075.pdf")
C("C201", "10uF", "VBUS", "GND", "E3", "0805")
C("C202", "10uF", "VSYS", "GND", "E3", "0805")
C("C203", "10uF", "VBAT", "GND", "E3", "0805")
R("R203", "2.2k", "CHG_ISET", "GND", "E3", note="ICHG = 890/2200 = 0,405 A (0,4 C da bateria de 1000 mAh)")
R("R204", "1.5k", "CHG_ILIM", "GND", "E3", note="obrigatorio (teste de curto no start-up); so vale com EN2=1")
R("R205", "10k", "VBUS", "CHG_EN1", "E3", note="EN1 = 1 quando ha USB (USB500)")
R("R208", "1M", "VBAT", "VBAT_S", "E3", note="medida da bateria: V(pino 16) = VBAT/2")
R("R209", "1M", "VBAT_S", "GND", "E3")
C("C204", "100nF", "VBAT_S", "GND", "E3")
# --- energy logic (R2SL; R18SL / A9: the volume knob carries a momentary PUSH switch (Alps RK117, 0.5 mm): its EDGE (through C260) is the SET of the latch (Q205), like a Casio power key;
# firmware reads the same switch (Q212 -> PUSH_N, pin 25) and gives KILL after 3 s; there is no sampler, no timer, no comparator any more). SYSOFF low = battery connected to OUT.
nmos("Q201", "ARM", "GND", "SYSOFF", "E4", note="liga o OUT (SYSOFF baixo) quando o latch ARM esta alto; A8: sai o Q202 em serie (a chave/Hall do volume nao existe mais: o OFF do knob agora so arma ou deixa de armar o latch)")
nmos("Q203", "ARMB", "GND", "ARM", "E4", note="latch ARM/ARMB (par cruzado Q203/Q204)")
R("R251", "1M", "VBAT", "ARM", "E4", note="pull-up do latch (uma das duas conduz sempre: ~3,7 uA)")
nmos("Q204", "ARM", "GND", "ARMB", "E4")
R("R252", "1M", "VBAT", "ARMB", "E4")
nmos("Q205", "SETG", "GND", "ARMB", "I5", note="SET pelo clique do knob de volume: a BORDA de subida do PUSH_G (C260) puxa a porta do Q205 por ~10 ms e ela puxa ARMB para GND (o latch arma). So a borda: segurar o knob 3 s nao mantem o SET, entao o KILL do firmware nao religa o instrumento")
R("R253", "1M", "SETG", "GND", "I5", note="mantem a porta do Q205 (SETG) em 0 entre cliques; com C260 forma o pulso de SET de ~10 ms (tau = 1 M x 10 nF)")
C("C260", "10nF", "PUSH_G", "SETG", "I5", note="acopla a BORDA de subida do PUSH_G (chave apertada) na porta do Q205: pulso de ~10 ms, folga larga para o latch (R251 1 M x portas ~1,3 nF = 0,4 ms ate virar). Soltar a chave da um pulso negativo de -VBAT na porta (AO3400A: Vgs max +-12 V)")
nmos("Q206", "SET", "GND", "ARMB", "E4", note="SET pelo firmware (pino 6): arma o latch depois de uma partida por USB com o knob ligado")
R("R254", "100k", "SET", "GND", "E4")
nmos("Q207", "KILL", "GND", "ARM", "E4", note="KILL pelo firmware (pino 10): desarma o latch no desligamento automatico e quando o firmware ve o knob em OFF; so religa com o knob passando por OFF e saindo (MEM)")
R("R255", "100k", "KILL", "GND", "E4")
nmos("Q208", "VBUS_G", "GND", "SYSOFF", "E4", note="com USB o SYSOFF fica baixo sempre (senao o BQ24075 nao carrega)")
R("R256", "100k", "VBUS", "VBUS_G", "E4")
R("R257", "100k", "VBUS_G", "GND", "E4")
R("R259", "10k", "BAT_NTC", "GND", "E3", note="A11: a bateria e de 2 fios e SEM NTC: o TS do BQ24075 recebe 10 k fixo ao VSS (TI SLUS810N p. 9, 29 e 35), o que da um nivel valido e mantem a carga; perde-se o corte por temperatura (a PCM da bateria continua)")
part("U204", sym("TPS63001", "Regulator_Switching"), "TPS63001DRCR",
     {"1": "+3V3", "2": "BB_L2", "3": "GND", "4": "BB_L1", "5": "VSYS", "6": "VSYS", "7": "GND",
      "8": "BB_VINA", "9": "GND", "10": "+3V3", "11": "GND"}, "E5", fp="slim:Texas_DRC0010J_Paste_C2",
     lcsc="C28060", cls="estendida", price=1.40, status="final", note="3,3 V fixo; EN em VSYS (sempre ligado com OUT); PS/SYNC baixo = economia",
     datasheet="https://www.ti.com/lit/ds/symlink/tps63001.pdf")
part("L201", sym("L", "Device"), "2.2uH", {"1": "BB_L1", "2": "BB_L2"}, "E5", fp="Inductor_SMD:L_Changjiang_FNR3015S",
     lcsc="C167747", cls="estendida", price=0.08, status="final", note="FNR3015S2R2MT, 3 x 3 x 1,5 mm, Isat 2 A (a carga media e ~0,15 A); era o FNR4020 de 2,6 mm (regra de alturas a)", rot=90)
C("C207", "10uF", "VSYS", "GND", "E5", "0805")
C("C208", "10uF", "+3V3", "GND", "E5", "0805")
C("C209", "10uF", "+3V3", "GND", "E5", "0805")
R("R217", "100", "VSYS", "BB_VINA", "E5")
C("C210", "100nF", "BB_VINA", "GND", "E5")
C("C211", "100nF", "+3V3", "GND", "E5")
sym("Conn_01x02", "Connector_Generic")
part("J202", sym("Conn_01x02", "Connector_Generic"), "B2B-PH-K-S",
     {"1": "VBAT", "2": "GND"}, "E6", fp="Connector_JST:JST_PH_B2B-PH-K_1x02_P2.00mm_Vertical", lcsc="C131337", cls="fora da JLCPCB", price=0.032, status="conferir", mount="casa (face de cima, furo passante)",
     note="R47SL/C5: conector da bateria. JST PH 2 vias vertical (2 A, retencao por atrito) na face de CIMA, soldado em casa: o plugue entra por cima com a placa parafusada e a casca fora. "
          "No cabo: rabicho pronto PHR-2 AWG26 (Adafruit 261) emendado aos fios da bateria (corta-se o plugue SYR-02T), nada de crimpar em casa. Pino 1 = + : CONFERIR a polaridade do rabicho com multimetro antes de encaixar")

# ---------------------------------------------------------------- F: headphone codec
CUR[0] = "F"
part("U301", sym("SGTL5000XNLA3", "Audio"), "SGTL5000XNLA3R2",
     {"1": "HP_R", "2": "HP_VGND", "3": "SGTL_VDDA", "4": "HP_L", "5": "SGTL_VAG", "6": "NC", "7": "NC",
      "8": "NC", "9": "NC", "10": "NC", "11": "NC", "12": "+3V3", "13": "AUD_MCLK", "14": "I2S_LRCLK",
      "15": "I2S_BCLK", "16": "NC", "17": "I2S_TX", "18": "I2C_SDA", "19": "I2C_SCL", "20": "SGTL_VDDD",
      "21": "GND"}, "F1", fp="slim:QFN-20_EP1.65_Paste_C2", lcsc="C2651833",
     cls="estendida", price=9.35, status="final",
     note="QFN-20 (C2651833, 952 em estoque; o C511764 do Viaggio era a variante QFN-32); sem microfone nem entrada de linha; I2C fixo 0x0A",
     datasheet="https://www.pjrc.com/teensy/SGTL5000.pdf")
part("FB301", sym("FerriteBead_Small", "Device"), "600R@100MHz 200mA GZ1608D601TF", {"1": "+3V3", "2": "SGTL_VDDA"}, "F1",
     fp=FP["0603L"], lcsc="C1002", cls="basica", price=0.005, status="final",
     note="A11/S3: Audio Board usa ferrite 600 no VDDA; trocada pela GZ1608D601TF (C1002, BASICA na JLCPCB, 600 ohm a 100 MHz, 200 mA, 450 mohm): o VDDA do SGTL5000 puxa poucos mA", rot=90)
C("C301", "2.2uF", "SGTL_VDDA", "GND", "F1", note="VDDA, pino 3")
C("C302", "100nF", "SGTL_VDDA", "GND", "F1", note="VDDA, pino 3")
C("C303", "2.2uF", "+3V3", "GND", "F1", note="VDDIO")
C("C304", "100nF", "+3V3", "GND", "F1", note="VDDIO, pino 12")
C("C305", "1uF", "+3V3", "GND", "F1", note="R40SL: CIN do XC6206 (U302), 1 uF como a folha pede; era 100 nF sem pino definido")
part("U302", sym("XC6206P182MR", "Regulator_Linear", "XC6206PxxxMR"), "XC6206P182MR",
     {"1": "GND", "2": "SGTL_VDDD", "3": "+3V3"}, "F1", fp="Package_TO_SOT_SMD:SOT-23-3", lcsc="C347373",
     cls="estendida", price=0.03, status="conferir", note="1,8 V do VDDD (a Audio Board usa AP7313)")
C("C306", "2.2uF", "SGTL_VDDD", "GND", "F1", note="VDDD do SGTL5000, colado no pino 20")
C("C308", "1uF", "SGTL_VDDD", "GND", "F1", note="R40SL: CL do XC6206 (U302), colado no pino de saida")
C("C307", "100nF", "SGTL_VAG", "GND", "F1", note="datasheet do SGTL5000: VAG = 0,1 uF (o Viaggio tinha 0,15)")
R("R301", "2.2k", "+3V3", "I2C_SDA", "F1")
R("R302", "2.2k", "+3V3", "I2C_SCL", "F1")
sym("PJ-320A", "custom", jack_symbol)
part("J301", "PJ-320A", "PJ-320A (XKB)",
     {"2": "HP_VGND", "3": "HP_R", "4": "HP_L", "5": "HP_VGND"}, "F2",
     fp="slim:Jack_3.5mm_PJ-320A_THT", lcsc="C2884926", cls="fora da JLCPCB", price=0.15, status="conferir", mount="casa (face de cima, furo passante)",
     note="A18/R36SL: XKB PJ-320A (LCSC C2884926, 5955 em estoque, US$ 0,146 a 5 un.), THT, soldada em casa na face de CIMA, boca na parede esquerda; eixo 2,5 mm acima da placa, corpo 14,2 x 6,1 x 5,0, "
          "rabos 1,7 mm abaixo do assento (0,5 mm abaixo da placa de 1,2). TRRS de 4 polos SEM chave de ponta: pino 4 ponta (L), 3 anel 1 (R), 2 anel 2 (HP_VGND, nunca no GND), 5 luva (R45SL: ligada ao HP_VGND, junto do pino 2; nada de ponte em casa). Conferido (B3d) no desenho XKB, "
          "no simbolo EasyEDA e no footprint keebio; CONFERIR COM A PECA (anel/ponta trocados = L e R trocados).",
     datasheet="https://datasheet.lcsc.com/datasheet/pdf/94455eb652dbe284b4343cce73aa335a.pdf")

# ---------------------------------------------------------------- I: interface
CUR[0] = "I"
sym("RK117_POT", "custom", pot_symbol)
part("RV401", "RK117_POT", "PRS11R-415F-S103B1", {"1": "GND", "2": "VOL_W", "3": "+3V3", "S1": "PUSH_V", "S2": "PUSH_G", "MP": "GND"}, "I2",
     fp="slim:Pot_Bourns_PRS11R-4xxF-S_Vertical", lcsc="", cls="fora da JLCPCB", price=3.5, status="conferir", mount="casa (face de cima, furo passante)",
     note="R44SL: volume = Bourns PRS11R-415F-S103B1 (10 k B1 linear, chave momentanea SPST 0,5 mm, 10 mA 5 V, 600 gf; corpo 6,8 mm, eixo D6 chato 4,5 x 5, L = 15; 15 000 giros / 20 000 acionamentos). "
          "Substitui o Alps RK117111400C (descontinuado) com os mesmos furos. S1 / S2 = terminais 4 / 5 da Bourns. Farnell 5002672. Soldado em casa. Direcao 1/3: conferir com a peca.",
     datasheet="https://www.bourns.com/docs/Product-Datasheets/prs11r.pdf")
R("R262", "10k", "VOL_W", "VOL_ADC", "I2", note="A8: 1 k -> 10 k: filtro do cursor (com C253: fc = 160 Hz, de sobra para volume) e protecao do pino 17 contra os pulsos do amostrador quando o RT1062 esta sem energia")
C("C253", "100nF", "VOL_ADC", "GND", "I2", note="filtro do ADC do volume, junto do pino 17")
sym("SRBV_7P", "custom", rotary7_symbol)
part("SW401", "SRBV_7P", "SRBV170501",
     {"1": "REG_ADC", "10": "REG_ADC", "2": "REG_L1", "3": "REG_L2", "4": "REG_L3", "5": "REG_L4", "6": "REG_L5", "7": "REG_L6", "8": "REG_L7", "9": "NC", "MP": "GND"}, "I1",
     fp="slim:Rotary_Alps_SRBV_Vertical", lcsc="C470375", cls="estendida", price=4.71, status="conferir", mount="casa (face de cima, furo passante)",
     note="R17SL: registros = Alps SRBV170501 (7 posicoes, 30 graus, 1 polo, sem curto entre posicoes, eixo chato D de 6 mm, L = 20 mm a cortar em 5 mm de chato, altura do corpo 7,5 mm, 0,3 A 16 V DC / 50 uA 3 V DC minimo; a 170701 (L = 15) tem so 2 em estoque). "
          "Comuns 1 e 10 no REG_ADC; contatos 2..8 nos degraus da escada (a ordem fisica das posicoes vem da peca: conferir; se for invertida o firmware inverte a tabela); 9 = terminal virtual (sem ligacao); "
          "as 2 orelhas metalicas (MP) no GND. Estoque da C470375: 310 pecas (1 dez 2026)",
     datasheet="https://datasheet.lcsc.com/datasheet/pdf/190b925bc48073e99305ed7b719b3b35.pdf?productCode=C470375")
R("R277", "4.7k", "+3V3", "REG_ADC", "I1", note="pull-up da escada: sem contato (entre posicoes) REG_ADC = 3,3 V; corrente na chave 130 a 650 uA (minimo da peca 50 uA a 3 V)")
R("R270", "330", "REG_L1", "GND", "I1", note="degrau 1 (posicao 1 = L): REG_ADC = 0,217 V")
R("R271", "1k", "REG_L2", "REG_L1", "I1", note="degrau 2: 0,728 V")
R("R272", "1k", "REG_L3", "REG_L2", "I1", note="degrau 3: 1,094 V")
R("R273", "1.5k", "REG_L4", "REG_L3", "I1", note="degrau 4: 1,482 V")
R("R274", "2.2k", "REG_L5", "REG_L4", "I1", note="degrau 5: 1,855 V")
R("R275", "4.7k", "REG_L6", "REG_L5", "I1", note="degrau 6: 2,295 V")
R("R276", "10k", "REG_L7", "REG_L6", "I1", note="degrau 7: 2,690 V")
C("C254", "100nF", "REG_ADC", "GND", "I1", note="filtro do ADC dos registros, junto do pino 22 (fonte de ate 4,7 k)")
part("D401", sym("LED_RG_CA_3mm", "Device", "LED_Dual_KAK", fix=led_pins3), "XL-B324SURSYGW",
     {"1": "LED_G_K", "2": "LED_R_K", "3": "+3V3"}, "I3", fp="slim:LED_3mm_RA_XL-B324", lcsc="C2895561",
     cls="fora da JLCPCB", price=0.044, status="conferir", mount="casa (face de cima, furo passante)",
     note="C9 / R58SL: LED de estado na PAREDE ESQUERDA, sem guia de luz: 3 mm vermelho / verde-amarelado XINGLIGHT, ANODO COMUM (pino 3; 1 = catodo verde, 2 = catodo vermelho), terminais dobrados 90 graus 2 mm atras da aba, eixo 2,5 mm acima da placa; acende com o pino em nivel BAIXO; soldado em casa",
     datasheet="https://datasheet.lcsc.com/datasheet/pdf/945641806af1dc9c69e9009dfd3ba40b.pdf?productCode=C2895561")
R("R409", "820", "LED_R", "LED_R_K", "I3", note="C9: LED lateral visto de frente; Vf vermelho 1,8 a 2,4 V: cerca de 1,0 a 1,7 mA")
R("R410", "270", "LED_G", "LED_G_K", "I3", note="C9: Vf verde-amarelado 2,0 a 2,6 V: cerca de 2,2 a 4,4 mA (maximo da folha 20 mA)")
# --- I5 (R18SL / A9): the PUSH switch of the volume knob.  VBAT -> R286 470 ohm (limits the gate-charging peak; steady current ~4 uA, no wetting) -> switch (S1/S2) -> PUSH_G.  PUSH_G is held at GND by R287; pressed it rises to ~VBAT:
# (a) its EDGE through C260 sets the power latch (Q205, sheet E4); (b) its LEVEL turns Q212 on, which pulls PUSH_N (RT1062 pin 25, internal pull-up to 3V3) LOW so the firmware sees the press and
# the 3 s hold -> KILL.  Open = 0 uA through the switch; the MCU pin never sees more than 3V3.
R("R286", "470", "VBAT", "PUSH_V", "I5", note="R44SL: 470 ohm limita o pico ao apertar a 9 mA a 4,2 V (~2 us, carga dos gates; a chave da Bourns aceita 10 mA); em regime ~4 uA (R287): a chave NAO recebe os 10 mA de contato molhado")
R("R287", "1M", "PUSH_G", "GND", "I5", note="mantem PUSH_G em 0 com a chave aberta (0 uA: nada conduz)")
nmos("Q212", "PUSH_G", "GND", "PUSH_N", "I5", note="leitura da chave pelo firmware: apertada, PUSH_G ~ VBAT liga o Q212 e o PUSH_N (pull-up interno do pino 25, 3V3) cai a 0; o pino nunca passa de 3V3")
part("SW403", sym("SW_Push", "Switch"), "Program", {"1": "PROG", "2": "GND"}, "I4",
     fp="Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A", lcsc="C318884", cls="basica", price=0.02,
     status="conferir", note="PROG: dentro do case, so abrindo a base (SPEC 4)", rot=0)

# ---------------------------------------------------------------- R: ruler connectors
CUR[0] = "R"
sym("Conn_01x08_MountingPin", "Connector_Generic_MountingPin")
for k in range(1, 5):
    part("J60%d" % k, "Conn_01x08_MountingPin", "FFC 8P 0.5 mm H1.0 (KH-FPC0.5-H1.0SMT-8P-QCHF)",
         {"1": "GND", "2": "GND", "3": "SCAN_LATCH", "4": "SCAN_CLK", "5": "SCAN_DATA", "6": "OUT_R%d" % k, "7": "+3V3",
          "8": "GND", "MP": "GND"}, "R%d" % k,
         fp="slim:FFC_8P_0.5_KH-H1.0", lcsc="C3250113", cls="estendida",
         price=0.10, status="conferir",
         note="fileira %d: cabo FFC reto de 8 vias ate a regua R8 (SPEC 5.1: GND 3V3 OUT DADO CLOCK LATCH GND GND na regua). R4SL: PINAGEM INVERTIDA (pino n daqui = pino 9-n da regua) porque as bocas dos dois conectores se olham (a placa gira 180 graus em relacao a regua) e o cabo reto mantem a posicao de cada condutor; LCSC C3250113, 1,0 mm de altura, contatos dos dois lados (entrada por cima ou por baixo), 2370 em estoque; "
              "footprint = Kinghelm KH-FPC0.5-H1.0 (pads do EasyEDA C3250113, conferidos na C5)" % k)
    R("R60%d" % k, "100k", "OUT_R%d" % k, "GND", "R%d" % k, note="pull-down da linha OUT da fileira (saidas dos TMAG5253 ficam em alta impedancia sem EN)")
R("R605", "100", "SCAN_DATA_P", "SCAN_DATA", "R5", note="serie junto do processador (as 4 fileiras em paralelo)")
R("R606", "100", "SCAN_CLK_P", "SCAN_CLK", "R5", note="serie junto do processador")
R("R607", "100", "SCAN_LATCH_P", "SCAN_LATCH", "R5", note="serie junto do processador")
C("C601", "10uF", "+3V3", "GND", "R5", "0805", note="reservatorio do +3V3 das reguas (um TMAG5253 por vez, ~2 mA)")



# ====================================================================== layout + writer
def fmt(v):
    v = round(v, 3)
    return ("%.3f" % v).rstrip("0").rstrip(".") if v != int(v) else str(int(v))


def rot_vec(a, b, rot):
    for _ in range((rot // 90) % 4):
        a, b = b, -a
    return a, b


DIR_ANGLE = {(1, 0): 0, (-1, 0): 180, (0, -1): 90, (0, 1): 270}
LABEL_H = 2.6


def label_len(name):
    return len(name) * 1.05 + 3.5


def unit_pins(p, unit):
    t = pin_table(p["sym"])
    return t.get(0, []) + t.get(unit, [])


def units_of(p):
    t = pin_table(p["sym"])
    us = sorted(u for u in t if u != 0)
    return us or [1]


def item_geometry(p, unit):
    """Pin endpoints (relative to origin, screen coords), label boxes, bbox."""
    pins = []
    for num, name, etype, x, y, ang in unit_pins(p, unit):
        cx, cy = rot_vec(x, -y, p["rot"])
        lx, ly = {0: (1, 0), 90: (0, 1), 180: (-1, 0), 270: (0, -1)}[ang]
        dx, dy = rot_vec(-lx, ly, p["rot"])      # outward, screen
        pins.append((num, name, etype, cx, cy, (round(dx), round(dy))))
    xs = [q[3] for q in pins] or [0]
    ys = [q[4] for q in pins] or [0]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    if x1 - x0 < 5:
        x0, x1 = x0 - 2.54, x1 + 2.54
    body = (x0, y0 - 2.54, x1, y1 + 2.54)
    bx0, by0, bx1, by1 = body
    for num, name, etype, cx, cy, (dx, dy) in pins:
        net = p["nets"].get(num, "NC")
        L = 2.54 + (0 if net == "NC" else label_len(net))
        ex, ey = cx + dx * L, cy + dy * L
        bx0, bx1 = min(bx0, ex, cx - LABEL_H / 2 * abs(dy)), max(bx1, ex, cx + LABEL_H / 2 * abs(dy))
        by0, by1 = min(by0, ey, cy - LABEL_H / 2 * abs(dx)), max(by1, ey, cy + LABEL_H / 2 * abs(dx))
    return pins, body, (bx0 - 1.27, by0 - 5.0, bx1 + 1.27, by1 + 3.0)


PAPERS = [("A4", 297, 210), ("A3", 420, 297), ("A2", 594, 420), ("A1", 841, 594), ("A0", 1189, 841)]


def pack(items, top=40.0):
    for paper, W, H in PAPERS:
        x, y, rowh, pos, ok = 15.0, top, 0.0, [], True
        for (bx0, by0, bx1, by1) in items:
            w, h = bx1 - bx0, by1 - by0
            if x + w > W - 15:
                x, y, rowh = 15.0, y + rowh + 2.54, 0.0
            if y + h > H - 40 or w > W - 30:
                ok = False
                break
            pos.append((x - bx0, y - by0))
            x += w + 2.54
            rowh = max(rowh, h)
        if ok:
            return paper, pos
    raise SystemExit("sheet too big")


def snap(v):
    return round(round(v / 2.54) * 2.54, 3)


def eff(justify=None, hide=False, size=1.27):
    e = '(effects (font (size %s %s))%s)' % (fmt(size), fmt(size), ' (justify %s)' % justify if justify else "")
    return ("(hide yes) " if hide else "") + e


def lib_symbols_block(names):
    out = []
    for n in sorted(names):
        s = _copy(SYMBOLS[n])
        s[1] = S.Q(LIB + ":" + n)
        out.append(S.dump(s, 1))
    return "\t(lib_symbols\n\t\t" + "\n\t\t".join(out) + "\n\t)\n"


ROOT_UUID = uid("root")
SHEET_UUID = {s: uid("sheet", s) for s, _ in SHEETS}
NOTES = {
    "P": ["P · Processador: modulo SparkFun MicroMod Teensy (DEV-16402) no conector M.2 Key E J101 + espacador H101 (R40SL / A19).",
          "O modulo recebe 3,3 V nos pads 2/74 (do TPS63001), o VBUS no pad 9 e o par USB nos pads 3/5. Botao Program = pad 11 (BOOT#).",
          "Pinos do Teensy MicroMod: ver pcb/PINOS.md."],
    "E": ["E · Energia: USB-C -> PTC -> BQ24075 (USB500, 0,4 A, NTC) -> VSYS -> TPS63001 (3,3 V).",
          "SYSOFF (pull-up interno ~5 Mohm no VBAT) fica ALTO = bateria desligada. Puxado a GND por Q201 (latch ARM) ou por USB (Q208).",
          "O latch ARM (Q203/Q204) e armado pelo clique do knob de volume (Q205, I5: borda da chave de empurrar) ou pelo firmware (SET) e desarmado pelo firmware (KILL): desligamento automatico sem reiniciar."],
    "F": ["F · Fone: SGTL5000 como a Audio Board Rev D2, so saida de fone. HP_VGND e terra virtual: NUNCA no GND."],
    "I": ["I · Interface (R18SL / A9): volume = Alps RK117 com chave de empurrar (cursor no ADC 17; a chave arma o latch e e lida no pino 25, codigo I5), registros = SRBV170501 por escada de resistores (ADC 22), LED bicolor, PROG."],
    "R": ["R · Reguas: 4 conectores FFC de 8 vias (GND 3V3 OUT DADO CLOCK LATCH GND GND); DADO, CLOCK e LATCH comuns com 100 ohm de serie."],
}


def write_sheet(sheet, title, parts, extra=None):
    """Write one sector sheet. Returns {net: [(ref, pin)]}, page size."""
    items, geo = [], []
    for p in parts:
        for u in units_of(p):
            pins, body, bbox = item_geometry(p, u)
            items.append(bbox)
            geo.append((p, u, pins, body))
    paper, pos = pack(items)
    body_txt, nets, used = [], {}, set()
    for (p, u, pins, body), (ox, oy) in zip(geo, pos):
        ox, oy = snap(ox), snap(oy)
        used.add(p["sym"])
        path = "/%s/%s" % (ROOT_UUID, SHEET_UUID[sheet])
        su = uid("sym", p["ref"], u)
        fields = [("Reference", p["ref"], ox + body[0], oy + body[1] - 1.27, "left", False),
                  ("Value", p["value"], ox + body[0], oy + body[3] + 1.27, "left", False),
                  ("Footprint", p["fp"], ox, oy, None, True),
                  ("Datasheet", p["datasheet"], ox, oy, None, True),
                  ("Description", p["note"], ox, oy, None, True),
                  ("Codigo", p["code"], ox + body[2], oy + body[1] - 1.27, "right", False),
                  ("LCSC", p["lcsc"], ox, oy, None, True),
                  ("Montagem", p["mount"], ox, oy, None, True)]
        t = ['\t(symbol (lib_id "%s:%s") (at %s %s %d) (unit %d) (exclude_from_sim no) (in_bom %s) (on_board yes) '
             '(dnp %s) (uuid "%s")' % (LIB, p["sym"], fmt(ox), fmt(oy), p["rot"], u,
                                         "no" if p["mount"].startswith("sem peca") else "yes",
                                         "yes" if p["dnp"] else "no", su)]
        for k, v, x, y, just, hide in fields:
            t.append('\t\t(property %s %s (at %s %s 0) %s)' % (S.quote(k), S.quote(v), fmt(x), fmt(y),
                                                               eff(just, hide)))
        for num, name, etype, cx, cy, d in pins:
            t.append('\t\t(pin %s (uuid "%s"))' % (S.quote(num), uid("pin", p["ref"], num)))
        t.append('\t\t(instances (project "%s" (path "%s" (reference "%s") (unit %d))))\n\t)' %
                 (PROJECT, path, p["ref"], u))
        body_txt.append("\n".join(t))
        for num, name, etype, cx, cy, (dx, dy) in pins:
            net = p["nets"].get(num)
            if net is None:
                if not p["nc_rest"]:
                    raise SystemExit("%s pin %s (%s) has no net" % (p["ref"], num, name))
                net = "NC"
            px, py = ox + cx, oy + cy
            if net == "NC":
                body_txt.append('\t(no_connect (at %s %s) (uuid "%s"))' % (fmt(px), fmt(py), uid("nc", p["ref"], num)))
                continue
            nets.setdefault(net, []).append((p["ref"], num, etype))
            ex, ey = px + dx * 2.54, py + dy * 2.54
            body_txt.append('\t(wire (pts (xy %s %s) (xy %s %s)) (stroke (width 0) (type default)) (uuid "%s"))' %
                            (fmt(px), fmt(py), fmt(ex), fmt(ey), uid("w", p["ref"], num)))
            ang = DIR_ANGLE[(dx, dy)]
            just = "left" if ang in (0, 90) else "right"
            body_txt.append('\t(global_label %s (shape passive) (at %s %s %d) (fields_autoplaced yes) %s '
                            '(uuid "%s") (property "Intersheetrefs" "${INTERSHEET_REFS}" (at %s %s 0) %s))' %
                            (S.quote(net), fmt(ex), fmt(ey), ang, eff(just), uid("gl", p["ref"], num),
                             fmt(ex), fmt(ey), eff(just, True)))
    notes = "\n".join('\t(text %s (exclude_from_sim no) (at 15 %s 0) %s (uuid "%s"))' %
                      (S.quote(line), fmt(18 + 5 * i), eff("left", size=2.0), uid("note", sheet, i))
                      for i, line in enumerate(NOTES[sheet] + (extra or [])))
    tb = ('\t(title_block (title %s) (date "%s") (rev %s) (company "beatconfused.com") '
          '(comment 1 "etutti/hardware/slim/pcb/schematic.py escreve este arquivo; nao editar a mao"))' %
          (S.quote("eTutti Slim · %s · %s" % (sheet, title)), DATE, S.quote(REV)))
    txt = ('(kicad_sch\n\t(version 20250610)\n\t(generator "slim_schematic")\n\t(generator_version "10.0")\n'
           '\t(uuid "%s")\n\t(paper "%s")\n%s\n' % (SHEET_UUID[sheet], paper, tb))
    txt += lib_symbols_block(used) + notes + "\n" + "\n".join(body_txt) + "\n\t(embedded_fonts no)\n)\n"
    open(os.path.join(KDIR, "%s_%s.kicad_sch" % (PROJECT, sheet)), "w", encoding="utf-8", newline="\n").write(txt)
    return nets, paper


def write_root(flags):
    sheets = []
    for i, (s, title) in enumerate(SHEETS):
        x, y = 25 + (i % 3) * 85, 45 + (i // 3) * 45
        sheets.append(
            '\t(sheet (at %s %s) (size 70 25) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) '
            '(fields_autoplaced yes) (stroke (width 0.1524) (type solid)) (fill (color 0 0 0 0.0000)) (uuid "%s")\n'
            '\t\t(property "Sheetname" %s (at %s %s 0) %s)\n'
            '\t\t(property "Sheetfile" "%s_%s.kicad_sch" (at %s %s 0) %s)\n'
            '\t\t(instances (project "%s" (path "/%s" (page "%d"))))\n\t)' %
            (x, y, SHEET_UUID[s], S.quote("%s · %s" % (s, title)), x, fmt(y - 0.7), eff("left bottom"),
             PROJECT, s, x, fmt(y + 25.6), eff("left top"), PROJECT, ROOT_UUID, i + 2))
    body = []
    for i, net in enumerate(flags):
        x, y = snap(25 + (i % 6) * 42), snap(150 + (i // 6) * 15)
        ref = "#FLG%02d" % (i + 1)
        body.append('\t(symbol (lib_id "%s:PWR_FLAG") (at %s %s 0) (unit 1) (exclude_from_sim no) (in_bom yes) '
                    '(on_board yes) (dnp no) (uuid "%s")\n'
                    '\t\t(property "Reference" "%s" (at %s %s 0) %s)\n'
                    '\t\t(property "Value" "PWR_FLAG" (at %s %s 0) %s)\n'
                    '\t\t(property "Footprint" "" (at %s %s 0) %s)\n'
                    '\t\t(property "Datasheet" "" (at %s %s 0) %s)\n'
                    '\t\t(pin "1" (uuid "%s"))\n'
                    '\t\t(instances (project "%s" (path "/%s" (reference "%s") (unit 1))))\n\t)' %
                    (LIB, fmt(x), fmt(y), uid("flag", net), ref, fmt(x), fmt(y - 5), eff(hide=True), fmt(x),
                     fmt(y - 3.5), eff(), fmt(x), fmt(y), eff(hide=True), fmt(x), fmt(y), eff(hide=True),
                     uid("flagpin", net), PROJECT, ROOT_UUID, ref))
        body.append('\t(wire (pts (xy %s %s) (xy %s %s)) (stroke (width 0) (type default)) (uuid "%s"))' %
                    (fmt(x), fmt(y), fmt(x), fmt(y + 2.54), uid("flagw", net)))
        body.append('\t(global_label %s (shape passive) (at %s %s 270) (fields_autoplaced yes) %s (uuid "%s") '
                    '(property "Intersheetrefs" "${INTERSHEET_REFS}" (at %s %s 0) %s))' %
                    (S.quote(net), fmt(x), fmt(y + 2.54), eff("right"), uid("flagl", net), fmt(x), fmt(y + 2.54),
                     eff("right", True)))
    notes = [
        "eTutti Slim · esquema eletrico (SPEC R40SL, sessao A19: MicroMod).",
        "Campo 'Codigo' = grupo da peca (P1... R5) para o posicionamento da etapa 2.",
        "Ligacoes entre folhas por rotulos globais.",
        "PWR_FLAG abaixo: redes alimentadas por conector, ferrite, indutor ou diodo (o ERC nao ve a fonte).",
    ]
    ntxt = "\n".join('\t(text %s (exclude_from_sim no) (at 25 %s 0) %s (uuid "%s"))' %
                     (S.quote(line), fmt(15 + 6 * i), eff("left", size=2.0), uid("rootnote", i))
                     for i, line in enumerate(notes))
    tb = ('\t(title_block (title "eTutti Slim · esquema") (date "%s") (rev %s) (company "beatconfused.com") '
          '(comment 1 "etutti/hardware/slim/pcb/schematic.py escreve este arquivo; nao editar a mao"))' %
          (DATE, S.quote(REV)))
    txt = ('(kicad_sch\n\t(version 20250610)\n\t(generator "slim_schematic")\n\t(generator_version "10.0")\n'
           '\t(uuid "%s")\n\t(paper "A4")\n%s\n' % (ROOT_UUID, tb))
    txt += lib_symbols_block({"PWR_FLAG"}) + ntxt + "\n" + "\n".join(sheets + body)
    txt += '\n\t(sheet_instances (path "/" (page "1")))\n\t(embedded_fonts no)\n)\n'
    open(os.path.join(KDIR, PROJECT + ".kicad_sch"), "w", encoding="utf-8", newline="\n").write(txt)


def write_library():
    syms = "\n\t".join(S.dump(SYMBOLS[n], 1) for n in sorted(SYMBOLS))
    open(os.path.join(KDIR, LIB + ".kicad_sym"), "w", encoding="utf-8", newline="\n").write(
        '(kicad_symbol_lib\n\t(version 20251024)\n\t(generator "slim_schematic")\n\t(generator_version "10.0")\n\t'
        + syms + "\n)\n")
    open(os.path.join(KDIR, "sym-lib-table"), "w", newline="\n").write(
        '(sym_lib_table\n\t(version 7)\n\t(lib (name "%s") (type "KiCad") (uri "${KIPRJMOD}/%s.kicad_sym") '
        '(options "") (descr "eTutti Slim, written by schematic.py"))\n)\n' % (LIB, LIB))
    open(os.path.join(KDIR, "fp-lib-table"), "w", newline="\n").write(
        '(fp_lib_table\n\t(version 7)\n\t(lib (name "%s") (type "KiCad") (uri "${KIPRJMOD}/%s.pretty") '
        '(options "") (descr "eTutti Slim footprints, written by footprints.py"))\n)\n' % (LIB, LIB))
    pro = os.path.join(KDIR, PROJECT + ".kicad_pro")
    if not os.path.exists(pro):
        json.dump({"meta": {"filename": PROJECT + ".kicad_pro", "version": 3},
                   "sheets": [[ROOT_UUID, "Root"]] + [[SHEET_UUID[s], "%s · %s" % (s, t)] for s, t in SHEETS]},
                  open(pro, "w"), indent=2)


def check_footprints():
    missing = []
    for s in PARTS:
        for p in PARTS[s]:
            if not p["fp"]:
                missing.append((p["ref"], "(sem footprint)"))
            else:
                lib, name = p["fp"].split(":")
                root = os.path.join(KDIR, LIB + ".pretty") if lib == LIB else os.path.join(KICAD_FP, lib + ".pretty")
                if not os.path.exists(os.path.join(root, name + ".kicad_mod")):
                    missing.append((p["ref"], p["fp"]))
    if missing:
        raise SystemExit("footprints not found: %s" % missing)


def write_bom():
    rows = {}
    for s, _ in SHEETS:
        for p in PARTS[s]:
            key = (p["code"], p["value"], p["fp"], p["lcsc"], p["mount"])
            r = rows.setdefault(key, dict(p, refs=[]))
            r["refs"].append(p["ref"])
    path = os.path.join(HERE, "bom_esquema.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["codigo", "referencias", "qtd", "valor_peca", "encapsulamento", "lcsc", "classe_jlc",
                    "preco_unit_usd_est", "montagem", "status", "nota"])
        for key in sorted(rows, key=lambda k: ("PEFIR".index(k[0][0]), int(k[0][1:]) if k[0][1:].isdigit() else 0,
                                              k[1])):
            r = rows[key]
            fp = r["fp"].split(":")[-1] if r["fp"] else "(a criar)"
            w.writerow([r["code"], " ".join(sorted(r["refs"], key=lambda x: (re.sub(r"\d", "", x),
                                                                              int(re.sub(r"\D", "", x))))),
                        len(r["refs"]), r["value"], fp, r["lcsc"] or "-", r["cls"] or "-",
                        "" if r["price"] is None else "%.3f" % r["price"], r["mount"], r["status"], r["note"]])
    return path


def run_checks(declared):
    os.makedirs(BUILD, exist_ok=True)
    root = os.path.join(KDIR, PROJECT + ".kicad_sch")
    erc = os.path.join(BUILD, "slim_erc.json")
    subprocess.run([KICAD_CLI, "sch", "erc", "--format", "json", "--severity-all", "-o", erc, root],
                   check=False, capture_output=True)
    rep = json.load(open(erc, encoding="utf-8"))
    counts = {}
    for sh in rep.get("sheets", []):
        for v in sh.get("violations", []):
            counts.setdefault(v["severity"], []).append((sh.get("path"), v["type"], v["description"],
                                                         [i.get("description") for i in v.get("items", [])]))
    net = os.path.join(BUILD, "slim_netlist.net")
    subprocess.run([KICAD_CLI, "sch", "export", "netlist", "--format", "kicadsexpr", "-o", net, root],
                   check=True, capture_output=True)
    tree = S.parse(open(net, encoding="utf-8").read())
    got = {}
    for n in S.find(S.first(tree, "nets"), "net"):
        name = S.first(n, "name")[1].lstrip("/")
        nodes = {(S.first(x, "ref")[1], S.first(x, "pin")[1]) for x in S.find(n, "node")}
        got[name] = nodes
    bad = []
    for name, nodes in declared.items():
        want = {(r, p) for r, p, _ in nodes}
        have = {x for x in got.get(name, set()) if not x[0].startswith("#")}
        if want != have:
            bad.append((name, sorted(want - have)[:4], sorted(have - want)[:4]))
    for name, nodes in got.items():
        real = {x for x in nodes if not x[0].startswith("#")}
        if name not in declared and len(real) > 1:
            bad.append((name, [], sorted(real)[:4]))
    return counts, bad


def main():
    os.makedirs(KDIR, exist_ok=True)
    fps, nballs = footprints.write_all()
    print("footprints: %s (M.2 %d pads)" % (", ".join(fps), nballs))
    check_footprints()
    sym("PWR_FLAG", "power")
    declared = {}
    pages = {}
    for s, title in SHEETS:
        nets, paper = write_sheet(s, title, PARTS[s])
        pages[s] = paper
        for k, v in nets.items():
            declared.setdefault(k, []).extend(v)
    for net, nodes in declared.items():
        if len(nodes) < 2:
            raise SystemExit("net %s has a single pin: %s" % (net, nodes))
    flags = sorted(n for n, nodes in declared.items()
                   if any(t == "power_in" for _, _, t in nodes) and not any(t == "power_out" for _, _, t in nodes))
    write_root(flags)
    write_library()
    bom = write_bom()
    counts, bad = run_checks(declared)
    nparts = sum(len(v) for v in PARTS.values())
    print("sheets: %s" % ", ".join("%s %s (%d parts)" % (s, pages[s], len(PARTS[s])) for s, _ in SHEETS))
    print("parts %d, nets %d, PWR_FLAG on %s" % (nparts, len(declared), ", ".join(flags)))
    print("BOM -> %s" % os.path.relpath(bom, HERE))
    for sev in ("error", "warning", "exclusion"):
        items = counts.get(sev, [])
        print("ERC %s: %d" % (sev, len(items)))
        for it in items[:25]:
            print("   ", it)
    print("netlist vs declared: %s" % ("OK" if not bad else bad[:10]))
    sys.exit(1 if counts.get("error") or bad else 0)


if __name__ == "__main__":
    main()
