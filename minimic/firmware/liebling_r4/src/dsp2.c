/* Liebling (R4MIC) F4: DSP de duas vias (ver dsp2.h).  C puro, sem pico-sdk: compila no PC (test/host_test.c) e no M33. */
#include <math.h>
#include <string.h>
#include "dsp2.h"

#define PI_F 3.14159265358979323846f

static const int32_t meter_thr[DSP2_METER_N] = {66633, 132950, 265271, 529285, 838861, 1329505, 2107123, 2976390, 4204263, 5938679, 8292583};
#define SENSOR_THR 4939578                 /* -4,6 dBFS: o MEMS satura no PDM aqui (F1/F2); a Primo satura em 0 dBFS do conversor */

/* ---------------------------------------------------------------- biquads */
static void set_norm(biq_t *b, double b0, double b1, double b2, double a0, double a1, double a2)
{
    b->b0 = (float)(b0 / a0); b->b1 = (float)(b1 / a0); b->b2 = (float)(b2 / a0);
    b->a1 = (float)(a1 / a0); b->a2 = (float)(a2 / a0);
    b->z1 = b->z2 = 0.0f;
}

void dsp2_design_hp2(biq_t *b, float fc, float q)
{
    const double w = 2.0 * 3.14159265358979323846 * fc / DSP2_FS, c = cos(w), s = sin(w), al = s / (2.0 * q);
    set_norm(b, (1 + c) / 2, -(1 + c), (1 + c) / 2, 1 + al, -2 * c, 1 - al);
}

void dsp2_design_lp2(biq_t *b, float fc, float q)
{
    const double w = 2.0 * 3.14159265358979323846 * fc / DSP2_FS, c = cos(w), s = sin(w), al = s / (2.0 * q);
    set_norm(b, (1 - c) / 2, 1 - c, (1 - c) / 2, 1 + al, -2 * c, 1 - al);
}

void dsp2_design_hp1(biq_t *b, float fc)
{
    const double k = tan(3.14159265358979323846 * fc / DSP2_FS);
    set_norm(b, 1.0, -1.0, 0.0, 1.0 + k, k - 1.0, 0.0);      /* (1 - z^-1) / ((1 + k) + (k - 1) z^-1) */
}

/* (s + wz) / (s + wp) por bilinear: ganho wz/wp em DC, 1 em alta frequencia */
void dsp2_design_shelf_eq(biq_t *b, float f_zero, float f_pole)
{
    const double kz = tan(3.14159265358979323846 * f_zero / DSP2_FS), kp = tan(3.14159265358979323846 * f_pole / DSP2_FS);
    /* s -> (1 - z^-1)/(1 + z^-1) / k0 ; usamos a forma normalizada em k (s = (1/k0)(1-z^-1)/(1+z^-1), wz -> kz, wp -> kp com k0 = 1) */
    set_norm(b, 1.0 + kz, kz - 1.0, 0.0, 1.0 + kp, kp - 1.0, 0.0);
}

void dsp2_design_peaking(biq_t *b, float fc, float q, float gain_db)
{
    const double A = pow(10.0, gain_db / 40.0), w = 2.0 * 3.14159265358979323846 * fc / DSP2_FS, c = cos(w), s = sin(w), al = s / (2.0 * q);
    set_norm(b, 1 + al * A, -2 * c, 1 - al * A, 1 + al / A, -2 * c, 1 - al / A);
}

float biq_run(biq_t *b, float x)
{
    const float y = b->b0 * x + b->z1;
    b->z1 = b->b1 * x - b->a1 * y + b->z2;
    b->z2 = b->b2 * x - b->a2 * y;
    return y;
}

float dsp2_mag_db(const biq_t *b, int n, float f)
{
    const double w = 2.0 * 3.14159265358979323846 * f / DSP2_FS;
    const double cr = cos(w), ci = -sin(w), c2r = cos(2 * w), c2i = -sin(2 * w);
    double mag = 1.0;
    for (int i = 0; i < n; i++) {
        const double nr = b[i].b0 + b[i].b1 * cr + b[i].b2 * c2r, ni = b[i].b1 * ci + b[i].b2 * c2i;
        const double dr = 1.0 + b[i].a1 * cr + b[i].a2 * c2r, di = b[i].a1 * ci + b[i].a2 * c2i;
        mag *= sqrt((nr * nr + ni * ni) / (dr * dr + di * di));
    }
    return (float)(20.0 * log10(mag));
}

/* ---------------------------------------------------------------- init e ganho */
static float gain_lin(int idx) { return powf(10.0f, ((float)idx * 1.5f - 12.0f) / 20.0f); }

void dsp2_init(dsp2_t *d, int gain_idx)
{
    memset(d, 0, sizeof *d);
    for (int c = 0; c < 2; c++) {
        dsp2_chan_t *h = &d->ch[c];
        dsp2_design_shelf_eq(&h->primo_eq[0], DSP2_PRIMO_HP_HZ, DSP2_PRIMO_LF_HZ);
        dsp2_design_peaking(&h->primo_eq[1], DSP2_PRIMO_TOP_HZ, DSP2_PRIMO_TOP_Q, DSP2_PRIMO_TOP_DB);
        dsp2_design_hp2(&h->primo_hp[0], DSP2_FC_HZ, 0.70710678f);
        dsp2_design_hp2(&h->primo_hp[1], DSP2_FC_HZ, 0.70710678f);
        dsp2_design_lp2(&h->mems_lp[0], DSP2_FC_HZ, 0.70710678f);
        dsp2_design_lp2(&h->mems_lp[1], DSP2_FC_HZ, 0.70710678f);
        dsp2_design_hp2(&h->hp25[0], DSP2_HP_HZ, 0.70710678f);
        dsp2_design_hp1(&h->hp25[1], DSP2_HP_HZ);
    }
    d->mems_sign = 1.0f;
    d->delay_mems = 0;
    d->mems_gain_target = d->mems_gain = gain_lin(gain_idx);
    d->mute_ms_left = DSP2_MUTE_MS;
}

void dsp2_set_gain_idx(dsp2_t *d, int gain_idx) { d->mems_gain_target = gain_lin(gain_idx); }

/* ---------------------------------------------------------------- um quadro */
static int32_t clamp24(float v, int *clipped)
{
    if (v > 8388607.0f) { *clipped = 1; return 8388607; }
    if (v < -8388607.0f) { *clipped = 1; return -8388607; }
    return (int32_t)lrintf(v);
}

void dsp2_frame(dsp2_t *d, const int32_t s[4], int32_t *out_l, int32_t *out_r)
{
    /* rampa do ganho digital do MEMS: ~ 1 ms de constante de tempo, sem degrau */
    d->mems_gain += (d->mems_gain_target - d->mems_gain) * (1.0f / 48.0f);
    int32_t pk = 0;
    int32_t outv[2];
    for (int c = 0; c < 2; c++) {
        dsp2_chan_t *h = &d->ch[c];
        float p = (float)(s[c] >> 8);                         /* Primo: 24 bits */
        p = biq_run(&h->primo_eq[1], biq_run(&h->primo_eq[0], p));
        p = biq_run(&h->primo_hp[1], biq_run(&h->primo_hp[0], p));
        float m = (float)(s[2 + c] >> 8) * d->mems_gain * d->mems_sign;
        m = biq_run(&h->mems_lp[1], biq_run(&h->mems_lp[0], m));
        if (d->delay_mems > 0) {                              /* alinhamento fino: atraso inteiro na via do MEMS */
            memmove(&h->dly[1], &h->dly[0], (size_t)DSP2_DELAY_MAX * sizeof(float));
            h->dly[0] = m;
            m = h->dly[d->delay_mems];                         /* atraso de N amostras: dly[0] e a atual */
        }
        float y = p + m;
        y = biq_run(&h->hp25[1], biq_run(&h->hp25[0], y));
        int clipped = 0;
        outv[c] = clamp24(y, &clipped);
        if (clipped) d->clipped_blk = 1;
        const int32_t a = outv[c] < 0 ? -outv[c] : outv[c];
        if (a > pk) pk = a;
        const int32_t pa = s[c] >> 8, ma = s[2 + c] >> 8;           /* sensores antes do ganho */
        const int32_t apa = pa < 0 ? -pa : pa, ama = ma < 0 ? -ma : ma;
        if (apa >= 8388000 || ama >= SENSOR_THR) d->clipped_blk = 1;   /* ADC (0 dBFS) ou sensor MEMS saturando */
    }
    if (pk > d->peak_ms_acc) d->peak_ms_acc = pk;
    *out_l = outv[0];
    *out_r = outv[1];
}

/* ---------------------------------------------------------------- medidor, 1 passo por ms (igual ao da V1: dsp.c) */
#define BLINK_PERIOD_MS 125

uint16_t dsp2_meter_ms(dsp2_t *d)
{
    int32_t lvl = d->level;
    lvl = lvl - (lvl >> 9) - (lvl >> 11) + (lvl >> 13);
    if (d->peak_ms_acc > lvl) lvl = d->peak_ms_acc;
    d->level = lvl;
    const int ev = d->clipped_blk || d->peak_ms_acc >= DSP2_CLIP_THR;
    d->peak_ms_acc = 0;
    d->clipped_blk = 0;
    if (ev) d->sat_ms = DSP2_SAT_MS;
    else if (d->sat_ms > 0) d->sat_ms--;
    uint16_t mask = 0;
    for (int k = 0; k < DSP2_METER_N; k++)
        if (lvl >= meter_thr[k]) mask |= (uint16_t)(1u << k);
    if (d->sat_ms > 0) {
        const int on = (d->t_ms % BLINK_PERIOD_MS) < (BLINK_PERIOD_MS / 2 + 1);
        mask &= (uint16_t)~((1u << 9) | (1u << 10));
        if (on) mask |= (uint16_t)((1u << 9) | (1u << 10) | (1u << 11));
    }
    d->t_ms++;
    if (d->mute_ms_left > 0) { d->mute_ms_left--; return 0; }
    return mask;
}
