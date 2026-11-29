# Compila e roda test/host_test.c (o MESMO dsp2.c do firmware) com o MinGW-w64 portatil.   powershell -File tools\host_test.ps1
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$root = Resolve-Path "$here\.."
$gcc  = "C:\Users\julia\pico\mingw\mingw64\bin\gcc.exe"
$out  = Join-Path $env:TEMP "liebling_r4_host_test.exe"
& $gcc -O2 -Wall -Wextra -I"$root\src" "$root\test\host_test.c" "$root\src\dsp2.c" -o $out -lm
if ($LASTEXITCODE -eq 0) { & $out; exit $LASTEXITCODE }
