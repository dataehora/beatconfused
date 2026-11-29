#ifndef TDM_H
#define TDM_H
#include <stdint.h>
#include <stdbool.h>

/* inicia o clock (BCLK/FSYNC) e a captura; o DMA enche um anel de TDM_BUF_FRAMES quadros (4 palavras de 32 bits cada) */
void tdm_start(void);
/* proximo quadro disponivel (4 palavras); false se nao ha. Reajusta sozinho se o anel foi ultrapassado. */
bool tdm_read_frame(int32_t s[4]);
uint32_t tdm_overruns(void);
#endif
