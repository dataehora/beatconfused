"""Liebling (Batschauer), R4MIC caso base, passo E6: escreve o esquema KiCad 10 do R4MIC, roda o ERC e compara a netlist.

    python minimic/pcb/schematic_r4.py

Plain CPython (stdlib only); chama o kicad-cli do KiCad 10 para o ERC e a netlist. Derivado de schematic.py (R3MIC, que
fica congelado); o que muda: o conversor TI TLV320ADC5120 (pino a pino igual ao ADC3120) le 4 canais, as duas capsulas
Primo EM297M1Z1 nas entradas analogicas (IN1 = L, IN2 = R, diferenciais, polarizadas pelo 3,3 V filtrado por 2,2 k) e
os dois IM72D128V01 numa linha PDM no GPIO2/GPI2 do conversor (o pino MICBIAS vira a entrada PDM; o clock sai do GPIO1);
saida TDM de 4 canais x 32 bits para o RP2350A (que e o mestre do BCLK/FSYNC, 153,6 MHz / 25 = 6,144 MHz) e I2C1 para o ganho.
O campo "Codigo" de cada peca e o codigo LCSC.

Escreve (em minimic/pcb/): kicad_r4/liebling_r4.kicad_sch (raiz) + liebling_r4_<S>.kicad_sch, liebling.kicad_sym,
sym-lib-table, fp-lib-table, liebling.pretty/ (footprints_r4.py); build/r4/*; bom_r4.csv; PINOS_R4.md (o contrato com o firmware).
Sai com codigo != 0 em erro/aviso de ERC, diferenca de netlist, pad faltando num footprint ou tabela de GPIO diferente.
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
import footprints_r4 as footprints  # noqa: E402

KICAD = "C:/Program Files/KiCad/10.0"
KICAD_SYM = KICAD + "/share/kicad/symbols"
KICAD_FP = KICAD + "/share/kicad/footprints"
KICAD_CLI = KICAD + "/bin/kicad-cli.exe"
KDIR = os.path.join(HERE, "kicad_r4")
BUILD = os.path.join(HERE, "build", "r4")
PROJECT = "liebling_r4"
LIB = "liebling"
DATE = "2026-11-29"
REV = "Liebling R4MIC E6"
NS = uuid.UUID("5d1f0a42-7c3b-4e9a-9b21-6c0e8a4d7f13")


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
    """A plain box symbol: units = [(left_pins, right_pins)], pin = (num, name, type) or None."""
    sym = ["symbol", S.Q(name), ["pin_names", ["offset", "1.016"]], ["exclude_from_sim", "no"],
           ["in_bom", "yes"], ["on_board", "yes"]]
    maxlen = max(len(p[1]) for lp, rp in units for p in lp + rp if p)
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


# ---- RP2350A QFN-60 (datasheet figure 2, pinout confirmed)
RP_PINS = {
    1: "IOVDD", 2: "GPIO0", 3: "GPIO1", 4: "GPIO2", 5: "GPIO3", 6: "DVDD", 7: "GPIO4", 8: "GPIO5", 9: "GPIO6",
    10: "GPIO7", 11: "IOVDD", 12: "GPIO8", 13: "GPIO9", 14: "GPIO10", 15: "GPIO11", 16: "GPIO12", 17: "GPIO13",
    18: "GPIO14", 19: "GPIO15", 20: "IOVDD", 21: "XIN", 22: "XOUT", 23: "DVDD", 24: "SWCLK", 25: "SWDIO", 26: "RUN",
    27: "GPIO16", 28: "GPIO17", 29: "GPIO18", 30: "IOVDD", 31: "GPIO19", 32: "GPIO20", 33: "GPIO21", 34: "GPIO22",
    35: "GPIO23", 36: "GPIO24", 37: "GPIO25", 38: "IOVDD", 39: "DVDD", 40: "GPIO26_ADC0", 41: "GPIO27_ADC1",
    42: "GPIO28_ADC2", 43: "GPIO29_ADC3", 44: "ADC_AVDD", 45: "IOVDD", 46: "VREG_AVDD", 47: "VREG_PGND",
    48: "VREG_LX", 49: "VREG_VIN", 50: "VREG_FB", 51: "USB_DM", 52: "USB_DP", 53: "USB_OTP_VDD", 54: "QSPI_IOVDD",
    55: "QSPI_SD3", 56: "QSPI_SCLK", 57: "QSPI_SD0", 58: "QSPI_SD2", 59: "QSPI_SD1", 60: "QSPI_SS", 61: "EP",
}
GPIO_PIN = {int(re.match(r"GPIO(\d+)", n).group(1)): p for p, n in RP_PINS.items() if n.startswith("GPIO")}


def rp_pin(p):
    n = RP_PINS[p]
    if n in ("IOVDD", "DVDD", "ADC_AVDD", "USB_OTP_VDD", "QSPI_IOVDD", "VREG_AVDD", "VREG_VIN", "VREG_PGND", "EP"):
        t = "power_in"
    else:
        t = "bidirectional" if n.startswith("GPIO") else "passive"
    return (str(p), n, t)


def rp_symbol():
    g = lambda ps: [rp_pin(p) for p in ps]   # noqa: E731
    gp = [GPIO_PIN[i] for i in range(30)]
    u1 = (g(gp[:15]), g(gp[15:]))
    u2 = (g([21, 22, 24, 25, 26, 51, 52]), g([60, 59, 58, 57, 56, 55]))
    u3 = (g([1, 11, 20, 30, 38, 45, 6, 23, 39, 44, 53, 54]), g([46, 47, 48, 49, 50, 61]))
    return box_symbol("RP2350A", "U", [u1, u2, u3], "Raspberry Pi RP2350A, QFN-60 7x7 (LCSC C42411118)")


def flash_symbol():
    return box_symbol("W25Q16JVSNIQ", "U", [([("1", "/CS", "passive"), ("6", "CLK", "passive"), ("5", "DI(IO0)", "passive"),
                                              ("2", "DO(IO1)", "passive"), ("3", "/WP(IO2)", "passive"),
                                              ("7", "/HOLD(IO3)", "passive")],
                                             [("8", "VCC", "power_in"), ("4", "GND", "power_in")])],
                      "Winbond W25Q16JV 16 Mbit QSPI flash, SOIC-8 150 mil")


def ldo_symbol():
    return box_symbol("XC6206P332MR", "U", [([("3", "VIN", "power_in"), ("1", "GND", "power_in")],
                                             [("2", "VOUT", "power_out")])],
                      "Torex XC6206 3.3 V 200 mA LDO, SOT-23: 1 VSS, 2 VOUT, 3 VIN")


def esd_symbol():
    return box_symbol("USBLC6-2SC6", "U", [([("1", "IO1a", "passive"), ("6", "IO1b", "passive"), ("3", "IO2a", "passive"),
                                             ("4", "IO2b", "passive")],
                                            [("5", "VBUS", "passive"), ("2", "GND", "power_in")])],
                      "ST USBLC6-2SC6 USB ESD protection, SOT-23-6")


def mic_symbol():
    return box_symbol("IM72D128V01", "MK", [([("1", "DATA", "passive"), ("3", "CLOCK", "passive"),
                                               ("4", "SELECT", "passive")],
                                              [("2", "VDD", "passive"), ("5", "GND", "power_in")])],
                      "Infineon IM72D128 PDM MEMS microphone, LLGA-5, port down (pin 4 = SELECT/LR)")


def uln_symbol():
    return box_symbol("ULN2003A", "U", [([("1", "1B", "passive"), ("2", "2B", "passive"), ("3", "3B", "passive"),
                                          ("4", "4B", "passive"), ("5", "5B", "passive"), ("6", "6B", "passive"),
                                          ("7", "7B", "passive"), ("8", "E", "power_in"), ("9", "COM", "passive")],
                                         [("16", "1C", "passive"), ("15", "2C", "passive"), ("14", "3C", "passive"),
                                          ("13", "4C", "passive"), ("12", "5C", "passive"), ("11", "6C", "passive"),
                                          ("10", "7C", "passive")])],
                      "TI ULN2003A 7-channel Darlington array, SOIC-16")


def usbc_symbol():
    a = [("A%d" % n, "A%d" % n, "passive") for n in range(1, 13)]
    b = [("B%d" % n, "B%d" % n, "passive") for n in range(1, 13)]
    return box_symbol("USB4155-03-C", "J", [(a, b + [("SH", "SHELL", "passive")])],
                      "GCT USB4155-03-C USB Type-C plug (A/B rows as the plug's contacts)")


def sw_symbol():
    return box_symbol("TS-1187A", "SW", [([("1", "A", "passive"), ("3", "C", "passive")],
                                          [("2", "B", "passive"), ("4", "D", "passive")])],
                      "XKB TS-1187A tactile switch: A-B joined, C-D joined, closes A-B to C-D")


def adc_symbol():
    return box_symbol("TLV320ADC5120", "U", [([("1", "IN1P", "passive"), ("2", "IN1M", "passive"),
                                               ("3", "IN2P_GPI1", "passive"), ("4", "IN2M_GPO1", "passive"),
                                               ("19", "MICBIAS_GPI2", "passive"), ("11", "GPIO1", "passive"),
                                               ("6", "SDOUT", "passive"), ("7", "BCLK", "passive"),
                                               ("8", "FSYNC", "passive"), ("12", "SDA", "passive"),
                                               ("13", "SCL", "passive")],
                                              [("16", "AVDD", "power_in"), ("9", "IOVDD", "power_in"),
                                               ("14", "DREG", "passive"), ("17", "AREG", "passive"),
                                               ("18", "VREF", "passive"), ("5", "VSS_5", "power_in"),
                                               ("10", "VSS_10", "power_in"), ("15", "VSS_15", "power_in"),
                                               ("20", "VSS_20", "power_in"), ("21", "VSS_EP", "power_in")])],
                      "TI TLV320ADC5120 (pin to pin with the ADC3120), WQFN-20 3x3: 2 analog + 2 PDM, TDM, I2C 0x4E")


def primo_symbol():
    return box_symbol("EM297M1Z1", "MC", [([("1", "HOT", "passive")], [("2", "GND", "passive")])],
                      "Primo EM297M1Z1 cardioid electret capsule, 10 x 4.5 mm; pin 1 HOT, pin 2 GND (also the case)")


SYMBOLS = {}


def sym(name, lib=None, base=None):
    if name in SYMBOLS:
        return name
    s = base() if lib == "custom" else _rename(kicad_symbol(lib, base or name), name)

    def walk(n):
        for x in n:
            if isinstance(x, list) and x and x[0] == "pin" and x[1] == "unspecified":
                x[1] = "passive"
            elif isinstance(x, list):
                walk(x)
    walk(s)
    SYMBOLS[name] = s
    return name


def pin_table(name):
    out = {}
    for sub in S.find(SYMBOLS[name], "symbol"):
        m = re.match(r".*_(\d+)_(\d+)$", sub[1])
        unit = int(m.group(1))
        if m.group(2) not in ("0", "1") and unit != 0:
            continue
        for p in S.find(sub, "pin"):
            at = S.first(p, "at")
            out.setdefault(unit, []).append((S.first(p, "number")[1], S.first(p, "name")[1], p[1],
                                             float(at[1]), float(at[2]), int(float(at[3]))))
    return out


# ====================================================================== parts
FP = {
    "R": "Resistor_SMD:R_0402_1005Metric", "C0402": "Capacitor_SMD:C_0402_1005Metric",
    "C0603": "Capacitor_SMD:C_0603_1608Metric",
    "LED0805": "LED_SMD:LED_0805_2012Metric", "LED0603": "LED_SMD:LED_0603_1608Metric",
    "SOT23": "Package_TO_SOT_SMD:SOT-23", "SOT236": "Package_TO_SOT_SMD:SOT-23-6",
    "SOIC8": "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", "SOIC16": "Package_SO:SOIC-16_3.9x9.9mm_P1.27mm",
    "QFN60": "Package_DFN_QFN:QFN-60-1EP_7x7mm_P0.4mm_EP3.4x3.4mm",
    "XTAL": "Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm", "TP": "TestPoint:TestPoint_Pad_D1.0mm",
    "GCT": LIB + ":" + footprints.GCT, "MIC": LIB + ":" + footprints.MIC, "SW": LIB + ":" + footprints.SW,
    "IND": LIB + ":" + footprints.IND,
    "ADC": LIB + ":" + footprints.ADC, "PRIMO": LIB + ":" + footprints.PRIMO,
}

# (lcsc, class): conferidos na E1b/E1c contra o encapsulamento da loja (28 nov 2026)
PASSIVES = {
    ("C", "100nF", "0402"): ("C1525", "Basic"), ("C", "1uF", "0402"): ("C52923", "Basic"),
    ("C", "15pF", "0402"): ("C1548", "Basic"), ("C", "4.7uF", "0402"): ("C23733", "Basic"),
    ("C", "10uF", "0603"): ("C19702", "Basic"),
    ("R", "0", "0402"): ("C17168", "Basic"), ("R", "10", "0402"): ("C25077", "Basic"),
    ("R", "100", "0402"): ("C25076", "Basic"),
    ("R", "22", "0402"): ("C25092", "Basic"), ("R", "27", "0402"): ("C25100", "Extended"),
    ("R", "33", "0402"): ("C25105", "Basic"), ("R", "330", "0402"): ("C25104", "Basic"),
    ("R", "470", "0402"): ("C25117", "Basic"), ("R", "1k", "0402"): ("C11702", "Basic"),
    ("R", "2.2k", "0402"): ("C25879", "Basic"), ("R", "4.7k", "0402"): ("C25900", "Basic"),
    ("R", "5.1k", "0402"): ("C25905", "Basic"), ("R", "10k", "0402"): ("C25744", "Basic"),
}

SHEETS = [("P", "Processador"), ("U", "USB e energia"), ("A", "Conversor e microfones"), ("L", "LEDs e botoes")]
PARTS = {s: [] for s, _ in SHEETS}
CUR = ["P"]


def part(ref, symbol, value, nets, lcsc, fp, cls, note="", rot=0, nc_rest=False, mount="JLC"):
    PARTS[CUR[0]].append(dict(ref=ref, sym=symbol, value=value, nets=nets, code=lcsc, fp=fp, lcsc=lcsc, cls=cls,
                              mount=mount, note=note, rot=rot, nc_rest=nc_rest, sheet=CUR[0], dnp=False, datasheet=""))


def RC(kind, ref, value, a, b, size="0402", note=""):
    lc, cls = PASSIVES[(kind, value, size)]
    part(ref, sym(kind, "Device"), value, {"1": a, "2": b}, lc, FP["R"] if kind == "R" else FP["C" + size], cls,
         note=note, rot=90)


R = lambda *a, **k: RC("R", *a, **k)   # noqa: E731
C = lambda *a, **k: RC("C", *a, **k)   # noqa: E731


def led(ref, color, a, k):
    lc, cls, fp = {"green": ("C2297", "Basic", "LED0805"), "yellow": ("C2296", "Basic", "LED0805"),
                   "red": ("C84256", "Basic", "LED0805"), "blue": ("C2293", "Extended", "LED0805"),
                   "white": ("C2290", "Basic", "LED0603")}[color]
    part(ref, sym("LED", "Device"), color, {"1": k, "2": a}, lc, FP[fp], cls, rot=90)


def tp(ref, net, note=""):
    part(ref, sym("TestPoint", "Connector"), "TP", {"1": net}, "", FP["TP"], "-", note=note, mount="sem peca (pad de teste)")


# ---------------------------------------------------------------- GPIO table (the contract with the firmware)
# gpio: (function, net, dir, level, pull)
METER = [("M%d" % i, c) for i, c in enumerate(["green"] * 6 + ["yellow"] * 3 + ["red"] * 2 + ["blue"], 1)]
GPIOS = {}
for i, (m, c) in enumerate(METER):
    GPIOS[i] = ("MEDIDOR %s (%s) -> ULN2003A entrada %d (via 4,7 k)" % (m, c, i % 7 + 1 if i < 7 else i - 6),
                "METER_PWM%d" % i, "saida PWM", "3,3 V (aciona o ULN)", "sem pull (saida)")
GPIOS[12] = ("TDM BCLK para o conversor (PIO, saida; mestre: 153,6 MHz / 25 = 6,144 MHz = 128 x 48 kHz)", "I2S_BCLK",
             "saida PIO", "3,3 V", "sem pull")
GPIOS[13] = ("TDM FSYNC para o conversor (PIO, saida; 48 kHz, 1 pulso de BCLK)", "I2S_FSYNC", "saida PIO", "3,3 V", "sem pull")
GPIOS[14] = ("TDM SDOUT do conversor (PIO, entrada; 4 slots x 32 bits)", "I2S_SDOUT", "entrada PIO", "3,3 V",
             "sem pull (acionada pelo conversor; 33 ohm em serie na saida dele)")
GPIOS[26] = ("I2C1 SDA (ganho e configuracao do conversor, endereco 0x4E)", "I2C_SDA", "bidirecional (I2C1)", "3,3 V",
             "pull-up EXTERNO 2,2 k (R320)")
GPIOS[27] = ("I2C1 SCL (ganho e configuracao do conversor)", "I2C_SCL", "saida (I2C1)", "3,3 V", "pull-up EXTERNO 2,2 k (R321)")
for k in range(5):
    GPIOS[16 + k] = ("CHARLIEPLEX pino %d (R 330 ohm em serie)" % (k + 1), "CP_IO%d" % (k + 1),
                     "saida / alta impedancia", "3,3 V", "sem pull; buffer de entrada DESLIGADO em Hi-Z (erratum E9)")
GPIOS[21] = ("BOTAO - (ganho -1,5 dB)", "BTN_DN", "entrada", "3,3 V; ativo em baixo",
             "pull-up EXTERNO 10 k (R430); pull-up interno opcional")
GPIOS[22] = ("BOTAO + (ganho +1,5 dB)", "BTN_UP", "entrada", "3,3 V; ativo em baixo",
             "pull-up EXTERNO 10 k (R431); pull-up interno opcional")
FREE = [15, 23, 24, 25, 28, 29]


# ---------------------------------------------------------------- P: processador
CUR[0] = "P"
sym("RP2350A", "custom", rp_symbol)
sym("W25Q16JVSNIQ", "custom", flash_symbol)
sym("Crystal_GND24", "Device")
sym("L", "Device")
rp_nets = {}
for p, n in RP_PINS.items():
    if n in ("IOVDD", "ADC_AVDD", "USB_OTP_VDD", "QSPI_IOVDD", "VREG_VIN"):
        rp_nets[str(p)] = "+3V3"
    elif n == "DVDD":
        rp_nets[str(p)] = "DVDD_1V1"
    elif n in ("VREG_PGND", "EP"):
        rp_nets[str(p)] = "GND"
    elif n == "VREG_AVDD":
        rp_nets[str(p)] = "VREG_AVDD"
    elif n == "VREG_LX":
        rp_nets[str(p)] = "VREG_LX"
    elif n == "VREG_FB":
        rp_nets[str(p)] = "DVDD_1V1"
rp_nets.update({"21": "XIN", "22": "XOUT", "24": "SWCLK", "25": "SWDIO", "26": "RUN", "51": "USB_DM", "52": "USB_DP",
                "60": "QSPI_SS", "59": "QSPI_SD1", "58": "QSPI_SD2", "57": "QSPI_SD0", "56": "QSPI_SCLK",
                "55": "QSPI_SD3"})
for g, (fn, net, *_r) in GPIOS.items():
    rp_nets[str(GPIO_PIN[g])] = net
for g in FREE:
    rp_nets[str(GPIO_PIN[g])] = "NC"
part("U1", "RP2350A", "RP2350A", rp_nets, "C42411118", FP["QFN60"], "Extended",
     note="153,6 MHz (VCO 1536 MHz /5/2); GPIO0-11 PWM do medidor, 12/13/14 TDM do conversor, 16-20 charlieplex, 21/22 botoes, 26/27 I2C1; PINOS_R4.md",
     nc_rest=True)
part("U2", "W25Q16JVSNIQ", "W25Q16JVSNIQ", {"1": "QSPI_SS", "2": "QSPI_SD1", "3": "QSPI_SD2", "4": "GND", "5": "QSPI_SD0",
                                          "6": "QSPI_SCLK", "7": "QSPI_SD3", "8": "+3V3"}, "C2456211", FP["SOIC8"],
     "Extended", note="flash QSPI 16 Mbit, SOIC-8 150 mil (SNIQ)")
part("Y1", "Crystal_GND24", "12MHz ABM8-272-T3", {"1": "XIN", "2": "GND", "3": "XTAL_B", "4": "GND"}, "C20625731",
     FP["XTAL"], "Extended", note="ESR <= 50 ohm, CL 10 pF (guia Raspberry Pi); 15 pF x 2 e 1 k em serie no XOUT")
part("L1", "L", "3.3uH AOTA-B201610S3R3-101-T", {"1": "VREG_LX", "2": "DVDD_1V1"}, "C42411119", FP["IND"], "Extended",
     note="POLARIDADE: copiar a orientacao do ponto do layout de referencia da Raspberry Pi (guia, secao 2.1)", rot=90)
R("R102", "1k", "XOUT", "XTAL_B", note="serie do cristal (guia Raspberry Pi)")
C("C113", "15pF", "XIN", "GND", note="cristal")
C("C114", "15pF", "XTAL_B", "GND", note="cristal")
R("R101", "33", "+3V3", "VREG_AVDD", note="filtro RC do VREG_AVDD (guia)")
C("C117", "4.7uF", "VREG_AVDD", "GND", note="filtro RC do VREG_AVDD (guia: C9)")
C("C115", "4.7uF", "+3V3", "GND", note="VREG_VIN (guia: C6)")
C("C116", "4.7uF", "DVDD_1V1", "GND", note="saida do regulador (guia: C7)")
for i in range(11):
    C("C%d" % (101 + i), "100nF", "DVDD_1V1" if 6 <= i <= 8 else "+3V3", "GND",
      note=["IOVDD pino 1", "IOVDD pino 11", "IOVDD pino 20", "IOVDD pino 30", "IOVDD pino 38", "IOVDD pino 45",
            "DVDD pino 6", "DVDD pino 23", "DVDD pino 39", "ADC_AVDD pino 44",
            "USB_OTP_VDD 53 + QSPI_IOVDD 54 (um so, como o guia)"][i])
C("C112", "100nF", "+3V3", "GND", note="flash U2")
R("R103", "1k", "QSPI_SS", "BOOT", note="guia: 1 k entre QSPI_SS e o botao de boot (aqui um pad de teste); tocar em GND = BOOTSEL")
tp("TP1", "+3V3", "3,3 V")
tp("TP2", "GND", "GND")
tp("TP3", "SWCLK", "SWD")
tp("TP4", "SWDIO", "SWD")
tp("TP5", "RUN", "reset (RUN a GND)")
tp("TP6", "BOOT", "BOOTSEL: ligar a GND ao ligar o USB")

# ---------------------------------------------------------------- U: USB e energia
CUR[0] = "U"
sym("USB4155-03-C", "custom", usbc_symbol)
sym("XC6206P332MR", "custom", ldo_symbol)
sym("USBLC6-2SC6", "custom", esd_symbol)
nets = {}
for n in range(1, 13):
    nets["A%d" % n] = "NC"
    nets["B%d" % n] = "NC"
for p in ("A1", "A12", "B1", "B12"):
    nets[p] = "GND"
for p in ("A4", "A9", "B4", "B9"):
    nets[p] = "VBUS"
nets.update({"A5": "USB_CC", "A6": "USB_DP_C", "A7": "USB_DM_C", "SH": "GND"})
part("J1", "USB4155-03-C", "USB4155-03-C", nets, "C5183853", FP["GCT"], "Extended",
     note="plugue macho (dispositivo UFP): CC = A5 com Rd 5,1 k; D+/D- nas linhas A6/A7; B5 (VCONN), SBU e SuperSpeed sem ligacao",
     nc_rest=True)
R("R201", "5.1k", "USB_CC", "GND", note="Rd do dispositivo (so no CC A5)")
part("U6", "USBLC6-2SC6", "USBLC6-2SC6", {"1": "USB_DP_C", "6": "USB_DP_C", "3": "USB_DM_C", "4": "USB_DM_C", "5": "VBUS",
                                         "2": "GND"}, "C2687116", FP["SOT236"], "Extended", note="ESD do D+/D-/VBUS (opcional)")
R("R202", "27", "USB_DP_C", "USB_DP", note="serie USB (guia: 27 ohm)")
R("R203", "27", "USB_DM_C", "USB_DM", note="serie USB (guia: 27 ohm)")
C("C201", "10uF", "VBUS", "GND", size="0603", note="entrada do LDO (limite de partida a quente <= 10 uF)")
part("U3", "XC6206P332MR", "XC6206P332MR-G", {"3": "VBUS", "1": "GND", "2": "+3V3"}, "C5446", FP["SOT23"], "Basic",
     note="pinagem SOT-23: 1 VSS, 2 VOUT, 3 VIN")
C("C202", "10uF", "+3V3", "GND", size="0603", note="saida do LDO")

# ---------------------------------------------------------------- A: conversor e microfones
CUR[0] = "A"
sym("TLV320ADC5120", "custom", adc_symbol)
sym("EM297M1Z1", "custom", primo_symbol)
sym("IM72D128V01", "custom", mic_symbol)
# rail analogico: 10 ohm + 10 uF do +3V3 (corrente do conversor ~ 15 mA: 0,15 V de queda)
R("R302", "10", "+3V3", "+3V3A", note="rail analogico do conversor, das capsulas e dos MEMS: 10 ohm + 10 uF (polo ~ 1,6 kHz)")
C("C306", "10uF", "+3V3A", "GND", size="0603", note="rail analogico")
# o conversor
part("U7", "TLV320ADC5120", "TLV320ADC5120IRTER", {
    "1": "ADC_IN1P", "2": "ADC_IN1M", "3": "ADC_IN2P", "4": "ADC_IN2M", "5": "GND", "6": "ADC_SDOUT", "7": "I2S_BCLK",
    "8": "I2S_FSYNC", "9": "+3V3", "10": "GND", "11": "PDM_CLK", "12": "I2C_SDA", "13": "I2C_SCL", "14": "ADC_DREG",
    "15": "GND", "16": "+3V3A", "17": "ADC_AREG", "18": "ADC_VREF", "19": "PDM_DATA", "20": "GND", "21": "GND"},
     "C5183767", FP["ADC"], "Extended",
     note="TI TLV320ADC5120 (alternativa pino a pino: TLV320ADC3120IRTER, C2875075). IN1 = Primo L, IN2 = Primo R (diferenciais, CA, 10 k); "
          "GPI2 (pino 19, antes MICBIAS) = dado PDM dos 2 MEMS (canais 3 e 4), GPIO1 = clock PDM; SDOUT = TDM de 4 slots; AVDD 3,3 V, AREG interno")
R("R313", "33", "ADC_SDOUT", "I2S_SDOUT", note="serie na saida TDM do conversor (ringing)")
R("R320", "2.2k", "+3V3", "I2C_SDA", note="pull-up do I2C")
R("R321", "2.2k", "+3V3", "I2C_SCL", note="pull-up do I2C")
C("C307", "100nF", "+3V3A", "GND", note="AVDD (pino 16)")
C("C308", "10uF", "ADC_AREG", "GND", size="0603", note="AREG (pino 17): 10 uF + 100 nF (ficha)")
C("C309", "100nF", "ADC_AREG", "GND", note="AREG")
C("C310", "10uF", "ADC_DREG", "GND", size="0603", note="DREG (pino 14): 10 uF + 100 nF (ficha)")
C("C311", "100nF", "ADC_DREG", "GND", note="DREG")
C("C312", "1uF", "ADC_VREF", "GND", note="VREF (pino 18): 1 uF (ficha)")
C("C313", "100nF", "+3V3", "GND", note="IOVDD (pino 9)")
# duas capsulas Primo: polarizacao 3,3 V filtrado, RL 2,2 k (a ficha mede com 3 V e 2 k), acoplamento CA para a entrada diferencial
for side, n_in, hot, cap_ref in (("L", 1, "HOT_L", "MC1"), ("R", 2, "HOT_R", "MC2")):
    k = 0 if side == "L" else 10
    part(cap_ref, "EM297M1Z1", "EM297M1Z1 (%s)" % side, {"1": hot, "2": "CAPG_" + side}, "", FP["PRIMO"], "-",
         note="Primo EM297M1Z1 cardioide, canal %s (ADC canal %d). Compra na DigiKey; solda manual no prototipo (SPEC R4MIC 5)" % (side, n_in),
         mount="peca avulsa (DigiKey), solda manual")
    R("R%d" % (330 + k), "2.2k", "BIAS_" + side, hot, note="RL da capsula %s (ficha: 2 k a 3 V)" % side)
    R("R%d" % (331 + k), "100", "+3V3A", "BIAS_" + side, note="filtro da polarizacao %s: 100 ohm + 10 uF (polo 160 Hz)" % side)
    C("C%d" % (330 + k), "10uF", "BIAS_" + side, "GND", size="0603", note="filtro da polarizacao %s" % side)
    C("C%d" % (331 + k), "1uF", hot, "ADC_IN%dP" % n_in, note="acoplamento CA, entrada P do canal %d (10 k + 1 uF: polo 16 Hz)" % n_in)
    C("C%d" % (332 + k), "1uF", "CAPG_" + side, "ADC_IN%dM" % n_in, note="acoplamento CA, entrada M do canal %d (sensor de terra da capsula)" % n_in)
    R("R%d" % (332 + k), "0", "CAPG_" + side, "GND", note="liga o terra da capsula %s ao plano num ponto so (o fio CAPG_%s leva o terra ate a entrada M)" % (side, side))
# dois MEMS graves (omni, PDM) na mesma linha
R("R301", "22", "+3V3A", "MIC_VDD", note="filtro dos MEMS: 22 ohm + 10 uF (polo ~ 720 Hz)")
C("C301", "10uF", "MIC_VDD", "GND", size="0603")
part("MK1", "IM72D128V01", "IM72D128V01 (L)", {"1": "PDM_DATA", "2": "MIC_VDD", "3": "PDM_CLK", "4": "GND", "5": "GND"},
     "C5119248", FP["MIC"], "Extended",
     note="graves, canal L (ADC canal 3): SELECT a GND (dado na borda de DESCIDA). Vizinho da capsula MC1. IM72D128V01XTMA1, estoque 4835 na JLCPCB")
part("MK2", "IM72D128V01", "IM72D128V01 (R)", {"1": "PDM_DATA", "2": "MIC_VDD", "3": "PDM_CLK", "4": "MIC_VDD", "5": "GND"},
     "C5119248", FP["MIC"], "Extended",
     note="graves, canal R (ADC canal 4): SELECT a VDD (dado na borda de SUBIDA). Vizinho da capsula MC2")
C("C302", "1uF", "MIC_VDD", "GND", note="MK1 (ficha: 1 uF perto do VDD)")
C("C303", "100nF", "MIC_VDD", "GND", note="MK1")
C("C304", "1uF", "MIC_VDD", "GND", note="MK2")
C("C305", "100nF", "MIC_VDD", "GND", note="MK2")

# ---------------------------------------------------------------- L: LEDs e botoes
CUR[0] = "L"
sym("ULN2003A", "custom", uln_symbol)
sym("LED", "Device")
sym("TS-1187A", "custom", sw_symbol)
LED_R = {"green": "2.2k", "yellow": "330", "red": "470", "blue": "470"}
for i, (m, color) in enumerate(METER):
    n = i + 1
    R("R%d" % (400 + n), LED_R[color], "VBUS", "MA%d" % n, note="%s (%s) a 5 V" % (m, color))
    led("D%d" % n, color, "MA%d" % n, "MC%d" % n)
    R("R%d" % (412 + n), "4.7k", "METER_PWM%d" % i, "ULN_IN%d" % i, note="serie da entrada do ULN2003A (0,26 mA)")
# U4: GPIO0-6 -> channels 1-7; U5: GPIO7-11 -> channels 1-5 (6 and 7 grounded)
u4 = {"8": "GND", "9": "NC"}
u5 = {"8": "GND", "9": "NC", "6": "GND", "7": "GND", "11": "NC", "10": "NC"}
for i in range(12):
    tgt, ch = (u4, i + 1) if i < 7 else (u5, i - 6)
    tgt[str(ch)] = "ULN_IN%d" % i
    tgt[str({1: 16, 2: 15, 3: 14, 4: 13, 5: 12, 6: 11, 7: 10}[ch])] = "MC%d" % (i + 1)
part("U4", "ULN2003A", "ULN2003ADR", u4, "C7512", FP["SOIC16"], "Basic", note="canais 1-7: M1-M7", nc_rest=True)
part("U5", "ULN2003A", "ULN2003ADR", u5, "C7512", FP["SOIC16"], "Basic",
     note="canais 1-5: M8-M12; entradas 6 e 7 a GND, saidas 6 e 7 sem ligacao", nc_rest=True)
for k in range(5):
    R("R%d" % (425 + k), "330", "CP_IO%d" % (k + 1), "CP_N%d" % (k + 1),
      note="charlieplex: UM resistor por pino (o LED passa por dois em serie: 660 ohm)")
# 15 white LEDs: anode node a, cathode node c. G1-G4 on anode 1, G5-G8 on 2, G9-G12 on 3, G13-G15 on 4.
CP_PAIRS = [(1, c) for c in (2, 3, 4, 5)] + [(2, c) for c in (1, 3, 4, 5)] + [(3, c) for c in (1, 2, 4, 5)] + \
           [(4, c) for c in (1, 2, 3)]
for i, (a, c) in enumerate(CP_PAIRS):
    led("D%d" % (13 + i), "white", "CP_N%d" % a, "CP_N%d" % c)
sw_part = lambda ref, net: part(ref, "TS-1187A", "TS-1187A-B-A-B", {"1": net, "2": net, "3": "GND", "4": "GND"},   # noqa: E731
                                "C318884", FP["SW"], "Basic", note="tatil SMD 5,1 x 5,1 x 1,6")
sw_part("SW1", "BTN_DN")
sw_part("SW2", "BTN_UP")
R("R430", "10k", "+3V3", "BTN_DN", note="pull-up externo (erratum E9: o pino nunca fica em nivel intermediario)")
R("R431", "10k", "+3V3", "BTN_UP", note="pull-up externo (erratum E9)")


# ====================================================================== netlist, layout, writers (as the other projects)
def netlist_of(root, out):
    os.makedirs(BUILD, exist_ok=True)
    subprocess.run([KICAD_CLI, "sch", "export", "netlist", "--format", "kicadsexpr", "-o", out, root],
                   check=True, capture_output=True)
    tree = S.parse(open(out, encoding="utf-8").read())
    got = {}
    for n in S.find(S.first(tree, "nets"), "net"):
        name = S.first(n, "name")[1].lstrip("/")
        for x in S.find(n, "node"):
            got.setdefault(S.first(x, "ref")[1], {})[S.first(x, "pin")[1]] = name
    return got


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
    pins = []
    for num, name, etype, x, y, ang in unit_pins(p, unit):
        cx, cy = rot_vec(x, -y, p["rot"])
        lx, ly = {0: (1, 0), 90: (0, 1), 180: (-1, 0), 270: (0, -1)}[ang]
        dx, dy = rot_vec(-lx, ly, p["rot"])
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
    "P": ["P - Processador: RP2350A (QFN-60) a 153,6 MHz; flash W25Q16JV; cristal ABM8-272-T3 (12 MHz); regulador interno de 1,1 V com L1 3,3 uH.",
          "GPIO0-11: PWM do medidor; 12/13/14: TDM BCLK/FSYNC/SDOUT; 16-20: charlieplex; 21/22: botoes; 26/27: I2C1; 15, 23-25, 28, 29 livres (NC). Contrato: pcb/PINOS_R4.md.",
          "Pontos de teste: 3V3, GND, SWCLK, SWDIO, RUN, BOOT (QSPI_SS por 1 k)."],
    "U": ["U - USB e energia: plugue GCT USB4155-03-C (placa de 1,0 mm); Rd 5,1 k no CC A5; ESD USBLC6; 27 ohm em D+/D-; LDO XC6206 3,3 V.",
          "VBUS (5 V) tambem alimenta os LEDs do medidor pelos ULN2003A (nao passa pelo LDO). Rail analogico +3V3A: folha A."],
    "A": ["A - Conversor e microfones: TLV320ADC5120 (canais 1-2 analogicos = 2 x Primo EM297M1Z1; canais 3-4 PDM = 2 x IM72D128V01 na mesma linha).",
          "Capsulas: RL 2,2 k a +3V3A filtrado, acoplamento CA 1 uF nas entradas P e M (terra sensado); MEMS: MK1 = L (SELECT a GND), MK2 = R (SELECT a VDD).",
          "TDM de 4 slots x 32 bits a 48 kHz (BCLK 6,144 MHz do RP2350A); I2C1 em 0x4E. O pino MICBIAS do conversor e a entrada PDM (as capsulas nao usam MICBIAS)."],
    "L": ["L - LEDs e botoes: medidor de 12 LEDs a 5 V por 2 x ULN2003A (resistor por cor: verde 2,2 k, amarelo 330, vermelho 470, azul 470).",
          "Barra de ganho: 15 LEDs brancos em charlieplex a 3,3 V (330 ohm por pino, 5 pinos). Botoes TS-1187A com pull-up externo de 10 k."],
}


def write_sheet(sheet, title, parts):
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
             '(dnp no) (uuid "%s")' % (LIB, p["sym"], fmt(ox), fmt(oy), p["rot"], u,
                                       "no" if p["mount"].startswith("sem peca") else "yes", su)]
        for k, v, x, y, just, hide in fields:
            t.append('\t\t(property %s %s (at %s %s 0) %s)' % (S.quote(k), S.quote(v), fmt(x), fmt(y), eff(just, hide)))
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
                      for i, line in enumerate(NOTES[sheet]))
    tb = ('\t(title_block (title %s) (date "%s") (rev %s) (company "Batschauer") '
          '(comment 1 "minimic/pcb/schematic_r4.py escreve este arquivo; nao editar a mao"))' %
          (S.quote("Liebling - %s - %s" % (sheet, title)), DATE, S.quote(REV)))
    txt = ('(kicad_sch\n\t(version 20250610)\n\t(generator "liebling_schematic")\n\t(generator_version "10.0")\n'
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
            (x, y, SHEET_UUID[s], S.quote("%s - %s" % (s, title)), x, fmt(y - 0.7), eff("left bottom"),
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
    notes = ["Liebling (Batschauer) - microfone USB-C estereo, caso base R4MIC. Esquema E6 (minimic/pcb/schematic_r4.py).",
             "Folhas: P (RP2350A), U (USB e energia), A (conversor e microfones), L (LEDs e botoes). Ligacoes entre folhas por rotulos globais.",
             "PWR_FLAG abaixo: redes alimentadas por conector ou regulador (o ERC nao ve a fonte)."]
    ntxt = "\n".join('\t(text %s (exclude_from_sim no) (at 25 %s 0) %s (uuid "%s"))' %
                     (S.quote(line), fmt(15 + 6 * i), eff("left", size=2.0), uid("rootnote", i))
                     for i, line in enumerate(notes))
    tb = ('\t(title_block (title "Liebling - esquema") (date "%s") (rev %s) (company "Batschauer") '
          '(comment 1 "minimic/pcb/schematic_r4.py escreve este arquivo; nao editar a mao"))' % (DATE, S.quote(REV)))
    txt = ('(kicad_sch\n\t(version 20250610)\n\t(generator "liebling_schematic")\n\t(generator_version "10.0")\n'
           '\t(uuid "%s")\n\t(paper "A4")\n%s\n' % (ROOT_UUID, tb))
    txt += lib_symbols_block({"PWR_FLAG"}) + ntxt + "\n" + "\n".join(sheets + body)
    txt += '\n\t(sheet_instances (path "/" (page "1")))\n\t(embedded_fonts no)\n)\n'
    open(os.path.join(KDIR, PROJECT + ".kicad_sch"), "w", encoding="utf-8", newline="\n").write(txt)


def write_library():
    syms = "\n\t".join(S.dump(SYMBOLS[n], 1) for n in sorted(SYMBOLS))
    open(os.path.join(KDIR, LIB + ".kicad_sym"), "w", encoding="utf-8", newline="\n").write(
        '(kicad_symbol_lib\n\t(version 20251024)\n\t(generator "liebling_schematic")\n\t(generator_version "10.0")\n\t'
        + syms + "\n)\n")
    open(os.path.join(KDIR, "sym-lib-table"), "w", newline="\n").write(
        '(sym_lib_table\n\t(version 7)\n\t(lib (name "%s") (type "KiCad") (uri "${KIPRJMOD}/%s.kicad_sym") '
        '(options "") (descr "Liebling, written by schematic.py"))\n)\n' % (LIB, LIB))
    open(os.path.join(KDIR, "fp-lib-table"), "w", newline="\n").write(
        '(fp_lib_table\n\t(version 7)\n\t(lib (name "%s") (type "KiCad") (uri "${KIPRJMOD}/%s.pretty") '
        '(options "") (descr "Liebling footprints, written by footprints.py"))\n)\n' % (LIB, LIB))
    pro = os.path.join(KDIR, PROJECT + ".kicad_pro")
    if not os.path.exists(pro):
        json.dump({"meta": {"filename": PROJECT + ".kicad_pro", "version": 3},
                   "sheets": [[ROOT_UUID, "Root"]] + [[SHEET_UUID[s], "%s - %s" % (s, t)] for s, t in SHEETS]},
                  open(pro, "w"), indent=2)


def fp_path(fp):
    lib, name = fp.split(":")
    root = os.path.join(KDIR, LIB + ".pretty") if lib == LIB else os.path.join(KICAD_FP, lib + ".pretty")
    return os.path.join(root, name + ".kicad_mod")


def check_footprints():
    """Every footprint exists and has a pad for every pin the symbol uses (the pad names are read from the .kicad_mod)."""
    bad = []
    for s in PARTS:
        for p in PARTS[s]:
            path = fp_path(p["fp"])
            if not os.path.exists(path):
                bad.append((p["ref"], "footprint ausente", p["fp"]))
                continue
            txt = open(path, encoding="utf-8").read()
            pads = set(re.findall(r'\(pad "([^"]*)"', txt))
            pins = {pin[0] for unit in pin_table(p["sym"]).values() for pin in unit}
            if p["sym"] == "TestPoint":
                pins = {"1"}
            miss = sorted(x for x in pins if x not in pads)
            if miss:
                bad.append((p["ref"], "pads ausentes", p["fp"], miss))
    if bad:
        raise SystemExit("footprints: %s" % bad)


def write_bom():
    rows = {}
    for s, _ in SHEETS:
        for p in PARTS[s]:
            if p["mount"].startswith("sem peca"):
                continue
            key = (p["code"], p["value"], p["fp"])
            r = rows.setdefault(key, dict(p, refs=[]))
            r["refs"].append(p["ref"])
    path = os.path.join(HERE, "bom_r4.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["lcsc", "referencias", "qtd", "valor", "footprint", "classe_jlc", "nota"])
        for key in sorted(rows):
            r = rows[key]
            w.writerow([r["code"], " ".join(sorted(r["refs"], key=lambda x: (re.sub(r"\d", "", x), int(re.sub(r"\D", "", x))))),
                        len(r["refs"]), r["value"], r["fp"].split(":")[-1], r["cls"], r["note"]])
    types = {(r["code"], r["cls"]) for r in rows.values()}
    return path, sorted(types), sum(len(r["refs"]) for r in rows.values())


def run_checks(declared):
    os.makedirs(BUILD, exist_ok=True)
    root = os.path.join(KDIR, PROJECT + ".kicad_sch")
    erc = os.path.join(BUILD, PROJECT + "_erc.json")
    subprocess.run([KICAD_CLI, "sch", "erc", "--format", "json", "--severity-all", "-o", erc, root],
                   check=False, capture_output=True)
    rep = json.load(open(erc, encoding="utf-8"))
    counts = {}
    for sh in rep.get("sheets", []):
        for v in sh.get("violations", []):
            counts.setdefault(v["severity"], []).append((sh.get("path"), v["type"], v["description"],
                                                         [i.get("description") for i in v.get("items", [])]))
    net = os.path.join(BUILD, PROJECT + "_netlist.net")
    subprocess.run([KICAD_CLI, "sch", "export", "netlist", "--format", "kicadsexpr", "-o", net, root],
                   check=True, capture_output=True)
    tree = S.parse(open(net, encoding="utf-8").read())
    got = {}
    for n in S.find(S.first(tree, "nets"), "net"):
        name = S.first(n, "name")[1].lstrip("/")
        got[name] = {(S.first(x, "ref")[1], S.first(x, "pin")[1]) for x in S.find(n, "node")}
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


def check_gpio_table(mine):
    """The GPIO table of PINOS_R4.md equals what the KiCad netlist has on U1's pins."""
    bad = []
    for g in range(30):
        have = mine["U1"].get(str(GPIO_PIN[g]), "")
        want = GPIOS[g][1] if g in GPIOS else None
        if want is None:
            if not have.startswith("unconnected-"):
                bad.append((g, have, "livre"))
        elif have != want:
            bad.append((g, have, want))
    return bad


def write_pinos():
    rows = []
    for g in range(30):
        slice_, ch = (g >> 1) & 7, "AB"[g & 1]
        pwm = "PWM%d%s" % (slice_, ch)
        if g in GPIOS:
            fn, net, dr, lvl, pull = GPIOS[g]
            use = pwm if g <= 11 else ("(PWM %s, nao usar: mesmo canal do GPIO%d)" % (pwm, g - 16) if 16 <= g <= 27 else pwm)
            rows.append("| GPIO%d | %d | %s | `%s` | %s | %s | %s | %s |" % (g, GPIO_PIN[g], fn, net, dr, use, lvl, pull))
        else:
            rows.append("| GPIO%d | %d | livre (sem ligacao; saida em nivel baixo ou buffer de entrada desligado: E9) | - | - | %s | - | - |"
                        % (g, GPIO_PIN[g], pwm))
    t = """# Liebling (Batschauer) - Mapa de pinos (contrato com o firmware), E6, R4MIC

**Gerado por `minimic/pcb/schematic_r4.py`** a partir da tabela GPIOS e conferido contra a netlist do KiCad (nao editar a mao).
**Chip:** RP2350A (QFN-60 7 x 7, LCSC C42411118), 12 MHz de cristal, **clk_sys = 153,6 MHz** (VCO 1536 MHz / 5 / 2; USB 48 MHz da PLL do USB).
**Nivel logico de todos os GPIO:** 3,3 V (IOVDD). Revisao: R4MIC (SPEC bloco R4MIC, 29 nov 2026), data %s. O `PINOS.md` da R3MIC fica congelado.

## GPIO (usados 24 de 30)

| GPIO | Pino QFN-60 | Funcao | Rede | Direcao | Canal de PWM (GPIO n e n+16 dividem o canal) | Nivel | Pull |
|---|---|---|---|---|---|---|---|
%s

**PWM:** `slice = (n >> 1) & 7`, canal A se n e par, B se impar. GPIO0-11 (medidor) usam as fatias 0 a 5, canais todos distintos;
**os GPIO16-27 caem nos mesmos canais dos GPIO0-11** e **nao podem ser usados como PWM enquanto o medidor usar esses canais**
(o charlieplex e os botoes sao estaticos ou por temporizador/PIO). Os GPIO15, 28 e 29 tem canal PWM proprio (nenhum par usado).

## Medidor (12 LEDs, 5 V, 2 x ULN2003A): ordem e cores

| LED | Cor | LCSC | GPIO (PWM) | ULN2003A, canal | Resistor do LED (ao +5 V) | mcd alvo |
|---|---|---|---|---|---|---|
%s

**Equalizacao de brilho (E1c, 3.1):** o PWM so reduz; duty-alvo para ~45 mcd por LED: vermelho 100 %%, azul 88 %%, amarelo 80 %%, verde 72 %%
(tabela em flash, a calibrar na Fase 2). Saida do GPIO = nivel alto liga o LED (o ULN inverte para o catodo). Frequencia do PWM >= 1 kHz.

## Barra de ganho (15 LEDs brancos, charlieplex, 3,3 V; 330 ohm por pino)

Nos CP_N1..CP_N5 (cada um atras de um resistor de 330 ohm ligado ao GPIO16..GPIO20, nesta ordem). **Anodo -> catodo** (o GPIO do anodo vai a 1, o do catodo a 0, os outros em alta impedancia com o **buffer de entrada desligado**):

| LED | Ganho (dB) | Anodo (GPIO) | Catodo (GPIO) |
|---|---|---|---|
%s

LEDs vizinhos G1-G4 (anodo comum GPIO16), G5-G8 (GPIO17), G9-G12 (GPIO18), G13-G15 (GPIO19) podem acender ao mesmo tempo (meio passo de 1,5 dB entre dois vizinhos do mesmo grupo); entre grupos, em fases alternadas.
Corrente por LED aceso: (3,15 V - Vf)/660 ohm = 0,3 a 1,1 mA; PWM ~ 33 a 100 %% por fase para ~25 mcd.

## Conversor (TLV320ADC5120, I2C 0x4E) e microfones

| Sinal | GPIO | Pino do conversor | Observacao |
|---|---|---|---|
| I2S_BCLK | GPIO12 (PIO, saida) | 7 BCLK | 6,144 MHz = clk_sys 153,6 MHz / 25 (128 x 48 kHz, exato); o conversor e escravo (PLL automatica) |
| I2S_FSYNC | GPIO13 (PIO, saida) | 8 FSYNC | 48 kHz = BCLK / 128, pulso de 1 BCLK (TDM) |
| I2S_SDOUT | GPIO14 (PIO, entrada) | 6 SDOUT por 33 ohm | 4 slots x 32 bits: ch1 = Primo L, ch2 = Primo R, ch3 = MEMS L, ch4 = MEMS R |
| I2C_SDA | GPIO26 (I2C1 SDA) | 12 SDA | 2,2 k ao +3V3 (R320) |
| I2C_SCL | GPIO27 (I2C1 SCL) | 13 SCL | 2,2 k ao +3V3 (R321) |
| PDM_CLK | (so entre o conversor e os MEMS) | 11 GPIO1 = PDMCLK | 3,072 MHz gerado pelo conversor; MK1 e MK2 pino 3 |
| PDM_DATA | (idem) | 19 MICBIAS_GPI2 = PDMDIN2 | MK1 e MK2 pino 1 (uma linha, duas bordas); o MICBIAS do conversor nao e usado |
| analogico | (idem) | 1-2 IN1P/M, 3-4 IN2P/M | capsulas Primo L e R, diferenciais CA |

**Canais do conversor:** ch1 = IN1 (Primo L), ch2 = IN2 (Primo R), ch3 = PDM latched na borda de DESCIDA (MK1, L, SELECT a GND),
ch4 = PDM na borda de SUBIDA (MK2, R, SELECT a VDD). Com IN2P/IN2M analogicos, GPIO1 e MICBIAS_GPI2 sao os unicos pinos que sobram
para o PDM (ficha SBASA91A, 8.3.9); por isso o MICBIAS nao existe aqui e as capsulas se polarizam pelo +3V3A (RL 2,2 k).
Nao usar a calibracao de fase com analogico e PDM juntos (ficha, 8.3.x). Partida dos MEMS: 20 a 50 ms; mudo de 50 ms no arranque.
I2C: PAGE 0; ganho do canal = CHn_CFG1 bits 7-1 (0,5 dB por passo, 0 a 42 dB), ver FIRMWARE.md (F4).

## Botoes

| Botao | GPIO | Ativo | Pull | Efeito |
|---|---|---|---|---|
| SW1 (-) | GPIO21 | baixo (a GND) | 10 k externo ao +3V3 | -1,5 dB por toque; segurar repete |
| SW2 (+) | GPIO22 | baixo (a GND) | 10 k externo ao +3V3 | +1,5 dB por toque; segurar repete |

## Plano da errata RP2350-E9 (so no stepping A2; A3 corrige em hardware, A4 = producao)

1. **Charlieplex (GPIO16-20):** em alta impedancia usar `gpio_set_input_enabled(pino, false)` (buffer de entrada desligado).
2. **Botoes:** pull-up externo de 10 k (o pino nunca fica entre VIL e VIH); o pull-up interno tambem serve (a ficha diz que funciona).
3. **SDOUT (GPIO14):** acionado pelo conversor (alta impedancia so entre quadros se o conversor assim configurar: manter o pull-down interno ligado).
4. **GPIO livres (15, 23-25, 28, 29):** saida em nivel baixo ou buffer de entrada desligado; nunca entrada flutuando.
5. Confirmar o stepping da primeira placa (marcacao "A2", "A3" ou "A4" no chip; ou CHIP_ID.REVISION por SWD).

## Outros sinais do chip

| Pino | Rede | Funcao |
|---|---|---|
| 21 / 22 (XIN/XOUT) | `XIN`, `XOUT` | cristal ABM8-272-T3 12 MHz, 2 x 15 pF, 1 k em serie no XOUT |
| 24 / 25 (SWCLK/SWDIO) | `SWCLK`, `SWDIO` | pads de teste TP3, TP4 |
| 26 (RUN) | `RUN` | pad de teste TP5 (interno com pull-up) |
| 60 (QSPI_SS) | `QSPI_SS` | flash CS; por 1 k ao pad TP6 `BOOT` (tocar em GND ao ligar = BOOTSEL USB) |
| 51 / 52 (USB_DM/DP) | `USB_DM`, `USB_DP` | 27 ohm em serie, ESD USBLC6, plugue GCT (A7/A6) |
| 46-50 (VREG_*) | `VREG_AVDD`, `VREG_LX`, `DVDD_1V1` | regulador chaveado interno: L1 3,3 uH, 3 x 4,7 uF, 33 ohm no VREG_AVDD |

## Para o firmware (erratas do RP2350 que importam; datasheet de 29 jul 2025)

- **E12:** clk_sys deve ser >= 10 %% maior que clk_usb (48 MHz) com o USB ativo: 153,6 MHz atende (3,2 vezes).
- **E5 / E8 (todos os steppings):** DMA com CHAIN_TO: no anel do PDM nao usar transferencia de comprimento zero nem ABORT em canal encadeado.
- **E4:** o nucleo 1 nao deve dormir com o clock cortado (WFI profundo): o DSP fica no nucleo 1.
- **Consumo:** ver `POWER.md` (E1c): pior caso empilhado 92 mA no brilho medio.
""" % (DATE, "\n".join(rows), "\n".join(
        "| M%d | %s | %s | GPIO%d (PWM%d%s) | U%d, canal %d | %s | ~45 |" % (
            i + 1, c, {"green": "C2297", "yellow": "C2296", "red": "C84256", "blue": "C2293"}[c], i,
            (i >> 1) & 7, "AB"[i & 1], 4 if i < 7 else 5, i + 1 if i < 7 else i - 6, LED_R[c]) for i, (m, c) in enumerate(METER)),
        "\n".join("| G%d | %d | GPIO%d | GPIO%d |" % (i + 1, 3 * i, 15 + a, 15 + c) for i, (a, c) in enumerate(CP_PAIRS)))
    open(os.path.join(HERE, "PINOS_R4.md"), "w", encoding="utf-8", newline="\n").write(t)


def main():
    os.makedirs(KDIR, exist_ok=True)
    os.makedirs(BUILD, exist_ok=True)
    fps, ngct = footprints.write_all()
    print("footprints: %s (GCT %d contatos)" % (", ".join(fps), ngct))
    check_footprints()
    sym("PWR_FLAG", "power")
    declared, pages = {}, {}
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
    bom, types, nparts = write_bom()
    json.dump([{k: p[k] for k in ("ref", "value", "nets", "code", "fp", "cls", "mount", "note", "sheet")}
               for s_, _ in SHEETS for p in PARTS[s_]], open(os.path.join(BUILD, "partes.json"), "w", encoding="utf-8"),
              indent=1, ensure_ascii=False)
    counts, bad = run_checks(declared)
    mine = netlist_of(os.path.join(KDIR, PROJECT + ".kicad_sch"), os.path.join(BUILD, PROJECT + "_netlist.net"))
    gbad = check_gpio_table(mine)
    write_pinos()
    n_all = sum(len(v) for v in PARTS.values())
    print("sheets: %s" % ", ".join("%s %s (%d parts)" % (s, pages[s], len(PARTS[s])) for s, _ in SHEETS))
    print("parts %d (%d on the BOM), nets %d, PWR_FLAG on %s" % (n_all, nparts, len(declared), ", ".join(flags)))
    ext = sorted({c for c, k in types if k == "Extended"})
    bas = sorted({c for c, k in types if k == "Basic"})
    print("types: %d Extended %s + %d Basic = %d" % (len(ext), ext, len(bas), len(ext) + len(bas)))
    print("BOM -> %s" % os.path.relpath(bom, HERE))
    for sev in ("error", "warning", "exclusion"):
        items = counts.get(sev, [])
        print("ERC %s: %d" % (sev, len(items)))
        for it in items[:25]:
            print("   ", it)
    print("netlist vs declared: %s" % ("OK" if not bad else bad[:10]))
    print("GPIO table (PINOS_R4.md) vs netlist: %s" % ("OK" if not gbad else gbad[:10]))
    sys.exit(1 if counts.get("error") or counts.get("warning") or bad or gbad else 0)


if __name__ == "__main__":
    main()
