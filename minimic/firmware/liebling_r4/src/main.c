/* Liebling (R4MIC) F4: duas construcoes do mesmo programa (CMake: LIEBLING_TARGET).
 *
 *   board  (padrao): RP2350A a 153,6 MHz.  O PIO gera BCLK/FSYNC (mestre) e captura os 4 slots do TLV320ADC5120; o DSP de duas vias
 *                    (dsp2.c) mistura Primo + MEMS em L e R; USB UAC1 (uac1.c); LEDs e botoes (ui.c, igual a V1); I2C para o ganho.
 *   pico2  (LIEBLING_TEST_TONE): Raspberry Pi Pico 2 SEM sensor: um tom em cada canal (L = 440 Hz, R = 880 Hz, -18 dBFS) pelo
 *                    mesmo UAC1.  So serve para o J testar o USB em celulares antes de qualquer placa.  O LED da Pico 2 (GPIO25)
 *                    acende quando o host abre o fluxo.
 *
 * Errata: E4 (o nucleo 1 nunca dorme), E5/E8 (DMA, ver tdm.c), E9 (GPIO, ver ui.c), E12 (clk_sys >= 1,1 x clk_usb). */
#include <math.h>
#include <string.h>
#include "pico/stdlib.h"
#include "config_pins.h"
#include "uac1.h"

#if LIEBLING_TEST_TONE
/* ------------------------------------------------------------------ Pico 2: tom de teste */
#define TONE_L_HZ   440.0f
#define TONE_R_HZ   880.0f
#define TONE_AMP    (8388607.0f * 0.126f)     /* -18 dBFS */

int main(void)
{
    gpio_init(25);
    gpio_set_dir(25, GPIO_OUT);
    uac1_init();
    float pl = 0.0f, pr = 0.0f;
    const float dl = 2.0f * 3.14159265f * TONE_L_HZ / (float)AUDIO_SAMPLE_RATE, dr = 2.0f * 3.14159265f * TONE_R_HZ / (float)AUDIO_SAMPLE_RATE;
    uint64_t made = 0;
    const uint64_t t0 = time_us_64();
    for (;;) {
        uac1_task();
        gpio_put(25, uac1_streaming());
        /* amostras devidas pelo relogio de 1 MHz do chip (cristal de 12 MHz): 48 por ms */
        const uint64_t due = ((time_us_64() - t0) * AUDIO_SAMPLE_RATE) / 1000000u;
        uint32_t n = (uint32_t)(due - made);
        if (n > 96) { made = due - 96; n = 96; }
        if (!n) continue;
        int32_t l[96], r[96];
        for (uint32_t i = 0; i < n; i++) {
            l[i] = (int32_t)(TONE_AMP * sinf(pl));
            r[i] = (int32_t)(TONE_AMP * sinf(pr));
            pl += dl; if (pl > 6.2831853f) pl -= 6.2831853f;
            pr += dr; if (pr > 6.2831853f) pr -= 6.2831853f;
        }
        uac1_push(l, r, n);
        made += n;
    }
}

#else
/* ------------------------------------------------------------------ placa R4MIC */
#include "pico/multicore.h"
#include "hardware/clocks.h"
#include "hardware/vreg.h"
#include "hardware/sync.h"
#include "adc3120.h"
#include "dsp2.h"
#include "store.h"
#include "tdm.h"
#include "ui.h"

/* pedido de gravacao do ganho: 0x80 | indice (o nucleo 0 escreve, o nucleo 1 limpa); o apagamento da flash (~45 ms) bloqueia so o nucleo 1 */
static volatile uint8_t save_req;

static void core1_main(void)
{
    for (;;) {                                  /* E4: nunca __wfi/__wfe neste nucleo */
        const uint8_t r = save_req;
        if (r & 0x80) {
            store_save(r & 0x7F);
            save_req = 0;
        }
    }
}

static dsp2_t dsp;

int main(void)
{
    /* clock: 12 MHz * 128 = VCO 1536 MHz, /5 /2 = 153,6 MHz; BCLK = clk_sys / 25 */
    vreg_set_voltage(VREG_VOLTAGE_1_15);
    sleep_ms(2);
    set_sys_clock_pll(1536u * 1000000u, 5, 2);

    uint8_t gain = GAIN_DEFAULT_IDX;
    if (!store_load(&gain) || gain >= GAIN_STEPS) gain = GAIN_DEFAULT_IDX;

    ui_init(gain);
    dsp2_init(&dsp, gain);
    uac1_init();
    multicore_launch_core1(core1_main);
    tdm_start();                                /* o conversor so aceita configurar o PLL com BCLK/FSYNC correndo */
    sleep_ms(2);
    const bool adc_ok = adc_init(gain);         /* se falhar, o medidor pisca o SAT azul e a saida fica muda */

    int32_t l[64], r[64];
    uint32_t ms_acc = 0;
    uint8_t last_gain = gain;
    for (;;) {
        uac1_task();
        int32_t s[4];
        uint32_t n = 0;
        while (n < 64 && tdm_read_frame(s)) {
            int32_t a, b;
            dsp2_frame(&dsp, s, &a, &b);
            l[n] = dsp.mute_ms_left > 0 || !adc_ok ? 0 : a;     /* mudo de 50 ms no arranque (SPEC R3MIC 10-7) */
            r[n] = dsp.mute_ms_left > 0 || !adc_ok ? 0 : b;
            n++;
            if (++ms_acc >= 48) {               /* 1 ms = 48 quadros */
                ms_acc = 0;
                uint16_t leds = dsp2_meter_ms(&dsp);
                if (!adc_ok) leds = ((dsp.t_ms / 125) & 1) ? (1u << 11) : 0;
                ui_gain_bar_enable(dsp.mute_ms_left == 0);
                const uint8_t g = ui_tick_1ms(leds);
                if (g != last_gain) {            /* botoes: PGA da Primo no conversor + ganho digital do MEMS */
                    last_gain = g;
                    dsp2_set_gain_idx(&dsp, g);
                    if (adc_ok) adc_set_gain_idx(g);
                }
                uint8_t sg;
                if (ui_save_pending(&sg) && !save_req) save_req = 0x80 | sg;
            }
        }
        if (n) uac1_push(l, r, n);
    }
}
#endif
