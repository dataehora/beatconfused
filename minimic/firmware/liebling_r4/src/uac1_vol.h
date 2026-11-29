/* Liebling (R5MIC) F5: mudo e volume do host (Unidade de Funcao do UAC1) como ganho digital de SAIDA (depois do DSP).  Cabecalho puro, testado no PC.
 * O volume do UAC1 e um inteiro de 16 bits em 1/256 dB.  Faixa publicada: -60 dB a 0 dB em passos de 1 dB; no minimo (-60 dB) a saida e muda.
 * NAO mexe no PGA do conversor nem no ganho de entrada dos botoes: so escala as amostras que vao para o USB. */
#ifndef UAC1_VOL_H
#define UAC1_VOL_H
#include <stdint.h>
#include <stdbool.h>
#include <math.h>

#define UAC1_VOL_MIN   (-60 * 256)
#define UAC1_VOL_MAX   0
#define UAC1_VOL_RES   256

static inline int16_t uac1_vol_clamp(int v)
{
    if (v < UAC1_VOL_MIN) v = UAC1_VOL_MIN;
    if (v > UAC1_VOL_MAX) v = UAC1_VOL_MAX;
    return (int16_t)v;
}

/* ganho linear aplicado as amostras: mudo ou volume no minimo = 0; 0 dB = 1 */
static inline float uac1_vol_gain(int16_t db256, bool mute)
{
    if (mute || db256 <= UAC1_VOL_MIN) return 0.0f;
    if (db256 >= UAC1_VOL_MAX) return 1.0f;
    return powf(10.0f, (float)db256 / (256.0f * 20.0f));
}
#endif
