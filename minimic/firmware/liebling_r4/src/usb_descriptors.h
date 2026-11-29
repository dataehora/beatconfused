#ifndef USB_DESCRIPTORS_H
#define USB_DESCRIPTORS_H
#include <stdint.h>

/* LIEBLING_FEATURE_UNIT = 1: o descritor traz uma Unidade de Funcao (mudo + volume do host, so no canal mestre) entre o terminal de entrada
 * e o de saida (R5MIC); 0: sem unidade (R4MIC).  Definido pelo CMake (-DLIEBLING_FU=ON/OFF). */
#ifndef LIEBLING_FEATURE_UNIT
#define LIEBLING_FEATURE_UNIT 1
#endif

/* interfaces: 0 = AudioControl, 1 = AudioStreaming (alt 0 sem banda, alt 1 = 2 x 24 bits a 48 kHz) */
enum { ITF_NUM_AUDIO_CONTROL = 0, ITF_NUM_AUDIO_STREAMING, ITF_NUM_TOTAL };
#define EPNUM_AUDIO_IN        0x81

/* entidades (UAC1) */
#define UAC1_ID_INPUT         1
#define UAC1_ID_FEATURE       3
#define UAC1_ID_OUTPUT        2
#if LIEBLING_FEATURE_UNIT
#define UAC1_FU_LEN           10                        /* 7 + (2 canais + mestre) x 1 byte de controles */
#define UAC1_OUT_SOURCE_ID    UAC1_ID_FEATURE
#else
#define UAC1_FU_LEN           0
#define UAC1_OUT_SOURCE_ID    UAC1_ID_INPUT
#endif

/* bytes da funcao de audio: da interface AC (0) ate o fim do descritor CS do endpoint (sem a IAD e sem o cabecalho da configuracao) */
#define UAC1_AC_CS_LEN        (9 + 12 + UAC1_FU_LEN + 9)             /* cabecalho CS (wTotalLength), terminal de entrada, [unidade], terminal de saida */
#define UAC1_AC_LEN           (9 + UAC1_AC_CS_LEN)                   /* + interface AC padrao */
#define UAC1_AS_LEN           (9 + 9 + 7 + 11 + 9 + 7)  /* std AS alt 0, alt 1, CS geral, formato tipo I, EP std (9 bytes), EP CS */
#define UAC1_FUNCTION_LEN     (UAC1_AC_LEN + UAC1_AS_LEN)
#define CONFIG_TOTAL_LEN      (9 + 8 + UAC1_FUNCTION_LEN)   /* configuracao + IAD + funcao: 108 sem unidade, 118 com */
#endif
