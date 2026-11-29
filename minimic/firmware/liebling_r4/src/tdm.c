/* Liebling (R4MIC) F4: TDM (PIO + DMA).  SM0 gera BCLK/FSYNC, SM1 captura o SDOUT; um canal de DMA em modo sem fim leva as palavras
 * do FIFO de recepcao para um anel de 4 KB (256 quadros).  Errata E5/E8 (DMA): sem CHAIN_TO nem ABORT, um unico canal. */
#include <string.h>
#include "pico/stdlib.h"
#include "hardware/pio.h"
#include "hardware/dma.h"
#include "hardware/clocks.h"
#include "config_pins.h"
#include "tdm.h"
#include "tdm.pio.h"

/* os literais do tdm.pio */
_Static_assert(PIN_TDM_BCLK == 12 && PIN_TDM_FSYNC == 13 && PIN_TDM_SDOUT == 14, "tdm.pio usa GPIO12/13/14");
_Static_assert(TDM_BUF_FRAMES * TDM_SLOTS * 4 == 4096, "anel de DMA de 4 KB (ring de 12 bits)");

static uint32_t ring[TDM_BUF_FRAMES * TDM_SLOTS] __attribute__((aligned(4096)));
static int dma_ch;
static uint32_t tail_frame;                    /* proximo quadro a ler (contador crescente) */
static uint32_t overruns;
static uint32_t skip_bits;                      /* TDM_BIT_OFFSET: aplicado como deslocamento de palavras (ver tdm_start) */

void tdm_start(void)
{
    const PIO pio = pio0;
    const uint off_clk = pio_add_program(pio, &tdm_clk_program);
    const uint off_rx = pio_add_program(pio, &tdm_rx_program);
    const uint sm_clk = 0, sm_rx = 1;
    tdm_clk_program_init(pio, sm_clk, off_clk, PIN_TDM_BCLK);
    tdm_rx_program_init(pio, sm_rx, off_rx, PIN_TDM_SDOUT);

    dma_ch = dma_claim_unused_channel(true);
    dma_channel_config c = dma_channel_get_default_config((uint)dma_ch);
    channel_config_set_transfer_data_size(&c, DMA_SIZE_32);
    channel_config_set_read_increment(&c, false);
    channel_config_set_write_increment(&c, true);
    channel_config_set_dreq(&c, pio_get_dreq(pio, sm_rx, false));
    channel_config_set_ring(&c, true, 12);                          /* escrita em anel de 4096 bytes */
    dma_channel_configure((uint)dma_ch, &c, ring, &pio->rxf[sm_rx], 1, false);
    /* RP2350: transferencia sem fim (modo ENDLESS), nunca zera o contador (E5/E8: sem encadeamento) */
    dma_channel_hw_addr((uint)dma_ch)->transfer_count = (DMA_CH0_TRANS_COUNT_MODE_VALUE_ENDLESS << DMA_CH0_TRANS_COUNT_MODE_LSB);
    dma_channel_start((uint)dma_ch);

    /* os dois SM partem juntos: o clock ja esta no periodo 0 quando o receptor espera o primeiro FSYNC */
    pio_enable_sm_mask_in_sync(pio, (1u << sm_clk) | (1u << sm_rx));
    tail_frame = 0;
    skip_bits = TDM_BIT_OFFSET;
    (void)skip_bits;
}

static uint32_t head_frame(void)
{
    const uint32_t wa = dma_channel_hw_addr((uint)dma_ch)->write_addr;
    return ((wa - (uint32_t)(uintptr_t)ring) & 4095u) / (TDM_SLOTS * 4);     /* indice do quadro que o DMA esta escrevendo (0..255) */
}

bool tdm_read_frame(int32_t s[4])
{
    static uint32_t last_head;
    static uint32_t total_head;
    const uint32_t h = head_frame();
    total_head += (h - last_head) & (TDM_BUF_FRAMES - 1);          /* contador crescente a partir do indice do anel */
    last_head = h;
    if (total_head - tail_frame > TDM_BUF_FRAMES - 8) {            /* ultrapassado: pula para perto da escrita */
        overruns++;
        tail_frame = total_head - 32;
    }
    if (tail_frame == total_head) return false;
    const uint32_t *w = &ring[(tail_frame & (TDM_BUF_FRAMES - 1)) * TDM_SLOTS];
    for (int i = 0; i < TDM_SLOTS; i++) s[i] = (int32_t)w[i];
    tail_frame++;
    return true;
}

uint32_t tdm_overruns(void) { return overruns; }
