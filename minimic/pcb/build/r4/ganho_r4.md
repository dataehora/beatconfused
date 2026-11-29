# Estrutura de ganho R4MIC (conta)

Capsula: 25,1 mV rms a 1 Pa (94 dB SPL); ruido proprio 2.82 uV(A); 115 dB SPL = 0.282 V rms. Fundo de escala do conversor (diferencial CA): 2 V rms a 0 dB, dividido pelo ganho.

| ganho PGA (dB) | Primo a 94 dB SPL (dBFS) | Primo a 115 dB SPL (dBFS) | SPL em que o canal Primo clipa | ruido do conversor (uV, entrada) | SNR da cadeia Primo (dB(A)) | ruido equivalente (dB(A) SPL) | ganho digital do MEMS (dB) | MEMS a 94 dB SPL (dBFS) |
|---|---|---|---|---|---|---|---|---|
| 0 | -38.0 | -17.0 | 132 | 8.9 | 68.6 | 25.4 | -12 | -38 |
| 6 | -32.0 | -11.0 | 126 | 6.5 | 71.0 | 23.0 | -6 | -32 |
| 12 | -26.0 | -5.0 | 120 | 4.0 | 74.2 | 19.8 | +0 | -26 |
| 18 | -20.0 | 1.0 | 114 | 3.5 | 74.9 | 19.1 | +6 | -20 |
| 24 | -14.0 | 7.0 | 108 | 3.0 | 75.7 | 18.3 | +12 | -14 |
| 30 | -8.0 | 13.0 | 102 | 3.0 | 75.7 | 18.3 | +18 | -8 |
| 36 | -2.0 | 19.0 | 96 | 3.0 | 75.7 | 18.3 | +24 | -2 |
| 42 | 4.0 | 25.0 | 90 | 3.0 | 75.7 | 18.3 | +30 | 4 |

MEMS (graves): SNR 72 dB(A) => ruido de 22 dB(A) SPL, independente do ganho (ganho digital depois da decimacao).
Capsula sozinha: 79 dB(A) => 15 dB(A) SPL.
Em 0 dB de ganho o conversor domina o ruido (8.9 uV contra 2.82 uV da capsula); de 12 dB para cima a cadeia fica a ~3-5 dB da capsula.

## Barra de ganho -> registrador (CH1_CFG1 = 0x3D, CH2_CFG1 = 0x42; bits 7-1 = ganho / 0,5 dB, bit 0 = sinal)

| posicao | ganho (dB) | valor do registrador | ganho digital do MEMS (dB) |
|---|---|---|---|
| 0 | 0.0 | 0x00 | -12.0 |
| 1 | 1.5 | 0x06 | -10.5 |
| 2 | 3.0 | 0x0C | -9.0 |
| 3 | 4.5 | 0x12 | -7.5 |
| 4 | 6.0 | 0x18 | -6.0 |
| 5 | 7.5 | 0x1E | -4.5 |
| 6 | 9.0 | 0x24 | -3.0 |
| 7 | 10.5 | 0x2A | -1.5 |
| 8 | 12.0 | 0x30 | +0.0 |
| 9 | 13.5 | 0x36 | +1.5 |
| 10 | 15.0 | 0x3C | +3.0 |
| 11 | 16.5 | 0x42 | +4.5 |
| 12 | 18.0 | 0x48 | +6.0 |
| 13 | 19.5 | 0x4E | +7.5 |
| 14 | 21.0 | 0x54 | +9.0 |
| 15 | 22.5 | 0x5A | +10.5 |
| 16 | 24.0 | 0x60 | +12.0 |
| 17 | 25.5 | 0x66 | +13.5 |
| 18 | 27.0 | 0x6C | +15.0 |
| 19 | 28.5 | 0x72 | +16.5 |
| 20 | 30.0 | 0x78 | +18.0 |
| 21 | 31.5 | 0x7E | +19.5 |
| 22 | 33.0 | 0x84 | +21.0 |
| 23 | 34.5 | 0x8A | +22.5 |
| 24 | 36.0 | 0x90 | +24.0 |
| 25 | 37.5 | 0x96 | +25.5 |
| 26 | 39.0 | 0x9C | +27.0 |
| 27 | 40.5 | 0xA2 | +28.5 |
| 28 | 42.0 | 0xA8 | +30.0 |