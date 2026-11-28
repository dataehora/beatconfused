/* Liebling (R3MIC) F2: DSP em C puro.  Veja dsp.h.  Cada funcao tem o equivalente em
 * minimic/firmware/sim/chain.py (F1) e em sim/dsp_port.py (porte linha a linha usado no teste). */
#include <string.h>
#include "dsp.h"

#define HB2_C   (DSP_HB2_HIST / 2)
#define HB3_C   (DSP_HB3_HIST / 2)

/* ------------------------------------------------------------ desentrelacar */
void dsp_unshuffle(uint32_t w, uint16_t *a16, uint16_t *b16)
{
    uint32_t x = w, t;
    t = (x ^ (x >> 1)) & 0x22222222u; x ^= t ^ (t << 1);
    t = (x ^ (x >> 2)) & 0x0C0C0C0Cu; x ^= t ^ (t << 2);
    t = (x ^ (x >> 4)) & 0x00F000F0u; x ^= t ^ (t << 4);
    t = (x ^ (x >> 8)) & 0x0000FF00u; x ^= t ^ (t << 8);
    *a16 = (uint16_t)(x >> 16);
    *b16 = (uint16_t)(x & 0xFFFFu);
}

/* ------------------------------------------------------------ frente */
void dsp_front_init(dsp_front_t *f)
{
    memset(f, 0, sizeof *f);
}

static void hb2_run(int32_t *buf, int32_t out[DSP_FRONT_OUT])
{
    for (int m = 0; m < DSP_FRONT_OUT; m++) {
        const int32_t *p = buf + DSP_HB2_HIST + 2 * m - HB2_C;
        int64_t acc = (int64_t)dsp_hb2_center * p[0];
#pragma GCC unroll 6
        for (int j = 0; j < DSP_HB2_PAIRS; j++) {
            const int k = 2 * j + 1;
            const int32_t sum = p[-k] + p[k];       /* |sum| < 2^25: cabe em int32 -> um SMLAL por par */
            acc += (int64_t)dsp_hb2_k[j] * sum;
        }
        out[m] = (int32_t)((acc + (1 << (DSP_HB_QBITS - 1))) >> DSP_HB_QBITS);
    }
}

void dsp_front_block(dsp_front_t *f, const uint32_t words[DSP_BLOCK_WORDS],
                     int32_t out_a[DSP_FRONT_OUT], int32_t out_b[DSP_FRONT_OUT])
{
    uint8_t bytes[2][DSP_HIST_BYTES + 2 * DSP_BLOCK_WORDS];
    int32_t *out[2] = { out_a, out_b };

    memcpy(bytes[0], f->hist[0], DSP_HIST_BYTES);
    memcpy(bytes[1], f->hist[1], DSP_HIST_BYTES);
    for (int w = 0; w < DSP_BLOCK_WORDS; w++) {
        uint16_t a, b;
        dsp_unshuffle(words[w], &a, &b);
        bytes[0][DSP_HIST_BYTES + 2 * w]     = (uint8_t)(a >> 8);
        bytes[0][DSP_HIST_BYTES + 2 * w + 1] = (uint8_t)a;
        bytes[1][DSP_HIST_BYTES + 2 * w]     = (uint8_t)(b >> 8);
        bytes[1][DSP_HIST_BYTES + 2 * w + 1] = (uint8_t)b;
    }
    for (int ch = 0; ch < 2; ch++) {
        int32_t *x = f->hb2_buf[ch] + DSP_HB2_HIST;          /* 192 saidas do sinc */
        for (int n = 0; n < DSP_BLOCK_WORDS; n++) {
            const uint8_t *p = &bytes[ch][DSP_HIST_BYTES + 2 * n + 1];
            int32_t y = 0;
#pragma GCC unroll 10
            for (int m = 0; m < DSP_SINC_LOOKUPS; m++)
                y += dsp_sinc_T[m][p[-m]];
            x[n] = y;
        }
        memcpy(f->hist[ch], &bytes[ch][2 * DSP_BLOCK_WORDS], DSP_HIST_BYTES);
        hb2_run(f->hb2_buf[ch], out[ch]);
        memmove(f->hb2_buf[ch], f->hb2_buf[ch] + DSP_BLOCK_WORDS, DSP_HB2_HIST * sizeof(int32_t));
    }
}

/* ------------------------------------------------------------ tras */
void dsp_back_init(dsp_back_t *b, uint8_t gain_idx)
{
    memset(b, 0, sizeof *b);
    b->gain_idx = gain_idx;
    b->gain_cur = dsp_gain_tab[gain_idx];
    b->mute_ms_left = DSP_MUTE_MS;
}

void dsp_hb3_block(dsp_chan_t *c, const int32_t in[DSP_FRONT_OUT], int32_t out[DSP_BACK_OUT])
{
    int32_t *buf = c->hb3_buf;
    memcpy(buf + DSP_HB3_HIST, in, DSP_FRONT_OUT * sizeof(int32_t));
    for (int m = 0; m < DSP_BACK_OUT; m++) {
        const int32_t *p = buf + DSP_HB3_HIST + 2 * m - HB3_C;
        int64_t acc = (int64_t)dsp_hb3_center * p[0];
#pragma GCC unroll 18
        for (int j = 0; j < DSP_HB3_PAIRS; j++) {
            const int k = 2 * j + 1;
            const int32_t sum = p[-k] + p[k];       /* |sum| < 2^25: cabe em int32 -> um SMLAL por par */
            acc += (int64_t)dsp_hb3_k[j] * sum;
        }
        out[m] = (int32_t)((acc + (1 << (DSP_HB_QBITS - 1))) >> DSP_HB_QBITS);
    }
    memmove(buf, buf + DSP_FRONT_OUT, DSP_HB3_HIST * sizeof(int32_t));
}

void dsp_comp_block(dsp_chan_t *c, int32_t x[DSP_BACK_OUT])
{
    int32_t x1 = c->comp_x1, x2 = c->comp_x2;
    for (int n = 0; n < DSP_BACK_OUT; n++) {
        const int32_t xn = x[n];
        int64_t acc = (int64_t)dsp_comp_q[0] * xn + (int64_t)dsp_comp_q[1] * x1 + (int64_t)dsp_comp_q[2] * x2;
        x[n] = (int32_t)((acc + (1 << (DSP_COMP_QBITS - 1))) >> DSP_COMP_QBITS);
        x2 = x1;
        x1 = xn;
    }
    c->comp_x1 = x1;
    c->comp_x2 = x2;
}

/* bloqueio de DC: dc += (d>>12) + (d>>13), 8 bits fracionarios (2.8 Hz a 48 kHz);
 * arranque rapido: nas primeiras 8192 amostras o deslocamento k = min(12, 1 + floor(log2(n+2))). */
void dsp_dc_block(dsp_chan_t *c, int32_t x[DSP_BACK_OUT])
{
    int64_t dc = c->dc;
    uint32_t n = c->dc_n;
    for (int i = 0; i < DSP_BACK_OUT; i++) {
        const int64_t diff = ((int64_t)x[i] << 8) - dc;
        if (n < 8192u) {
            int k = 32 - __builtin_clz(n + 2u);
            if (k > 12) k = 12;
            dc += diff >> k;
            n++;
        } else {
            dc += (diff >> 12) + (diff >> 13);
        }
        x[i] = (int32_t)(x[i] - (int32_t)(dc >> 8));
    }
    c->dc = dc;
    c->dc_n = n;
}

static inline int32_t iabs32(int32_t v) { return v < 0 ? -v : v; }

void dsp_gain_block(int64_t *gp, int32_t target_q24, const int32_t pre[2][DSP_BACK_OUT],
                    int32_t out[2][DSP_BACK_OUT], dsp_stats_t *st)
{
    int64_t g = *gp;
    int32_t pk_out = 0, pk_pre = 0, clipped = 0;
    for (int i = 0; i < DSP_BACK_OUT; i++) {
        const int64_t d = (int64_t)target_q24 - g;
        if (d > -(1 << 9) && d < (1 << 9)) g = target_q24;
        else g += d >> 9;
        for (int ch = 0; ch < 2; ch++) {
            const int32_t x = pre[ch][i];
            int64_t v = ((int64_t)x * (int32_t)g + (1 << (DSP_GAIN_Q - 1))) >> DSP_GAIN_Q;   /* g < 2^31: SMULL */
            if (v > DSP_MAXOUT)       { v = DSP_MAXOUT;  clipped = 1; }
            else if (v < -DSP_MAXOUT) { v = -DSP_MAXOUT; clipped = 1; }
            out[ch][i] = (int32_t)v;
            const int32_t a = iabs32((int32_t)v), p = iabs32(x);
            if (a > pk_out) pk_out = a;
            if (p > pk_pre) pk_pre = p;
        }
    }
    *gp = g;
    st->peak_out = pk_out;
    st->peak_pre = pk_pre;
    st->clipped = clipped;
}

#define SAT_MS          2000
#define BLINK_PERIOD_MS 125

uint16_t dsp_meter_step(dsp_meter_t *m, const dsp_stats_t *st)
{
    int32_t lvl = m->level;
    lvl = lvl - (lvl >> 9) - (lvl >> 11) + (lvl >> 13);
    if (st->peak_out > lvl) lvl = st->peak_out;
    m->level = lvl;

    const int ev = st->clipped || st->peak_out >= DSP_CLIP_THR || st->peak_pre >= DSP_SENSOR_THR;
    if (ev) m->sat_ms = SAT_MS;
    else if (m->sat_ms > 0) m->sat_ms--;

    uint16_t mask = 0;
    for (int k = 0; k < DSP_METER_N; k++)
        if (lvl >= dsp_meter_thr[k]) mask |= (uint16_t)(1u << k);
    if (m->sat_ms > 0) {
        const int on = (m->t_ms % BLINK_PERIOD_MS) < (BLINK_PERIOD_MS / 2 + 1);
        mask &= (uint16_t)~((1u << 9) | (1u << 10));
        if (on) mask |= (uint16_t)((1u << 9) | (1u << 10) | (1u << 11));
    }
    m->t_ms++;
    return mask;
}

void dsp_back_block(dsp_back_t *b, const int32_t in_a[DSP_FRONT_OUT], const int32_t in_b[DSP_FRONT_OUT],
                    int32_t out_a[DSP_BACK_OUT], int32_t out_b[DSP_BACK_OUT])
{
    int32_t x[2][DSP_BACK_OUT], y[2][DSP_BACK_OUT];
    dsp_stats_t st;

    dsp_hb3_block(&b->ch[0], in_a, x[0]);
    dsp_hb3_block(&b->ch[1], in_b, x[1]);
    for (int ch = 0; ch < 2; ch++) {
        dsp_comp_block(&b->ch[ch], x[ch]);
        dsp_dc_block(&b->ch[ch], x[ch]);
    }
    uint8_t gi = b->gain_idx;
    if (gi >= DSP_GAIN_N) gi = DSP_GAIN_N - 1;
    dsp_gain_block(&b->gain_cur, dsp_gain_tab[gi], (const int32_t (*)[DSP_BACK_OUT])x, y, &st);

    if (b->mute_ms_left > 0) {                     /* mudo de 50 ms: saida e medidor parados */
        b->mute_ms_left--;
        memset(out_a, 0, DSP_BACK_OUT * sizeof(int32_t));
        memset(out_b, 0, DSP_BACK_OUT * sizeof(int32_t));
        b->leds = 0;
        return;
    }
    memcpy(out_a, y[0], DSP_BACK_OUT * sizeof(int32_t));
    memcpy(out_b, y[1], DSP_BACK_OUT * sizeof(int32_t));
    b->leds = dsp_meter_step(&b->meter, &st);
}
