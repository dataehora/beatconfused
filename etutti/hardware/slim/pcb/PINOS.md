# eTutti Slim · mapa de pinos (R1SL, etapa 1)

Contrato entre a eletronica e a programacao. Numeracao da Teensy 4.1 (`teensy:avr:teensy41`); o processador e o RT1062 chip-down da propria placa. Gerado por `pcb/pinos.py` a partir de `pcb/schematic.py`; conferido contra o sketch por `etutti/firmware/slim/check_pins.py`.

## Pinos usados

| Pino | Rede | Pad RT1062 | Bola | Tipo | Funcao |
|---:|---|---|---|---|---|
| 0 | CHG_STAT | GPIO_AD_B0_03 | G11 | in | ~CHG do BQ24075 (0 = carregando), pull-up 100k |
| 1 | PGOOD_N | GPIO_AD_B0_02 | M11 | in | ~PGOOD do BQ24075 (0 = USB presente) |
| 2 | SCAN_DATA_P | GPIO_EMC_04 | F2 | out | DADO do 74HC595 das 4 reguas (100 ohm em serie) |
| 3 | SCAN_CLK_P | GPIO_EMC_05 | G5 | out | CLOCK (SRCLK) das reguas |
| 4 | SCAN_LATCH_P | GPIO_EMC_06 | H5 | out | LATCH (RCLK) das reguas |
| 5 | LED_G | GPIO_EMC_08 | H3 | out PWM | LED verde |
| 6 | SET | GPIO_B0_10 | D9 | out | arma o latch de energia (Q206): partida por USB e clique em soft off |
| 7 | I2S_TX | GPIO_B1_01 | B11 | I2S | SAI1 TX_DATA0 -> SGTL5000 DIN |
| 10 | KILL | GPIO_B0_00 | D7 | out | desarma o latch de energia (Q207): segurar o knob 3 s e desligamento automatico |
| 13 | LED_R | GPIO_B0_03 | D8 | out PWM | LED vermelho |
| 14 | OUT_R1 | GPIO_AD_B1_02 | L11 | ADC | saida analogica da fileira 1 (a mais baixa) |
| 15 | OUT_R2 | GPIO_AD_B1_03 | M12 | ADC | fileira 2 |
| 16 | VBAT_S | GPIO_AD_B1_07 | K10 | ADC | VBAT/2 (1M/1M) |
| 17 | VOL_ADC | GPIO_AD_B1_06 | J12 | ADC | cursor do potenciometro de volume Alps RK117 (10 k linear, com chave de empurrar; topo no +3V3; 10 k + 100 nF); so volume, batente a batente |
| 18 | I2C_SDA | GPIO_AD_B1_01 | K11 | I2C | Wire SDA (SGTL5000 0x0A) |
| 19 | I2C_SCL | GPIO_AD_B1_00 | J11 | I2C | Wire SCL |
| 20 | I2S_LRCLK | GPIO_AD_B1_10 | L13 | I2S | LRCLK |
| 21 | I2S_BCLK | GPIO_AD_B1_11 | J13 | I2S | BCLK |
| 22 | REG_ADC | GPIO_AD_B1_08 | H13 | ADC | chave de 7 posicoes SRBV por escada de resistores (pull-up 4,7 k no 3V3; 100 nF); sem contato = 3,3 V; tabela abaixo |
| 23 | AUD_MCLK_P | GPIO_AD_B1_09 | M13 | I2S | MCLK 11,3 MHz (100 ohm em serie) |
| 25 | PUSH_N | GPIO_AD_B0_13 | L14 | in pull-up | chave de empurrar do knob de volume: BAIXO = apertada (Q212 puxa para GND); clique liga (hardware), segurar 3 s desliga (firmware), ver 'Liga/desliga' |
| 26 | OUT_R3 | GPIO_AD_B1_14 | G12 | ADC | fileira 3 |
| 27 | OUT_R4 | GPIO_AD_B1_15 | J14 | ADC | fileira 4 (a mais alta) |

Pinos de ADC das 4 linhas OUT: 14, 15, 26, 27 (cada um pertence aos dois conversores, ADC1 e ADC2: leitura em paralelo de duas fileiras de cada vez).
Livres: 8, 9, 11, 12, 24 (A10) e os demais pads do RT1062. O I2C (18/19) ficou so com o SGTL5000 (0x0A): os TMAG5273 sairam na R15SL.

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

Sem contato entre posicoes (nao ha curto): V = 3,3 V, leitura > 3,0 V = invalida (nao muda o registro). Histerese: a troca de posicao so depois de passar 0,10 V do limite (a margem minima e 0,18 V). O firmware guarda a ultima posicao valida. A ordem fisica L...H (posicao 1 no batente anti-horario ou no horario) e a que a peca real tiver: se for invertida, inverte-se a tabela.

## Liga/desliga pelo clique do knob de volume (R18SL / A9)

O volume e um Alps RK117 com chave de empurrar momentanea (0,5 mm). **Um clique liga** (hardware: a borda da chave arma o latch pelo Q205; o firmware nao participa) e **segurar 3 s desliga** (firmware). O potenciometro e so volume, de batente a batente (300 graus): nao ha mais zona de OFF, amostrador, TPL5111, MCP6542 nem memoria MEM.

**O que a programacao faz (pino 25 = PUSH_N):**

- `PUSH_N` (pino 25, `INPUT_PULLUP`): o Q212 puxa o pino para GND quando a chave esta apertada (a chave nunca leva o pino acima de 3,3 V). Nivel BAIXO = apertada. Debounce de 20 ms (`power_logic.h`, `PushLogic`).
- **Segurar 3 s = HOLD (uma vez)**: fade, gravar o que for preciso e `KILL` (pino 10, pulso de 50 ms): o latch cai e a bateria e desconectada. Com USB o instrumento fica em soft off (silencioso, carregando, MIDI vivo) e um **clique** o acorda (e pulsa `SET`).
- **O toque que ligou o instrumento ainda esta apertado quando o firmware sobe**: `PushLogic.begin(pressed)` o ignora ate ser solto (ligar nunca desliga).
- Soltar depois do HOLD nao gera clique. A borda de subida do `PUSH_G` e o que arma o latch (C260 + Q205): segurar a chave com o `KILL` ja dado nao religa.
- Ler o volume em `VOL_ADC` (pino 17): o topo do pot e o proprio +3V3, fundo de escala ~4095; `volumeFromCounts` (power_logic.h) usa 1 % de cada ponta como batente. Partida por USB: pulsar `SET` (pino 6) como antes.
- Contato molhado: R286 220 ohm do VBAT ate a chave: **a chave da Alps pede >= 10 mA**; so conduz apertada (13,6 mA a 3,0 V, 19 mA a 4,2 V).

## Bolas que mandam no posicionamento do BGA (12 x 12, 14 x 14, passo 0,8; colunas 1-14, linhas A-P sem I e O)

| Grupo | Bolas |
|---|---|
| USB (D+, D-) | L8 (USB_OTG1_DP), M8 (USB_OTG1_DN) |
| Flash QSPI | L3 (SD_B1_06), L4 (SD_B1_07), N4 (SD_B1_09), P3 (SD_B1_08), P4 (SD_B1_10), P5 (SD_B1_11) |
| Cristal 24 MHz e 32 kHz | P11 (XTALI), N11 (XTALO), N9 (RTC_XTALI), P9 (RTC_XTALO) |
| I2S e I2C | B11 (B1_01), K11 (AD_B1_01), J11 (AD_B1_00), L13 (AD_B1_10), J13 (AD_B1_11), M13 (AD_B1_09) |
| ADC (4 fileiras) | L11 (AD_B1_02), M12 (AD_B1_03), G12 (AD_B1_14), J14 (AD_B1_15) |
| ADC (knobs, bateria) | K10 (AD_B1_07), J12 (AD_B1_06), H13 (AD_B1_08), L14 (AD_B0_13) |
| Varredura | F2 (EMC_04), G5 (EMC_05), H5 (EMC_06) |
| Bootloader (MKL02) | F11 (AD_B0_04), E14 (AD_B0_06), F12 (AD_B0_07), F13 (AD_B0_08), F14 (AD_B0_09), G13 (AD_B0_10), G10 (AD_B0_11), F3 (EMC_01), D10 (B0_13), K3 (DCDC_PSWITCH), M7 (POR_B) |
| Energia do DCDC | M2 (DCDC_LP), L2 (DCDC_IN), K4 (DCDC_IN_Q), J5 (DCDC_SENSE), K3 (DCDC_PSWITCH) |

Lado da matriz (N = linhas A-C, S = L-P, O = colunas 1-3, L = 12-14; as letras cardeais valem para o desenho do esquema do NXP, nao para a placa; a orientacao final sai do posicionamento): USB (D+, D-): S; Flash QSPI: S/SO; Cristal 24 MHz e 32 kHz: S; I2S e I2C: L/N/SL/centro; ADC (4 fileiras): L/S/SL; ADC (knobs, bateria): L/SL/centro; Varredura: O/centro; Bootloader (MKL02): L/O/S/centro; Energia do DCDC: O/SO/centro

## Notas

- ONOFF e deixado sem ligacao (a Teensy 4.1 sem botao); PMIC_ON_REQ tem 100 k para GND; o 3,3 V nao depende dele (sobe com o OUT do BQ24075).
- R2SL: DVJ6B 12 x 12 mm (decisao do J); footprint e mapa de bolas conferidos contra a SamacSys (`pcb/confere_rt1062.py`: 196/196 pads, desvio 0 mm, 0 diferencas de nome).
- Bolas SD_B1_05 (N3) e EMC_23 (G2) sem ligacao, como no Viaggio; sem PSRAM (pinos 48-54 livres).
