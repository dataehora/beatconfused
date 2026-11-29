#ifndef USB_DESCRIPTORS_H
#define USB_DESCRIPTORS_H
#include <stdint.h>

/* interfaces: 0 = AudioControl, 1 = AudioStreaming (alt 0 sem banda, alt 1 = 2 x 24 bits a 48 kHz) */
enum { ITF_NUM_AUDIO_CONTROL = 0, ITF_NUM_AUDIO_STREAMING, ITF_NUM_TOTAL };
#define EPNUM_AUDIO_IN        0x81

/* bytes da funcao de audio: da interface AC (0) ate o fim do descritor CS do endpoint (sem a IAD e sem o cabecalho da configuracao) */
#define UAC1_AC_LEN           (9 + 9 + 12 + 9)          /* std AC, cabecalho CS, terminal de entrada, terminal de saida */
#define UAC1_AS_LEN           (9 + 9 + 7 + 11 + 9 + 7)  /* std AS alt 0, alt 1, CS geral, formato tipo I, EP std (9 bytes), EP CS */
#define UAC1_FUNCTION_LEN     (UAC1_AC_LEN + UAC1_AS_LEN)
#define CONFIG_TOTAL_LEN      (9 + 8 + UAC1_FUNCTION_LEN)   /* configuracao + IAD + funcao = 108 */
#endif
