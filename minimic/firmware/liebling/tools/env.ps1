# Liebling F2: ambiente de compilacao SO desta sessao do PowerShell (nao altera o Windows).
#   . .\tools\env.ps1      (com o ponto, para valer na sessao)
# Tudo em C:\Users\julia\pico\ (pacotes portateis; ver FIRMWARE.md F2.3).
$Pico = "C:\Users\julia\pico"
$env:PICO_SDK_PATH       = "$Pico\pico-sdk"
# compilador: Arm GNU Toolchain 14.2.Rel1 (o do Teensyduino, 15.2.1, nao traz libgcc/newlib de M33)
$env:PICO_TOOLCHAIN_PATH = "$Pico\armgcc"
$env:picotool_DIR        = "$Pico\picotool-pkg\picotool"
$env:pioasm_DIR          = "$Pico\pico-sdk-tools\pioasm"
$env:PATH = "$Pico\cmake-pkg\cmake-4.5.0-windows-x86_64\bin;$Pico\ninja;$Pico\picotool-pkg\picotool;$env:PICO_TOOLCHAIN_PATH\bin;$env:PATH"
Write-Host "PICO_SDK_PATH=$env:PICO_SDK_PATH"
