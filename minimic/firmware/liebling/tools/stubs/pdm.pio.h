#pragma once
#include "hardware/pio.h"
extern const pio_program_t pdm_stereo_program;
pio_sm_config pdm_stereo_program_get_default_config(uint);
static inline void pdm_stereo_program_init(PIO pio, uint sm, uint offset, uint pin_clk, uint pin_data, float div){(void)pio;(void)sm;(void)offset;(void)pin_clk;(void)pin_data;(void)div;}
