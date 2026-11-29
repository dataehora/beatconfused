/* Liebling (R4MIC) F4: testes no PC do DSP de duas vias (o MESMO dsp2.c do firmware), do controle de fluxo do UAC1 e do registrador de ganho.
 *   powershell -File tools\host_test.ps1
 * Sai com codigo 1 se algum teste falhar. */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "dsp2.h"
#include "uac1_flow.h"
#include "uac1_vol.h"
#include "adc3120.h"
#include "usb_descriptors.h"
#include "config_pins.h"

static int fails;
#define CHECK(cond, ...) do { if (!(cond)) { fails++; printf("  FALHA: "); printf(__VA_ARGS__); printf("\n"); } } while (0)

static void cresp(const biq_t *b, int n, double f, double *re, double *im)
{
    const double w = 2.0 * 3.14159265358979323846 * f / 48000.0;
    double hr = 1.0, hi = 0.0;
    for (int i = 0; i < n; i++) {
        const double c1 = cos(w), s1 = -sin(w), c2 = cos(2 * w), s2 = -sin(2 * w);
        const double nr = b[i].b0 + b[i].b1 * c1 + b[i].b2 * c2, ni = b[i].b1 * s1 + b[i].b2 * s2;
        const double dr = 1.0 + b[i].a1 * c1 + b[i].a2 * c2, di = b[i].a1 * s1 + b[i].a2 * s2;
        const double den = dr * dr + di * di;
        const double qr = (nr * dr + ni * di) / den, qi = (ni * dr - nr * di) / den;
        const double r2 = hr * qr - hi * qi, i2 = hr * qi + hi * qr;
        hr = r2; hi = i2;
    }
    *re = hr; *im = hi;
}

static void test_crossover(void)
{
    printf("LR4 em %.0f Hz: soma das duas vias\n", DSP2_FC_HZ);
    biq_t hp[2], lp[2];
    dsp2_design_hp2(&hp[0], DSP2_FC_HZ, 0.70710678f); hp[1] = hp[0];
    dsp2_design_lp2(&lp[0], DSP2_FC_HZ, 0.70710678f); lp[1] = lp[0];
    double worst = 0;
    for (double f = 20; f < 20000; f *= 1.05) {
        double hr, hi, lr, li;
        cresp(hp, 2, f, &hr, &hi);
        cresp(lp, 2, f, &lr, &li);
        const double db = 20 * log10(hypot(hr + lr, hi + li));
        if (fabs(db) > worst) worst = fabs(db);
    }
    printf("  desvio maximo de |LP + HP| de 20 Hz a 20 kHz: %.4f dB\n", worst);
    CHECK(worst < 0.05, "a soma deveria ser plana (passa-tudo): %.4f dB", worst);
    double hr, hi, lr, li;
    cresp(hp, 2, DSP2_FC_HZ, &hr, &hi);
    cresp(lp, 2, DSP2_FC_HZ, &lr, &li);
    printf("  cada via em fc: %.2f dB (LR4: -6 dB)\n", 20 * log10(hypot(hr, hi)));
    CHECK(fabs(20 * log10(hypot(hr, hi)) + 6.02) < 0.1, "-6 dB em fc");
}

static void test_primo_eq(void)
{
    printf("EQ da Primo contra a capsula (passa-altas de 1a ordem em %.0f Hz)\n", DSP2_PRIMO_HP_HZ);
    biq_t cap, eq[2];
    dsp2_design_hp1(&cap, DSP2_PRIMO_HP_HZ);
    dsp2_design_shelf_eq(&eq[0], DSP2_PRIMO_HP_HZ, DSP2_PRIMO_LF_HZ);
    dsp2_design_peaking(&eq[1], DSP2_PRIMO_TOP_HZ, DSP2_PRIMO_TOP_Q, DSP2_PRIMO_TOP_DB);
    const double fs[] = { 100, 150, 200, 300, 500, 1000, 3000, 8000 };      /* acima de 3 kHz: o realce da ficha nao esta no modelo da capsula */
    for (unsigned i = 0; i < sizeof fs / sizeof *fs; i++) {
        const float f = (float)fs[i];
        const float tot = dsp2_mag_db(&cap, 1, f) + dsp2_mag_db(eq, 2, f);
        printf("  %5.0f Hz: capsula %6.2f dB, EQ %+6.2f dB, soma %+5.2f dB\n", f, dsp2_mag_db(&cap, 1, f), dsp2_mag_db(eq, 2, f), tot);
        CHECK(f > 3000.0f || fabsf(tot) < 1.0f, "capsula + EQ deveria ficar plana em %.0f Hz: %.2f dB", f, tot);
    }
    /* a ficha: -11 dB a 100 Hz e -14 dB a 60 Hz em relacao a 1 kHz */
    const float a100 = dsp2_mag_db(&cap, 1, 100) - dsp2_mag_db(&cap, 1, 1000), a60 = dsp2_mag_db(&cap, 1, 60) - dsp2_mag_db(&cap, 1, 1000);
    printf("  modelo da capsula: %.1f dB a 100 Hz, %.1f dB a 60 Hz (ficha, lido do grafico: -11 e -14)\n", a100, a60);
    CHECK(fabsf(a100 + 11.0f) < 2.0f && fabsf(a60 + 14.0f) < 2.5f, "modelo da capsula longe da ficha");
}

static void test_hp25(void)
{
    biq_t h[1];
    dsp2_design_hp2(&h[0], DSP2_HP_HZ, 0.70710678f);
    const float a25 = dsp2_mag_db(h, 1, 25), a100 = dsp2_mag_db(h, 1, 100), a41 = dsp2_mag_db(h, 1, 41);
    printf("passa-altas de %.0f Hz (Butterworth de 2a ordem, R5MIC): %.2f dB a 25 Hz, %.2f dB a 41 Hz (E1 do bayan), %.2f dB a 100 Hz\n", DSP2_HP_HZ, a25, a41, a100);
    CHECK(fabsf(a25 + 3.01f) < 0.1f, "-3 dB em 25 Hz");
    CHECK(a41 > -0.8f && a41 < -0.4f, "a E1 (41 Hz) perde so ~0,6 dB: %.2f", a41);
    CHECK(a100 > -0.1f, "100 Hz quase intacto");
}

/* chama o dsp2 de ponta a ponta.  mask: bit 0 = vias Primo (passam antes pelo modelo da capsula: passa-altas de 1a ordem em 300 Hz),
 * bit 1 = vias MEMS.  A entrada e limitada a +-(2^23 - 1) como o conversor faria. */
static float run_tone(float f, float amp, int idx, int mask, float *peak_out)
{
    dsp2_t d;
    dsp2_init(&d, idx);
    d.mute_ms_left = 0;
    biq_t cap[2];
    dsp2_design_hp1(&cap[0], DSP2_PRIMO_HP_HZ);
    cap[1] = cap[0];
    double ph = 0, acc = 0;
    long n = 0;
    float pk = 0;
    const long N = 48000 * 2;
    for (long k = 0; k < N; k++) {
        double v = amp * 8388607.0 * sin(ph);
        ph += 2 * 3.14159265358979323846 * f / 48000.0;
        if (v > 8388607.0) v = 8388607.0;
        if (v < -8388607.0) v = -8388607.0;
        const int32_t xm = (mask & 2) ? ((int32_t)v) * 256 : 0;
        int32_t xp[2] = { 0, 0 };
        if (mask & 1) for (int c = 0; c < 2; c++) xp[c] = ((int32_t)biq_run(&cap[c], (float)v)) * 256;
        const int32_t s[4] = { xp[0], xp[1], xm, xm };
        int32_t l, r;
        dsp2_frame(&d, s, &l, &r);
        if (k > 48000) { acc += (double)l * l; n++; if (fabsf((float)l) > pk) pk = fabsf((float)l); }
    }
    if (peak_out) *peak_out = pk;
    const double rms_in = amp * 8388607.0 / sqrt(2.0);
    return (float)(20 * log10(sqrt(acc / n) / rms_in + 1e-12));
}

static void test_end_to_end(void)
{
    puts("dsp2_frame de ponta a ponta (Primo pelo modelo da capsula + MEMS, ganho padrao = vias no mesmo nivel acustico):");
    const float fs[] = { 60, 150, 300, 1000, 5000 };
    for (int i = 0; i < 5; i++) {
        const float db = run_tone(fs[i], 0.1f, GAIN_DEFAULT_IDX, 3, NULL);
        printf("  %5.0f Hz: ganho total %+.2f dB (esperado ~ 0 dB; abaixo de ~100 Hz a Primo ja nao conta)\n", fs[i], db);
        CHECK(fs[i] < 100.0f || fabsf(db) < 1.0f, "ganho total em %.0f Hz fora de +-1 dB: %.2f", fs[i], db);
    }
    float pk;
    run_tone(1000, 2.0f, GAIN_DEFAULT_IDX, 3, &pk);       /* sobrecarga: clamp em +-(2^23 - 1) */
    printf("  sobrecarga: pico de saida %.0f (maximo 8388607)\n", pk);
    CHECK(pk <= 8388607.0f && pk > 4000000.0f, "clamp de 24 bits");
    /* ganho digital do MEMS: so a via MEMS, em 60 Hz (so passa-baixas e passa-altas de 25 Hz) */
    const float g0 = run_tone(60, 0.01f, 0, 2, NULL), g8 = run_tone(60, 0.01f, 8, 2, NULL), g28 = run_tone(60, 0.01f, 28, 2, NULL);   /* 0,01 x 31,6 (+30 dB) = 0,32: sem clamp */
    printf("  so MEMS a 60 Hz: idx 0 -> %+.1f dB, idx 8 -> %+.1f dB, idx 28 -> %+.1f dB (esperado -12, 0, +30 mais o filtro)\n", g0, g8, g28);
    CHECK(fabsf((g8 - g0) - 12.0f) < 0.5f && fabsf((g28 - g8) - 30.0f) < 0.5f, "o ganho do MEMS deve ser G - 12 dB (12 dB e 30 dB de diferenca)");
    /* so a Primo a 1 kHz: o PGA e analogico, entao o ganho digital nao mexe nela */
    const float p0 = run_tone(1000, 0.05f, 0, 1, NULL), p28 = run_tone(1000, 0.05f, 28, 1, NULL);
    CHECK(fabsf(p28 - p0) < 0.3f, "a via Primo nao deveria depender do indice no DSP (o ganho dela e do PGA)");
}

static void test_meter(void)
{
    dsp2_t d;
    dsp2_init(&d, 8);
    uint16_t m = 0;
    for (int i = 0; i < DSP2_MUTE_MS; i++) m = dsp2_meter_ms(&d);
    CHECK(m == 0, "medidor apagado durante o mudo de 50 ms");
    d.peak_ms_acc = 600000;                              /* ~ -23 dBFS */
    m = dsp2_meter_ms(&d);
    printf("medidor a 600000 (%.1f dBFS): mascara 0x%03X\n", 20 * log10(600000.0 / 8388608.0), m);
    CHECK(m == 0x00F, "4 LEDs a -23 dBFS (limiares -42, -36, -30, -24)");
    d.peak_ms_acc = 8388607;
    m = dsp2_meter_ms(&d);
    CHECK((m & (1u << 11)) || (m & 0x7FF) == 0x7FF, "SAT ou barra cheia a 0 dBFS");
    for (int i = 0; i < 100; i++) m = dsp2_meter_ms(&d);
    CHECK(d.sat_ms > 0, "SAT segura 2 s");
}

static void test_flow_and_regs(void)
{
    printf("controle de fluxo UAC1 (quadros no FIFO -> quadros no pacote)\n");
    const uint32_t lv[] = { 0, 10, 46, 47, 48, 55, 56, 60, 70, 83, 84, 120, 300 };
    for (unsigned i = 0; i < sizeof lv / sizeof *lv; i++) printf("  %3u -> %u\n", lv[i], uac1_flow_frames(lv[i]));
    CHECK(uac1_flow_frames(70) == 48 && uac1_flow_frames(84) == 49 && uac1_flow_frames(55) == 47 && uac1_flow_frames(10) == 10 && uac1_flow_frames(0) == 0,
          "tamanhos de pacote");
    /* simulacao: produtor a 48,000 kHz (o nosso relogio), consumidor a 1 kHz (host); com um erro de +-100 ppm o FIFO nao deriva */
    for (int ppm = -100; ppm <= 100; ppm += 100) {
        double fifo = 70;
        const double rate = 48.0 * (1 + ppm * 1e-6);              /* quadros por ms produzidos */
        uint32_t lo = 9999, hi = 0;
        for (int ms = 0; ms < 120000; ms++) {                       /* 2 minutos */
            fifo += rate;
            const uint32_t n = uac1_flow_frames((uint32_t)fifo);
            fifo -= n;
            if (ms > 2000) { if ((uint32_t)fifo < lo) lo = (uint32_t)fifo; if ((uint32_t)fifo > hi) hi = (uint32_t)fifo; }
        }
        printf("  %+4d ppm: FIFO entre %u e %u quadros em 2 min\n", ppm, lo, hi);
        CHECK(lo >= 6 && hi <= 40, "FIFO derivou com %d ppm (residuo depois do pacote)", ppm);
    }
    CHECK(adc_gain_reg(0) == 0x00 && adc_gain_reg(8) == 0x30 && adc_gain_reg(28) == 0xA8, "registrador de ganho: 0 dB, +12 dB (0x30), +42 dB (0xA8)");
#if LIEBLING_FEATURE_UNIT
    CHECK(UAC1_FUNCTION_LEN == 101 && CONFIG_TOTAL_LEN == 118 && UAC1_AC_CS_LEN == 40, "descritor UAC1 com Unidade de Funcao: 101 / 118 bytes");
    puts("descritor UAC1 COM Feature Unit: funcao 101 B, configuracao 118 B");
#else
    CHECK(UAC1_FUNCTION_LEN == 91 && CONFIG_TOTAL_LEN == 108 && UAC1_AC_CS_LEN == 30, "descritor UAC1 sem Unidade de Funcao: 91 / 108 bytes");
    puts("descritor UAC1 SEM Feature Unit: funcao 91 B, configuracao 108 B");
#endif
}

static void test_vol(void)
{
    puts("volume/mudo do host (Unidade de Funcao): ganho digital de saida");
    CHECK(uac1_vol_gain(0, false) == 1.0f, "0 dB = ganho 1");
    CHECK(uac1_vol_gain(0, true) == 0.0f, "mudo = 0");
    CHECK(uac1_vol_gain(UAC1_VOL_MIN, false) == 0.0f, "no minimo, mudo");
    CHECK(fabsf(uac1_vol_gain(-6 * 256, false) - 0.5012f) < 0.001f, "-6 dB = 0,501");
    CHECK(fabsf(uac1_vol_gain(-20 * 256, false) - 0.1f) < 0.001f, "-20 dB = 0,1");
    CHECK(uac1_vol_clamp(-99999) == UAC1_VOL_MIN && uac1_vol_clamp(5000) == UAC1_VOL_MAX && uac1_vol_clamp(-256) == -256, "clamp de -60 a 0 dB");
    CHECK(UAC1_VOL_RES == 256 && UAC1_VOL_MIN == -15360, "faixa publicada: -60 a 0 dB em passos de 1 dB");
}

int main(void)
{
    test_crossover();
    test_primo_eq();
    test_hp25();
    test_end_to_end();
    test_meter();
    test_flow_and_regs();
    test_vol();
    printf(fails ? "\n%d FALHA(S)\n" : "\nTODOS OS TESTES PASSARAM\n", fails);
    return fails ? 1 : 0;
}
