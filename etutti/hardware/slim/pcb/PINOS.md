# eTutti Slim · mapa de pinos (R40SL, sessao A19: SparkFun MicroMod Teensy)

Contrato entre a eletronica e a programacao. O processador e o modulo **SparkFun MicroMod Teensy** (DEV-16402) no conector M.2 J101. A firmware compila como **`teensy:avr:teensyMM`** ("Teensy MicroMod" no Teensyduino) e usa os numeros de pino do Teensy MicroMod. O pad M.2 -> pino vem do esquema da SparkFun (`MicroMod-Teensy.sch`, a mesma tabela `MM_PADS` da Viaggio MicroMod). Gerado por `pcb/pinos.py`; conferido por `etutti/firmware/slim/check_pins.py` e `check_placa.py`.

## Pinos usados

| Pino | Rede | Pad M.2 | Nome MicroMod | Tipo | Funcao |
|---:|---|---:|---|---|---|
| 0 | CHG_STAT | 19 | RX1 | in | ~CHG do BQ24075 (0 = carregando), pull-up 100k |
| 1 | PGOOD_N | 17 | TX1 | in | ~PGOOD do BQ24075 (0 = USB presente) |
| 2 | SCAN_DATA_P | 47 | PWM1 | out | DADO do 74HC595 das 4 reguas (100 ohm em serie) |
| 3 | SCAN_CLK_P | 32 | PWM0 | out | CLOCK (SRCLK) das reguas |
| 4 | SCAN_LATCH_P | 10 | D0 | out | LATCH (RCLK) das reguas |
| 5 | LED_G | 18 | D1 | out PWM | LED verde |
| 6 | SET | 71 | G6 | out | arma o latch de energia (Q206): partida por USB e clique em soft off |
| 7 | I2S_TX | 56 | AUD_OUT | I2S | SAI1 TX_DATA0 -> SGTL5000 DIN |
| 9 | LED_R | 69 | G7 | out PWM | LED vermelho |
| 10 | KILL | 55 | SPI_CS# | out | desarma o latch de energia (Q207): segurar o knob 3 s e desligamento automatico |
| 14 | OUT_R1 | 34 | A0 | ADC | saida analogica da fileira 1 (a mais baixa) |
| 15 | OUT_R2 | 38 | A1 | ADC | fileira 2 |
| 16 | VBAT_S | 20 | RX2 | ADC | VBAT/2 (1M/1M) |
| 17 | VOL_ADC | 22 | TX2 | ADC | cursor do potenciometro de volume Bourns PRS11R-415F (10 k linear, com chave de empurrar; topo no +3V3; 10 k + 100 nF); so volume, batente a batente |
| 18 | I2C_SDA | 12 | I2C_SDA | I2C | Wire SDA (SGTL5000 0x0A) |
| 19 | I2C_SCL | 14 | I2C_SCL | I2C | Wire SCL |
| 20 | I2S_LRCLK | 52 | AUD_LRCLK | I2S | LRCLK |
| 21 | I2S_BCLK | 50 | AUD_BCLK | I2S | BCLK |
| 22 | REG_ADC | 49 | BATT_VIN/3 | ADC | chave de 7 posicoes SRBV por escada de resistores (pull-up 4,7 k no 3V3; 100 nF); sem contato = 3,3 V; tabela abaixo |
| 23 | AUD_MCLK_P | 58 | AUD_MCLK | I2S | MCLK 11,3 MHz (100 ohm em serie) |
| 25 | PUSH_N | 51 | I2C_SDA1 | in pull-up | chave de empurrar do knob de volume: BAIXO = apertada (Q212 puxa para GND); clique liga (hardware), segurar 3 s desliga (firmware), ver 'Liga/desliga' |
| 26 | OUT_R3 | 67 | G8 | ADC | fileira 3 |
| 27 | OUT_R4 | 8 | G11 | ADC | fileira 4 (a mais alta) |

**Todos os 23 sinais cabem no modulo.** Livres: 8, 11, 12, 13, 24, 28. e 29-45.
**Unica mudanca em relacao ao chip-down:** LED_R passou do pino 13 para o **9** (o pino 13 acende o LED azul do proprio modulo, 1 kohm ao GND: com o nosso LED de anodo comum ele ficaria aceso sempre que o vermelho estivesse apagado).
ADC das 4 linhas OUT: 14, 15, 26, 27 (iguais). O I2C (18/19) so tem o SGTL5000 (0x0A).

## Outros pads do J101

| Pad | Nome MicroMod | Rede | Nota |
|---:|---|---|---|
| 2, 74 | 3.3V | +3V3 | do TPS63001; o modulo nao tem regulador |
| 3, 5 | USB_D+ / USB_D- | USB_DP / USB_DN | par ate o USBLC6 e a USB-C |
| 9 | USB_VIN | VBUS | 5 V da USB (o modulo ve o cabo) |
| 11 | BOOT# | PROG | botao Program SW403 |
| 4 | 3.3V_EN | - | sem ligacao (o pino 28 nao e usado) |
| 6 | RESET# (ONOFF) | - | sem ligacao |
| 72 | RTC_3V | - | sem pilha do relogio |

## Registros: escada de resistores no pino 22 (R15SL)

Pull-up R277 4,7 k no +3V3; contatos 2..8 da SRBV170501 (R17SL; a 170701 tem a mesma pegada) nos degraus (GND - 330 - 1 k - 1 k - 1,5 k - 2,2 k - 4,7 k - 10 k); comuns 1 e 10 no pino 22; 100 nF no pino.

| Posicao | Contato | R do degrau ao GND | V ideal | Faixa de decisao (ponto medio) | Margem a cada lado |
|---:|---:|---:|---:|---|---:|
| 1 | 2 | 330 | 0.217 V | 0.00 - 0.47 V | 0.22 V |
| 2 | 3 | 1330 | 0.728 V | 0.47 - 0.91 V | 0.18 V |
| 3 | 4 | 2330 | 1.094 V | 0.91 - 1.29 V | 0.18 V |
| 4 | 5 | 3830 | 1.482 V | 1.29 - 1.67 V | 0.19 V |
| 5 | 6 | 6030 | 1.855 V | 1.67 - 2.07 V | 0.19 V |
| 6 | 7 | 10730 | 2.295 V | 2.07 - 2.49 V | 0.20 V |
| 7 | 8 | 20730 | 2.690 V | 2.49 - 3.00 V | 0.20 V |

Sem contato entre posicoes (nao ha curto): V = 3,3 V, leitura > 3,0 V = invalida (nao muda o registro). Histerese: a troca de posicao so depois de passar 0,10 V do limite (a margem minima e 0,18 V). O firmware guarda a ultima posicao valida. Pelo desenho da Alps (p.141, visto pelo eixo) a posicao 1 (terminal 2 = L) esta no batente anti-horario e o giro ate H e horario: a tabela esta nessa ordem; conferir na peca real.

## Liga/desliga pelo clique do knob de volume (R18SL / A9)

O volume e um Bourns PRS11R-415F com chave de empurrar momentanea (0,5 mm). **Um clique liga** (hardware: a borda da chave arma o latch pelo Q205; o firmware nao participa) e **segurar 3 s desliga** (firmware). O potenciometro e so volume, de batente a batente (300 graus): nao ha mais zona de OFF, amostrador, TPL5111, MCP6542 nem memoria MEM.

**O que a programacao faz (pino 25 = PUSH_N):**

- `PUSH_N` (pino 25, `INPUT_PULLUP`): o Q212 puxa o pino para GND quando a chave esta apertada (a chave nunca leva o pino acima de 3,3 V). Nivel BAIXO = apertada. Debounce de 20 ms (`power_logic.h`, `PushLogic`).
- **Segurar 3 s = HOLD (uma vez)**: fade, gravar o que for preciso e `KILL` (pino 10, pulso de 50 ms): o latch cai e a bateria e desconectada. Com USB o instrumento fica em soft off (silencioso, carregando, MIDI vivo) e um **clique** o acorda (e pulsa `SET`).
- **O toque que ligou o instrumento ainda esta apertado quando o firmware sobe**: `PushLogic.begin(pressed)` o ignora ate ser solto (ligar nunca desliga).
- Soltar depois do HOLD nao gera clique. A borda de subida do `PUSH_G` e o que arma o latch (C260 + Q205): segurar a chave com o `KILL` ja dado nao religa.
- Ler o volume em `VOL_ADC` (pino 17): o topo do pot e o proprio +3V3, fundo de escala ~4095; `volumeFromCounts` (power_logic.h) usa 1 % de cada ponta como batente. Partida por USB: pulsar `SET` (pino 6) como antes.
- Contato molhado: R286 220 ohm do VBAT ate a chave: **a chave da Alps pede >= 10 mA**; so conduz apertada (13,6 mA a 3,0 V, 19 mA a 4,2 V).

## Notas

- O modulo liga o 3,3 V dele proprio (chave comandada pelo PMIC_ON_REQ); o 3,3 V da carrier sobe com o OUT do BQ24075 e e cortado pela bateria (SYSOFF), como antes.
- 3.3V_EN (pad 4) chega ao pino 28 do modulo: sem ligacao. RESET# (ONOFF), RTC_3V: sem ligacao.
- O pino 13 acende o LED azul do modulo (ele nao e visto com a caixa fechada); o firmware nao o usa.
- D401 (C9): LED de 3 mm na parede esquerda, anodo comum no +3V3, ativo em BAIXO; pino 9 = vermelho (R409 820 ohm), pino 5 = verde-amarelado (R410 270 ohm). A SPEC ainda escreve 13/5: o certo para o MicroMod e 9/5 (esquema e slim.ino).
