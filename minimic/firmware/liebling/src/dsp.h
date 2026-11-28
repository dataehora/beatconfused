/* Liebling (R3MIC) F2: DSP em C puro (sem pico-sdk), igual a cadeia do F1 (sim/chain.py).
 *
 * Duas metades, uma por nucleo:
 *   frente (nucleo 1): 192 words do PIO (1 ms) -> desentrelacar -> sinc^5 LUT -> meia-banda 192->96 kHz
 *   tras   (nucleo 0): meia-banda 96->48 kHz -> compensacao -> DC -> ganho -> clamp -> medidor
 * Escala: 2^23 = fundo de escala (0 dBFS).  Nenhuma funcao aloca memoria.
 */
#ifndef DSP_H
#define DSP_H

#include <stdint.h>
#include "dsp_tables.h"

#define DSP_BLOCK_WORDS   192      /* 192 words de 32 bits = 1 ms de PDM, 2 canais */
#define DSP_FRONT_OUT     96       /* amostras por canal por ms a 96 kHz */
#define DSP_BACK_OUT      48       /* amostras por canal por ms a 48 kHz */
#define DSP_MUTE_MS       50
#define DSP_HIST_BYTES    8        /* bytes de historia do sinc (10 consultas - 2) */

/* ---------------------------------------------------------------- frente */
typedef struct {
    uint8_t  hist[2][DSP_HIST_BYTES];
    int32_t  hb2_buf[2][DSP_HB2_HIST + 2 * DSP_FRONT_OUT];
} dsp_front_t;

void dsp_front_init(dsp_front_t *f);
/* slot A = bits pares da sequencia (primeira amostra de cada par), B = impares. */
void dsp_front_block(dsp_front_t *f, const uint32_t words[DSP_BLOCK_WORDS],
                     int32_t out_a[DSP_FRONT_OUT], int32_t out_b[DSP_FRONT_OUT]);

/* funcoes soltas (testadas uma a uma no PC) */
void dsp_unshuffle(uint32_t w, uint16_t *a16, uint16_t *b16);

/* ---------------------------------------------------------------- tras */
typedef struct {
    int32_t hb3_buf[DSP_HB3_HIST + 2 * DSP_BACK_OUT];
    int32_t comp_x1, comp_x2;
    int64_t dc;
    uint32_t dc_n;
} dsp_chan_t;

typedef struct {
    int32_t level;          /* nivel do medidor (inteiro de 24 bits) */
    int32_t sat_ms;
    uint32_t t_ms;
} dsp_meter_t;

typedef struct {
    dsp_chan_t ch[2];
    int64_t gain_cur;                 /* Q24 */
    volatile uint8_t gain_idx;        /* alvo, escrito pelo nucleo 0 (botoes) */
    int32_t mute_ms_left;
    dsp_meter_t meter;
    uint16_t leds;                    /* bits 0..10 medidor, bit 11 SAT (azul) */
} dsp_back_t;

typedef struct {
    int32_t peak_out, peak_pre;
    int32_t clipped;
} dsp_stats_t;

void dsp_back_init(dsp_back_t *b, uint8_t gain_idx);

/* HB 96->48 (71 taps), compensacao, DC: 96 amostras -> 48 (por canal) */
void dsp_hb3_block(dsp_chan_t *c, const int32_t in[DSP_FRONT_OUT], int32_t out[DSP_BACK_OUT]);
void dsp_comp_block(dsp_chan_t *c, int32_t x[DSP_BACK_OUT]);                 /* no lugar */
void dsp_dc_block(dsp_chan_t *c, int32_t x[DSP_BACK_OUT]);                   /* no lugar */
/* ganho com rampa e clamp (2 canais), alvo em Q24 */
void dsp_gain_block(int64_t *g, int32_t target_q24, const int32_t pre[2][DSP_BACK_OUT],
                    int32_t out[2][DSP_BACK_OUT], dsp_stats_t *st);
/* medidor: um passo por bloco de 1 ms; devolve mascara de 12 bits */
uint16_t dsp_meter_step(dsp_meter_t *m, const dsp_stats_t *st);

/* bloco completo do nucleo 0: entrada = saida da frente (96 por canal),
 * saida = 48 quadros finais de 24 bits (int32).  Durante o mudo (50 ms) a saida e zero. */
void dsp_back_block(dsp_back_t *b, const int32_t in_a[DSP_FRONT_OUT], const int32_t in_b[DSP_FRONT_OUT],
                    int32_t out_a[DSP_BACK_OUT], int32_t out_b[DSP_BACK_OUT]);

#endif
