# Compila o Liebling R4MIC para RP2350: a placa (build\) e a Pico 2 de teste (build_pico2\).
#   powershell -File tools\build.ps1 [board|pico2]     (sem argumento: as duas)
param([string]$alvo = "")
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
. "$here\env.ps1"
$src = Resolve-Path "$here\.."
function Build-Alvo($nome, $dir) {
    cmake -S $src -B "$src\$dir" -G Ninja "-DLIEBLING_TARGET=$nome" -DPICO_PLATFORM=rp2350-arm-s `
          -Dpicotool_DIR="$env:picotool_DIR" -Dpioasm_DIR="$env:pioasm_DIR" -DCMAKE_BUILD_TYPE=Release
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    cmake --build "$src\$dir"
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}
if ($alvo -eq "" -or $alvo -eq "board") { Build-Alvo "board" "build" }
if ($alvo -eq "" -or $alvo -eq "pico2") { Build-Alvo "pico2" "build_pico2" }
