"""Writes pcb/PINOS.md: the Slim's RT1062 pin map (Teensy 4.1 pin numbers) and the ball positions that matter for placing the BGA.

    python etutti/hardware/slim/pcb/pinos.py

Reads the nets declared in schematic.py (P1_NETS) and rt1062_balls.json. The firmware sketch pins are checked against this by
etutti/firmware/slim/check_pins.py.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import schematic as M  # noqa: E402

BALLS = json.load(open(os.path.join(HERE, "rt1062_balls.json")))
NAME2BALL = {v: k for k, v in BALLS.items()}
# Teensy 4.1 pin -> RT1062 pad (from the Teensy 4.1 schematic)
T41 = {0: "GPIO_AD_B0_03", 1: "GPIO_AD_B0_02", 2: "GPIO_EMC_04", 3: "GPIO_EMC_05", 4: "GPIO_EMC_06", 5: "GPIO_EMC_08",
       6: "GPIO_B0_10", 7: "GPIO_B1_01", 8: "GPIO_B1_00", 9: "GPIO_B0_11", 10: "GPIO_B0_00", 11: "GPIO_B0_02",
       12: "GPIO_B0_01", 13: "GPIO_B0_03", 14: "GPIO_AD_B1_02", 15: "GPIO_AD_B1_03", 16: "GPIO_AD_B1_07",
       17: "GPIO_AD_B1_06", 18: "GPIO_AD_B1_01", 19: "GPIO_AD_B1_00", 20: "GPIO_AD_B1_10", 21: "GPIO_AD_B1_11",
       22: "GPIO_AD_B1_08", 23: "GPIO_AD_B1_09", 24: "GPIO_AD_B0_12", 25: "GPIO_AD_B0_13", 26: "GPIO_AD_B1_14",
       27: "GPIO_AD_B1_15"}
PAD2PIN = {v: k for k, v in T41.items()}

FUNC = {
    "CHG_STAT": ("in", "~CHG do BQ24075 (0 = carregando), pull-up 100k"), "PGOOD_N": ("in", "~PGOOD do BQ24075 (0 = USB presente)"),
    "SCAN_DATA_P": ("out", "DADO do 74HC595 das 4 reguas (100 ohm em serie)"), "SCAN_CLK_P": ("out", "CLOCK (SRCLK) das reguas"),
    "SCAN_LATCH_P": ("out", "LATCH (RCLK) das reguas"), "LED_G": ("out PWM", "LED verde"), "LED_R": ("out PWM", "LED vermelho"),
    "I2S_TX": ("I2S", "SAI1 TX_DATA0 -> SGTL5000 DIN"), "KILL": ("out", "desarma o latch de energia (Q207): segurar o knob 3 s e desligamento automatico"), "SET": ("out", "arma o latch de energia (Q206): partida por USB e clique em soft off"),
    "OUT_R1": ("ADC", "saida analogica da fileira 1 (a mais baixa)"), "OUT_R2": ("ADC", "fileira 2"),
    "OUT_R3": ("ADC", "fileira 3"), "OUT_R4": ("ADC", "fileira 4 (a mais alta)"),
    "VBAT_S": ("ADC", "VBAT/2 (1M/1M)"), "VOL_ADC": ("ADC", "cursor do potenciometro de volume Alps RK117 (10 k linear, com chave de empurrar; topo no +3V3; 10 k + 100 nF); so volume, batente a batente"),
    "PUSH_N": ("in pull-up", "chave de empurrar do knob de volume: BAIXO = apertada (Q212 puxa para GND); clique liga (hardware), segurar 3 s desliga (firmware), ver 'Liga/desliga'"),
    "REG_ADC": ("ADC", "chave de 7 posicoes SRBV por escada de resistores (pull-up 4,7 k no 3V3; 100 nF); sem contato = 3,3 V; tabela abaixo"),
    "I2C_SDA": ("I2C", "Wire SDA (SGTL5000 0x0A)"), "I2C_SCL": ("I2C", "Wire SCL"), "I2S_LRCLK": ("I2S", "LRCLK"),
    "I2S_BCLK": ("I2S", "BCLK"), "AUD_MCLK_P": ("I2S", "MCLK 11,3 MHz (100 ohm em serie)"),
}


LADDER = [330, 1000, 1000, 1500, 2200, 4700, 10000]


def ladder_rows():
    rows, tot, volts = [], 0, []
    for r in LADDER:
        tot += r
        volts.append((3.3 * tot / (tot + 4700.0), tot))
    cuts = [0.0] + [(volts[i][0] + volts[i + 1][0]) / 2 for i in range(6)] + [3.0]
    for i, (v, t) in enumerate(volts):
        lo, hi = cuts[i], cuts[i + 1]
        m = min(v - lo if i else v, hi - v)
        rows.append("| %d | %d | %d | %.3f V | %.2f - %.2f V | %.2f V |" % (i + 1, i + 2, t, v, lo, hi, m))
    return rows


LADDER_ROWS = ladder_rows()


def main():
    rows = []
    for ball_name, net in M.P1_NETS.items():
        if net in FUNC:
            pad = ball_name
            rows.append((PAD2PIN.get(pad, 99), net, pad, NAME2BALL[pad], FUNC[net]))
    rows.sort()
    L = ["# eTutti Slim · mapa de pinos (R1SL, etapa 1)", "",
         "Contrato entre a eletronica e a programacao. Numeracao da Teensy 4.1 (`teensy:avr:teensy41`); o processador e o RT1062 chip-down da propria placa. "
         "Gerado por `pcb/pinos.py` a partir de `pcb/schematic.py`; conferido contra o sketch por `etutti/firmware/slim/check_pins.py`.", "",
         "## Pinos usados", "", "| Pino | Rede | Pad RT1062 | Bola | Tipo | Funcao |", "|---:|---|---|---|---|---|"]
    for pin, net, pad, ball, (kind, what) in rows:
        L.append("| %d | %s | %s | %s | %s | %s |" % (pin, net, pad, ball, kind, what))
    L += ["", "Pinos de ADC das 4 linhas OUT: 14, 15, 26, 27 (cada um pertence aos dois conversores, ADC1 e ADC2: leitura em paralelo de duas fileiras de cada vez).",
          "Livres: 8, 9, 11, 12, 24 (A10) e os demais pads do RT1062. O I2C (18/19) ficou so com o SGTL5000 (0x0A): os TMAG5273 sairam na R15SL.", "",
          "## Registros: escada de resistores no pino 22 (R15SL)", "",
          "Pull-up R277 4,7 k no +3V3; contatos 2..8 da SRBV170501 (R17SL; a 170701 tem a mesma pegada) nos degraus (GND - 330 - 1 k - 1 k - 1,5 k - 2,2 k - 4,7 k - 10 k); comuns 1 e 10 no pino 22; 100 nF no pino.", "",
          "| Posicao | Contato | R do degrau ao GND | V ideal | Faixa de decisao (ponto medio) | Margem a cada lado |", "|---:|---:|---:|---:|---|---:|"] + LADDER_ROWS + ["", "Sem contato entre posicoes (nao ha curto): V = 3,3 V, leitura > 3,0 V = invalida (nao muda o registro). Histerese: a troca de posicao so depois de passar 0,10 V do limite (a margem minima e 0,18 V). O firmware guarda a ultima posicao valida. A ordem fisica L...H (posicao 1 no batente anti-horario ou no horario) e a que a peca real tiver: se for invertida, inverte-se a tabela.", "",
          "## Liga/desliga pelo clique do knob de volume (R18SL / A9)", "",
          "O volume e um Alps RK117 com chave de empurrar momentanea (0,5 mm). **Um clique liga** (hardware: a borda da chave arma o latch pelo Q205; o firmware nao participa) e **segurar 3 s desliga** (firmware). "
          "O potenciometro e so volume, de batente a batente (300 graus): nao ha mais zona de OFF, amostrador, TPL5111, MCP6542 nem memoria MEM.", "",
          "**O que a programacao faz (pino 25 = PUSH_N):**", "",
          "- `PUSH_N` (pino 25, `INPUT_PULLUP`): o Q212 puxa o pino para GND quando a chave esta apertada (a chave nunca leva o pino acima de 3,3 V). Nivel BAIXO = apertada. Debounce de 20 ms (`power_logic.h`, `PushLogic`).",
          "- **Segurar 3 s = HOLD (uma vez)**: fade, gravar o que for preciso e `KILL` (pino 10, pulso de 50 ms): o latch cai e a bateria e desconectada. Com USB o instrumento fica em soft off (silencioso, carregando, MIDI vivo) e um **clique** o acorda (e pulsa `SET`).",
          "- **O toque que ligou o instrumento ainda esta apertado quando o firmware sobe**: `PushLogic.begin(pressed)` o ignora ate ser solto (ligar nunca desliga).",
          "- Soltar depois do HOLD nao gera clique. A borda de subida do `PUSH_G` e o que arma o latch (C260 + Q205): segurar a chave com o `KILL` ja dado nao religa.",
          "- Ler o volume em `VOL_ADC` (pino 17): o topo do pot e o proprio +3V3, fundo de escala ~4095; `volumeFromCounts` (power_logic.h) usa 1 % de cada ponta como batente. Partida por USB: pulsar `SET` (pino 6) como antes.",
          "- Contato molhado: R286 220 ohm do VBAT ate a chave: **a chave da Alps pede >= 10 mA**; so conduz apertada (13,6 mA a 3,0 V, 19 mA a 4,2 V).", "",
          "## Bolas que mandam no posicionamento do BGA (12 x 12, 14 x 14, passo 0,8; colunas 1-14, linhas A-P sem I e O)", ""]
    groups = {
        "USB (D+, D-)": ["USB_OTG1_DP", "USB_OTG1_DN"], "Flash QSPI": [n for n in BALLS.values() if n.startswith("GPIO_SD_B1_") and M.P1_NETS.get(n, "").startswith("FLASH")],
        "Cristal 24 MHz e 32 kHz": ["XTALI", "XTALO", "RTC_XTALI", "RTC_XTALO"],
        "I2S e I2C": [n for n, net in M.P1_NETS.items() if net in ("I2S_TX", "I2S_LRCLK", "I2S_BCLK", "AUD_MCLK_P", "I2C_SDA", "I2C_SCL")],
        "ADC (4 fileiras)": [n for n, net in M.P1_NETS.items() if net in ("OUT_R1", "OUT_R2", "OUT_R3", "OUT_R4")],
        "ADC (knobs, bateria)": [n for n, net in M.P1_NETS.items() if net in ("VBAT_S", "VOL_ADC", "REG_ADC", "PUSH_N")],
        "Varredura": [n for n, net in M.P1_NETS.items() if net in ("SCAN_DATA_P", "SCAN_CLK_P", "SCAN_LATCH_P")],
        "Bootloader (MKL02)": [n for n, net in M.P1_NETS.items() if net.startswith("BL_") or net in ("PSWITCH", "POR_B")],
        "Energia do DCDC": ["DCDC_LP", "DCDC_IN", "DCDC_IN_Q", "DCDC_SENSE", "DCDC_PSWITCH"],
    }
    L += ["| Grupo | Bolas |", "|---|---|"]
    for g, names in groups.items():
        L.append("| %s | %s |" % (g, ", ".join("%s (%s)" % (NAME2BALL[n], n.replace("GPIO_", "")) for n in names if n in NAME2BALL)))
    def side(ball):
        r, c = ball[0], int(ball[1:])
        s = []
        if r in "ABC": s.append("N")
        if r in "LMNP": s.append("S")
        if c <= 3: s.append("O")
        if c >= 12: s.append("L")
        return "".join(s) or "centro"
    sides = {}
    for g, names in groups.items():
        for n in names:
            if n in NAME2BALL:
                sides.setdefault(g, set()).add(side(NAME2BALL[n]))
    L += ["", "Lado da matriz (N = linhas A-C, S = L-P, O = colunas 1-3, L = 12-14; as letras cardeais valem para o desenho do esquema do NXP, nao para a placa; "
          "a orientacao final sai do posicionamento): " + "; ".join("%s: %s" % (g, "/".join(sorted(v))) for g, v in sides.items()), "",
          "## Notas", "",
          "- ONOFF e deixado sem ligacao (a Teensy 4.1 sem botao); PMIC_ON_REQ tem 100 k para GND; o 3,3 V nao depende dele (sobe com o OUT do BQ24075).",
          "- R2SL: DVJ6B 12 x 12 mm (decisao do J); footprint e mapa de bolas conferidos contra a SamacSys (`pcb/confere_rt1062.py`: 196/196 pads, desvio 0 mm, 0 diferencas de nome).",
          "- Bolas SD_B1_05 (N3) e EMC_23 (G2) sem ligacao, como no Viaggio; sem PSRAM (pinos 48-54 livres).", ""]
    open(os.path.join(HERE, "PINOS.md"), "w", encoding="utf-8").write("\n".join(L))
    print("PINOS.md: %d pinos" % len(rows))


if __name__ == "__main__":
    main()
