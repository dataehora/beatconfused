# Liebling (Batschauer) - Mapa de pinos (contrato com o firmware), E6, R4MIC

**Gerado por `minimic/pcb/schematic_r4.py`** a partir da tabela GPIOS e conferido contra a netlist do KiCad (nao editar a mao).
**Chip:** RP2350A (QFN-60 7 x 7, LCSC C42411118), 12 MHz de cristal, **clk_sys = 153,6 MHz** (VCO 1536 MHz / 5 / 2; USB 48 MHz da PLL do USB).
**Nivel logico de todos os GPIO:** 3,3 V (IOVDD). Revisao: R4MIC (SPEC bloco R4MIC, 29 nov 2026), data 2026-11-29. O `PINOS.md` da R3MIC fica congelado.

## GPIO (usados 24 de 30)

| GPIO | Pino QFN-60 | Funcao | Rede | Direcao | Canal de PWM (GPIO n e n+16 dividem o canal) | Nivel | Pull |
|---|---|---|---|---|---|---|---|
| GPIO0 | 2 | MEDIDOR M1 (green) -> ULN2003A entrada 1 (via 4,7 k) | `METER_PWM0` | saida PWM | PWM0A | 3,3 V (aciona o ULN) | sem pull (saida) |
| GPIO1 | 3 | MEDIDOR M2 (green) -> ULN2003A entrada 2 (via 4,7 k) | `METER_PWM1` | saida PWM | PWM0B | 3,3 V (aciona o ULN) | sem pull (saida) |
| GPIO2 | 4 | MEDIDOR M3 (green) -> ULN2003A entrada 3 (via 4,7 k) | `METER_PWM2` | saida PWM | PWM1A | 3,3 V (aciona o ULN) | sem pull (saida) |
| GPIO3 | 5 | MEDIDOR M4 (green) -> ULN2003A entrada 4 (via 4,7 k) | `METER_PWM3` | saida PWM | PWM1B | 3,3 V (aciona o ULN) | sem pull (saida) |
| GPIO4 | 7 | MEDIDOR M5 (green) -> ULN2003A entrada 5 (via 4,7 k) | `METER_PWM4` | saida PWM | PWM2A | 3,3 V (aciona o ULN) | sem pull (saida) |
| GPIO5 | 8 | MEDIDOR M6 (green) -> ULN2003A entrada 6 (via 4,7 k) | `METER_PWM5` | saida PWM | PWM2B | 3,3 V (aciona o ULN) | sem pull (saida) |
| GPIO6 | 9 | MEDIDOR M7 (yellow) -> ULN2003A entrada 7 (via 4,7 k) | `METER_PWM6` | saida PWM | PWM3A | 3,3 V (aciona o ULN) | sem pull (saida) |
| GPIO7 | 10 | MEDIDOR M8 (yellow) -> ULN2003A entrada 1 (via 4,7 k) | `METER_PWM7` | saida PWM | PWM3B | 3,3 V (aciona o ULN) | sem pull (saida) |
| GPIO8 | 12 | MEDIDOR M9 (yellow) -> ULN2003A entrada 2 (via 4,7 k) | `METER_PWM8` | saida PWM | PWM4A | 3,3 V (aciona o ULN) | sem pull (saida) |
| GPIO9 | 13 | MEDIDOR M10 (red) -> ULN2003A entrada 3 (via 4,7 k) | `METER_PWM9` | saida PWM | PWM4B | 3,3 V (aciona o ULN) | sem pull (saida) |
| GPIO10 | 14 | MEDIDOR M11 (red) -> ULN2003A entrada 4 (via 4,7 k) | `METER_PWM10` | saida PWM | PWM5A | 3,3 V (aciona o ULN) | sem pull (saida) |
| GPIO11 | 15 | MEDIDOR M12 (blue) -> ULN2003A entrada 5 (via 4,7 k) | `METER_PWM11` | saida PWM | PWM5B | 3,3 V (aciona o ULN) | sem pull (saida) |
| GPIO12 | 16 | TDM BCLK para o conversor (PIO, saida; mestre: 153,6 MHz / 25 = 6,144 MHz = 128 x 48 kHz) | `I2S_BCLK` | saida PIO | PWM6A | 3,3 V | sem pull |
| GPIO13 | 17 | TDM FSYNC para o conversor (PIO, saida; 48 kHz, 1 pulso de BCLK) | `I2S_FSYNC` | saida PIO | PWM6B | 3,3 V | sem pull |
| GPIO14 | 18 | TDM SDOUT do conversor (PIO, entrada; 4 slots x 32 bits) | `I2S_SDOUT` | entrada PIO | PWM7A | 3,3 V | sem pull (acionada pelo conversor; 33 ohm em serie na saida dele) |
| GPIO15 | 19 | livre (sem ligacao; saida em nivel baixo ou buffer de entrada desligado: E9) | - | - | PWM7B | - | - |
| GPIO16 | 27 | CHARLIEPLEX pino 1 (R 330 ohm em serie) | `CP_IO1` | saida / alta impedancia | (PWM PWM0A, nao usar: mesmo canal do GPIO0) | 3,3 V | sem pull; buffer de entrada DESLIGADO em Hi-Z (erratum E9) |
| GPIO17 | 28 | CHARLIEPLEX pino 2 (R 330 ohm em serie) | `CP_IO2` | saida / alta impedancia | (PWM PWM0B, nao usar: mesmo canal do GPIO1) | 3,3 V | sem pull; buffer de entrada DESLIGADO em Hi-Z (erratum E9) |
| GPIO18 | 29 | CHARLIEPLEX pino 3 (R 330 ohm em serie) | `CP_IO3` | saida / alta impedancia | (PWM PWM1A, nao usar: mesmo canal do GPIO2) | 3,3 V | sem pull; buffer de entrada DESLIGADO em Hi-Z (erratum E9) |
| GPIO19 | 31 | CHARLIEPLEX pino 4 (R 330 ohm em serie) | `CP_IO4` | saida / alta impedancia | (PWM PWM1B, nao usar: mesmo canal do GPIO3) | 3,3 V | sem pull; buffer de entrada DESLIGADO em Hi-Z (erratum E9) |
| GPIO20 | 32 | CHARLIEPLEX pino 5 (R 330 ohm em serie) | `CP_IO5` | saida / alta impedancia | (PWM PWM2A, nao usar: mesmo canal do GPIO4) | 3,3 V | sem pull; buffer de entrada DESLIGADO em Hi-Z (erratum E9) |
| GPIO21 | 33 | BOTAO - (ganho -1,5 dB) | `BTN_DN` | entrada | (PWM PWM2B, nao usar: mesmo canal do GPIO5) | 3,3 V; ativo em baixo | pull-up EXTERNO 10 k (R430); pull-up interno opcional |
| GPIO22 | 34 | BOTAO + (ganho +1,5 dB) | `BTN_UP` | entrada | (PWM PWM3A, nao usar: mesmo canal do GPIO6) | 3,3 V; ativo em baixo | pull-up EXTERNO 10 k (R431); pull-up interno opcional |
| GPIO23 | 35 | livre (sem ligacao; saida em nivel baixo ou buffer de entrada desligado: E9) | - | - | PWM3B | - | - |
| GPIO24 | 36 | livre (sem ligacao; saida em nivel baixo ou buffer de entrada desligado: E9) | - | - | PWM4A | - | - |
| GPIO25 | 37 | livre (sem ligacao; saida em nivel baixo ou buffer de entrada desligado: E9) | - | - | PWM4B | - | - |
| GPIO26 | 40 | I2C1 SDA (ganho e configuracao do conversor, endereco 0x4E) | `I2C_SDA` | bidirecional (I2C1) | (PWM PWM5A, nao usar: mesmo canal do GPIO10) | 3,3 V | pull-up EXTERNO 2,2 k (R320) |
| GPIO27 | 41 | I2C1 SCL (ganho e configuracao do conversor) | `I2C_SCL` | saida (I2C1) | (PWM PWM5B, nao usar: mesmo canal do GPIO11) | 3,3 V | pull-up EXTERNO 2,2 k (R321) |
| GPIO28 | 42 | livre (sem ligacao; saida em nivel baixo ou buffer de entrada desligado: E9) | - | - | PWM6A | - | - |
| GPIO29 | 43 | livre (sem ligacao; saida em nivel baixo ou buffer de entrada desligado: E9) | - | - | PWM6B | - | - |

**PWM:** `slice = (n >> 1) & 7`, canal A se n e par, B se impar. GPIO0-11 (medidor) usam as fatias 0 a 5, canais todos distintos;
**os GPIO16-27 caem nos mesmos canais dos GPIO0-11** e **nao podem ser usados como PWM enquanto o medidor usar esses canais**
(o charlieplex e os botoes sao estaticos ou por temporizador/PIO). Os GPIO15, 28 e 29 tem canal PWM proprio (nenhum par usado).

## Medidor (12 LEDs, 5 V, 2 x ULN2003A): ordem e cores

| LED | Cor | LCSC | GPIO (PWM) | ULN2003A, canal | Resistor do LED (ao +5 V) | mcd alvo |
|---|---|---|---|---|---|---|
| M1 | green | C2297 | GPIO0 (PWM0A) | U4, canal 1 | 2.2k | ~45 |
| M2 | green | C2297 | GPIO1 (PWM0B) | U4, canal 2 | 2.2k | ~45 |
| M3 | green | C2297 | GPIO2 (PWM1A) | U4, canal 3 | 2.2k | ~45 |
| M4 | green | C2297 | GPIO3 (PWM1B) | U4, canal 4 | 2.2k | ~45 |
| M5 | green | C2297 | GPIO4 (PWM2A) | U4, canal 5 | 2.2k | ~45 |
| M6 | green | C2297 | GPIO5 (PWM2B) | U4, canal 6 | 2.2k | ~45 |
| M7 | yellow | C2296 | GPIO6 (PWM3A) | U4, canal 7 | 330 | ~45 |
| M8 | yellow | C2296 | GPIO7 (PWM3B) | U5, canal 1 | 330 | ~45 |
| M9 | yellow | C2296 | GPIO8 (PWM4A) | U5, canal 2 | 330 | ~45 |
| M10 | red | C84256 | GPIO9 (PWM4B) | U5, canal 3 | 470 | ~45 |
| M11 | red | C84256 | GPIO10 (PWM5A) | U5, canal 4 | 470 | ~45 |
| M12 | blue | C2293 | GPIO11 (PWM5B) | U5, canal 5 | 470 | ~45 |

**Equalizacao de brilho (E1c, 3.1):** o PWM so reduz; duty-alvo para ~45 mcd por LED: vermelho 100 %, azul 88 %, amarelo 80 %, verde 72 %
(tabela em flash, a calibrar na Fase 2). Saida do GPIO = nivel alto liga o LED (o ULN inverte para o catodo). Frequencia do PWM >= 1 kHz.

## Barra de ganho (15 LEDs brancos, charlieplex, 3,3 V; 330 ohm por pino)

Nos CP_N1..CP_N5 (cada um atras de um resistor de 330 ohm ligado ao GPIO16..GPIO20, nesta ordem). **Anodo -> catodo** (o GPIO do anodo vai a 1, o do catodo a 0, os outros em alta impedancia com o **buffer de entrada desligado**):

| LED | Ganho (dB) | Anodo (GPIO) | Catodo (GPIO) |
|---|---|---|---|
| G1 | 0 | GPIO16 | GPIO17 |
| G2 | 3 | GPIO16 | GPIO18 |
| G3 | 6 | GPIO16 | GPIO19 |
| G4 | 9 | GPIO16 | GPIO20 |
| G5 | 12 | GPIO17 | GPIO16 |
| G6 | 15 | GPIO17 | GPIO18 |
| G7 | 18 | GPIO17 | GPIO19 |
| G8 | 21 | GPIO17 | GPIO20 |
| G9 | 24 | GPIO18 | GPIO16 |
| G10 | 27 | GPIO18 | GPIO17 |
| G11 | 30 | GPIO18 | GPIO19 |
| G12 | 33 | GPIO18 | GPIO20 |
| G13 | 36 | GPIO19 | GPIO16 |
| G14 | 39 | GPIO19 | GPIO17 |
| G15 | 42 | GPIO19 | GPIO18 |

LEDs vizinhos G1-G4 (anodo comum GPIO16), G5-G8 (GPIO17), G9-G12 (GPIO18), G13-G15 (GPIO19) podem acender ao mesmo tempo (meio passo de 1,5 dB entre dois vizinhos do mesmo grupo); entre grupos, em fases alternadas.
Corrente por LED aceso: (3,15 V - Vf)/660 ohm = 0,3 a 1,1 mA; PWM ~ 33 a 100 % por fase para ~25 mcd.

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

- **E12:** clk_sys deve ser >= 10 % maior que clk_usb (48 MHz) com o USB ativo: 153,6 MHz atende (3,2 vezes).
- **E5 / E8 (todos os steppings):** DMA com CHAIN_TO: no anel do PDM nao usar transferencia de comprimento zero nem ABORT em canal encadeado.
- **E4:** o nucleo 1 nao deve dormir com o clock cortado (WFI profundo): o DSP fica no nucleo 1.
- **Consumo:** ver `POWER.md` (E1c): pior caso empilhado 92 mA no brilho medio.
