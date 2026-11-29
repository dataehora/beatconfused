/* Liebling (R4MIC) F4: microfone USB Audio Class 1 (UAC1), 2 canais, 24 bits, 48 kHz, endpoint isocrono IN ASSINCRONO.
 *
 * Driver de classe da aplicacao sobre o TinyUSB 0.18 (que so traz o UAC2).  O dispositivo e a fonte do relogio: o tamanho do
 * pacote de 1 ms (47, 48 ou 49 quadros) segue o nivel do FIFO, como o controle de fluxo do exemplo uac2 do TinyUSB, e nao ha
 * endpoint de realimentacao (isso so existe para fluxo de SAIDA).  Sem unidade de funcao: mudo/volume do host nao existem
 * (o ganho e o dos LEDs e botoes). */
#ifndef UAC1_H
#define UAC1_H
#include <stdint.h>
#include <stdbool.h>

void uac1_init(void);                                   /* tusb_init() */
void uac1_task(void);                                   /* tud_task(): chamar sempre que possivel */
bool uac1_streaming(void);                              /* o host escolheu a interface de fluxo com banda (alt 1) */
uint32_t uac1_overruns(void);                           /* quadros descartados porque o FIFO estava cheio */
uint32_t uac1_underruns(void);                          /* pacotes de 1 ms mandados curtos (menos de 47 quadros) */
uint32_t uac1_fifo_frames(void);                        /* quadros no FIFO */
/* n quadros de 24 bits (int32 com sinal, +-2^23); entrelacados L, R em 3 bytes pequeno-primeiro.  Devolve quantos entraram. */
uint32_t uac1_push(const int32_t *left, const int32_t *right, uint32_t n);

#endif
