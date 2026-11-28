#ifndef PDM_DMA_H
#define PDM_DMA_H
#include <stdint.h>
#include <stdbool.h>
#include "dsp.h"

/* Chamar do NUCLEO 1 (o NVIC do DMA e por nucleo).  Liga o PIO e os dois canais de DMA. */
void pdm_dma_start(void);
/* Copia o proximo bloco de 192 words (1 ms) se ja houver; false se ainda nao. */
bool pdm_dma_read_block(uint32_t dst[DSP_BLOCK_WORDS]);
uint32_t pdm_dma_overruns(void);
#endif
