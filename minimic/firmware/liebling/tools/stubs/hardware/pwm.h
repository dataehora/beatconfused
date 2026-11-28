#pragma once
#include "pico/platform.h"
typedef struct { int x; } pwm_config;
pwm_config pwm_get_default_config(void); void pwm_config_set_clkdiv(pwm_config*,float); void pwm_config_set_wrap(pwm_config*,uint16_t);
void pwm_init(uint,pwm_config*,bool); void pwm_set_gpio_level(uint,uint16_t); uint pwm_gpio_to_slice_num(uint);
