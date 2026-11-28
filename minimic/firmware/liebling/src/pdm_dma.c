/* Liebling (R3MIC) F2: PIO do PDM + DMA ping-pong em 64 KB (o anel do hardware vai so ate 32 KB).
 *
 * Errata RP2350 tratadas aqui:
 *   E5 e E8 (CHAIN_TO do DMA, ate o A4): so usamos transferencias de 8192 words (nunca de comprimento
 *      zero) e nunca ABORT em canal encadeado; cada canal e rearmado SEM gatilho na interrupcao do
 *      proprio canal, depois que o outro ja foi disparado pelo encadeamento.
 *   E4: o nucleo 1 nunca dorme (sem WFI/WFE): ver main.c. */
#include "hardware/pio.h"
#include "hardware/dma.h"
#include "hardware/irq.h"
#include "hardware/sync.h"
#include "pico/platform.h"
#include "pdm.pio.h"
#include "config_pins.h"
#include "pdm_dma.h"

static uint32_t pdm_buf[PDM_BUF_WORDS] __attribute__((aligned(4)));
static int dma_ch[2];
static volatile uint32_t halves_done;       /* metades completas (incrementa na IRQ) */
static uint32_t read_words;                 /* total de words ja entregues */
static volatile uint32_t overruns;

static void __not_in_flash_func(pdm_irq)(void)
{
    for (int i = 0; i < 2; i++) {
        if (dma_hw->ints0 & (1u << dma_ch[i])) {
            dma_hw->ints0 = 1u << dma_ch[i];
            dma_channel_set_write_addr(dma_ch[i], pdm_buf + i * PDM_HALF_WORDS, false);
            dma_channel_set_trans_count(dma_ch[i], PDM_HALF_WORDS, false);
            halves_done++;
        }
    }
}

void pdm_dma_start(void)
{
    PIO pio = pio0;
    const uint sm = 0;
    const uint off = pio_add_program(pio, &pdm_stereo_program);
    pdm_stereo_program_init(pio, sm, off, PIN_PDM_CLK, PIN_PDM_DATA, PDM_PIO_DIV);

    dma_ch[0] = dma_claim_unused_channel(true);
    dma_ch[1] = dma_claim_unused_channel(true);
    for (int i = 0; i < 2; i++) {
        dma_channel_config c = dma_channel_get_default_config(dma_ch[i]);
        channel_config_set_transfer_data_size(&c, DMA_SIZE_32);
        channel_config_set_read_increment(&c, false);
        channel_config_set_write_increment(&c, true);
        channel_config_set_dreq(&c, pio_get_dreq(pio, sm, false));
        channel_config_set_chain_to(&c, dma_ch[1 - i]);
        dma_channel_configure(dma_ch[i], &c, pdm_buf + i * PDM_HALF_WORDS, &pio->rxf[sm], PDM_HALF_WORDS, false);
        dma_channel_set_irq0_enabled(dma_ch[i], true);
    }
    irq_set_exclusive_handler(DMA_IRQ_0, pdm_irq);
    irq_set_enabled(DMA_IRQ_0, true);

    halves_done = 0;
    read_words = 0;
    dma_channel_start(dma_ch[0]);
    pio_sm_set_enabled(pio, sm, true);
}

static uint32_t written_words(void)
{
    uint32_t h1, h2, pos;
    do {
        h1 = halves_done;
        const int act = h1 & 1;
        pos = (uint32_t)((uint32_t *)dma_hw->ch[dma_ch[act]].write_addr - (pdm_buf + act * PDM_HALF_WORDS));
        h2 = halves_done;
    } while (h1 != h2);
    if (pos > PDM_HALF_WORDS) pos = PDM_HALF_WORDS;
    return h1 * PDM_HALF_WORDS + pos;
}

bool pdm_dma_read_block(uint32_t dst[DSP_BLOCK_WORDS])
{
    const uint32_t w = written_words();
    if (w - read_words < DSP_BLOCK_WORDS) return false;
    if (w - read_words > PDM_BUF_WORDS - DSP_BLOCK_WORDS) {     /* o DSP ficou atras mais de 85 ms */
        overruns++;
        read_words = w - DSP_BLOCK_WORDS;
    }
    const uint32_t i = read_words % PDM_BUF_WORDS;
    const uint32_t n1 = (PDM_BUF_WORDS - i < DSP_BLOCK_WORDS) ? PDM_BUF_WORDS - i : DSP_BLOCK_WORDS;
    for (uint32_t k = 0; k < n1; k++) dst[k] = pdm_buf[i + k];
    for (uint32_t k = n1; k < DSP_BLOCK_WORDS; k++) dst[k] = pdm_buf[k - n1];
    read_words += DSP_BLOCK_WORDS;
    return true;
}

uint32_t pdm_dma_overruns(void) { return overruns; }
