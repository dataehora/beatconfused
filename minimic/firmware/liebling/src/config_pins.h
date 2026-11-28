/* Liebling (R3MIC) F2: mapa de pinos e constantes de interface.
 *
 * FONTE: plano de GPIO da E1c (ELETRONICA.md, secao 1.2 e 3).  NAO e o contrato definitivo:
 * o contrato e pcb/PINOS.md (E3).  Rode tools/check_pins.py para comparar os dois. */
#ifndef CONFIG_PINS_H
#define CONFIG_PINS_H

/* ------------------------------------------------------------ pinos */
#define PIN_METER_FIRST      0      /* GPIO0..11 = PWM do medidor (entradas dos ULN2003A); LED k = GPIO k */
#define PIN_METER_COUNT      12
#define PIN_PDM_CLK          12
#define PIN_PDM_DATA         13
#define PIN_CHARLIE_0        16     /* GPIO16..20: charlieplex da barra de ganho */
#define PIN_CHARLIE_COUNT    5
#define PIN_BTN_MINUS        21     /* botao -, pull-up externo de 10 kohm */
#define PIN_BTN_PLUS         22     /* botao +, idem */
/* GPIO livres (E9: ficam saida em nivel baixo): 14 15 23 24 25 26 27 28 29 */
#define PIN_FREE_LIST        { 14, 15, 23, 24, 25, 26, 27, 28, 29 }

/* Cor de cada LED do medidor (indice = GPIO = degrau): 6 verdes, 3 amarelos, 2 vermelhos, SAT azul */
#define METER_COLOR_LIST     { C_GREEN, C_GREEN, C_GREEN, C_GREEN, C_GREEN, C_GREEN, \
                               C_YELLOW, C_YELLOW, C_YELLOW, C_RED, C_RED, C_BLUE }
enum { C_GREEN, C_YELLOW, C_RED, C_BLUE, C_COUNT };

/* PWM por cor para igualar o brilho a ~45 mcd (E1c, secao 3.1; vermelho 470 ohm = o mais fraco = 100 %).
 * As correntes de ensaio do vermelho e do amarelo sao HIPOTESE da E1c: recalcular quando a E3 ler as fichas. */
#define METER_DUTY_PCT_LIST  { 72, 80, 100, 88 }      /* verde, amarelo, vermelho, azul */
#define METER_PWM_WRAP       1023
#define METER_PWM_CLKDIV     75.0f                    /* 153,6 MHz / (75 * 1024) = 2 kHz */

/* ------------------------------------------------------------ PDM / clock */
#define LIEBLING_SYS_HZ           153600000u               /* 12 MHz * 128 / 5 / 2 (VCO 1536 MHz) */
#define PDM_CLK_HZ           3072000u
#define PDM_PIO_DIV          5.0f                     /* 153,6 MHz / 5 = 30,72 MHz = 10 ciclos por periodo de PDM */
#define PDM_BUF_WORDS        16384                    /* 64 KB = 85 ms de bits */
#define PDM_HALF_WORDS       (PDM_BUF_WORDS / 2)
/* A primeira amostra de cada par (borda de subida) e do sensor com SELECT/LR no VDD.  Segundo a E1,
 * esse e o canal "R" (DC de saida -40 dBFS).  Troque aqui se a E3 disser o contrario. */
#define PDM_SLOT0_IS_LEFT    0

/* E12: clk_sys precisa ser >= 1,1 * clk_usb (48 MHz) com o USB ativo. */
_Static_assert(LIEBLING_SYS_HZ >= 52800000u, "E12: clk_sys >= 1,1 x clk_usb");
_Static_assert(LIEBLING_SYS_HZ == PDM_CLK_HZ * 50u, "PDM exato: clk_sys = 50 x 3,072 MHz");

/* ------------------------------------------------------------ interface */
#define GAIN_STEPS           29                       /* 0..42 dB em passos de 1,5 dB */
#define GAIN_DEFAULT_IDX     8                        /* +12 dB */
#define BTN_DEBOUNCE_MS      10
#define BTN_REPEAT_DELAY_MS  500
#define BTN_REPEAT_PERIOD_MS 125                      /* 8 passos/s */
#define GAIN_SAVE_DELAY_MS   3000

/* Charlieplex: varredura a 4 kHz, 4 fatias por ciclo; cada LED aceso ocupa 1 fatia (25 % do tempo,
 * ~ metade do brilho "medio" do medidor; calibrar na Fase 2, E1c: PWM entre 33 e 100 %). */
#define CHARLIE_TICK_US      250
#define CHARLIE_SLOTS        4
/* LED i (0..14) = anodo no pino a, catodo no pino c (indices 0..4 de PIN_CHARLIE_0).  Provisorio:
 * os 15 primeiros pares ordenados (a != c); a E3 define o real. */
#define CHARLIE_ANODE_LIST   { 0,0,0,0, 1,1,1,1, 2,2,2,2, 3,3,3 }
#define CHARLIE_CATHODE_LIST { 1,2,3,4, 0,2,3,4, 0,1,3,4, 0,1,2 }

/* ------------------------------------------------------------ USB (provisorio) */
#define USB_VID              0xCAFE
#define USB_PID              0x4001
#define USB_MFR              "Batschauer"
#define USB_PRODUCT          "Liebling"

#endif
