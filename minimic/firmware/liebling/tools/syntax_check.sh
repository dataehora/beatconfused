#!/bin/sh
# Verificacao de sintaxe/tipos SEM pico-sdk: compila dsp.c de verdade (M33 e M0+) e checa os
# demais arquivos contra STUBS escritos de memoria (tools/stubs): nao substitui a compilacao real.
# Usa o arm-none-eabi-gcc 15.2.1 que ja vem com o Teensyduino (nada instalado).
B="${ARM_GCC:-$HOME/AppData/Local/Arduino15/packages/teensy/tools/teensy-compile/15.2.1/arm/bin/arm-none-eabi-gcc.exe}"
cd "$(dirname "$0")/.." || exit 1
for cpu in cortex-m33 cortex-m0plus; do
  "$B" -mcpu=$cpu -mthumb -O2 -std=gnu11 -Wall -Wextra -Wconversion -Wno-sign-conversion -Isrc -c src/dsp.c -o /dev/null || exit 1
  "$B" -mcpu=$cpu -mthumb -O2 -std=gnu11 -Isrc -c src/dsp_tables.c -o /dev/null || exit 1
done
for f in ui store pdm_dma main usb_audio; do
  "$B" -mcpu=cortex-m33 -mthumb -std=gnu11 -fsyntax-only -Wall -Wextra -Itools/stubs -Isrc src/$f.c || exit 1
done
"$B" -mcpu=cortex-m33 -mthumb -fsyntax-only -Wall -Wextra -Isrc test/host_test.c || exit 1
echo "syntax_check: ok"
