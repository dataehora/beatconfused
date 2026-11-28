#pragma once
#include "pico/platform.h"
#define __dmb() __asm volatile("dmb")
uint32_t save_and_disable_interrupts(void); void restore_interrupts(uint32_t);
