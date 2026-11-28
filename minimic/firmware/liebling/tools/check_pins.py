"""Liebling (R3MIC) F2: compara src/config_pins.h com o contrato de pinos da eletronica.

    python tools/check_pins.py [caminho/PINOS.md]

Padrao: minimic/pcb/PINOS.md (E3, gerado por pcb/schematic.py).  Confere, GPIO a GPIO:
  funcao (medidor, PDM CLK/DATA, charlieplex, botoes, livres), a COR de cada LED do medidor,
  o par anodo/catodo de cada um dos 15 LEDs do charlieplex e os GPIO livres.
Se o PINOS.md nao existir, usa a tabela da E1c em ELETRONICA.md (so as funcoes).
Sai com codigo 1 se houver diferenca.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))        # minimic/
CFG = os.path.join(HERE, "..", "src", "config_pins.h")


def _arr(t, name):
    m = re.search(r"#define\s+%s\s*\{([^}]*)\}" % name, t, re.S)
    return [x.strip() for x in m.group(1).replace("\\\n", " ").split(",") if x.strip()]


def read_cfg():
    t = open(CFG, encoding="utf-8").read()

    def d(name):
        return int(re.search(r"#define\s+%s\s+(\d+)" % name, t).group(1))

    first, n = d("PIN_METER_FIRST"), d("PIN_METER_COUNT")
    colors = {"C_GREEN": "green", "C_YELLOW": "yellow", "C_RED": "red", "C_BLUE": "blue"}
    cfg = {
        "funcao": {},
        "cor": {first + i: colors[c] for i, c in enumerate(_arr(t, "METER_COLOR_LIST"))},
        "led": {},
    }
    for g in range(first, first + n):
        cfg["funcao"][g] = "medidor"
    cfg["funcao"][d("PIN_PDM_CLK")] = "pdm_clk"
    cfg["funcao"][d("PIN_PDM_DATA")] = "pdm_data"
    c0, cn = d("PIN_CHARLIE_0"), d("PIN_CHARLIE_COUNT")
    for g in range(c0, c0 + cn):
        cfg["funcao"][g] = "charlieplex"
    cfg["funcao"][d("PIN_BTN_MINUS")] = "botao_menos"
    cfg["funcao"][d("PIN_BTN_PLUS")] = "botao_mais"
    for g in (int(x) for x in _arr(t, "PIN_FREE_LIST")):
        cfg["funcao"][g] = "livre"
    an = [int(x) for x in _arr(t, "CHARLIE_ANODE_LIST")]
    ca = [int(x) for x in _arr(t, "CHARLIE_CATHODE_LIST")]
    for i, (a, c) in enumerate(zip(an, ca)):
        cfg["led"][i + 1] = (c0 + a, c0 + c)
    return cfg


def classify(func):
    f = func.lower()
    if "medidor" in f:
        return "medidor"
    if "pdm clk" in f:
        return "pdm_clk"
    if "pdm data" in f:
        return "pdm_data"
    if "charlieplex" in f:
        return "charlieplex"
    if "botao -" in f or "botao-" in f:
        return "botao_menos"
    if "botao +" in f:
        return "botao_mais"
    if f.startswith("livre"):
        return "livre"
    return "?"


def read_pinos(path):
    got = {"funcao": {}, "cor": {}, "led": {}}
    for line in open(path, encoding="utf-8"):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not line.lstrip().startswith("|") or len(cells) < 3:
            continue
        m = re.fullmatch(r"GPIO(\d+)", cells[0])
        if m:
            g = int(m.group(1))
            got["funcao"][g] = classify(cells[2])
            c = re.search(r"MEDIDOR M\d+ \((\w+)\)", cells[2])
            if c:
                got["cor"][g] = c.group(1).lower()
            continue
        m = re.fullmatch(r"G(\d+)", cells[0])
        if m and len(cells) >= 4 and cells[2].startswith("GPIO") and cells[3].startswith("GPIO"):
            got["led"][int(m.group(1))] = (int(cells[2][4:]), int(cells[3][4:]))
    return got


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "pcb", "PINOS.md")
    if not os.path.exists(path):
        print("ERRO: %s nao existe (a E3 ainda nao o gerou)." % path)
        return 2
    cfg, got = read_cfg(), read_pinos(path)
    bad = 0
    for g in sorted(set(cfg["funcao"]) | set(got["funcao"])):
        a, b = cfg["funcao"].get(g, "(nao usado)"), got["funcao"].get(g, "(ausente)")
        if a != b:
            bad += 1
            print("GPIO%-2d funcao   config=%-12s contrato=%s   DIFERE" % (g, a, b))
    for g in sorted(cfg["cor"]):
        if got["cor"].get(g) != cfg["cor"][g]:
            bad += 1
            print("GPIO%-2d cor      config=%-8s contrato=%s   DIFERE" % (g, cfg["cor"][g], got["cor"].get(g)))
    for i in sorted(set(cfg["led"]) | set(got["led"])):
        if cfg["led"].get(i) != got["led"].get(i):
            bad += 1
            print("G%-2d anodo/catodo config=%s contrato=%s   DIFERE" % (i, cfg["led"].get(i), got["led"].get(i)))
    print("conferido: %d GPIO, %d cores, %d LEDs do charlieplex" % (len(cfg["funcao"]), len(cfg["cor"]), len(cfg["led"])))
    print("RESULTADO:", "IGUAL" if not bad else "%d diferenca(s)" % bad)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
