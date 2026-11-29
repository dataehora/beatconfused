/* Controle de fluxo do endpoint isocrono: quadros no FIFO -> quadros do proximo pacote de 1 ms (47, 48 ou 49).  Cabecalho puro, testado no PC. */
#ifndef UAC1_FLOW_H
#define UAC1_FLOW_H
#include <stdint.h>

#define UAC1_TARGET_FRAMES 70                           /* nivel (visto no SOF, depois da producao) de repouso: ~1,5 pacote; sobram ~22 depois de mandar 48 */

static inline uint32_t uac1_flow_frames(uint32_t fifo_frames)
{
    uint32_t n = 48;
    if (fifo_frames >= UAC1_TARGET_FRAMES + 14) n = 49;       /* sobra amostra: manda uma a mais */
    else if (fifo_frames < UAC1_TARGET_FRAMES - 14) n = 47;   /* esvaziando: manda uma a menos */
    if (n > fifo_frames) n = fifo_frames;
    return n;
}
#endif
