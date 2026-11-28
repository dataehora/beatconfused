#ifndef UI_H
#define UI_H
#include <stdint.h>
#include <stdbool.h>

void ui_init(uint8_t gain_idx);
/* 1 vez por ms (nucleo 0).  leds = mascara do medidor (bits 0..10) + SAT (bit 11).
 * Devolve o indice de ganho atual (alterado pelos botoes). */
uint8_t ui_tick_1ms(uint16_t meter_mask);
/* true uma vez, 3 s depois da ultima mudanca de ganho: o nucleo 1 deve gravar */
bool ui_save_pending(uint8_t *gain_idx);
/* barra de ganho (charlieplex) apagada durante o mudo de 50 ms do arranque */
void ui_gain_bar_enable(bool on);
#endif
