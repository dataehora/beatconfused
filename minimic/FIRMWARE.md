# Liebling — FIRMWARE (programação e som); F5 e F4 (R5MIC/R4MIC) no topo

**Seção F5 (R5MIC, 29 nov à noite) logo abaixo: prevalece sobre a F4 onde mudou (filtro, Feature Unit, UF2 de teste).**

# F5 — R5MIC: passa-altas de 2ª ordem, Feature Unit opcional e as duas Pico 2 de teste (29 nov 2026, noite)

**Atende:** SPEC **R5MIC**, tarefa F5 (e os itens 5 e 7). **Prevalece sobre a F4 abaixo onde mudou.** Nada rodou em hardware; compilei e testei no PC.

## 5.1 O que mudou

| | F4 | **F5** |
|---|---|---|
| Passa-altas de 25 Hz | 2ª + 1ª ordem (3ª ordem): −1,95 dB em 41 Hz | **Butterworth de 2ª ordem**: **−0,57 dB em 41 Hz (E1 do bayan)**, −3,01 dB em 25 Hz, −0,02 dB em 100 Hz |
| Descritor UAC1 | sem unidade de função (108 B) | **opção de compilação `LIEBLING_FU`**: com a **Unidade de Função** (ID 3, entre o terminal de entrada e o de saída; controles do **canal mestre**: mudo e volume; L e R sem controle) a configuração tem **118 B** (função de áudio 101 B); sem ela, 108 B (91 B) |
| Mudo e volume do host | não existiam | **ganho digital de SAÍDA**, aplicado às amostras que vão para o USB **depois do DSP** (`uac1_push`): **não mexe no PGA do conversor, nem no ganho digital do MEMS, nem nos botões/LEDs**. Faixa publicada: **−60 dB a 0 dB em passos de 1 dB** (1/256 dB no protocolo); no mínimo (−60 dB) ou com mudo, a saída é zero; o padrão é 0 dB, sem mudo. Pedidos tratados: GET_CUR/MIN/MAX/RES do volume, GET_CUR e SET_CUR do mudo e do volume (aplica no estágio ACK) |
| Nome do produto | "Liebling" | nas Pico 2 de teste: **"Liebling teste FU"** e **"Liebling teste sem FU"** (o nome diz a variante; na placa continua "Liebling") |
| Build da placa | sem unidade | **com Feature Unit por padrão** (`LIEBLING_FU=ON`); muda para OFF no CMake se o teste mostrar que atrapalha |
| UF2 | `dist/liebling_r4_pico2_test.uf2` | **`dist/liebling_r4_pico2_test_fu.uf2`** (43 KB) e **`dist/liebling_r4_pico2_test_sem_fu.uf2`** (35 KB); o antigo saiu do repositório |

`powershell -File tools\build.ps1` compila a placa e as duas Pico 2 e copia os UF2 para `dist/` (**sem avisos**). `powershell -File tools\host_test.ps1` roda os testes **duas vezes, com e sem a unidade**: **os dois passam** (`test/host_test_saida.txt`): cruzamento LR4 plano dentro de 0,001 dB; ganho de ponta a ponta de −0,22 dB em 150 Hz, −0,08 dB em 300 Hz, −0,02 dB em 1 kHz; ganho do MEMS em −12,4 / −0,4 / +29,6 dB nos índices 0 / 8 / 28 (12 e 30 dB de diferença); passa-altas −0,57 dB a 41 Hz; descritor 101/118 B com a unidade e 91/108 B sem; conversão do volume (0 dB → 1, −6 dB → 0,501, −20 dB → 0,1, mínimo e mudo → 0) e limites da faixa.

## 5.2 Teste das duas Pico 2 no celular (o único teste que decide FU ou sem FU)

**Material:** uma Raspberry Pi Pico 2 e um cabo **OTG USB-C macho → micro-USB macho** (SPEC R5MIC item 5). **Não precisa de sensor nem de microfone.**

**Gravar (uma variante por vez):**
1. Desligue a Pico 2 do USB. Segure o botão **BOOTSEL** e ligue o cabo ao PC; solte. Aparece a unidade **RP2350**.
2. Copie **`firmware/liebling_r4/dist/liebling_r4_pico2_test_sem_fu.uf2`** (ou o `_fu`) para a unidade. Ela some e a placa reinicia sozinha.
3. Para trocar de variante: repita 1 e 2 com o outro UF2.

**Testar no celular (cada variante, cada aparelho):**
1. Ligue a Pico 2 ao celular pelo cabo OTG (celulares com USB-C: o cabo vai no celular; o micro-USB, na Pico 2).
2. Abra um app de gravação que mostre o **dispositivo de entrada** e o **espectro** (Android: por exemplo "Spectroid" ou o gravador do aparelho; iPhone USB-C: Memos de Voz ou Câmera, ou um app como o "AudioShare"/"Spectrum"). Escolha a entrada **"Liebling teste sem FU"** ou **"Liebling teste FU"** se o app deixar escolher.
3. Veja se aparece o dispositivo, se grava, se o **LED verde da Pico 2** acende quando a gravação começa, e se o espectro mostra **um pico em 440 Hz só no canal esquerdo e um em 880 Hz só no direito** (se o app só mostra mono, escute com fones: um tom em cada ouvido; **mono mistura os dois**).
4. Grave **1 minuto** e escute: há **estalos** ou falhas?
5. **Variante FU:** se o aparelho mostra um controle de volume ou mudo da entrada, mexa nele: o nível das duas senoides deve cair e subir juntos (de 0 a −60 dB) e o mudo zerar. Se o aparelho não mostra o controle, anote "sem controle".
6. Se **não** reconhecer: ligue a Pico 2 a um **PC** e diga o que o Windows mostra no Gerenciador de Dispositivos (dispositivo desconhecido? erro 10/43?).

**Tabela (o J preenche uma linha por aparelho e variante):**

| Aparelho (modelo) | Sistema (versão) | App | Variante (FU / sem FU) | Reconheceu? | LED acendeu? | 440 Hz em L e 880 Hz em R? | Estalos em 1 min? | Volume/mudo do host funcionou? (só FU) | Observações |
|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | |
| | | | | | | | | | |
| | | | | | | | | | |
| | | | | | | | | | |
| | | | | | | | | | |
| | | | | | | | | | |

**Como o Chat decide:** (a) se **os dois** funcionam em todos os aparelhos, o padrão é **sem FU** (menos código, menos risco) ou **com FU** se algum aparelho mostrar volume útil; (b) se **só o FU** funciona em algum aparelho, **FU** (a placa já sai assim); (c) se **só o sem FU** funciona, `LIEBLING_FU=OFF` no CMake e a nota fica registrada; (d) se **nenhum** funciona em algum aparelho, o problema é o driver de classe: o próximo relatório abre o descritor e os pedidos de controle.

## 5.3 Riscos novos

1. **Os pedidos de classe da unidade** (GET/SET de mudo e volume) passam pelo `control_xfer_cb` do driver; o estágio ACK aplica o SET_CUR. Como o resto, **não falou com um host real**. O volume **só muda a saída** (sem mexer no PGA): um volume a 0 dB do host com o ganho dos botões em +42 dB continua saturando.
2. Alguns sistemas **multiplicam** o volume do host pelo da aplicação: o ganho final pode ser menor do que o esperado; a tabela pede para anotar.
3. **Android**: alguns aparelhos escondem o volume de entrada mesmo com a unidade; **iOS** (iPhone USB-C) pode ignorá-la. Isso **não é erro**; é o que a tabela serve para registrar.
4. **VID/PID** (0xCAFE/0x4004) provisórios: antes da venda, PID da Raspberry Pi (VID 0x2E8A) (SPEC R5MIC 7).

## F5 — Perguntas para o design

1. A faixa de volume **−60 a 0 dB** (passo de 1 dB) serve? (o padrão de microfones USB é −X a 0 dB; não tenho como saber o que os apps esperam).
2. Se **nenhum** celular mostrar o controle na variante FU, devo mantê-la na placa mesmo assim (custa 10 bytes de descritor) ou tirar?
3. O **EQ da Primo em 13 kHz** segue provisório (SPEC R5MIC 7); quando as duas cápsulas chegarem, que medição o J pode fazer (varredura com um alto-falante conhecido, ou só ouvir)? Eu escrevo o roteiro.

---

**Seção F4 (R4MIC, 29 nov) logo abaixo: prevalece sobre F1 a F3.**

# F4 — R4MIC: UAC1, TDM de 4 canais, DSP de duas vias e a Pico 2 de teste (29 nov 2026)

**Atende:** SPEC **R4MIC**, tarefa F4. **Prevalece sobre F1 a F3 (R3MIC) no que trata de USB, entrada de áudio e DSP.** O firmware da V1 (`firmware/liebling/`, UAC2 + PDM por PIO) fica **congelado**; o novo é `firmware/liebling_r4/`. Pico-sdk 2.3.1 (TinyUSB 0.18.0), arm-none-eabi-gcc 14.2, na máquina do J (`C:\Users\julia\pico\`).
**Resultado:** as duas construções **compilam sem avisos** (`powershell -File tools\build.ps1`): **placa** (`build\liebling_r4.uf2`, 52 KB de UF2) e **Pico 2 de teste** (`build_pico2\liebling_r4_pico2_test.uf2`, 34 KB; **cópia pronta em `firmware/liebling_r4/dist/`**). O DSP, o controle de fluxo do USB e o registrador de ganho passam nos testes no PC (`powershell -File tools\host_test.ps1`, saída em `test/host_test_saida.txt`). **Nada rodou em hardware: nem a placa (não existe), nem a Pico 2 em celular.** Este é o primeiro teste que o J pode fazer (7 abaixo).

## 4.1 O que mudou em relação à V1

| Parte | V1 (R3MIC) | R4MIC |
|---|---|---|
| USB | UAC2 pelo `audio_device` do TinyUSB | **UAC1** (SPEC R4MIC 8): o TinyUSB 0.18 só tem UAC2, então é um **driver de classe da aplicação** (`src/uac1.c`, `usbd_app_driver_get_cb`) com descritores escritos byte a byte (`usb_descriptors.c`): AC com terminal de entrada (microfone, L + R) e terminal de saída USB, **sem unidade de função**; AS alt 0 sem banda e alt 1 = PCM tipo I, 2 canais × 24 bits, **48 kHz única**; EP IN 0x81 isócrono **assíncrono**, 294 B, 1 ms; configuração de **108 bytes** (150 mA declarados) |
| Entrada de áudio | PDM por PIO a 3,072 MHz + decimação (sinc⁵ + 2 meias-bandas) | **TDM de 4 slots × 32 bits** do TLV320ADC5120; o RP2350A é o **mestre**: BCLK **6,144 MHz = clk_sys / 25** (12 ciclos em baixo + 13 em cima), FSYNC 48 kHz exatos (128 BCLK); `tdm.pio` (SM0 gera o clock, SM1 amostra o SDOUT na descida do BCLK) + 1 canal de DMA em modo sem fim num anel de 4 KB (`tdm.c`; E5/E8: sem CHAIN_TO nem ABORT) |
| Conversor | — | `adc3120.c`: I2C1 (GPIO26/27, 400 kHz, 0x4E), reset, TDM de 32 bits com TX_OFFSET = 1, canais 1-2 analógicos (microfone, diferencial, CA, 10 kΩ, **PGA em passos de 0,5 dB = 3 × índice**), PDM (clock no GPIO1, dado no GPI2 → canais 3 e 4), MICBIAS desligado |
| DSP | decimação + compensação + DC + ganho em Q24 inteiro | `dsp2.c`, **ponto flutuante simples** (FPU do M33): por canal, **Primo** → EQ da ficha → LR4 passa-altas (150 Hz); **MEMS** → ganho digital (G − 12 dB) → LR4 passa-baixas (150 Hz) → **soma** → passa-altas de 25 Hz → clamp de 24 bits → medidor; atraso e polaridade ajustáveis da via do MEMS (`delay_mems`, `mems_sign`) para a medição da Fase 2 |
| Ganho | só digital | **PGA do conversor (Primo) + ganho digital no MEMS**: `ganho_MEMS = G − 12 dB` mantém as duas vias no mesmo nível acústico (E6 6.5); botões e LEDs como na V1 (`ui.c` copiado sem mudança; `config_pins.h` novo) |
| Pinos | PINOS.md | `pcb/PINOS_R4.md`; `tools/check_pins_r4.py` confere 24 GPIO: **OK** |

## 4.2 O DSP (números do teste no PC; `dsp2.c` é o mesmo código do firmware)

- **Linkwitz-Riley de 4ª ordem em 150 Hz** (2 biquads Butterworth em cascata por via): soma das duas vias **plana dentro de 0,001 dB de 20 Hz a 20 kHz**; cada via **−6,02 dB em fc**.
- **EQ da Primo** (inverso de um passa-altas de 1ª ordem em 300 Hz, com polo de limite em 40 Hz = ganho máximo de 17,5 dB, mais um peaking −4 dB em 13 kHz, Q 1 contra o realce de 10-15 kHz da ficha). O modelo da cápsula dá −9,6 dB a 100 Hz e −13,8 dB a 60 Hz contra −11 e −14 lidos do gráfico da ficha. **Cápsula + EQ planos dentro de 0,64 dB de 100 Hz a 3 kHz** (acima disso o realce da cápsula não está no modelo de teste: ver Pergunta 3).
- **Passa-altas de 25 Hz** (2ª ordem + 1ª ordem): −6 dB a 25 Hz, **−1,95 dB a 41 Hz (E1 do bayan)**, −0,28 dB a 100 Hz. *A SPEC não fixa a ordem; escolhi 3ª. Ela tira 2 dB da E1; com só a 2ª ordem tiraria ≈ 0,6 dB: o J decide (Pergunta 2).*
- **De ponta a ponta** (Primo pelo modelo da cápsula + MEMS, ganho padrão): **−0,34 dB a 150 Hz, −0,11 dB a 300 Hz, −0,02 dB a 1 kHz, −0,40 dB a 5 kHz** (a 60 Hz a Primo não conta: −0,90 dB só do MEMS + filtros). **Ganho do MEMS:** índices 0, 8 e 28 dão −13,1, −1,1 e +28,9 dB: diferença de 12 e 30 dB, como deve ser. A via Primo não depende do índice (o ganho dela é do PGA).
- **Clamp** de 24 bits em sobrecarga; **medidor** como o da V1 (limiares de −42 a 0 dBFS, SAT 2 s, mudo de 50 ms no arranque); o **SAT** agora também acende se o conversor chega a 0 dBFS ou o MEMS passa de −4,6 dBFS no PDM (antes do ganho).
- **CPU (conta por instruções, sem medição):** 16 biquads por quadro (≈ 5 multiplicações e somas cada) ≈ 300 ciclos por quadro a 48 kHz ≈ **14 Mciclos/s = ≈ 9 % do núcleo a 153,6 MHz**, mais o USB, o medidor e as leituras do DMA: folga grande; o medidor e o USB ficam no mesmo laço do núcleo 0, a gravação do ganho no núcleo 1 (como na V1).

## 4.3 USB UAC1: controle de fluxo e testes

O endpoint é **assíncrono sem realimentação** (o dispositivo é a fonte do relógio, 48 kHz exatos do clock do RP2350A): a cada SOF (1 ms) o driver monta um pacote de **47, 48 ou 49 quadros** conforme o nível do FIFO (`uac1_flow.h`; alvo de 70 quadros vistos no SOF, sobram ≈ 22 depois de mandar 48), nunca mais do que há. **Simulação de 2 minutos com o relógio do chip ±100 ppm do host: o resíduo do FIFO fica entre 8 e 26 quadros** (sem estouro nem esvaziamento). Não há unidade de função: mudo e volume do host **não existem**.

## 4.4 Pico 2 de teste (a exceção de compra da SPEC)

Mesmo `uac1.c` e `usb_descriptors.c`, sem sensor: `main.c` com `LIEBLING_TEST_TONE` gera **440 Hz no canal L e 880 Hz no canal R a −18 dBFS** (seno em float, relógio do timer de 1 MHz do chip), e acende o LED da placa (GPIO25) **quando o host abre o fluxo**. É para testar **se o celular reconhece, abre e grava** o dispositivo UAC1.

**Como gravar:** segure o botão BOOTSEL da Pico 2 ao ligar o USB, arraste `firmware/liebling_r4/dist/liebling_r4_pico2_test.uf2` para a unidade RP2350 que aparece. O dispositivo vira **"Liebling" (Batschauer), VID 0xCAFE / PID 0x4004 (provisórios)**, "microfone USB de 2 canais, 24 bits, 48 kHz".
**O que verificar (celular):** (1) o aparelho **reconhece** o microfone (Android: aparece no app de gravação; iPhone USB-C: no gravador de voz/Câmera); (2) **abre o fluxo** (o LED da Pico 2 acende); (3) o **espectro** (app com analisador, ex.: Spectroid) mostra **440 Hz só no canal L e 880 Hz só no canal R**; (4) sem estalos em 1 minuto; (5) **anote** o modelo, a versão do sistema e o app; (6) se não reconhecer, **conecte a Pico 2 a um PC e diga o que o Windows mostra** (Gerenciador de Dispositivos: erro de descritor?).

## 4.5 Riscos e incertezas (o que só o hardware e o celular provam)

1. **O driver UAC1 compila mas nunca falou com um host.** Os pontos de maior risco: o tratamento de `SET_INTERFACE` pelo driver de classe do TinyUSB 0.18 (chamo `usbd_edpt_open`/`usbd_edpt_close` no alt 1/0; o `audio_device` do TinyUSB faz o mesmo com `usbd_edpt_iso_*` em outros controladores), o EP isócrono de 294 B no controlador do RP2040/RP2350, e a ordem do SOF contra a conclusão da transferência anterior.
2. **Android e iOS sem unidade de função:** a maioria dos celulares aceita microfones UAC1 sem Feature Unit, mas isso só se prova em aparelho (a V1 já levantava o mesmo risco para UAC2). Se algum não aceitar, o plano é somar uma Feature Unit (mudo e volume) ao descritor, 3 linhas.
3. **TDM:** a ordem dos bits (`TDM_BIT_OFFSET`, `ASI_CFG1.TX_OFFSET = 1`), o desvio de 1 BCLK entre o FSYNC e o MSB do slot 0 e a amostragem na descida do BCLK **só se provam com a placa**; um osciloscópio ou analisador lógico nos 3 pinos resolve em minutos.
4. **Registradores do conversor:** `ASI_CFG1.TX_OFFSET`, `PDMIN_CFG` (a borda dos canais 3/4 só está descrita para 1/2), `DEV_STS0` (usado só em `adc_alive`, não no caminho do áudio) e `GPI_CFG0 = 0x05` foram lidos da ficha, não rodaram. Valores errados aparecem como canais trocados ou silêncio.
5. **Fase entre as vias:** o atraso de grupo do caminho analógico e do PDM do conversor pode diferir (não li esse número); `delay_mems` e `mems_sign` existem para isso, mas o cruzamento só se acerta medindo (Fase 2).
6. **EQ da Primo** é um modelo de 2 estágios lido de um gráfico; a resposta real (proximidade, bayan a 20-60 cm) muda tudo abaixo de 500 Hz. É ponto de partida.
7. O **medidor, os botões e a gravação do ganho** são os da V1 (compilados, nunca rodados).

## F4 — Perguntas para o design

1. A **Pico 2 de teste** serve como está (440 Hz L, 880 Hz R, −18 dBFS)? Prefere outro sinal (varredura, ruído rosa, pulsos para medir a latência)?
2. **Passa-altas de 25 Hz de 3ª ordem** (substituída por 2ª ordem na F5) tira **1,95 dB da E1 (41 Hz)** do bayan; de 2ª ordem tiraria ≈ 0,6 dB. Manter 3ª ou 2ª?
3. O modelo do EQ da Primo ignora o realce de 10-15 kHz da ficha (+5 dB): o `peaking −4 dB` em 13 kHz é uma tentativa; confirmar com a medição de uma cápsula na mão.
4. **Feature Unit** (mudo/volume do host): devo acrescentar já na UAC1 para aumentar a compatibilidade, ou só se o teste na Pico 2 mostrar que algum celular a exige?
5. **VID/PID:** 0xCAFE/0x4004 são provisórios. A SPEC diz que marca e certificação são tratadas fora; quando e com que identificador isso entra?

---

**Atende:** SPEC **R3MIC**, só a versão A (2 × Infineon IM72D128, RP2040, USB 2 canais, 24 bits, 48 kHz).
**Etapa:** F1, simulação no PC. Nada foi comprado, nenhum hardware foi usado, nenhum firmware foi compilado ainda (o F2 vem depois).
Tudo está em `minimic/firmware/sim/` (Python, numpy, scipy, numba). Gráficos e números em `minimic/firmware/sim/out/`.

Reprodução (cerca de 45 s):
`C:/Users/julia/.venvs/cadquery/Scripts/python.exe minimic/firmware/sim/run_f1.py` (aceita grupos: `resp ruido dist alias sat ganho medidor cpu arranque`),
`export_coefs.py` (escreve `out/coeficientes.json`, a entrada das tabelas do F2) e `clock_plan.py` (planos de clock).

## 1. Resumo (números principais)

| Pergunta | Resultado da simulação | Meta / ficha |
|---|---|---|
| −3 dB nos graves, cadeia digital sozinha | ≈ 2,8 Hz (−0,33 dB em 10 Hz, −0,02 dB em 41 Hz) | — |
| −3 dB, sensor (1ª ordem 11 Hz, **hipótese**) + cadeia | **11,7 Hz** (−2,0 dB em 15 Hz; −0,32 dB em 41 Hz, a E1 do bayan) | ≤ 15 Hz: **cumpre** |
| Ondulação de 100 Hz a 16 kHz | −0,005 a +0,155 dB (pico em 14 kHz, por causa da compensação) | < 0,5 dB: **cumpre** |
| Fim da banda | +0,01 dB em 20 kHz, −0,64 em 22 kHz, −6,5 em 24 kHz | — |
| Excesso de ruído que a cadeia soma ao fluxo de bits | **+0,08 a +0,12 dB(A)** (sinc⁵) contra uma decimação ideal (parede de tijolo) | — |
| Faixa dinâmica do caminho digital (modulador sintético, 20 Hz–20 kHz) | 101 dB | — |
| Ruído total simulado (sensor + cadeia) | −108,4 dBFS(A) = 24,6 dB SPL(A), SNR 69,4 dB(A) | ficha 22,5 dB SPL(A) / 71,5 dB(A) (ver §4) |
| Distorção do caminho digital (sensor linear) | harmônicas < −133 dBc; THD+N −96 dB a −6 dBFS, limitado pelo ruído do modulador sintético | — |
| Rejeição de aliasing, 28 kHz a 1,4 MHz | **≥ 88 dB** dentro de 0–20 kHz (medida e analítica); o pior ponto é 28–32 kHz | meta própria ≥ 80 dB |
| Erro do ganho (29 degraus) | 0,0002 dB | — |
| Estalo no ganho (banda lateral fora de ±300 Hz) | rampa −91 dB (+1,5 dB), −80 dB (+42 dB); degrau seco: −70 e −54 dB | sem estalo |
| Medidor | limiares exatos a 1 kHz; queda **20,0 dB/s**; ataque no mesmo bloco de 1 ms | SPEC §3: ~20 dB/s |
| SAT | pisca a 8 Hz, dura 2 s depois do último evento, os dois vermelhos piscam junto | SPEC R3MIC §3 |
| **CPU no RP2040, 2 canais** | **91 Mciclos/s (pessimista) / 75 (otimista)**: 69 % / 56 % de um núcleo a 133 MHz; 59 % / 49 % a 153,6 MHz; 46 % / 37 % a 200 MHz | cabe |

Resposta curta às duas perguntas de risco: **sim, o filtro mantém os graves de 15–40 Hz** (o que corta é o sensor e o bloqueio de DC em 2,8 Hz, e juntos ficam em 11,7 Hz), e **cabe no RP2040**, com folga razoável só se o DSP ficar num núcleo e o USB e a interface no outro (§5, §8).

## 2. Cadeia simulada e parâmetros (a que vai para o F2)

Escala: 2²³ = fundo de escala (0 dBFS de seno, pico). Tudo em inteiros; o simulador usa a mesma aritmética (LUT de bytes, Q17, deslocamentos).

```
IM72D128 ×2 → linha PDM única, 3,072 MHz, 2 bits por período de clock (um por canal)
 → PIO (autopush de 32 bits, MSB = mais antigo) → DMA em blocos de 1 ms (192 words)
 → desentrelaçar (truque de bits, 20 operações por word) → 2 fluxos de 16 bits
 → sinc⁵ por LUT, R = 16  → 192 kHz       (10 consultas de 256 entradas int32 por saída)
 → meia-banda 23 taps, 192 → 96 kHz      (Q17)
 → meia-banda 71 taps,  96 → 48 kHz      (Q17)
 → compensação 3 taps [−0,0252  1,0504  −0,0252] (Q15)
 → bloqueio de DC 1ª ordem, ≈ 2,8 Hz
 → ganho 0…+42 dB, 29 passos de 1,5 dB, rampa de um polo → clamp ±(2²³−1)
 → USB (2 canais, 24 bits)  e  medidor / SAT
```

| Bloco | Parâmetros | Observação |
|---|---|---|
| Sinc⁵, R = 16 | núcleo de 76 taps (soma 16⁵ = 2²⁰), tabelas escaladas ×8 → fundo de escala exato 2²³ | Tabelas de 10 × 256 × 4 B = 10 KB em SRAM. Sinc⁴ custa 4,6 Mc/s a menos, mas deixa +0,35 a +0,85 dB(A) de ruído dobrado (modulador de 5ª e de 4ª ordem). Fica o sinc⁵. |
| Meia-banda 192 → 96 kHz | Kaiser β 10,06, 23 taps, banda passante 20 kHz, parada 76 kHz, projeto 100 dB | Q17: parada real −89 dB. 6 pares de taps. |
| Meia-banda 96 → 48 kHz | Kaiser β 8,96, 71 taps, passante 20 kHz, parada 28 kHz, projeto 90 dB | Q17: parada real −87 dB. 18 pares. Com Q15 a parada piorava para −77 dB: **Q17 é necessário** (sem custo, ver abaixo). |
| MAC no M0+ | dado de 24 bits dividido em duas metades de 12 bits × coeficiente de 18 bits | acumuladores de no máximo 2^29,8: cabem em 32 bits, 2 multiplicações de 32 bits por tap, sem 64 bits |
| Compensação | 3 taps Q15, +0,78 dB em 20 kHz | cancela a queda do sinc⁵ (−0,5 dB em 16 kHz) com erro residual de +0,15 dB |
| Bloqueio de DC | `dc += (d>>12) + (d>>13)`, 8 bits fracionários, α = 3/8192 → 2,8 Hz | arranque rápido: nas primeiras 8192 amostras o deslocamento cresce de 1 a 12 |
| Ganho | tabela de 29 valores Q24 (máximo 126 × 2²⁴, cabe em 31 bits), `g += (alvo−g) >> 9` (τ = 10,7 ms) | multiplicação 24 × 32 bits com produto de 64 bits (≈ 30 ciclos no M0+); 99 % do degrau em 29 ms (1,5 dB) e 49 ms (+42 dB) |
| Medidor | pico por bloco de 1 ms de max(\|L\|, \|R\|) depois do ganho; queda `lvl −= lvl>>9 + lvl>>11 − lvl>>13` por ms | limiares inteiros em `out/coeficientes.json` |
| SAT | (a) saída ≥ −0,1 dBFS (corte) ou (b) pico antes do ganho, depois do DC, ≥ −4,6 dBFS; 2 s a partir do último evento; pisca com período de 125 ms (8 Hz) e força os dois vermelhos a piscarem juntos | (b) é o limiar do **sensor simulado**: precisa de calibração com o sensor real (§4) |

Latência do caminho: cerca de 0,46 ms (HB de 71 taps a 96 kHz = 0,37 ms; o resto é pouco).

Formato dos bits no fio (ficha IM72D128VV01 v1.2, tabela 8): o canal com LR = GND põe o dado na borda de descida do CLK e o com LR = VDD na de subida, os dois na mesma linha, alta impedância na outra metade. O dado fica válido até 100 ns depois da borda (tDV) e vai a alta impedância 5 a 30 ns depois da próxima. Pressão positiva = mais 1s. O PIO lê duas vezes por período; os bits pares e ímpares da sequência são os dois canais (o simulador tem o desentrelaçamento verificado bit a bit).

## 3. Resultados detalhados

### 3.1 Resposta em frequência (`out/resposta_frequencia.png`)
Medida com tons de 10 Hz a 24 kHz entrando como fluxo PDM de verdade (ajuste de senoide, 33 frequências). Cadeia sozinha: −0,33 dB em 10 Hz, −0,15 em 15 Hz, −0,02 em 41 Hz, +0,14 em 16 kHz, +0,01 em 20 kHz. Com o sensor como filtro de 1ª ordem em 11 Hz: −3,77 dB em 10 Hz, −2,02 em 15 Hz, −0,32 em 41 Hz; −3 dB em 11,7 Hz. Se o sensor real for de 2ª ordem com −3 dB em 11 Hz, o conjunto fica em torno de 11,5 Hz (a ficha dá só "queda em 11 Hz", sem a ordem). Isso supõe que a queda de 11 Hz é a do sensor com a variante **VV01**; a V01 cai em 20 Hz e então o conjunto ficaria perto de 20 Hz, fora da meta: a E1 deve comprar a VV01.

### 3.2 Ruído e SNR (`out/ruido.png`, tabela em `resultados.json`)
Ruído do sensor modelado como branco, calibrado para SNR 71,5 dB(A) a 94 dB SPL (−36 dBFS). Com um modulador sintético de 5ª ordem (OBG 1,3, 1 bit), o ruído total fica em −108,4 dBFS(A), ou seja, 2,1 dB acima do alvo da ficha (−110,5). **Essa diferença é do modulador sintético, não da cadeia**: a mesma sequência de bits, decimada de forma ideal (parede de tijolo 20 Hz–20 kHz), dá −108,5 dBFS(A); a cadeia inteira soma só +0,08 dB(A) em cima disso (sinc⁴: +0,19; sem sensor, com modulador de 4ª ordem: +0,11 contra +0,84 do sinc⁴). O ruído de arredondamento dos inteiros está dentro desses números. O modulador real do IM72D128 já está contado nos 71,5 dB(A) da ficha, então o número que vale é o excesso da cadeia.
Sem filtro, o ruído de quantização do modulador sintético sobe forte acima de 8 kHz (ver gráfico); o sinc⁵ mais as meias-bandas o seguram.

### 3.3 Distorção (`out/distorcao.png`)
Sensor linear, sem ruído, bin coerente (FFT de 65 536 pontos, Blackman-Harris). Harmônicas 2 a 5 de 41 Hz e de 1 kHz: de −133 a −170 dBc. THD+N (20 Hz–20 kHz): 41 Hz a −6 dBFS −96,0 dB; 41 Hz a −26 dBFS −74,9 dB; 1 kHz a −6 dBFS −95,6 dB; acorde de lá menor com E1 (5 tons a −20 dBFS) −88,3 dB; acorde forte (5 tons a −18 dBFS) −90,5 dB. Esses números são o piso de ruído (o THD em si é o ruído de quantização do modulador sintético), não distorção da cadeia; não aparecem produtos de intermodulação acima do piso.

### 3.4 Aliasing (`out/alias.png`)
Tons de 0,3 de amplitude entrando em 26 kHz a 1,4 MHz, medida a amplitude na frequência dobrada: 28 a 32 kHz −90 a −92 dB, 36 a 100 kHz −93 a −131 dB, acima de 150 kHz −120 a −170 dB. Pior caso analítico (qualquer frequência que dobra para dentro de 0–20 kHz): −88,1 dB. Um tom de 37,5 kHz (a ressonância do sensor) cai em 10,5 kHz a −92,7 dB. Tons entre 20 e 28 kHz dobram para 20–28 kHz, fora da banda de interesse (26 kHz → 22 kHz a −25 dB, como em qualquer conversor de 48 kHz).

### 3.5 Saturação (`out/saturacao.png`)
- **Sensor** (soft-clip ajustado para 10 % de THD em 128 dB SPL, que é a definição de AOP da ficha; a 125 dB dá 1,4 %): 120 dB SPL = −10 dBFS sem distorção, 124 dB = 0,5 %, 128 dB = 10 %. Acima de 126 dB o pico de saída praticamente não sobe mais (−4,3 dBFS no modelo): o pico por amostra **não separa** 127 de 130 dB SPL. O limiar SAT do sensor em −4,6 dBFS acende a partir de 127 dB SPL (sem acender em 126). O que o limiar significa precisa ser calibrado com o sensor real (§7).
- **Ganho:** a 1 kHz e −30 dBFS o pico segue o ganho exatamente até +30 dB (0 dBFS); acima disso corta no limite de 24 bits (sem volta de fase, sem *wrap*) e a SAT acende por corte.

### 3.6 Ganho e estalos (`out/ganho.png`)
Erro máximo de 0,0002 dB nos 29 degraus. Com rampa de um polo (`>> 9`) a banda lateral de um degrau de +1,5 dB em 1 kHz fica em −91 dB (seco: −70 dB); o salto 0 → +42 dB fica em −80 dB (seco: −54 dB). A variação de ganho por amostra cai de 16 % (+1,5 dB seco) e 99 % (+42 dB seco) para 0,03 % e 0,2 %.

### 3.7 Medidor e SAT (`out/medidor.png`)
- Limiares: erro de 0,00 dB a 1 kHz nos 11 degraus (−0,1 dB no "0": o degrau 0 dBFS vale pico ≥ −0,1 dBFS, e é o mesmo limite do SAT por corte). A 8 kHz e 16 kHz, o pico **por amostra** subestima o pico verdadeiro em até 1,25 dB no pior caso de fase (6 e 3 amostras por ciclo). Para um medidor de LEDs é aceitável; o bayan tem energia útil abaixo de ~4 kHz (erro máximo 0,3 dB em 4 kHz).
- Ataque: um pulso de uma amostra a −10 dBFS acende na hora, no bloco de 1 ms em que ocorre (7 LEDs).
- Queda: 20,0 dB/s (o LED de −42 apaga 2,05 s depois de um pico de −1 dBFS).
- SAT: um corte de 0,5 s mantém o SAT piscando por 1,94 s depois do último corte (2437 ms no total), a 7,8 Hz medidos em janela finita (8 Hz de projeto); os LEDs de −3 e 0 dBFS seguem o SAT exatamente. Sem evento (pico de −6 dBFS) o SAT fica apagado.

### 3.8 Arranque (`out/arranque.png`)
O DC de saída do IM72D128 é −80 dBFS (LR = GND) ou **−40 dBFS** (LR = VDD) segundo a ficha. Com o bloqueio de DC só de 2,8 Hz o canal L leva 130 ms para cair abaixo de −60 dBFS (pico de −55 dBFS depois de 100 ms, que com +42 dB viram −13 dBFS). Com o arranque rápido leva 12 ms (−72 dBFS depois de 100 ms). **O firmware deve usar o arranque rápido e manter saída e medidor mudos por 50 ms depois de ligar o PDM** (a ficha tem tom ocioso de até 3 ms e um tempo de arranque de dezenas de ms, ±0,5 dB e ±0,2 dB; os valores no PDF que consegui ler ficaram embaralhados, a confirmar).

### 3.9 Carga de CPU (`out/cpu.png`)
Conta de ciclos por amostra no Cortex-M0+ (sem multiplicador de 64 bits, 1 ciclo por `MULS`, carga de SRAM em 2 ciclos). **Hipóteses:** código e tabelas em SRAM (não em flash/XIP), sem esperas de barramento (os DMA do PIO e do USB roubam alguns ciclos), um núcleo só.

| Bloco | Rotina | Mc/s pessimista | Mc/s otimista |
|---|---|---|---|
| Desentrelaçar | 26 ciclos por word (192 000 words/s) | 5,0 | 5,0 |
| Sinc⁵ por LUT | 10 consultas × (6 \| 5 ciclos) + 8 por saída, 2 × 192 k saídas/s | 26,1 | 22,3 |
| Meia-banda 192 → 96 | 6 pares × (14 \| 10 ciclos) + 20 por saída | 20,0 | 15,4 |
| Meia-banda 96 → 48 | 18 pares × (14 \| 10) + 20 por saída | 26,1 | 19,2 |
| Compensação, DC | 28 e 14 ciclos por amostra | 4,0 | 4,0 |
| Ganho (produto de 64 bits 30 \| 20 ciclos), clamp, rampa | por quadro de 2 canais | 4,3 | 3,4 |
| Medidor | | 0,6 | 0,6 |
| USB (cópia de 24 bits + interrupção TinyUSB a 1 kHz) | **estimativa a verificar no F2** | 4,0 | 4,0 |
| LEDs (charlieplex, medidor), botões, flash | estimativa | 1,0 | 1,0 |
| **Total** | | **91,2** | **74,8** |

| Clock | pessimista | otimista |
|---|---|---|
| 133 MHz | 69 % | 56 % |
| 153,6 MHz | 59 % | 49 % |
| 200 MHz | 46 % | 37 % |

(Só o DSP, sem USB e LEDs, a 133 MHz: 65 % pessimista.) Alavancas já medidas, caso apertasse: sinc⁴ (−4,6 Mc/s, mais ruído dobrado), banda passante de 18 kHz na última meia-banda (47 taps em vez de 71, −8,1 Mc/s), apagar os taps externos de ±1 do Q17, e o desentrelaçamento feito no próprio PIO com duas máquinas de estado (−5 Mc/s, mas tem risco de temporização, ver §6).

## 4. O que ficou como suposição

1. **Ficha lida:** IM72D128**VV01** v1.2 (2025-05-04): sensibilidade −36 dBFS a 1 kHz e 94 dB SPL (±1 dB), AOP 128 dB SPL (10 % THD), SNR 71,5 dB(A) a 3,072 MHz (70,5 a 2,4 MHz), queda em 11 Hz, clock até 3,072 MHz no modo de alto desempenho (430 µA típicos por sensor), L/R por pino. **Daqui sai "130 dB SPL = 0 dBFS de seno"**, então 128 dB SPL ≈ −2 dBFS, e a SPEC ("0 dBFS ≈ 128 dB SPL") está na ordem certa de grandeza. Os intervalos exatos de clock de cada modo e o tempo de arranque saíram embaralhados do PDF e não foram usados.
2. **Sensor sintético, não o real:** ruído branco com SNR 71,5 dB(A); queda de 11 Hz de 1ª ordem (a ficha dá só a frequência); saturação por soft-clip tipo `x / (1 + |x/0,606|¹⁰)^0,1` calibrada para dar 10 % de THD em 128 dB SPL (não é a curva real, que a ficha não dá); modulador de 5ª ordem, 1 bit, OBG 1,3 (o interno do IM72D128 é desconhecido). DC de −40 e −80 dBFS conforme a ficha. A 130 dB SPL e acima, o modulador de 4ª ordem com OBG 1,5 saía da estabilidade; por isso o de 5ª com OBG 1,3.
3. **Limiar SAT (b):** −4,6 dBFS pico após o DC e antes do ganho é calibrado no modelo; só com o sensor real (alto-falante a 128 dB SPL, F3) sabemos em que dBFS o sensor real corta. O limiar é uma constante.
4. **CPU:** hipóteses da §3.9; sem compilar para o M0+ não sei o número de ciclos real dos laços, nem a espera da flash (a conta supõe tudo em SRAM).
5. **Calibração absoluta** (−36 dBFS a 94 dB SPL ±1 dB) vale para os dois canais com a mesma sensibilidade nominal; o pareamento L/R de ±1 dB é da ficha e nada o corrige no firmware (SPEC: sem processamento além de ganho e DC).

## 5. Riscos

1. **Clock PDM: jitter.** Com cristal de 12 MHz e `sys_clk` de 133 MHz, o divisor do PIO é fracionário e a borda do CLK treme de ±1 ciclo de `sys` (7,5 ns). Para um modulador de tempo discreto o efeito é desprezível (−100 dB), para um de tempo contínuo não sei, e a ficha não diz. `clock_plan.py` mostra que **com o cristal de 12 MHz de sempre dá para ter `sys_clk` = 153,6 MHz exatos** (VCO 768 MHz, 64/5, PIO ÷ 5 com 10 ciclos por período de PDM) **e USB em 48,000 MHz exatos**, tudo com divisor inteiro; o preço é rodar o RP2040 20 % acima dos 133 MHz da ficha (tensão do regulador interno a 1,15 V, que o SDK permite; a conferir na Fase 2). Outra opção: 147,43 MHz (−190 ppm no PDM). Um cristal de 12,288 MHz também fecha exato (e dá USB exato com refdiv 2 / fb 125), mas **o USB de boot do RP2040 pressupõe 12 MHz** e deixaria de funcionar; só sobraria o SWD. **Pergunta ao design / eletrônica no fim.**
2. **Tempo do PIO.** Os dois sensores só garantem dado válido 100 ns depois da borda (tDV) e soltam 5 a 30 ns depois da próxima. Com 10 ciclos por período a 153,6 MHz (32,6 ns por ciclo), a leitura cai 130 ns depois de cada borda, com 30 ns de margem; precisa do bypass do sincronizador de entrada do pino DATA. Com 133 MHz fracionário a margem é parecida. Isso só se confirma na bancada (osciloscópio) na Fase 2.
3. **Carga de CPU de 59 a 69 % de um núcleo.** Cabe, mas um USB com muita carga de interrupção, ou uma cópia mal feita, pode comer a margem. Plano: DSP em interrupção de DMA a 1 kHz no **núcleo 1**; USB, LEDs, botões, flash no núcleo 0.
4. **Variante do sensor.** Só a **VV01** (11 Hz) cumpre "−3 dB em ≤ 15 Hz"; a V01 cai em 20 Hz (§3.1).
5. **Sensores a 128 dB SPL com o sistema do celular.** Android e iOS podem aplicar filtros de graves e AGC conforme o app; fora do nosso controle (SPEC §6).
6. **Gravação em flash do ganho** (3 s depois da última mudança, rodízio em 4 setores): bloqueia o núcleo que executa da flash por alguns ms durante o apagamento; usar o núcleo 0 (UI) com o DSP em SRAM no núcleo 1, para não haver falha no áudio.
7. **Toolchain não instalada.** `arduino-cli core list` só tem `arduino:avr` e `teensy:avr`, sem arduino-pico, pico-sdk, nem arm-none-eabi-gcc. O F2 precisa instalar um deles (pico-sdk com CMake ou o núcleo arduino-pico); pergunto antes de instalar.

## 6. Plano do F2

Blocos do firmware (pico-sdk ou arduino-pico, a decidir com o J; recomendo pico-sdk + TinyUSB pelo controle do DMA/PIO):

1. **Clock e PLL:** `sys` 153,6 MHz e USB 48 MHz exatos (cristal de 12 MHz); opção de compilação para 133 MHz fracionário.
2. **PIO** `pdm_stereo` (programa de 4 instruções com `side-set` para o CLK, 10 ciclos por período, duas leituras por período em 130 ns depois de cada borda, `in pins,1` com autopush de 32 bits, deslocamento à esquerda, bypass do sincronizador no pino DATA) e **DMA** em anel de 192 words (1 ms), duas cadeias de canais ping-pong.
3. **DSP** (núcleo 1, em RAM): desentrelaçar, sinc⁵ LUT, as duas meias-bandas, compensação, DC, ganho; coeficientes e tabelas geradas por script a partir de `out/coeficientes.json`.
4. **Medidor e SAT** a 1 ms; 11 + 1 LEDs diretos por GPIO com PWM por brilho (o azul e os vermelhos).
5. **Barra de ganho:** 15 LEDs por charlieplexing (5 pinos), no máximo 2 LEDs acesos (posição ou meio passo), varredura a ≥ 1 kHz.
6. **Botões − e +:** repetição ao segurar (500 ms, depois 8 passos/s), debounce de 10 ms, passo de 1,5 dB; padrão +12 dB.
7. **Flash:** ganho guardado 3 s depois da última mudança, em 4 setores de 4 KB com 16 slots cada (rodízio; ≈ 6 milhões de gravações).
8. **USB:** áudio de entrada, 2 canais, 24 bits, 48 kHz, 288 bytes por frame de 1 ms; fonte assíncrona (sem endpoint de feedback; pacotes de 47, 48 ou 49 amostras guiados pelo nível do FIFO). **Dois caminhos, decididos em celular real na Fase 2:** (a) UAC2 com TinyUSB (já tem classe de áudio no pico-sdk); (b) UAC1 (descritores próprios, driver de classe do TinyUSB escrito à mão). Eu não sei qual dos dois cada Android e cada iPhone aceita sem teste; é item de verificação F3, com modelo, sistema e resultado.
9. **Consumo:** medir no hardware; estimativa preliminar: RP2040 a 153,6 MHz com um núcleo em DSP, 25 a 35 mA (a confirmar), 2 sensores = 0,9 mA, LEDs conforme a eletrônica. Com o limite de 100 mA do USB. **Quem fecha é a `POWER.md`.**
10. **Verificação sem hardware no F2:** compilação limpa (arm-none-eabi), teste no PC do mesmo código C do DSP contra a simulação em Python (mesmos vetores de bits), medida de ciclos no simulador se houver, e checagem cruzada do mapa de pinos × `pcb/PINOS.md`.

### Pinos que preciso da eletrônica (peço, não decido o contrato `pcb/PINOS.md`)

| Função | Quantidade | Requisitos |
|---|---|---|
| PDM CLK | 1 GPIO (saída) | com resistor série curto (cerca de 100 Ω) perto do RP2040; cada sensor recebe o mesmo CLK |
| PDM DATA | 1 GPIO (entrada), linha única compartilhada pelos dois sensores | o PIO lê o pino de DATA; a ficha usa terminação RTERM no barramento; preciso saber o valor |
| Medidor | 12 GPIOs (11 LEDs + SAT azul), diretos | um resistor por LED; corrente por pino dentro do limite do RP2040 |
| Barra de ganho | 5 GPIOs (charlieplexing, 15 LEDs) | um resistor por pino; a eletrônica confirma contra 2 × 74HC595 |
| Botões − e + | 2 GPIOs (entrada, pull-up interno) | |
| LR dos sensores | fixo em hardware | L = LR no VDD (DC −40 dBFS), R = LR no GND (DC −80 dBFS); me diga qual lado é L na placa, a troca é só um bit |
| Cristal | 12 MHz (padrão) | o plano de clock da §5 depende dele; **não use 12,288 MHz** sem falar comigo (USB de boot) |
| Teste | SWD (2 pinos) + BOOTSEL | já previstos |

Contando CLK + DATA + 12 + 5 + 2 = **21 GPIOs**, como na SPEC.

## 7. Verificação que fica para a Fase 2 (não tentada)

Ruído próprio medido com o sensor tapado, resposta contra um microfone de referência, calibração do limiar SAT (b) a 128 dB SPL, jitter do CLK no osciloscópio, margem de tempo do PIO, consumo real, e a lista de celulares (modelo, sistema, resultado) para UAC1 × UAC2. Nada foi gravado em hardware do J.

## Perguntas para o design (F1)

1. **Cristal e clock (R3MIC, §5-1):** posso contar com o cristal de 12 MHz comum e rodar o RP2040 a **153,6 MHz** (20 % acima do nominal, com a tensão do regulador interno em 1,15 V)? Se a resposta for "só 133 MHz", o PDM sai do divisor fracionário e o jitter da borda vira questão de bancada.
2. **Sensor:** confirmam que só se compra a **IM72D128VV01** (queda em 11 Hz)? A V01 (20 Hz) não cumpre a meta de graves.
3. **Mudos no arranque:** tudo bem a saída ficar muda por ~50 ms depois de ligar (o DC de −40 dBFS do L precisa assentar), e que o medidor também não reaja nesse tempo?
4. **Pior caso do pico por amostra:** o medidor mostra o pico **por amostra**, que subestima em até 1,25 dB tons de 8–16 kHz. Aceito, ou prefere um estimador de pico verdadeiro (custa uns 3 Mc/s)?
5. **SAT do sensor:** aceitam que o limiar seja uma constante calibrada na Fase 2 (hoje −4,6 dBFS no modelo), em vez de "128 dB SPL" fixo na SPEC? O pico por amostra do sensor real quase não sobe entre 126 e 130 dB SPL, então "128 dB" só se define de forma indireta (ou por THD).
6. **Ferramentas:** posso instalar o pico-sdk (cmake, arm-none-eabi-gcc) ou o núcleo arduino-pico na máquina do J para o F2? Qual dos dois prefere?
7. **UAC:** começo o F2 em UAC2 (TinyUSB nativo) e deixo o UAC1 como segundo caminho documentado, ou o contrário?
8. **Pinos:** a eletrônica fecha os 21 GPIOs acima em `pcb/PINOS.md`? Preciso do valor de RTERM e do resistor série do CLK, e de qual lado é L.

---

# F1b — orçamento com USB UAC2 e opções de CPU (R3MIC, SPEC §10 itens 8 a 12)

**Decisões do J, adotadas:** medidor por **pico por amostra** (item 4 do F1 fechado); toolchain **pico-sdk**; **UAC2**; mudo de 50 ms no arranque; clock de 153,6 MHz autorizado, mas **o J prefere margens**. Meta de folga: **≥ 40 % por núcleo no pior caso.** Script: `minimic/firmware/sim/f1b.py` (gera `out/f1b.json`, `out/f1b_variantes.png`, `out/f1b_opcoes.png`). Nada foi instalado, compilado nem gravado.

## F1b.1 O que o F1 não contava

O total de 91 Mc/s do F1 trazia o USB como 4 Mc/s "a verificar". Agora a conta inclui a pilha, a interface e uma margem de barramento. **Todas as contas abaixo são estimativas de ciclos por contagem de instruções, sem compilar; as hipóteses estão na tabela.**

| Item | Hipótese | RP2040 pess. / otim. (Mc/s) | RP2350 M33 pess. / otim. |
|---|---|---|---|
| USB UAC2, TinyUSB audio, 1 quadro/ms | por ms: IRQ de fim de buffer do EP IN (`dcd_rp2040`) ≈ 700, fila de eventos + `tud_task` ≈ 1200, driver de áudio (copia FIFO → buffer do EP, 288–294 B) ≈ 1500, empacotar 24 bits ≈ 0 (o DSP já grava empacotado), controle de nível de FIFO ≈ 200, SOF e pedidos de controle ≈ 600; o pessimista soma cache frio e filas: 9 000 ciclos/ms | **9,0 / 4,0** | 6,5 / 2,8 |
| LEDs | PWM por **hardware** nos 12 do medidor (zero CPU depois de configurar; só o duty a cada ms); charlieplex por interrupção de timer a 2 kHz (ou PIO + DMA, zero CPU); **brilho igual por cor** = um duty por cor (verde, amarelo, vermelho, azul), constantes em tabela; **meio brilho** do charlieplex = metade do tempo da fatia | 0,9 / 0,45 (LEDs) | — |
| Botões | debounce a 1 kHz + repetição | 0,15 / 0,08 | — |
| Flash do ganho | só 3 s depois da última mudança: programação de 1 página (≈ 0,5 a 1 ms) a cada gravação; apagamento de setor (≈ 45 ms) a cada 16 gravações (rodízio de páginas) | média < 0,1 | — |
| Contenção de SRAM / DMA | +10 % em todo o pior caso (suposição: duas CPUs e DMA nos mesmos bancos; tabelas do sinc em bancos separados dos buffers do USB) | ×1,10 | ×1,10 |

**Restrição de pinos:** o PWM do RP2040 tem 16 canais (GPIO *n*: fatia (n/2) mod 8, canal n mod 2); os 12 LEDs do medidor precisam de GPIOs que **não repitam** (fatia, canal): GPIO *n* e *n*+16 colidem. É pedido à eletrônica (§F1b.7).

**Pilha UAC2 (TinyUSB, `CFG_TUD_AUDIO`):** dispositivo só de entrada: entidade de relógio interna de 48 kHz fixa (sem lista de taxas), terminal de entrada "microfone" com 2 canais, **sem unidade de função** (mudo e volume do host brigariam com o ganho dos LEDs), terminal de saída USB; interface de fluxo com *alt 0* sem banda e *alt 1* de 2 canais × 3 bytes; **endpoint isócrono IN, assíncrono** (atributos 0x05, sem endpoint de realimentação, porque o relógio de amostragem é nosso, o cristal), tamanho máximo **294 B** (49 quadros × 6 B), nominal 288 B/ms: 2,3 Mbit/s dos 12 do Full Speed. **Controle de taxa:** o cristal e o relógio SOF do host diferem de algumas dezenas de ppm; o nível do FIFO escolhe o tamanho do pacote (47, 48 ou 49 quadros), sem reamostragem; FIFO do USB com 4 ms. Se o TinyUSB não deixar o tamanho do pacote variar, o F2 escreve o tratamento de `tx_done` à mão (risco médio, a verificar).

## F1b.2 Variantes do DSP (custo em atenuação, medido na simulação)

Mesmo fluxo de bits em todas (ruído do sensor, 2,4 s). "Alias" = pior ganho, acima de 20 kHz, de qualquer frequência que dobra para dentro da banda indicada; "ruído" = excesso A-ponderado sobre a decimação ideal; DSP em Mc/s do RP2040 (pess. / otim.), só o DSP.

| Variante | Taps das meias-bandas | Alias → 0–16 kHz | Alias → 0–20 kHz | Ondulação 100 Hz–16 kHz; ganho em 20 kHz | Ruído | DSP RP2040 (Mc/s) |
|---|---|---|---|---|---|---|
| **Base** (sinc⁵ R16, HB 100/90 dB, passante 20 kHz) | 23 + 71 | −90 dB | −88 dB | 0 a +0,08 dB; −0,12 dB | +0,01 dB | 87,0 / 70,2 |
| HB de 80 dB | 19 + 63 | −87 dB | −79 dB | idem | +0,02 | 81,6 / 66,4 |
| Passante 18 kHz, 90 dB | 23 + 47 | −90 dB | −36 dB (os 18 a 20 kHz dobram para dentro) | idem; −0,27 dB | 0,00 | 78,9 / 64,5 |
| Passante 18 kHz, 80 dB | 19 + 43 | −86 dB | −36 dB | idem; −0,29 dB | +0,01 | 74,9 / 61,6 |
| Sinc⁴ R16 + base | 23 + 71 | −83 dB | −75 dB | idem | +0,06 | 82,4 / 66,4 |
| **K**: sinc⁶ **R32** → 96 kHz, **uma** meia-banda de 71 taps, compensação de 5 taps | 71 | −84 dB | −70 dB | −0,13 a +0,03 dB; −0,41 dB | −0,08 | **70,9 / 57,8** |
| K5: sinc⁵ R32, uma meia-banda | 71 | −70 dB | −58 dB | idem | +0,19 | 66,3 / 53,9 |
| K18: sinc⁶ R32, passante 18 kHz, 80 dB | 43 | −84 dB | −39 dB | −0,58 dB em 20 kHz | −0,09 | 61,5 / 51,0 |

Leitura: menos taps custa atenuação e a economia é pequena (de 5 a 16 Mc/s). A variante **K** poupa 16 Mc/s (−18 %) ao tirar a meia-banda de 192 → 96 kHz; o preço é aliasing de −70 dB em 20–28 kHz (contra −88) e −0,41 dB em 20 kHz (as tabelas passam a arredondar em 2⁻⁷ LSB por entrada, −135 dBFS, desprezível). **Não vale aceitar essa perda se os 40 % já vêm de outro lado (§F1b.4).**

Outras otimizações do RP2040, avaliadas:
- **Desentrelaçar no PIO:** duas máquinas de estado em lockstep, uma por canal (a segunda sem `side-set`, ligada com `pio_enable_sm_mask_in_sync`), cada uma já entrega um fluxo por canal: **−6 Mc/s** e nenhum risco de clock, mas ocupa 1 SM a mais e exige a fase certa entre elas (medir na bancada). Opcional.
- **DMA:** já traz os bits (zero CPU). Também poderia copiar a saída para o buffer do USB (−0,4 Mc/s), pouco ganho. O sniffer do DMA soma mas não conta bits; uma sinc inteira por DMA encadeado (endereços de tabela montados pelo PIO) é possível em teoria, de risco alto: **descartado**.
- **Pré-decimação no PIO:** o PIO não tem somador; contar 1s de 16 bits custaria mais instruções do que cabem por período de PDM. **Descartado.**
- **Tabelas e código em SRAM:** já assumido; o programa inteiro em RAM (`copy_to_ram`) tira a flash do caminho do áudio e permite apagar a flash sem parar o DSP nem o USB (nenhum acesso a XIP). 10 KB de tabelas + ≈ 60 KB de TinyUSB e código (estimativa) dos 264 KB.
- **PDM a 2,4 MHz** (ficha: SNR 70,5 contra 71,5 dB(A)): decimar 50 = 25 × 2 pede quadros de 25 bits (desalinhados de bytes: 8 fases de tabela, ≈ 128 KB de SRAM), poupa uns 8 Mc/s, perde 1 dB de SNR e perde o divisor inteiro. **Não recomendado** (estimativa, não simulada).
- **Divisão de núcleos (a mais eficaz):** núcleo 1 = desentrelaçar + sinc + meia-banda 192 → 96, em interrupção de DMA a 1 kHz, tudo em RAM; núcleo 0 = meia-banda 96 → 48, compensação, DC, ganho, medidor, USB, LEDs, botões, flash. Falam por um anel de 96 amostras/ms por canal (768 kB/s).

## F1b.3 Opções comparadas (pior caso = pessimista, +10 % de contenção)

Os valores do núcleo 0 incluem USB 9,0 + interface 1,25 Mc/s. Divisão: núcleo 1 = desentrelaçar + sinc + HB1 (52,2 Mc/s pess., base); núcleo 0 = o resto (45,0).

| Opção | Mc/s por núcleo (pess.) | Folga por núcleo, pior caso | Folga, caso otimista | Sobra para erro | Risco |
|---|---|---|---|---|---|
| **a1** RP2040 133 MHz, núcleo único, DSP base | 97,3 | **20 %** | 44 % | nenhuma | alto: não cumpre 40 % |
| **a2** RP2040 133 MHz, 2 núcleos, DSP base | 45,0 / 52,2 | **63 % / 57 %** | 77 % / 67 % | > 20 Mc/s em cada núcleo | baixo no CPU; **clock PDM fracionário** (jitter de ±7,5 ns na borda do CLK) |
| **a3** 133 MHz, 2 núcleos, DSP K | 45,8 / 35,3 | 62 % / 71 % | 76 % / 77 % | mais | igual ao a2, com 18 dB menos de aliasing; sem necessidade |
| **b1** RP2040 153,6 MHz, núcleo único, DSP base | 97,3 | **30 %** | 51 % | pouca | médio: não cumpre 40 % |
| **b2** RP2040 153,6 MHz, 2 núcleos, DSP base | 45,0 / 52,2 | **68 % / 63 %** | 80 % / 72 % | ≥ 30 Mc/s em cada núcleo | baixo; clock PDM **exato** (÷ 5 no PIO) |
| **b3** 153,6 MHz, 2 núcleos, DSP K | 45,8 / 35,3 | 67 % / 75 % | 79 % / 80 % | mais | só se faltar CPU |
| **c1** RP2350A 150 MHz (M33), núcleo único, DSP base | 52,9 | 61 % | 75 % | boa | **suposição:** contagens do M33 (SMLAL de 32×32+64 em 1 ciclo, cargas em pipeline: lookup 4, par de MAC 5, produto de 64 bits 4); em 150 MHz o divisor do PIO é fracionário (usar 153,6) |
| **c2** RP2350A 150 MHz, 2 núcleos | 21,8 / 31,1 | 84 % / 77 % | 91 % / 84 % | muita | o mesmo; **troca de peça**: footprint e pinout diferentes (QFN-60), estoque e preço na LCSC/JLCPCB não conferidos; errata de silício a conferir (suposição não verificada: GPIO com pull-down interno, corrigida em passo posterior) |

Barras em `out/f1b_opcoes.png`. **O que dá a folga é dividir os núcleos, não o clock**: com a divisão, até o RP2040 a 133 MHz cumpre os 40 %. O clock de 153,6 MHz soma ≈ 5 pontos de folga e, sobretudo, o **PDM exato**.

## F1b.4 Pontos do pior caso que a tabela não mostra

- **Apagamento de flash (≈ 45 ms, a cada 16 gravações):** com `copy_to_ram` nenhum código nem tabela vem da flash, então o apagamento não para o DSP nem o USB; só bloqueia o núcleo que chama a ROM (45 ms). Plano: chamar do **núcleo 1**, com o anel de DMA do PDM de 64 KB (≈ 83 ms de bits). O núcleo 1 recupera 45 ms em ≈ 26 ms (carga de 37 % em b2). O USB pode ter um vazio de 1 a 2 quadros, junto do toque do usuário no botão. A conferir na Fase 2.
- **Arranque:** mudo de 50 ms (aprovado) e arranque rápido do bloqueio de DC (F1, §3.8).
- **Medidor por pico por amostra:** subestima em até 1,25 dB tons de 8 a 16 kHz; aceito.

## F1b.5 Recomendação

**Opção b2: RP2040 a 153,6 MHz, os dois núcleos, DSP base do F1 (sinc⁵ R16, meias-bandas de 23 e 71 taps, aliasing −88 dB), programa inteiro em RAM.**
- Folga no pior caso: **68 % no núcleo 0 e 63 % no núcleo 1** (meta 40 %), 72 a 80 % no caso otimista. Mesmo com o USB custando o dobro do estimado (18 Mc/s), o núcleo 0 fica com ≈ 56 %.
- Qualidade intacta (aliasing −88 dB, ondulação < 0,2 dB).
- Clock exato: PDM com divisor inteiro (153,6 / 5 = 30,72 MHz de PIO, 10 ciclos por período) e USB em 48,000 MHz com o cristal de 12 MHz. O RP2040 roda 15 % acima de 133 MHz (regulador interno a 1,15 V; consumo a medir).
- Plano B sem overclock: **a2** (133 MHz, mesmos 2 núcleos), com 57 a 63 % de folga, mas volta ao divisor fracionário e ao jitter.
- **RP2350 (c2) fica como rota de evolução**, não neste ciclo: troca a peça, a eletrônica e o plano de pinos, e os números do M33 são suposição sem compilação.
- Reservas se algo apertar: PIO com 2 SMs para desentrelaçar (−6 Mc/s no núcleo 1), variante K (−16 Mc/s, com 18 dB menos de aliasing), sinc⁴ (−5 Mc/s).

**O que seria instalado (só com o OK do J; nada foi instalado):** pico-sdk 2.x com seus submódulos (TinyUSB incluído), Arm GNU Toolchain `arm-none-eabi` (≈ 0,5 GB), CMake ≥ 3.13, Ninja, `picotool`, Python 3 (já existe); no Windows, o instalador oficial do Raspberry Pi Pico ou a extensão do VS Code traz tudo; tamanho total estimado de 1 a 2 GB. Para o RP2350 o SDK precisa ser o 2.0 ou mais novo. Compilar não exige hardware.

## F1b.6 Pedidos à eletrônica (acréscimos ao F1; sem decidir `pcb/PINOS.md`)

- 12 GPIOs do medidor com **canais de PWM distintos** (nenhum par *n* e *n*+16); brilho igual por cor e meio brilho viram duty por cor: preciso da corrente e da intensidade luminosa de cada LED (verde, amarelo, vermelho, azul).
- 5 GPIOs quaisquer para o charlieplex (varredura por timer ou PIO).
- Cristal de **12 MHz** (já pedido), sem 12,288 MHz.

## Perguntas para o design (F1b)

1. **Recomendação b2** (RP2040 a 153,6 MHz, 2 núcleos, programa em RAM) aceita? Se o J preferir ficar nos 133 MHz, o plano a2 também cumpre 40 %, mas o PDM sai de divisor fracionário.
2. **Vazio de 1 a 2 quadros de USB a cada 16 gravações do ganho** (apagamento de flash) é aceitável, já que acontece logo depois de o usuário mexer no ganho? Alternativa: nunca apagar em uso (só gravar páginas livres e apagar ao ligar).
3. **UAC2 sem unidade de função (mudo/volume):** o celular não mostra controle de volume do microfone, só vale o ganho dos LEDs. Concordam?
4. **Pico-sdk:** posso instalar (lista em F1b.5) quando o J disser? Pede de 1 a 2 GB de disco.
5. **RP2350 como evolução:** a eletrônica abre um estudo de peça na E1 (QFN-60, estoque, preço, errata) ou fica fora deste ciclo?
6. **Brilho por cor:** a eletrônica pode passar a corrente nominal e a intensidade (mcd) de cada LED, para calcular os duty de PWM e o meio brilho do charlieplex?

---

# F2 — firmware do Liebling (R3MIC, SPEC §10 itens 13 a 17)

**Escopo:** RP2350A a 153,6 MHz, 2 núcleos, UAC2 (2 canais, 24 bits, 48 kHz), pico por amostra, mudo de 50 ms, pico-sdk. Código em `minimic/firmware/liebling/` (projeto CMake). **Estado: compila e liga para RP2350 (pico-sdk 2.3.1) e gera o `liebling.uf2` sem avisos; o DSP está provado bit a bit contra o modelo do F1 (por porte em Python). Nada rodou: nenhum hardware foi usado e nada foi gravado.**

## F2.1 O que existe

| Arquivo | Conteúdo | Núcleo |
|---|---|---|
| `CMakeLists.txt`, `pico_sdk_import.cmake`, `boards/liebling.h` | projeto, placa própria (RP2350A, flash 2 MB), `copy_to_ram` (programa e tabelas inteiros em RAM) | |
| `src/config_pins.h` | pinos, cores, PWM por cor, clock, charlieplex | |
| `src/dsp.c`, `dsp.h` | DSP em C puro (sem SDK): desentrelaçar, sinc⁵ por LUT, HB 192→96 | frente: **núcleo 1** |
| | HB 71 taps Q17 (96→48), compensação, bloqueio de DC com arranque rápido, ganho com rampa, clamp, medidor por pico por amostra, SAT, mudo de 50 ms | tras: **núcleo 0** |
| `src/dsp_tables.c/.h` | tabelas **geradas** por `tools/gen_tables.py` a partir de `sim/chain.py` (o mesmo F1; as de `export_coefs.py` seguem iguais) | |
| `src/pdm.pio`, `pdm_dma.c` | PIO do PDM e DMA ping-pong em 64 KB | núcleo 1 |
| `src/ui.c` | PWM do medidor com brilho igual por cor, charlieplex a 4 kHz, botões com repetição | núcleo 0 |
| `src/store.c` | ganho em flash com rodízio (4 setores × 16 páginas) | núcleo 1 |
| `src/usb_audio.c`, `usb_descriptors.c`, `tusb_config.h` | TinyUSB UAC2 | núcleo 0 |
| `src/main.c` | clock, anel entre núcleos, laços dos dois núcleos | ambos |
| `tools/check_pins.py` | compara `config_pins.h` com `pcb/PINOS.md` | |
| `tools/gen_tables.py`, `tools/env.ps1`, `tools/build.ps1` | tabelas; ambiente só da sessão; compilação | |
| `test/host_test.c` | teste em C do MESMO `dsp.c` contra vetores do F1 (**não rodado**) | |
| `sim/dsp_port.py`, `sim/test_equiv.py` | porte linha a linha do `dsp.c` em Python, com checagem de estouro de int32/int64, e a prova de equivalência | |

### Como cada requisito foi tratado

- **Clock:** `vreg_set_voltage(1,15 V)` e `set_sys_clock_pll(1536 MHz, 5, 2)` = 153,6 MHz (= 50 × 3,072 MHz; `_Static_assert` no `config_pins.h`). O PIO roda a 153,6 / 5 = 30,72 MHz: 10 ciclos por período de PDM, leitura 130 ns depois de cada borda, bypass do sincronizador de entrada. **E12:** `clk_sys` ≥ 1,1 × 48 MHz (assert).
- **Anel de 64 KB:** o anel do hardware do DMA só vai até 32 KB; fica um ping-pong de dois canais de 8192 words (2 × 32 KB), cada um rearmado na própria IRQ. O núcleo 1 lê blocos de 192 words (1 ms), detecta estouro (DSP atrás de mais de 85 ms) e conta.
- **E5 e E8:** transferências sempre de 8192 words (nunca zero), nunca `abort` em canal encadeado, rearme **sem gatilho**. **E4:** o laço do núcleo 1 nunca chama `wfi`/`wfe`.
- **E9:** charlieplex em alta impedância com `gpio_set_input_enabled(pino, false)`; botões com pull-up externo de 10 kΩ (mais o interno); GPIO livres (14, 15, 23 a 29) como saída em nível baixo; PDM DATA conduzido pelos sensores.
- **Mudo de 50 ms:** nos 50 primeiros blocos a saída do USB é zero e o medidor fica parado (nada de SAT); o bloqueio de DC e o ganho já rodam, e o arranque rápido do bloqueio (F1 §3.8) assenta o DC de −40 dBFS do canal R.
- **Medidor por pico por amostra, degraus da SPEC §3:** onze limiares inteiros (−42 a −3 dBFS, e 0 dBFS = pico ≥ −0,1 dBFS), ataque instantâneo, queda de 20 dB/s (`lvl -= lvl>>9 + lvl>>11 − lvl>>13` por ms). **SAT:** corte (≥ −0,1 dBFS) ou sensor (pico antes do ganho ≥ −4,6 dBFS), 2 s depois do último evento, 8 Hz, com os dois vermelhos piscando junto.
- **Ganho:** 29 degraus de 1,5 dB (0 a +42 dB), tabela Q24, rampa de um polo (τ = 10,7 ms), clamp de 24 bits; padrão +12 dB; botões − e + com debounce de 10 ms, repetição depois de 500 ms a 8 passos/s.
- **LEDs:** o medidor usa PWM de hardware (2 kHz, 12 canais distintos: GPIO0 a 11); o duty por cor vem da E1c, seção 3.1 (verde 72 %, amarelo 80 %, vermelho 100 %, azul 88 %, ~45 mcd por LED, "brilho médio", SPEC §10-15). A barra de ganho é um charlieplex varrido por timer a 4 kHz, 4 fatias, 1 fatia por LED aceso (25 % do tempo; **valor a calibrar na Fase 2**, a E1c dá de 33 a 100 %). Meio passo de 1,5 dB = dois LEDs vizinhos.
- **Flash:** registro de 16 bytes numa página de 256 B, CRC FNV-1a, 4 setores de 4 KB no fim da flash de 2 MB (64 gravações por volta). O **apagamento só acontece ao entrar num setor novo** (a cada 16 gravações) e **só no núcleo 1**, com o programa inteiro em RAM; o ganho é gravado 3 s depois da última mudança. O núcleo 1 recupera os ~45 ms parados em ≈ 26 ms (F1b).
- **USB UAC2:** microfone com 2 canais, 24 bits, 48 kHz fixos; relógio interno fixo (GET CUR e GET RANGE de 48 000 Hz, CLOCK VALID), **sem unidade de função**, endpoint isócrono IN **assíncrono** (0x05), 294 B no máximo (49 quadros), FIFO de ~4 ms; o nível do FIFO escolhe 47, 48 ou 49 quadros por pacote através de `CFG_TUD_AUDIO_EP_IN_FLOW_CONTROL` (confirmado no TinyUSB do SDK 2.3.1). Corrente declarada: 100 mA no descritor (150 mA se o J subir o limite, SPEC §10-15).
- **Ordem L/R:** `PINOS.md` fixa L = MK1 (LR = GND, borda de descida) e R = MK2 (LR = VDD, borda de subida, DC −40 dBFS). A primeira leitura de cada par (depois da borda de subida) é o R; `PDM_SLOT0_IS_LEFT = 0` troca no `main.c`.

## F2.2 Verificação (atualizada depois da instalação autorizada pelo J)

| Verificação | Resultado |
|---|---|
| **Compilação completa para RP2350** (`PICO_PLATFORM=rp2350-arm-s`, placa `liebling`, pico-sdk 2.3.1, GCC 14.2.Rel1, CMake 4.5.0, Ninja 1.13.2, `-O3` Release) | **compila e liga, sem nenhum aviso**: `liebling.elf`, `.bin`, `.hex` e **`liebling.uf2`** (68 608 B). `picotool info` lê o UF2: família `rp2350-arm-s`, imagem ARM Secure, SDK 2.3.1, placa `liebling` |
| **pioasm** (programa `pdm.pio`) | montou (`pdm.pio.h` gerado) |
| **TinyUSB 2.3.1** (UAC2) | compila; os descritores foram **decodificados byte a byte do ELF**: configuração de 127 B (igual ao `wTotalLength`), IAD de áudio 2.0, relógio interno fixo (ID 4), terminal de entrada de microfone com 2 canais, terminal de saída USB, `alt 0` sem endpoint e `alt 1` com formato Tipo I PCM de 3 bytes / 24 bits, **endpoint 0x81 isócrono assíncrono (atributo 0x05), 294 B, intervalo 1** |
| `dsp.c` em M33 e em M0+ (checagem anterior, `-Wall -Wextra -Wconversion`) | sem erros nem avisos |
| Porte do `dsp.c` em Python (`sim/dsp_port.py`) × modelo do F1, 3 cenários de 500 ms | **igual bit a bit** (frente 47 904 amostras/canal, trás 24 000 quadros, medidor 500 máscaras por cenário, sem estouro de int32/int64) |
| `tools/check_pins.py` × `pcb/PINOS.md` (E3) | **IGUAL**: 30 GPIO (função), 12 cores do medidor, 15 pares anodo/catodo do charlieplex |
| `test/host_test.c` (o MESMO `dsp.c` em C contra os vetores do F1) | só sintaxe; **não rodado** (sem compilador de host: o gcc de host/MSYS2 não está autorizado) |
| **Execução** (chip, USB, PDM, PWM, flash, consumo) | **nada rodou**: sem hardware |

### O que quebrou na primeira compilação e como foi corrigido
1. **Compilador:** o `arm-none-eabi-gcc` 15.2.1 do Teensyduino não traz `libgcc`/newlib de M33 (`cannot find -lgcc`, `-lc`). Foi baixado o **Arm GNU Toolchain 14.2.Rel1** oficial (hash conferido).
2. `TUD_AUDIO_EP_SIZE` tem 3 argumentos nesta versão do TinyUSB (já soma 1 quadro): `TUD_AUDIO_EP_SIZE(48000, 3, 2)` = 294 B.
3. A macro de controle de fluxo chama-se **`CFG_TUD_AUDIO_EP_IN_FLOW_CONTROL`** (eu tinha escrito outro nome): é o que o `audiod_tx_done_cb` usa (`audiod_tx_packet_size`) para mandar 47, 48 ou 49 quadros conforme o FIFO, a partir da taxa lida no GET CUR do relógio e do `bCSourceID` do terminal de saída (ambos já presentes nos nossos descritores).
4. `CFG_TUSB_OS` (já definida pelo SDK) e `SYS_CLK_HZ` (já definida em `platform_defs.h`; renomeada `LIEBLING_SYS_HZ`) estavam redefinidas; um aviso de comparação com sinal em `store.c`.
O `set_sys_clock_pll` compilou sem ajuste; se o `runtime_init` do SDK (150 MHz) conflita na prática só se vê no chip.

### Tamanhos (Release, `copy_to_ram`)
| | Bytes |
|---|---|
| Imagem na flash (`.bin`) | **34 252** (de 2 MB); UF2 68 608 |
| Código (`.text`, em RAM) | 18 820 |
| Dados inicializados (`.data`: tabelas do sinc 10 240 B, coeficientes, descritores) | 14 884 |
| `.bss` | **97 244** (anel do PDM 65 536 + anel entre núcleos 24 576 + `front` 1 728 + `back` 1 408 + buffers do TinyUSB 1 176 + pilhas) |
| **RAM total usada** | **≈ 133 KB de 520 KB (26 %)** |
Flash livre para o rodízio do ganho: o fim dos 2 MB (4 setores), não tocado pela imagem.

### Ciclos: o que dá para medir sem hardware
Não há simulador de M33 nesta máquina; o que foi feito é **contagem estática de instruções do código compilado** (`objdump` do ELF) e conta de ciclos com uma hipótese de CPI.
- O compilador não desenrolava os laços em `-O3`: o par de taps da meia-banda custava 9 instruções e cada consulta da sinc 9. Foi acrescentado `#pragma GCC unroll` (consultas da sinc, pares das duas meias-bandas): o par passou a ≈ 5 instruções (3 cargas, soma, **SMLAL**) e a consulta a ≈ 3 (`ldrb`, `ldr` indexado, `add`). A equivalência com o F1 não muda (só o laço foi aberto).
- **Instruções executadas por ms (dois canais), estimadas da estrutura do código compilado:** frente (núcleo 1) ≈ 24 500 (desentrelaçar 2 700, sinc 13 400, HB 192→96 8 400); trás (núcleo 0) ≈ 20 000 (HB 71 taps 12 100, compensação 1 200, DC 2 600, ganho ≈ 4 000, medidor e laços do bloco). Isto dá **≈ 24,5 e ≈ 20 Minstr/s**; com CPI de 1,0 a 1,5 (cargas de 2 ciclos, desvios), **≈ 25 a 37 Mc/s no núcleo 1 (16 a 24 % de 153,6 MHz) e ≈ 20 a 30 Mc/s no núcleo 0 (13 a 20 %)** antes do USB (6,5 Mc/s estimados, hipótese do F1b) e da interface.
- Folga no pior caso (CPI 1,5, +10 % de contenção, USB e interface somados no núcleo 0): **núcleo 1 ≈ 73 %, núcleo 0 ≈ 66 %**; a meta era 40 %. **São contagens estáticas, não medições:** o número real só sai com o contador de ciclos (DWT) no chip, na Fase 2.

## F2.3 O que foi instalado (autorizado pelo J), tudo portátil em `C:\Users\julia\pico\`
Nenhum instalador, nenhuma alteração de PATH ou de variável permanente do Windows: `minimic/firmware/liebling/tools/env.ps1` define `PICO_SDK_PATH`, `PICO_TOOLCHAIN_PATH`, `picotool_DIR`, `pioasm_DIR` e o PATH **só na sessão**; `tools/build.ps1` configura e compila. Cada download ficou em `C:\Users\julia\pico\dl\<nome>\` (diretório novo), com o hash conferido.

| Item | Versão | Origem | Conferência | Tamanho |
|---|---|---|---|---|
| pico-sdk (+ submódulo `lib/tinyusb`) | **2.3.1** (git, `--depth 1`) | github.com/raspberrypi/pico-sdk | tag oficial | 60 MB |
| Arm GNU Toolchain `arm-none-eabi` | **14.2.Rel1** (mingw-w64 x86_64) | developer.arm.com | SHA-256 do `.sha256asc` do fabricante: OK | 312 MB zip, 1,2 GB extraído |
| CMake | **4.5.0** (zip) | cmake.org | `cmake-4.5.0-SHA-256.txt`: OK | ≈ 45 MB |
| Ninja | **1.13.2** (zip) | github.com/ninja-build/ninja | SHA-256 da API do GitHub: OK | 0,3 MB |
| picotool | **2.3.1** (binário Windows pronto) | github.com/raspberrypi/pico-sdk-tools (v2.3.1-0) | SHA-256: OK | 1,7 MB |
| pioasm | **2.3.1** (binário Windows pronto) | idem, `pico-sdk-tools-2.3.1-x64-win.zip` | SHA-256: OK | 0,8 MB |
Os binários prontos de picotool e pioasm evitam um compilador de host (que não existe nesta máquina). Só foram executados compilador, CMake, Ninja, picotool e pioasm, depois de extraídos. O compilador do Teensyduino (15.2.1) continua intacto e não é usado pelo projeto. Total em disco ≈ 1,6 GB (o compilador pesa 1,2 GB). Compilar: `powershell -File minimic\firmware\liebling\tools\build.ps1`. A pasta `build\` está no `.gitignore`.

## F2.4 Riscos e o que ainda depende de hardware
1. **Tudo o que rodar:** PDM no PIO (temporização de 130 ns depois da borda contra tDV ≤ 100 ns, só no osciloscópio), DMA ping-pong e o tratamento das erratas, UAC2 com enumeração e pacotes de 47/48/49 quadros em celulares reais, PWM do medidor e o brilho por cor, charlieplex (brilho depende da Vf dos brancos), botões, gravação em flash com o apagamento no núcleo 1 e o USB transmitindo, consumo a 153,6 MHz com 1,15 V.
2. **Ciclos medidos** só com o DWT no chip; os números acima são estáticos.
3. **`set_sys_clock_pll`** depois de o `runtime_init` do SDK já ter ligado 150 MHz: compilou, mas a ordem de programação do clock e do regulador (1,15 V) só se confirma no chip.
4. **Prova do `dsp.c` em C:** continua sendo a do porte em Python (por inspeção) até haver um compilador de host para `test/host_test.c`; não está autorizado.
5. **Erratas do RP2350:** o passo (A2, A3, A4) só se sabe pela marcação do chip; o código trata o pior caso (A2).
6. **Pico por amostra** subestima 8 a 16 kHz em até 1,25 dB (F1 §3.7).

## Perguntas para o design (F2)

1. **Compilador de host:** o J autoriza um gcc de host (MinGW-w64 portátil, sem instalador, ≈ 300 MB) só para rodar `test/host_test.c` e provar o `dsp.c` em C bit a bit, sem depender do chip? (Hoje não está autorizado e não foi instalado.)
2. **Brilho do charlieplex:** 25 % do tempo por LED (1 de 4 fatias) serve de ponto de partida para "metade do brilho do medidor"? A E1c dá de 33 a 100 %.
3. **Corrente declarada:** o descritor sai com 100 mA; se o J subir para 150 mA (SPEC §10-15), troco o `bMaxPower`.
4. **L/R:** confirmam `PDM_SLOT0_IS_LEFT = 0` (primeira leitura = MK2 = R, LR no VDD), como em `PINOS.md`?
5. **Mudo de 50 ms:** vale também para a barra de ganho ou os 15 LEDs brancos já mostram o ganho guardado desde o primeiro instante?
6. **Primeira gravação no chip** (Fase 2): quem grava o UF2 e em qual placa? Nada foi gravado em hardware do J.

---

# F3 — decisões do J (SPEC §10 itens 18 a 24) e prova do `dsp.c` em C

## F3.1 Decisões aplicadas
| Decisão | Aplicação |
|---|---|
| gcc de host autorizado | instalado o **MinGW-w64 (WinLibs, GCC 16.2.0, UCRT, posix-seh, build r3)** em `C:\Users\julia\pico\mingw\` (portátil, zip de 276 MB, ≈ 0,95 GB extraído). Origem: github.com/brechtsanders/winlibs_mingw, release `16.2.0posix-23.1.3-14.0.0-ucrt-r3`; **SHA-256 do `.zip.sha256` do fabricante conferido (OK)**; nada de administrador, instalador nem PATH permanente. Só o `gcc.exe` foi executado |
| Charlieplex a 25 % do tempo por LED | mantido (`CHARLIE_SLOTS 4`, 1 fatia por LED aceso) |
| Corrente declarada: 150 mA | `TUD_CONFIG_DESCRIPTOR(..., 150)` no descritor, ou seja **`bMaxPower` = 75** |
| `PDM_SLOT0_IS_LEFT = 0` | confirmado, sem mudança |
| Mudo de 50 ms vale para a barra de ganho | a barra (charlieplex) fica apagada durante os 50 blocos de mudo (`ui_gain_bar_enable(back.mute_ms_left == 0)` no `main.c`, lido pela interrupção do charlieplex) e acende com o ganho guardado ao fim do mudo; o medidor e a saída do USB já ficavam parados |
| Quem grava o UF2 | **não decidido: nada foi gravado** |
| Marca "BATSCHAUER.AUDIO" | só em strings USB, e elas não mudam: produto "Liebling", fabricante "Batschauer" (conferido em `config_pins.h`) |

## F3.2 O `dsp.c` em C é igual ao modelo do F1, bit a bit
`test/host_test.c` (o MESMO `src/dsp.c` e `dsp_tables.c` que vão para o RP2350) foi compilado com o MinGW-w64 e rodado contra os vetores de `sim/test_equiv.py` (palavras do PIO, saída da meia-banda 192→96 kHz, saída final de 24 bits, máscara de 12 LEDs e índice de ganho por ms):

| Cenário (500 ms cada) | Resultado |
|---|---|
| normal (1 kHz + 41 Hz, ganho 8 → 20 → 3) | **igual bit a bit** (500 blocos: frente 96 amostras/ms por canal, trás 48 quadros/ms, medidor) |
| corte (ganho +42 dB, SAT por corte) | **igual bit a bit** |
| sensor (127,5 dB SPL, SAT do sensor) | **igual bit a bit** |
| mudo de 50 ms | **ok** (50 blocos de saída zero, medidor parado, depois anda) |

Compilado com `-O0`, `-O2` e `-O3` (`-Wall -Wextra`, sem avisos): o mesmo resultado. O `-fsanitize=undefined` não existe neste pacote (falta `libubsan`); os asserts de estouro de int32/int64 continuam só no porte em Python. A prova agora é dupla: o porte em Python e o C compilado no PC dão o mesmo que o F1. A diferença em relação ao chip é só a aritmética de 32 bits do M33 (a mesma), o alinhamento e o tempo. Reproduzir: `powershell -NoProfile -ExecutionPolicy Bypass -File minimic\firmware\liebling\tools\host_test.ps1` (os vetores saem de `sim\test_equiv.py` e estão no `.gitignore`).

## F3.3 Recompilação e estado
- `tools/build.ps1` recompila **sem avisos**: `liebling.uf2` **69 632 B** (era 68 608), `.bin` **34 716 B**, `.text` 18,8 KB, `.bss` 97,2 KB, RAM ≈ 133 KB de 520 KB. A diferença de ≈ 0,5 KB vem do descritor, da flag da barra e do tratamento do mudo.
- `tools/check_pins.py` × `pcb/PINOS.md`: **IGUAL** (30 GPIO, 12 cores, 15 pares do charlieplex).
- Nada foi gravado em hardware; o UF2 só foi lido por `picotool info` (arquivo, sem placa).
- **Continua dependendo do chip:** PDM no PIO e a margem de 130 ns, DMA e erratas, enumeração UAC2 e pacotes de 47/48/49 quadros em celulares, PWM e brilho por cor, charlieplex (25 % do tempo é ponto de partida; calibrar), botões, flash com apagamento no núcleo 1, consumo a 153,6 MHz e os ciclos medidos pelo DWT.

## Perguntas para o design

1. **Quem grava o UF2** e em qual placa na Fase 2 (item 6 ainda aberto)? Preciso saber se o primeiro teste usa BOOTSEL USB (TP6 `BOOT`) ou SWD.
2. **Calibração do SAT do sensor** (hoje −4,6 dBFS pico antes do ganho, constante `DSP_SENSOR_THR`): o J consegue um alto-falante de teste a 128 dB SPL na Fase 2, ou prefere que eu proponha outra referência?
3. **Brilho do charlieplex:** depois da primeira placa, quem mede o brilho dos 15 brancos para ajustar de 25 % para o valor final (E1c: 33 a 100 % por fase)?
4. **Espaço em disco:** o MinGW pesa 0,95 GB e o Arm GNU 1,2 GB em `C:\Users\julia\pico\`; o J quer manter os dois depois da Fase 1 ou apagar o MinGW (a prova em C fica registrada neste relatório)?
