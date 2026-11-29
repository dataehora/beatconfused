/* Liebling (R4MIC) F4: DSP de duas vias por canal, em ponto flutuante simples (o Cortex-M33 do RP2350 tem FPU de precisao simples).
 *
 *   Primo (analogica, ch1/ch2)  -> equalizacao da ficha -> passa-altas LR4 em fc ------------+
 *                                                                                          soma -> passa-altas de 25 Hz -> clamp 24 bits -> medidor
 *   MEMS (PDM, ch3/ch4)         -> ganho digital (G - 12 dB) -> passa-baixas LR4 em fc ------+
 *
 * LR4 = dois biquads Butterworth de 2a ordem em cascata (Linkwitz-Riley de 4a ordem): as duas vias somam com resposta plana
 * (passa-tudo de 2a ordem) e fase coerente, se as duas chegarem com o mesmo atraso e a mesma polaridade (delay_mems abaixo).
 * Todos os coeficientes saem de formulas (bilinear transform) em dsp2_init(); nenhuma funcao aloca memoria.
 * Escala: 2^23 = fundo de escala; as entradas sao as palavras de 32 bits do TDM (24 bits justificados a esquerda). */
#ifndef DSP2_H
#define DSP2_H
#include <stdint.h>

#define DSP2_FS            48000.0f
#define DSP2_FC_HZ         150.0f          /* cruzamento LR4; ajuste final por medicao na Fase 2 */
#define DSP2_HP_HZ         25.0f           /* passa-altas (manuseio e fole) */
#define DSP2_PRIMO_HP_HZ   300.0f          /* a Primo cai como um passa-altas de 1a ordem em ~300 Hz (ficha: -11 dB a 100 Hz, -14 a 60 Hz) */
#define DSP2_PRIMO_LF_HZ   40.0f           /* limite da equalizacao (ganho maximo = 300/40 = 17,5 dB em baixa frequencia) */
#define DSP2_PRIMO_TOP_HZ  13000.0f        /* realce da ficha em 10-15 kHz (+5 dB), cortado por um peaking */
#define DSP2_PRIMO_TOP_DB  (-4.0f)
#define DSP2_PRIMO_TOP_Q   1.0f
#define DSP2_DELAY_MAX     8               /* atraso de alinhamento (amostras) para a via do MEMS */
#define DSP2_METER_N       11
#define DSP2_CLIP_THR      8292583         /* -0,1 dBFS */
#define DSP2_SAT_MS        2000
#define DSP2_MUTE_MS       50

typedef struct { float b0, b1, b2, a1, a2, z1, z2; } biq_t;      /* forma transposta II */

typedef struct {
    biq_t primo_eq[2];                    /* 1a ordem (como biquad) + peaking */
    biq_t primo_hp[2];                    /* LR4 passa-altas: 2 biquads */
    biq_t mems_lp[2];                     /* LR4 passa-baixas: 2 biquads */
    biq_t hp25[2];                        /* passa-altas de 25 Hz: Butterworth de 2a ordem + 1a ordem (como biquad) */
    float dly[DSP2_DELAY_MAX + 1];
} dsp2_chan_t;

typedef struct {
    dsp2_chan_t ch[2];
    float mems_gain;                      /* linear = 10^((G - 12) / 20) */
    float mems_gain_target;
    int delay_mems;                       /* 0..DSP2_DELAY_MAX amostras de atraso na via do MEMS */
    float mems_sign;                      /* +1 ou -1 (polaridade) */
    int32_t level;                        /* medidor */
    int32_t sat_ms;
    uint32_t t_ms;
    int32_t peak_ms_acc;                  /* pico do bloco corrente */
    int32_t mute_ms_left;
    int clipped_blk;
} dsp2_t;

void dsp2_init(dsp2_t *d, int gain_idx);
void dsp2_set_gain_idx(dsp2_t *d, int gain_idx);          /* alvo do ganho digital do MEMS; o PGA do conversor e escrito a parte (adc3120) */
/* um quadro: s[0..3] = ch1 Primo L, ch2 Primo R, ch3 MEMS L, ch4 MEMS R (palavras de 32 bits do TDM, 24 bits em cima).
 * Devolve L e R em int32 de 24 bits. */
void dsp2_frame(dsp2_t *d, const int32_t s[4], int32_t *out_l, int32_t *out_r);
/* medidor (chamar 1 vez por ms com a mascara de LEDs desejada: bits 0..10 medidor, 11 SAT) */
uint16_t dsp2_meter_ms(dsp2_t *d);

/* coeficientes (exportados para o teste no PC) */
void dsp2_design_hp2(biq_t *b, float fc, float q);        /* passa-altas de 2a ordem */
void dsp2_design_lp2(biq_t *b, float fc, float q);
void dsp2_design_shelf_eq(biq_t *b, float f_zero, float f_pole);  /* (s + wz)/(s + wp): ganho wz/wp em DC, 1 em alta frequencia */
void dsp2_design_hp1(biq_t *b, float fc);                 /* passa-altas de 1a ordem */
void dsp2_design_peaking(biq_t *b, float fc, float q, float gain_db);
float biq_run(biq_t *b, float x);
float dsp2_mag_db(const biq_t *b, int n, float f);        /* |H| de n biquads em cascata, em dB */
#endif
