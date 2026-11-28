#pragma once
#include "pico/platform.h"
typedef struct { volatile uint32_t rxf[4]; volatile uint32_t input_sync_bypass; } pio_hw_t; typedef pio_hw_t *PIO; extern PIO pio0;
typedef struct { int x; } pio_sm_config; typedef struct { const uint16_t *instructions; uint8_t length; int8_t origin; } pio_program_t;
#define PIO_FIFO_JOIN_RX 2
uint pio_add_program(PIO, const pio_program_t*); uint pio_get_dreq(PIO,uint,bool);
void sm_config_set_in_pins(pio_sm_config*,uint); void sm_config_set_sideset_pins(pio_sm_config*,uint); void sm_config_set_in_shift(pio_sm_config*,bool,bool,uint);
void sm_config_set_fifo_join(pio_sm_config*,int); void sm_config_set_clkdiv(pio_sm_config*,float);
void pio_gpio_init(PIO,uint); void pio_sm_set_consecutive_pindirs(PIO,uint,uint,uint,bool); void pio_sm_init(PIO,uint,uint,const pio_sm_config*); void pio_sm_set_enabled(PIO,uint,bool);
