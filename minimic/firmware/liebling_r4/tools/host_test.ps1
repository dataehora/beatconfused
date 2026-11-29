# Compila e roda test/host_test.c (o MESMO dsp2.c do firmware) com o MinGW-w64 portatil, com e sem a Unidade de Funcao.   powershell -File tools\host_test.ps1
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$root = Resolve-Path "$here\.."
$gcc  = "C:\Users\julia\pico\mingw\mingw64\bin\gcc.exe"
$rc = 0
foreach ($fu in 1, 0) {
    $out = Join-Path $env:TEMP "liebling_r4_host_test_$fu.exe"
    & $gcc -O2 -Wall -Wextra "-DLIEBLING_FEATURE_UNIT=$fu" -I"$root\src" "$root\test\host_test.c" "$root\src\dsp2.c" -o $out -lm
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    Write-Host "=== LIEBLING_FEATURE_UNIT=$fu ==="
    & $out
    if ($LASTEXITCODE -ne 0) { $rc = $LASTEXITCODE }
}
exit $rc
