/* Liebling (R4MIC) F4: TLV320ADC5120 (ou ADC3120, pino a pino e mesmos registradores) por I2C1, endereco 0x4E.
 * ch1/ch2 = analogicos diferenciais (Primo L/R, PGA 0..42 dB em passos de 0,5 dB); ch3/ch4 = PDM (MEMS L/R) pelo GPI2 (clock no GPIO1).
 * Sequencia lida nas tabelas de registradores da ficha SBASA91A; NADA rodou em hardware (so se prova com a placa). */
#ifndef ADC3120_H
#define ADC3120_H
#include <stdint.h>
#include <stdbool.h>

bool adc_init(uint8_t gain_idx);               /* reset, configuracao, canais ligados; false se o conversor nao responde no I2C */
bool adc_set_gain_idx(uint8_t gain_idx);       /* gain_idx * 1,5 dB nos PGA dos canais 1 e 2 */
bool adc_alive(void);                          /* leitura de DEV_STS (0x76): o conversor esta ligado e sem erro de relogio? */

/* valor do registrador CHn_CFG1 (0x3D / 0x42) para o ganho de 1,5 dB x idx: ganho em passos de 0,5 dB nos bits 7-1 (testado no PC) */
static inline uint8_t adc_gain_reg(uint8_t gain_idx) { return (uint8_t)((gain_idx * 3u) << 1); }
#endif
