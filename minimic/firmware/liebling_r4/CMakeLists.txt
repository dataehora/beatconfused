cmake_minimum_required(VERSION 3.13)

# Liebling (R4MIC, caso base): RP2350A a 153,6 MHz, TLV320ADC5120 em TDM (4 canais), DSP de duas vias, USB UAC1 (2 canais, 24 bits, 48 kHz).
# Duas construcoes (LIEBLING_TARGET):
#   board (padrao): a placa R4MIC (placa "liebling" deste projeto, RP2350A QFN-60, flash de 2 MB)
#   pico2         : Raspberry Pi Pico 2 sem sensor, tom de teste nos dois canais, so para testar o USB UAC1 em celulares
# Compilar:  powershell -File tools\build.ps1            (as duas)   ou
#            cmake -S . -B build -G Ninja -DLIEBLING_TARGET=board && cmake --build build     (precisa do pico-sdk 2.x)
set(LIEBLING_TARGET "board" CACHE STRING "board ou pico2")
option(LIEBLING_FU "Unidade de Funcao (mudo e volume do host) no descritor UAC1" ON)
if(LIEBLING_TARGET STREQUAL "pico2")
    set(PICO_BOARD pico2)
else()
    set(PICO_BOARD liebling)
    set(PICO_BOARD_HEADER_DIRS ${CMAKE_CURRENT_LIST_DIR}/boards)
endif()
set(PICO_PLATFORM rp2350-arm-s)

include(pico_sdk_import.cmake)
project(liebling_r4 C CXX ASM)
set(CMAKE_C_STANDARD 11)
pico_sdk_init()

if(LIEBLING_TARGET STREQUAL "pico2")
    if(LIEBLING_FU)
        set(NAME liebling_r4_pico2_test_fu)
    else()
        set(NAME liebling_r4_pico2_test_sem_fu)
    endif()
    add_executable(${NAME} src/main.c src/uac1.c src/usb_descriptors.c)
    target_compile_definitions(${NAME} PRIVATE LIEBLING_TEST_TONE=1)
else()
    set(NAME liebling_r4)
    add_executable(${NAME}
        src/main.c src/dsp2.c src/tdm.c src/adc3120.c src/ui.c src/store.c src/uac1.c src/usb_descriptors.c)
    pico_generate_pio_header(${NAME} ${CMAKE_CURRENT_LIST_DIR}/src/tdm.pio)
    target_compile_definitions(${NAME} PRIVATE LIEBLING_TEST_TONE=0)
    # programa inteiro em RAM: nenhum acesso a flash no caminho do audio; a gravacao do ganho so bloqueia o nucleo que a chama
    pico_set_binary_type(${NAME} copy_to_ram)
endif()

if(LIEBLING_FU)
    target_compile_definitions(${NAME} PRIVATE LIEBLING_FEATURE_UNIT=1)
else()
    target_compile_definitions(${NAME} PRIVATE LIEBLING_FEATURE_UNIT=0)
endif()
target_include_directories(${NAME} PRIVATE ${CMAKE_CURRENT_LIST_DIR}/src)
target_compile_options(${NAME} PRIVATE -Wall -Wextra -O2)
pico_enable_stdio_usb(${NAME} 0)
pico_enable_stdio_uart(${NAME} 0)

target_link_libraries(${NAME}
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
    hardware_i2c
    tinyusb_device
)
pico_add_extra_outputs(${NAME})
