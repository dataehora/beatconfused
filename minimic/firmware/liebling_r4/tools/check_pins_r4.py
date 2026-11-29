"""Liebling (R4MIC) F4: compara src/config_pins.h com o contrato de pinos da eletronica (pcb/PINOS_R4.md, gerado por pcb/schematic_r4.py).

    python tools/check_pins_r4.py [caminho/PINOS_R4.md]

GPIO a GPIO: medidor (METER_PWMn), TDM (I2S_BCLK/FSYNC/SDOUT), charlieplex (CP_IOn), botoes, I2C e os GPIO livres; e o endereco I2C do
conversor.  Sai com codigo 1 se houver diferenca.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = os.path.join(HERE, "..", "src", "config_pins.h")
PINOS = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "..", "..", "pcb", "PINOS_R4.md")


def main():
    t = open(CFG, encoding="utf-8").read()

    def d(name):
        return int(re.search(r"#define\s+%s\s+(\d+)" % name, t).group(1))

    want = {}
    first, n = d("PIN_METER_FIRST"), d("PIN_METER_COUNT")
    for i in range(n):
        want[first + i] = "METER_PWM%d" % i
    want[d("PIN_TDM_BCLK")] = "I2S_BCLK"
    want[d("PIN_TDM_FSYNC")] = "I2S_FSYNC"
    want[d("PIN_TDM_SDOUT")] = "I2S_SDOUT"
    c0 = d("PIN_CHARLIE_0")
    for k in range(d("PIN_CHARLIE_COUNT")):
        want[c0 + k] = "CP_IO%d" % (k + 1)
    want[d("PIN_BTN_MINUS")] = "BTN_DN"
    want[d("PIN_BTN_PLUS")] = "BTN_UP"
    want[d("PIN_I2C_SDA")] = "I2C_SDA"
    want[d("PIN_I2C_SCL")] = "I2C_SCL"
    free = [int(x) for x in re.search(r"#define\s+PIN_FREE_LIST\s*\{([^}]*)\}", t).group(1).split(",")]
    for g in free:
        want[g] = None

    got = {}
    for line in open(PINOS, encoding="utf-8"):
        m = re.match(r"\|\s*GPIO(\d+)\s*\|[^|]*\|([^|]*)\|\s*(`([^`]*)`|-)\s*\|", line)
        if m:
            got[int(m.group(1))] = m.group(4) if m.group(4) else None
    bad = []
    for g in range(30):
        if got.get(g, "ausente") != want.get(g, None) and not (g not in want and got.get(g) is None):
            bad.append((g, "PINOS_R4.md = %s" % got.get(g, "ausente"), "config_pins.h = %s" % want.get(g, "nada")))
    adr = re.search(r"#define\s+ADC_I2C_ADDR\s+(0x[0-9A-Fa-f]+)", t).group(1)
    if int(adr, 16) != 0x4E:
        bad.append(("ADC_I2C_ADDR", adr, "0x4E (ficha: endereco fixo 1001110)"))
    if bad:
        print("DIFERENCAS:")
        for b in bad:
            print("  ", b)
        sys.exit(1)
    print("OK: %d GPIO usados conferem com %s (TDM 12/13/14, I2C 26/27, livres %s)" % (len([g for g in want if want[g]]), os.path.basename(PINOS), free))


if __name__ == "__main__":
    main()
