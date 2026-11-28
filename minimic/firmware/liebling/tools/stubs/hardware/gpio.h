#pragma once
#include "pico/platform.h"
#define GPIO_IN 0
#define GPIO_OUT 1
#define GPIO_FUNC_PWM 4
void gpio_init(uint); void gpio_set_dir(uint,bool); void gpio_put(uint,bool); bool gpio_get(uint);
void gpio_set_function(uint,int); void gpio_pull_up(uint); void gpio_disable_pulls(uint); void gpio_set_input_enabled(uint,bool);
