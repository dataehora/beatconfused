/* GERADO por tools/gen_tables.py a partir de minimic/firmware/sim/chain.py (F1). NAO EDITAR. */
#ifndef DSP_TABLES_H
#define DSP_TABLES_H
#include <stdint.h>

#define DSP_SINC_LOOKUPS   10
#define DSP_HB2_PAIRS      6
#define DSP_HB2_HIST       22      /* 2 * centro */
#define DSP_HB3_PAIRS      18
#define DSP_HB3_HIST       70
#define DSP_HB_QBITS       17
#define DSP_COMP_QBITS     15
#define DSP_GAIN_N         29
#define DSP_GAIN_Q         24
#define DSP_METER_N        11

extern const int32_t dsp_sinc_T[DSP_SINC_LOOKUPS][256];
extern const int32_t dsp_hb2_center;
extern const int32_t dsp_hb2_k[DSP_HB2_PAIRS];   /* q[c+1], q[c+3], ... */
extern const int32_t dsp_hb3_center;
extern const int32_t dsp_hb3_k[DSP_HB3_PAIRS];
extern const int32_t dsp_comp_q[3];
extern const int32_t dsp_gain_tab[DSP_GAIN_N];
extern const int32_t dsp_meter_thr[DSP_METER_N];
#define DSP_CLIP_THR    8292583
#define DSP_SENSOR_THR  4939578
#define DSP_MAXOUT      8388607

#endif
