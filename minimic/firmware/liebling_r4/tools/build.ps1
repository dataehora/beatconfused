# Compila o Liebling R4MIC/R5MIC para RP2350: a placa (build\) e as duas Pico 2 de teste, com e sem Feature Unit (build_pico2_fu\, build_pico2_sem_fu\).
#   powershell -File tools\build.ps1 [board|pico2]     (sem argumento: tudo)
# Os UF2 da Pico 2 vao para dist\ (liebling_r4_pico2_test_fu.uf2 e liebling_r4_pico2_test_sem_fu.uf2).
param([string]$alvo = "")
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
. "$here\env.ps1"
$src = Resolve-Path "$here\.."
function Build-Alvo($nome, $dir, $fu) {
    cmake -S $src -B "$src\$dir" -G Ninja "-DLIEBLING_TARGET=$nome" "-DLIEBLING_FU=$fu" -DPICO_PLATFORM=rp2350-arm-s `
          -Dpicotool_DIR="$env:picotool_DIR" -Dpioasm_DIR="$env:pioasm_DIR" -DCMAKE_BUILD_TYPE=Release
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    cmake --build "$src\$dir"
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}
if ($alvo -eq "" -or $alvo -eq "board") { Build-Alvo "board" "build" "ON" }
if ($alvo -eq "" -or $alvo -eq "pico2") {
    Build-Alvo "pico2" "build_pico2_fu" "ON"
    Build-Alvo "pico2" "build_pico2_sem_fu" "OFF"
    New-Item -ItemType Directory -Force "$src\dist" | Out-Null
    Remove-Item "$src\dist\liebling_r4_pico2_test.uf2" -ErrorAction SilentlyContinue
    Copy-Item "$src\build_pico2_fu\liebling_r4_pico2_test_fu.uf2" "$src\dist\" -Force
    Copy-Item "$src\build_pico2_sem_fu\liebling_r4_pico2_test_sem_fu.uf2" "$src\dist\" -Force
}
