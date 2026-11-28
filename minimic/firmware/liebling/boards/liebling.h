/* Placa Liebling (R3MIC, versao A): RP2350A QFN-60, flash W25Q16JV (2 MB), cristal 12 MHz (ABM8-272). */
#ifndef _BOARDS_LIEBLING_H
#define _BOARDS_LIEBLING_H

pico_board_cmake_set_default(PICO_PLATFORM, rp2350)

#define LIEBLING 1
#ifndef PICO_RP2350A
#define PICO_RP2350A 1
#endif

#define PICO_FLASH_SIZE_BYTES (2 * 1024 * 1024)
#define PICO_FLASH_SPI_CLKDIV 2


#endif
