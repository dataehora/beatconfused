#pragma once
#include "pico/platform.h"
#define FLASH_SECTOR_SIZE 4096
#define FLASH_PAGE_SIZE 256
#define XIP_BASE 0x10000000
#define PICO_FLASH_SIZE_BYTES (2*1024*1024)
void flash_range_erase(uint32_t,size_t); void flash_range_program(uint32_t,const uint8_t*,size_t);
