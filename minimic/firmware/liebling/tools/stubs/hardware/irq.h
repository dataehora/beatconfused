#pragma once
#include "pico/platform.h"
#define DMA_IRQ_0 10
void irq_set_exclusive_handler(uint,void(*)(void)); void irq_set_enabled(uint,bool);
