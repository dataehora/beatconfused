/* Liebling (R4MIC) F4: mapa de pinos e constantes.  Contrato: pcb/PINOS_R4.md (gerado por pcb/schematic_r4.py);
 * tools/check_pins_r4.py compara os dois.
 *
 * Duas construcoes (CMake, LIEBLING_TARGET):
 *   board : a placa R4MIC (RP2350A, TLV320ADC5120, 4 canais em TDM, duas vias por canal);
 *   pico2 : Raspberry Pi Pico 2 SEM sensor: um tom de teste em cada canal, so para testar o USB UAC1 em celulares. */
#ifndef CONFIG_PINS_H
#define CONFIG_PINS_H

/* ------------------------------------------------------------ pinos (placa) */
#define PIN_METER_FIRST      0      /* GPIO0..11 = PWM do medidor (entradas dos ULN2003A); LED k = GPIO k */
#define PIN_METER_COUNT      12
#define PIN_TDM_BCLK         12     /* PIO, saida: 6,144 MHz = clk_sys / 25 */
#define PIN_TDM_FSYNC        13     /* PIO, saida: 48 kHz (BCLK e FSYNC tem de ser consecutivos: side-set de 2 bits) */
#define PIN_TDM_SDOUT        14     /* PIO, entrada: 4 slots x 32 bits do TLV320ADC5120 */
#define PIN_CHARLIE_0        16     /* GPIO16..20: charlieplex da barra de ganho */
#define PIN_CHARLIE_COUNT    5
#define PIN_BTN_MINUS        21     /* botao -, pull-up externo de 10 kohm */
#define PIN_BTN_PLUS         22     /* botao +, idem */
#define PIN_I2C_SDA          26     /* I2C1 SDA, pull-up externo de 2,2 k */
#define PIN_I2C_SCL          27     /* I2C1 SCL */
/* GPIO livres (E9: ficam saida em nivel baixo) */
#define PIN_FREE_LIST        { 15, 23, 24, 25, 28, 29 }

/* Cor de cada LED do medidor (indice = GPIO = degrau): 6 verdes, 3 amarelos, 2 vermelhos, SAT azul */
#define METER_COLOR_LIST     { C_GREEN, C_GREEN, C_GREEN, C_GREEN, C_GREEN, C_GREEN, \
                               C_YELLOW, C_YELLOW, C_YELLOW, C_RED, C_RED, C_BLUE }
enum { C_GREEN, C_YELLOW, C_RED, C_BLUE, C_COUNT };

#define METER_DUTY_PCT_LIST  { 72, 80, 100, 88 }      /* verde, amarelo, vermelho, azul */
#define METER_PWM_WRAP       1023
#define METER_PWM_CLKDIV     75.0f                    /* 153,6 MHz / (75 * 1024) = 2 kHz */

/* ------------------------------------------------------------ clock e TDM */
#define LIEBLING_SYS_HZ      153600000u               /* 12 MHz * 128 / 5 / 2 (VCO 1536 MHz) */
#define TDM_BCLK_DIV         25u                      /* BCLK = clk_sys / 25 = 6,144 MHz = 128 x 48 kHz, exato */
#define TDM_SLOTS            4                        /* ch1 = Primo L, ch2 = Primo R, ch3 = MEMS L, ch4 = MEMS R */
#define TDM_SLOT_BITS        32
#define TDM_FRAME_BITS       (TDM_SLOTS * TDM_SLOT_BITS)      /* 128 BCLK por quadro */
#define TDM_BIT_OFFSET       0                        /* bits a descartar depois do FSYNC: 0 ou 1 conforme o ASI_CFG1.TX_OFFSET; so se prova em hardware */
#define TDM_BUF_FRAMES       256                      /* anel de DMA: 256 quadros = 5,3 ms (4 x 32 bits = 4 palavras por quadro) */
#define FRAME_RATE_HZ        48000
_Static_assert(LIEBLING_SYS_HZ == TDM_BCLK_DIV * TDM_FRAME_BITS * FRAME_RATE_HZ, "BCLK exato: clk_sys = 25 x 128 x 48 kHz");
_Static_assert(LIEBLING_SYS_HZ >= 52800000u, "E12: clk_sys >= 1,1 x clk_usb (48 MHz)");

/* ------------------------------------------------------------ conversor (TLV320ADC5120, I2C 0x4E) */
#define ADC_I2C_ADDR         0x4E
#define ADC_I2C_HZ           400000u

/* ------------------------------------------------------------ interface */
#define GAIN_STEPS           29                       /* 0..42 dB em passos de 1,5 dB */
#define GAIN_DEFAULT_IDX     8                        /* +12 dB: sensibilidade igual das duas vias (ganho_r4.py) */
#define GAIN_STEP_DB_X10     15                       /* 1,5 dB */
#define GAIN_MEMS_OFFSET_DB  12                       /* ganho digital do MEMS = G - 12 dB */
#define BTN_DEBOUNCE_MS      10
#define BTN_REPEAT_DELAY_MS  500
#define BTN_REPEAT_PERIOD_MS 125
#define GAIN_SAVE_DELAY_MS   3000

#define CHARLIE_TICK_US      250
#define CHARLIE_SLOTS        4
#define CHARLIE_ANODE_LIST   { 0,0,0,0, 1,1,1,1, 2,2,2,2, 3,3,3 }
#define CHARLIE_CATHODE_LIST { 1,2,3,4, 0,2,3,4, 0,1,3,4, 0,1,2 }

/* ------------------------------------------------------------ USB (UAC1: 2 canais, 24 bits, 48 kHz) */
#define USB_VID              0xCAFE                   /* provisorio (SPEC: marca e certificacao tratadas fora deste projeto) */
#define USB_PID              0x4004
#define USB_MFR              "Batschauer"
#define USB_PRODUCT          "Liebling"
#define AUDIO_SAMPLE_RATE    48000
#define AUDIO_CHANNELS       2
#define AUDIO_BYTES          3
#define AUDIO_FRAME_BYTES    (AUDIO_CHANNELS * AUDIO_BYTES)
#define AUDIO_EP_MAX_FRAMES  49                       /* 48 +- 1 quadros por pacote de 1 ms */
#define AUDIO_EP_MAX_BYTES   (AUDIO_EP_MAX_FRAMES * AUDIO_FRAME_BYTES)    /* 294 */
#define USB_CURRENT_MA       150                      /* declarado no descritor (SPEC R3MIC: 150 mA; POWER.md R4MIC: pior caso ~109 mA) */

#endif
