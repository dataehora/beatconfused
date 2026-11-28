/* Liebling (R3MIC, versao A) F2: RP2350A a 153,6 MHz, 2 nucleos, USB UAC2.
 *
 *   nucleo 1: PIO/DMA do PDM -> desentrelacar -> sinc^5 LUT -> meia-banda 192->96 kHz -> anel entre nucleos
 *             (+ gravacao do ganho em flash, com o programa em RAM)
 *   nucleo 0: anel -> meia-banda 96->48 -> compensacao -> DC -> ganho -> medidor -> USB + LEDs + botoes
 *
 * Errata: E4 (o nucleo 1 nunca dorme), E5/E8 (DMA, ver pdm_dma.c), E9 (GPIO, ver ui.c), E12 (clk_sys >= 1,1 x clk_usb).
 * NAO FOI COMPILADO: o pico-sdk nao esta instalado (depende do OK do J).  O DSP (dsp.c) compila para M33. */
#include <stdio.h>
#include <string.h>
#include "pico/stdlib.h"
#include "pico/multicore.h"
#include "hardware/clocks.h"
#include "hardware/vreg.h"
#include "hardware/sync.h"
#include "config_pins.h"
#include "dsp.h"
#include "pdm_dma.h"
#include "store.h"
#include "ui.h"
#include "usb_audio.h"

#define RING_N 32                                  /* 32 ms entre os nucleos */

typedef struct { int32_t a[DSP_FRONT_OUT], b[DSP_FRONT_OUT]; } blk_t;
static blk_t ring[RING_N];
static volatile uint32_t ring_head, ring_tail;     /* head: nucleo 1; tail: nucleo 0 */
static volatile uint32_t ring_overruns;

/* pedido de gravacao do ganho: 0x80 | indice (nucleo 0 escreve, nucleo 1 limpa) */
static volatile uint8_t save_req;

static dsp_front_t front;
static dsp_back_t back;

static void core1_main(void)
{
    uint32_t words[DSP_BLOCK_WORDS];
    int32_t a[DSP_FRONT_OUT], b[DSP_FRONT_OUT];

    dsp_front_init(&front);
    pdm_dma_start();                               /* a IRQ do DMA fica neste nucleo */
    for (;;) {                                     /* E4: nunca __wfi/__wfe aqui */
        while (pdm_dma_read_block(words)) {
            dsp_front_block(&front, words, a, b);
            if (ring_head - ring_tail >= RING_N) { ring_overruns++; continue; }
            blk_t *s = &ring[ring_head % RING_N];
            memcpy(s->a, a, sizeof a);
            memcpy(s->b, b, sizeof b);
            __dmb();
            ring_head++;
        }
        const uint8_t r = save_req;
        if (r & 0x80) {                            /* apagamento so aqui; os 85 ms de DMA cobrem os ~45 ms */
            store_save(r & 0x7F);
            save_req = 0;
        }
    }
}

int main(void)
{
    /* clock: 12 MHz * 128 = VCO 1536 MHz, /5 /2 = 153,6 MHz (2,4 % acima dos 150 MHz da ficha, aceito pelo J) */
    vreg_set_voltage(VREG_VOLTAGE_1_15);
    sleep_ms(2);
    set_sys_clock_pll(1536u * 1000000u, 5, 2);     /* VERIFICAR: ou definir PLL_SYS_* na placa */

    uint8_t gain = GAIN_DEFAULT_IDX;
    if (!store_load(&gain)) gain = GAIN_DEFAULT_IDX;

    ui_init(gain);
    dsp_back_init(&back, gain);
    usb_audio_init();
    multicore_launch_core1(core1_main);

    int32_t oa[DSP_BACK_OUT], ob[DSP_BACK_OUT];
    for (;;) {
        usb_audio_task();
        if (ring_tail == ring_head) continue;
        const blk_t *s = &ring[ring_tail % RING_N];
        dsp_back_block(&back, s->a, s->b, oa, ob);
        __dmb();
        ring_tail++;
        ui_gain_bar_enable(back.mute_ms_left == 0);     /* mudo de 50 ms: barra de ganho tambem apagada */

        /* o slot 0 do PDM e o sensor com LR no VDD */
#if PDM_SLOT0_IS_LEFT
        usb_audio_push(oa, ob);
#else
        usb_audio_push(ob, oa);
#endif
        back.gain_idx = ui_tick_1ms(back.leds);
        uint8_t g;
        if (ui_save_pending(&g) && !save_req) save_req = 0x80 | g;
    }
}
