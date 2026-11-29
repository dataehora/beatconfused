#ifndef STORE_H
#define STORE_H
#include <stdint.h>
#include <stdbool.h>

/* Ganho guardado em flash com rodizio: 4 setores de 4 KB, 1 registro por pagina de 256 B (16 por setor).
 * O apagamento (~45 ms) so ocorre quando o setor enche (a cada 16 gravacoes) e so no NUCLEO 1,
 * com o programa inteiro em RAM (copy_to_ram). */
bool store_load(uint8_t *gain_idx);          /* nucleo 0, no boot, antes de lancar o nucleo 1 */
bool store_save(uint8_t gain_idx);           /* nucleo 1 */
#endif
