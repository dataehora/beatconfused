# Compila o Liebling para RP2350 (PICO_PLATFORM=rp2350-arm-s, placa liebling).  Uso: powershell -File tools\build.ps1
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
. "$here\env.ps1"
$src = Resolve-Path "$here\.."
cmake -S $src -B "$src\build" -G Ninja -DPICO_PLATFORM=rp2350-arm-s -DPICO_BOARD=liebling `
      -Dpicotool_DIR="$env:picotool_DIR" -Dpioasm_DIR="$env:pioasm_DIR" -DCMAKE_BUILD_TYPE=Release
if ($LASTEXITCODE -eq 0) { cmake --build "$src\build" }
