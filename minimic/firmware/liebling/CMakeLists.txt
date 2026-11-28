cmake_minimum_required(VERSION 3.13)

# Liebling (R3MIC, versao A): RP2350A a 153,6 MHz, 2 nucleos, USB UAC2 (2 canais, 24 bits, 48 kHz).
# Compilar:  cmake -S . -B build -G Ninja && cmake --build build   (precisa do pico-sdk 2.x)
set(PICO_BOARD liebling)
set(PICO_BOARD_HEADER_DIRS ${CMAKE_CURRENT_LIST_DIR}/boards)
set(PICO_PLATFORM rp2350-arm-s)

include(pico_sdk_import.cmake)
project(liebling C CXX ASM)
set(CMAKE_C_STANDARD 11)
pico_sdk_init()

add_executable(liebling
    src/main.c
    src/dsp.c
    src/dsp_tables.c
    src/pdm_dma.c
    src/ui.c
    src/store.c
    src/usb_audio.c
    src/usb_descriptors.c
)
pico_generate_pio_header(liebling ${CMAKE_CURRENT_LIST_DIR}/src/pdm.pio)

target_include_directories(liebling PRIVATE ${CMAKE_CURRENT_LIST_DIR}/src)
target_compile_options(liebling PRIVATE -Wall -Wextra -O2)

# programa e tabelas inteiros em RAM: nenhum acesso a flash no caminho do audio, e a gravacao do ganho
# (apagamento ~45 ms) so bloqueia o nucleo que a chama.
pico_set_binary_type(liebling copy_to_ram)
pico_enable_stdio_usb(liebling 0)
pico_enable_stdio_uart(liebling 0)

target_link_libraries(liebling
    pico_stdlib
    pico_multicore
    hardware_pio
    hardware_dma
    hardware_pwm
    hardware_gpio
    hardware_clocks
    hardware_vreg
    hardware_flash
    hardware_irq
    hardware_sync
    tinyusb_device
)
pico_add_extra_outputs(liebling)
