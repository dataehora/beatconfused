# Compila e roda test/host_test.c (o MESMO dsp.c do firmware) com o MinGW-w64 portatil contra os vetores do F1.
# Antes (uma vez): python minimic\firmware\sim\test_equiv.py  (gera test\vectors\)
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$root = Resolve-Path "$here\.."
$gcc  = "C:\Users\julia\pico\mingw\mingw64\bin\gcc.exe"
$out  = Join-Path $env:TEMP "liebling_host_test.exe"
& $gcc -O2 -Wall -Wextra -I"$root\src" "$root\test\host_test.c" "$root\src\dsp.c" "$root\src\dsp_tables.c" -o $out
if ($LASTEXITCODE -eq 0) { & $out "$root\test\vectors"; exit $LASTEXITCODE }
