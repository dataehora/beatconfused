"""Writes pcb/PINOS.md: the Slim's pin map on the SparkFun MicroMod Teensy (Teensy pin numbers -> M.2 pad of J101). R40SL / A19.

    python etutti/hardware/slim/pcb/pinos.py

Reads the nets declared in schematic.py (TEENSY_NETS, MM_PADS). Checked against the sketch by etutti/firmware/slim/check_pins.py and against the
placed board by etutti/firmware/slim/check_placa.py.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import schematic as M  # noqa: E402

FUNC = {
    "CHG_STAT": ("in", "~CHG do BQ24075 (0 = carregando), pull-up 100k"), "PGOOD_N": ("in", "~PGOOD do BQ24075 (0 = USB presente)"),
    "SCAN_DATA_P": ("out", "DADO do 74HC595 das 4 reguas (100 ohm em serie)"), "SCAN_CLK_P": ("out", "CLOCK (SRCLK) das reguas"),
    "SCAN_LATCH_P": ("out", "LATCH (RCLK) das reguas"), "LED_G": ("out PWM", "LED verde"), "LED_R": ("out PWM", "LED vermelho"),
    "I2S_TX": ("I2S", "SAI1 TX_DATA0 -> SGTL5000 DIN"), "KILL": ("out", "desarma o latch de energia (Q207): segurar o knob 3 s e desligamento automatico"), "SET": ("out", "arma o latch de energia (Q206): partida por USB e clique em soft off"),
    "OUT_R1": ("ADC", "saida analogica da fileira 1 (a mais baixa)"), "OUT_R2": ("ADC", "fileira 2"),
    "OUT_R3": ("ADC", "fileira 3"), "OUT_R4": ("ADC", "fileira 4 (a mais alta)"),
    "VBAT_S": ("ADC", "VBAT/2 (1M/1M)"), "VOL_ADC": ("ADC", "cursor do potenciometro de volume Bourns PRS11R-415F (10 k linear, com chave de empurrar; topo no +3V3; 10 k + 100 nF); so volume, batente a batente"),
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
    nets = M.p1_nets()
    role_of = {r.split("/")[0]: (n, nm) for n, (nm, r) in M.MM_PADS.items()}
    rows = []
    for role, net in M.TEENSY_NETS.items():
        pin = int(role.split("/")[0])
        pad, mmname = role_of[str(pin)]
        rows.append((pin, net, pad, mmname, FUNC[net]))
    rows.sort()
    used = {r[0] for r in rows}
    free = sorted(p for p in range(46) if p not in used)
    L = ["# eTutti Slim · mapa de pinos (R40SL, sessao A19: SparkFun MicroMod Teensy)", "",
         "Contrato entre a eletronica e a programacao. O processador e o modulo **SparkFun MicroMod Teensy** (DEV-16402) no conector M.2 J101. A firmware compila como "
         "**`teensy:avr:teensyMM`** (\"Teensy MicroMod\" no Teensyduino) e usa os numeros de pino do Teensy MicroMod. O pad M.2 -> pino vem do esquema da SparkFun "
         "(`MicroMod-Teensy.sch`, a mesma tabela `MM_PADS` da Viaggio MicroMod). Gerado por `pcb/pinos.py`; conferido por `etutti/firmware/slim/check_pins.py` e `check_placa.py`.", "",
         "## Pinos usados", "", "| Pino | Rede | Pad M.2 | Nome MicroMod | Tipo | Funcao |", "|---:|---|---:|---|---|---|"]
    for pin, net, pad, mm, (kind, what) in rows:
        L.append("| %d | %s | %d | %s | %s | %s |" % (pin, net, pad, mm, kind, what))
    L += ["", "**Todos os %d sinais cabem no modulo.** Livres: %s." % (len(rows), ", ".join(str(p) for p in free if p <= 28)) + " e 29-45.",
          "**Unica mudanca em relacao ao chip-down:** LED_R passou do pino 13 para o **9** (o pino 13 acende o LED azul do proprio modulo, 1 kohm ao GND: com o nosso LED de anodo comum ele ficaria aceso sempre que o vermelho estivesse apagado).",
          "ADC das 4 linhas OUT: 14, 15, 26, 27 (iguais). O I2C (18/19) so tem o SGTL5000 (0x0A).", "",
          "## Outros pads do J101", "", "| Pad | Nome MicroMod | Rede | Nota |", "|---:|---|---|---|",
          "| 2, 74 | 3.3V | +3V3 | do TPS63001; o modulo nao tem regulador |", "| 3, 5 | USB_D+ / USB_D- | USB_DP / USB_DN | par ate o USBLC6 e a USB-C |",
          "| 9 | USB_VIN | VBUS | 5 V da USB (o modulo ve o cabo) |", "| 11 | BOOT# | PROG | botao Program SW403 |",
          "| 4 | 3.3V_EN | - | sem ligacao (o pino 28 nao e usado) |", "| 6 | RESET# (ONOFF) | - | sem ligacao |", "| 72 | RTC_3V | - | sem pilha do relogio |", "",
          "## Registros: escada de resistores no pino 22 (R15SL)", "",
          "Pull-up R277 4,7 k no +3V3; contatos 2..8 da SRBV170501 (R17SL; a 170701 tem a mesma pegada) nos degraus (GND - 330 - 1 k - 1 k - 1,5 k - 2,2 k - 4,7 k - 10 k); comuns 1 e 10 no pino 22; 100 nF no pino.", "",
          "| Posicao | Contato | R do degrau ao GND | V ideal | Faixa de decisao (ponto medio) | Margem a cada lado |", "|---:|---:|---:|---:|---|---:|"] + LADDER_ROWS + ["", "Sem contato entre posicoes (nao ha curto): V = 3,3 V, leitura > 3,0 V = invalida (nao muda o registro). Histerese: a troca de posicao so depois de passar 0,10 V do limite (a margem minima e 0,18 V). O firmware guarda a ultima posicao valida. Pelo desenho da Alps (p.141, visto pelo eixo) a posicao 1 (terminal 2 = L) esta no batente anti-horario e o giro ate H e horario: a tabela esta nessa ordem; conferir na peca real.", "",
          "## Liga/desliga pelo clique do knob de volume (R18SL / A9)", "",
          "O volume e um Bourns PRS11R-415F com chave de empurrar momentanea (0,5 mm). **Um clique liga** (hardware: a borda da chave arma o latch pelo Q205; o firmware nao participa) e **segurar 3 s desliga** (firmware). "
          "O potenciometro e so volume, de batente a batente (300 graus): nao ha mais zona de OFF, amostrador, TPL5111, MCP6542 nem memoria MEM.", "",
          "**O que a programacao faz (pino 25 = PUSH_N):**", "",
          "- `PUSH_N` (pino 25, `INPUT_PULLUP`): o Q212 puxa o pino para GND quando a chave esta apertada (a chave nunca leva o pino acima de 3,3 V). Nivel BAIXO = apertada. Debounce de 20 ms (`power_logic.h`, `PushLogic`).",
          "- **Segurar 3 s = HOLD (uma vez)**: fade, gravar o que for preciso e `KILL` (pino 10, pulso de 50 ms): o latch cai e a bateria e desconectada. Com USB o instrumento fica em soft off (silencioso, carregando, MIDI vivo) e um **clique** o acorda (e pulsa `SET`).",
          "- **O toque que ligou o instrumento ainda esta apertado quando o firmware sobe**: `PushLogic.begin(pressed)` o ignora ate ser solto (ligar nunca desliga).",
          "- Soltar depois do HOLD nao gera clique. A borda de subida do `PUSH_G` e o que arma o latch (C260 + Q205): segurar a chave com o `KILL` ja dado nao religa.",
          "- Ler o volume em `VOL_ADC` (pino 17): o topo do pot e o proprio +3V3, fundo de escala ~4095; `volumeFromCounts` (power_logic.h) usa 1 % de cada ponta como batente. Partida por USB: pulsar `SET` (pino 6) como antes.",
          "- Contato molhado: R286 220 ohm do VBAT ate a chave: **a chave da Alps pede >= 10 mA**; so conduz apertada (13,6 mA a 3,0 V, 19 mA a 4,2 V).", "",
          "## Notas", "",
          "- O modulo liga o 3,3 V dele proprio (chave comandada pelo PMIC_ON_REQ); o 3,3 V da carrier sobe com o OUT do BQ24075 e e cortado pela bateria (SYSOFF), como antes.",
          "- 3.3V_EN (pad 4) chega ao pino 28 do modulo: sem ligacao. RESET# (ONOFF), RTC_3V: sem ligacao.",
          "- O pino 13 acende o LED azul do modulo (ele nao e visto com a caixa fechada); o firmware nao o usa.",
          "- D401 (C9): LED de 3 mm na parede esquerda, anodo comum no +3V3, ativo em BAIXO; pino 9 = vermelho (R409 820 ohm), pino 5 = verde-amarelado (R410 270 ohm). A SPEC ainda escreve 13/5: o certo para o MicroMod e 9/5 (esquema e slim.ino).", ""]
    open(os.path.join(HERE, "PINOS.md"), "w", encoding="utf-8").write("\n".join(L))
    print("PINOS.md: %d pinos" % len(rows))


if __name__ == "__main__":
    main()
