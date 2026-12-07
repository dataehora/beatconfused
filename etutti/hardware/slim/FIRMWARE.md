# eTutti Slim · Firmware (SPEC R40SL, sessão A19: SparkFun MicroMod Teensy, 7 dez 2026)

## A19 · Pinos e firmware

- **Todos os 23 sinais cabem no módulo** (`pcb/PINOS.md`, gravado 2026-12-07 11:47). Mesmos números de pino do chip-down, com **uma troca: LED_R 13 → 9** (o pino 13 acende o LED azul do módulo; com o nosso LED de ânodo comum, o pino 13 não serve).
- Sketch: `PIN_LED_R 9` e comentários. Nenhuma outra linha de lógica mudou. USB continua forçada a 12 Mbit/s (o par da carrier não é de impedância controlada; MIDI não precisa de mais).
- **Compila** `teensy:avr:teensyMM:usb=midi,speed=396` ("Teensy MicroMod", 7 dez 11:47–11:48): FLASH code 78 208 + data 1 208 632 B, RAM1 variáveis 61 984 B, RAM2 22 400 B. Bancada `teensy40`: code 73 088, data 1 207 528 B.
- Testes no PC: 23 318 verificações, 0 falhas (11:49). `check_pins.py`: 17 pinos, 0 errados.
- Não rodou no módulo (J ainda não o tem; nada se compra).

---

## (histórico) eTutti Slim · Firmware (SPEC R20SL, sessão A11: sem mudança de firmware)

## A11 · Firmware

Nenhuma linha do sketch mudou: a bateria de 2 fios sem NTC e a tomada noutro lugar não tocam os pinos (PINOS.md inalterado, `check_pins.py`: 17 pinos, 0 errados). Reconferido nesta sessão: **compilou `teensy41:usb=midi,speed=396`** (FLASH code 79 232 + data 1 208 648 + headers 8 500 B; RAM1 variáveis 61 984 B; RAM2 22 400 B) e a de bancada **`teensy40`** (code 73 088, data 1 207 528; RAM1 60 128 B); **testes no PC: 23 318 verificações, 0 falhas** (1 dez 23:12:44). Nada lê o NTC. Mudança de hardware que o firmware vê: o R286 (contato molhado da chave) passou a 220 Ω, o que só afeta a corrente apertada (13,6 a 19 mA).

---

## (histórico) eTutti Slim · Firmware (SPEC R18SL, sessão A9: liga com um clique, desliga segurando 3 s; as seções abaixo são histórico)

## A9 · Firmware para o hardware A9 (R18SL item 5 e §8.10 item 4)

Sketch `etutti/firmware/slim/slim.ino` + `power_logic.h` (lógica pura, sem Arduino, a mesma no sketch e nos testes do PC).

- **Liga:** um clique no knob de volume arma o latch **por hardware** (a borda da chave, C260 + Q205); o firmware não participa.
- **Desliga:** `PushLogic` lê **PUSH_N (pino 25, `INPUT_PULLUP`; Q212 puxa a 0 apertado)**, debounce de 20 ms; **segurar 3 000 ms = `PUSH_HOLD` uma vez**: fade do codec, grava o que precisa, pulso de **KILL** (pino 10, 50 ms). Com USB a placa continua viva em soft off (silenciosa) e **um clique a acorda** (pulsa SET). O toque que ligou o instrumento, ainda apertado no boot, é **ignorado até soltar** (ligar nunca desliga); soltar depois do HOLD não gera clique.
- **Volume:** `volumeFromCounts` (40…4 055 contagens = 1 %…99 % do curso; o topo do pot é o +3V3); sem zona de OFF, histerese de OFF, `autoOff`, nem `VOL_OFF_*`.
- **Registros:** a decodificação da escada foi para `RegDecoder` (power_logic.h), mesma lógica da A8.
- O watchdog de 2 s continua; o desligamento por 15 min parado ou bateria vazia por 5 s continua (só sem USB).

**Compilação (1 dez 2026):** `teensy:avr:teensy41:usb=midi,speed=396` **compilou**: FLASH code 79 232 + data 1 208 648 + headers 8 500 B (= 1 296 380 B; livres para arquivos 6 830 084), **RAM1 variáveis 61 984 B**, RAM2 variáveis 22 400 B. Não rodou em placa (a placa A9 não existe; o `PUSH_N` só se testa com a peça).

**Testes no PC:** `etutti/firmware/slim/test/run_host_tests.py` (g++ do MinGW da toolchain do Pico): **23 318 verificações, 0 falhas** (detalhes em `ELETRONICA.md` A9.4).

---

## (histórico) eTutti Slim · Firmware (SPEC R17SL, sessão A8: OFF no firmware, volume sem chave; as seções abaixo são histórico)

## A8 · Firmware para o hardware A8 (R17SL item 3 e §8.9 item 3, 1 dez 2026)

Contrato: `pcb/PINOS.md` (regenerado pela Eletrônica na A8; seção "OFF do volume (A8)") e `ELETRONICA.md` A8.2/A8.4. Só `slim.ino`, `check_pins.py` e `check_placa.py` mudaram.

**O que mudou em `etutti/firmware/slim/slim.ino`**
1. **Pino 25 (`KNOB_N`) removido** do sketch, do `check_pins.py` e do `check_placa.py` (o `check_pins.py` agora falha se `KNOB_N` reaparecer). O pino 25 fica livre.
2. **Volume pelo ADC** (pino 17): RK09L, média de 4 leituras, filtro de 1 polo, **histerese de 10 contagens**, mapa **linear** `VOL_ADC_LO` = 15 → `VOL_ADC_HI` = **3500** contagens (topo do pot em ~3,05 V = ~86 % de 4095 = ~3520; fundo de escala fixo, `-DVOL_ADC_HI=` muda sem editar). `codec.volume(v × 0,8)` e CC 7 como antes. Sentido: horário = mais alto (pino 1 anti-horário = GND); se a peça vier ao contrário, `-DVOL_INVERT=1`.
3. **OFF no firmware (opção T):** `knobOff` = volume < **3 %** do curso; sai só acima de **6 %**.
   - Entrar em OFF (`powerDown`): fade do codec em 10 passos de 15 ms, `allSoundOff`, grava os fundos de tecla se houver pendência, **pulso KILL de 50 ms**. Sem USB a placa morre; com USB ela segue viva pelo cabo, em OFF suave (silêncio, sem varredura de teclas, MIDI e carga vivos, LED verde quando cheia).
   - Sem USB e ainda vivo em OFF: repete o KILL a cada 2 s.
   - Sair de OFF com o instrumento vivo (cabo): pulso **SET** de 10 ms, recalibra o repouso das teclas, tique.
   - **Partida por USB com o knob fora de OFF:** pulso SET no `setup()`, depois de assentar o filtro do volume (12 leituras). Partida com o knob em OFF e sem cabo (por exemplo depois de um reset do watchdog): KILL de novo.
   - **Desligamento automático** (15 min sem uso sem USB, ou bateria < 3,3 V por 5 s): o mesmo `powerDown`; marca `autoOff`, e o instrumento só volta se o knob passar abaixo de 3 % (o hardware tem a mesma regra por MEM).
4. **Watchdog obrigatório:** WDOG1, **2 s** (`WT = 3`), alimentado no início de cada volta do `loop()` e em cada passo do fade. Um travamento reinicia, o boot lê o volume e, com o knob em OFF e sem USB, pulsa KILL. Também ativo no build de bancada.
5. **Registros:** o código da A6 já era a escada de 7 faixas com histerese (0,10 V), debounce de 2 leituras, guarda a última posição na EEPROM e manda CC 26; **sem mudança** (a SRBV170501 tem a mesma escada). Não é lido em OFF. SET/KILL iguais.
6. **Tique de confirmação e LED laranja ao ligar:** senoide de 1 kHz, ~45 ms (novo `tickOsc` → `tickEnv` → entrada 2 do `master`), tocada no fim do `setup()` e ao sair de OFF, no nível do volume; o LED laranja de 0,6 s ao ligar já existia.

**Verificação (1 dez 2026)**
- **Compila, sem avisos:** `arduino-cli compile --fqbn teensy:avr:teensy41:usb=midi,speed=396 etutti/firmware/slim` (produção; **o FQBN é teensy41, não teensyMM**: o MicroMod é da Student V01): flash código 79 232 B + dados 1 208 648 B, **RAM1 variáveis 61 984 B** (código 75 800), RAM2 22 400 B. Bancada `teensy40` (também `usb=midi,speed=396`): código 73 088 B + dados 1 207 528 B, **RAM1 60 128 B**, RAM2 22 400 B. Com as amostras licenciadas locais (fora do Git, intactas).
- `check_pins.py`: 16 conferidos, 0 errados (17:22). `check_teclas.py`: 32/32 (17:22). `check_placa.py` (via `rodar_verificado.py`, saída inteira lida, código de saída 0, 17:22; leu `pcb/principal/posicao_principal.json` gravado 16:52): **22 pinos conferidos, 0 errados**, sketch x placa 0 erros (17 → J12, 22 → H13, SET → D9, KILL → D7, VBAT_S → K10); par USB 46,7 / 45,4 mm (Manhattan).

**Só compilação.** Nenhuma Teensy conectada (`arduino-cli board list`: só COM1 desconhecida), então **não gravei e nada rodou em hardware**. Não testados: as faixas do volume e do OFF (3 %/6 %) com o pot real, o sentido do giro, a leitura máxima real (~3520?), o fade e o KILL com o latch, o SET na partida por USB, o watchdog (reinício em 2 s e o religamento depois dele), o tique e a escada dos registros. O build de bancada não exercita nada disso (sem knob).

**Riscos que conheço**
- O fundo de escala 3500 é conta; se a leitura máxima real for outra, o volume satura antes do fim do curso (ou nunca chega a 1). Medir e ajustar `VOL_ADC_HI`.
- O OFF a 3 % depende de a ponta do pot chegar perto de 0 pelo ADC; se o contato ficar acima de ~120 contagens (3 % de 3500 ≈ 105) o OFF nunca dispara. A medida na peça decide `VOL_ADC_LO`.
- O `KILL` com o knob em OFF e o instrumento ligado só tem efeito sem USB; o watchdog usa o `WDOG1` do RT1062 (o `WDOG_B` não é afirmado; o reset é interno).
- Fade e gravação de EEPROM bloqueiam o `loop()` por ~150 ms mais a gravação (o watchdog é alimentado no fade, não dentro da gravação, que leva bem menos que 2 s).

### Perguntas para o design/gestão
1. Para o Design: a lingueta/degrau do knob a ~12° do batente (ELETRONICA A8.2) existe? É o que dá o "clique" de OFF; o tique do firmware só confirma depois.
2. O J aceita que o OFF com o instrumento ligado dependa do firmware (watchdog de 2 s como rede de segurança)? O hardware só decide a partida.
3. A Eletrônica mede o fundo de escala real do pino 17 (e o mínimo perto de OFF) no protótipo para eu fixar `VOL_ADC_LO/HI`?
4. Há uma bancada (Teensy 4.0 + pot de 10 k + a escada) para testar o ADC e o fade antes da B2? Sem ela, tudo acima segue só como compilação.

---

## A6 · Knobs pelo ADC (R15SL §8.7 item 3, 1 dez 2026)

Atende a **SPEC R15SL, item 8 e §8.7 item 3**. Contrato de pinos: `pcb/PINOS.md` (gerado pela Eletrônica na A6).

**O que mudou em `etutti/firmware/slim/slim.ino`**
- **Saiu** toda a leitura I²C dos TMAG5273 (`tmagInit/tmagAngle`, endereços 0x35/0x22, `tmagOk`, repetição a cada 1 s, `REG_A0`, `VOL_A_MIN/MAX`). O I²C (18/19) ficou só com o SGTL5000 (`Wire.begin()` continua, o codec usa).
- **Volume** (pino 17, `VOL_ADC`, A3): pot RK097 de 10 k entre 3V3 e GND, cursor → 1 k → pino, 100 nF. `analogRead` de 12 bits, média de 4 leituras, filtro de 1 polo (0,25), **histerese de 12 contagens** (cerca de 1/3 de passo do CC 7) e mapa **linear** 40…4055 contagens → 0…1 (a lei de volume continua digital: `codec.volume(v × 0,8)` e CC 7).
  - **Suposição documentada:** sentido horário = cursor para o 3V3 = mais alto. A folha do pino 1/3 está "conferir" (ELETRONICA A6.2). Se a peça real for ao contrário: compilar com `-DVOL_INVERT=1`, uma linha.
- **Registros** (pino 22, `REG_ADC`, A8): 12 bits, média de 4; 7 faixas separadas nos pontos médios das tensões da escada (0,47 / 0,91 / 1,29 / 1,67 / 2,07 / 2,49 V; ideais 0,217 / 0,728 / 1,094 / 1,482 / 1,855 / 2,295 / 2,690 V).
  - **Histerese:** a troca só vale com a leitura a 0,10 V do limite, para dentro da faixa nova (a margem mínima da escada é 0,18 V).
  - **> 3,00 V = contato aberto entre posições** (3,30 V): não muda nada; guarda a última posição válida.
  - **Debounce:** a mesma posição nova em 2 leituras seguidas (40 ms, a 50 Hz).
  - Ao mudar: `setRegister`, EEPROM, **CC 26** com a máscara. Ordem L, LM, M, MM, MH, LH, H → `REG_MASK` como antes (a ordem física é a da peça: se vier invertida, inverte-se `REG_MASK`/a tabela).
- **Chave do volume:** agora é mecânica (RK097), no nó HALL_X. O firmware só lê o pino 25 (`KNOB_N`, 0 = fora de OFF, via Q209), como antes; não dependia da Hall por outro caminho. Só comentários ajustados. O LED de falha rápida deixou de incluir "sensor de knob mudo" (não há sensor).
- Bancada (`SLIM_BANCADA`, Teensy 4.0): sem mudança; os knobs simulados continuam (a leitura por ADC fica fora do build de bancada, como estava a do I²C).

**Verificação (1 dez 2026)**
- `check_pins.py` (agora com `PIN_VOL_ADC`/`PIN_REG_ADC`): 17 conferidos, 0 errados.
- `check_placa.py` (KiCad python via `rodar_verificado.py`, saída inteira lida, código de saída 0, 1 dez 2026 01:10): lê `pcb/PINOS.md` e `pcb/principal/posicao_principal.json` (a placa posicionada na A6; o script não grava arquivos). **23 pinos conferidos, 0 errados** (17 → bola J12 `VOL_ADC`, 22 → bola H13 `REG_ADC`, 25 → L14 `KNOB_N`, 18/19 → I²C só com o codec). Acrescentei a ele a checagem dos `#define` do sketch (VOL_ADC, REG_ADC, KNOB_N, SET, KILL, VBAT_S) contra as redes da placa: 0 erros. Distâncias: VOL_ADC 12,3 mm, REG_ADC 30,1 mm até a outra ponta (estimativa Manhattan).
- Compilação (Teensyduino 1.60, `usb=midi,speed=396`, com as amostras licenciadas locais, que continuam no .gitignore): **teensy41 (produção)**: flash código 78 016 B + dados 1 208 648 B, RAM1 variáveis 61 856 B (livre p/ locais 364 128), RAM2 22 400 B; **teensy40 (bancada)**: código 72 640 B + dados 1 207 528 B, RAM1 60 000 B, RAM2 22 400 B. Sem avisos nem erros.

**Não testado**
- **Nada rodou em hardware.** `arduino-cli board list` não achou Teensy conectado (só COM1 desconhecida) e não há pot nem escada de bancada; não gravei. As faixas, a histerese, o debounce e o sentido do volume são só cálculo e compilação.
- Confirmar com as peças reais: sentido do pot; ordem física da SRBV (posição 1 no batente anti-horário?); tensões reais da escada (resistores ±1 % e ADC do RT1062: se as faixas ficarem estreitas, `REG_LIMIT_V` e `REG_HYST_V` são constantes no topo do bloco); ruído do ADC no pino 17 com o 3,3 V da bateria (a leitura é ratiométrica, mas o ADC do RT1062 usa o 3,3 V como referência, então segue o mesmo trilho).
- O limite `VOL_ADC_LO/HI` (40/4055) é estimativa; o volume zero real depende do fim do curso e da resistência de contato.

### Perguntas para o design
1. O RK097 gira horário = mais alto (suposição)? Se a peça for ao contrário, compilo com `VOL_INVERT=1`. A Eletrônica/Design confirmam na folha ou na peça.
2. A posição 1 (L) da SRBV fica no batente anti-horário, como no desenho do tampo? Senão a ordem de `REG_MASK` inverte.
3. Há uma bancada (Teensy 4.0 + potenciômetro de 10 k e uma escada de 7 resistores) para testar o ADC antes do B2?

---

# eTutti Slim · Firmware (SPEC R2SL, etapa 1 — portão A)

Atende a **SPEC R2SL §8, item 2**. Sketch próprio e independente da V4: `etutti/firmware/slim/` (`slim.ino`, `name.c` = nome USB “eTutti”, `check_pins.py`). **Compila** para Teensy 4.1:

```powershell
& "C:/Program Files/Arduino IDE/resources/app/lib/backend/resources/arduino-cli.exe" compile --fqbn teensy:avr:teensy41:usb=midi,speed=396 etutti/firmware/slim
```

Resultado (25 nov 2026, Teensyduino 1.60): flash 66 KB de código + 9,8 KB de dados, RAM1 17,5 KB, RAM2 13 KB, sem avisos. **Nunca rodou numa placa Slim** (ela não existe). `check_pins.py` confere os 15 pinos do sketch contra `pcb/PINOS.md`: 0 erros.

## O que mudou na R2SL

| Função | Como ficou | Estado |
|---|---|---|
| **Registros (7 posições)** | TMAG5273A2 (0x35) por I²C: ângulo XY (registros 0x19/0x1A, 13 bits, 1/16°); posição = `round((ângulo − REG_A0)/45°)`, 7 posições a 45°; **histerese** (uma nova posição só vale a ≤ 14,5° do seu centro) e **memória da última** (a zona morta entre a posição 7 e a 1 não muda nada); envia **CC 26** com a máscara (L, LM, M, MM, MH, LH, H) | compila; `REG_A0` é provisório (depende de como o chip fica na placa): ajustar com o primeiro knob |
| **Volume contínuo** | TMAG5273B2 (0x22): ângulo entre o clique de OFF (`VOL_A_MIN`) e o fim de curso (`VOL_A_MAX`) → 0…1, filtro de 1 polo, `codec.volume()` e **CC 7** quando muda | compila; limites provisórios |
| **OFF pela chave Hall** | não há mais KEEP nem leitura de chave de pot. O pino 25 (`KNOB_N`) lê a chave Hall invertida (0 = fora de OFF); **a bateria é desconectada em hardware** com o knob em OFF; o firmware só trata o desligamento automático | compila |
| **Latch de energia** | **SET** (pino 6): pulso de 10 ms na partida se o knob já está ligado (partida por USB); **KILL** (pino 10): pulso de 50 ms no desligamento automático (15 min sem uso sem USB, ou bateria < 3,3 V por 5 s) → a placa morre e não reinicia até o knob passar por OFF | compila; lógica na seção 3 do `ELETRONICA.md` |
| **Full Speed forçado** | `USB1_PORTSC1 \|= USB_PORTSC1_PFSC` no início do `setup()` | **compila; não verificado** em host real (se a enumeração já tiver começado em High Speed, pode ser preciso um desconectar/reconectar suave) |
| Tudo o mais | varredura das 32 teclas (4 linhas analógicas em paralelo, 595 por LATCH/CLOCK/DADO), modelo de tecla (cubo-raiz, 45 %/30 %, velocity logarítmica), LED, USB MIDI “eTutti”: **como na R1SL** | — |

Os dois sensores são lidos a 50 Hz (loop lento); a I²C a 400 kHz leva ~0,3 ms por leitura de 2 bytes. Configuração: modo contínuo (`DEVICE_CONFIG_2` = 0x02), canais X e Y, faixa ±266 mT (`SENSOR_CONFIG_2` = 0x07, o ímã dá 80–150 mT no sensor, estimativa).

## O que NÃO está aqui

- O **motor de acordeão** (palhetas amostradas, dados licenciados): 8 vozes simples placeholder; os 7 registros só mudam a forma de onda.
- A página `/etutti/` não conhece o Slim; sem EEPROM (registro e fundo de tecla não são guardados); sem watchdog.
- Modo **wake-and-sleep** dos TMAG5273 (economizaria ~4 mA): o modo contínuo é mais simples e robusto.

## Consumo, bateria e prateleira (**estimativas**, não medidas)

- **Corrente a 3,3 V:** núcleo a 396 MHz ~70 mA, 4 TMAG5253 ligados por vez ~8 mA, **2 × TMAG5273 contínuos 4,6 mA** (novo), SGTL5000 com fone ~15–20 mA, resto ~5 mA → **~105 mA**; na bateria (TPS63001 a ~90 %) **~105 mA**.
- **Autonomia (85 % da capacidade útil):** B1 1000 mAh **~8,1 h**; B2 1200 mAh **~9,7 h**; B3 1400 mAh **~11,3 h**. A 600 MHz, ~1,5 h a menos.
- **OFF (knob em OFF, sem USB):** **≤ 18 µA** no pior caso (típico ~10 µA): chave Hall ~3 µA + pull-up da chave 4,2 µA + latch 4,2 µA + BQ24075 ≤ 6,5 µA. **Prateleira só pela eletrônica ≈ 70 meses (B1)**; a autodescarga da LiPo (2–3 %/mês) é o fator real, não a eletrônica.
- **CPU de áudio:** como na R1SL (motor definitivo ~12–20 % medido na V4 no mesmo RT1062; o placeholder não foi medido). A varredura roda no `loop()` abaixo do áudio.

## Contrato com a eletrônica

Todos os pinos vêm de `etutti/hardware/slim/pcb/PINOS.md`; se o mapa mudar, `check_pins.py` quebra. Endereços I²C: SGTL5000 0x0A, TMAG5273A2 0x35, TMAG5273B2 0x22.

## Perguntas

Sem perguntas para o design. Para a bancada: ângulos de referência dos knobs, o pulso de SET e o Full Speed (`ELETRONICA.md` §3 e §7).

## R3SL: índice × posição × nota (conferido contra a régua posicionada)

`etutti/firmware/slim/check_teclas.py` compara a tabela `NOTE[][]` do sketch com o contrato do Design (`case/envelope_regua.json`) e com a régua posicionada (`pcb/regua/posicao_regua.json`): **32/32 teclas batem** (índice = 8 × (fileira − 1) + posição; posição 1 = esquerda; nota → MIDI com C4 = 60). A coluna c da varredura é o estágio c do 595 (QA…QH = EN1…EN8 = TMAG5253 U1…U8, nos pinos 15, 1, 2, 3, 4, 5, 6, 7 do 595): conferido nas redes da régua posicionada. O sketch não mudou.

## R4SL — bateria escolhida, NTC, carga e autonomia

Bateria: **VARTA 1/LPP 523450 S PCM W (56457 201 016)**, 1000 mAh (cabeçalho da folha; a tabela diz 1320 mín./1400 típ.: usei o conservador), PCM, **NTC 10 kΩ ±1 %, B 3380**, fios vermelho (+), branco (NTC), preto (−), AWG24.
- **NTC:** 28,2 kΩ a 0 °C, 10 kΩ a 25 °C, 4,9 kΩ a 45 °C, 3,6 kΩ a 50 °C (B 3380). Vai direto no TS do BQ24075 (R259 **não monta**); o BQ24075 corta a carga fora da janela dele. O firmware não lê o NTC (só o VBAT/2 no pino 16).
- **Corrente de carga:** R203 = 2,2 kΩ → ICHG = 890/2200 = **0,405 A = 0,41 C** de 1000 mAh (**≤ 0,5 C**; a folha admite 1,98 A); carga completa ≈ 2,8 h.
- **Autonomia (≈ 105 mA, 85 % útil):** **~8,1 h** a 396 MHz (1320 mAh mín. da tabela: ~10,7 h); OFF ≤ 18 µA. O desligamento por bateria vazia (< 3,3 V por 5 s) fica **acima** do corte do PCM (2,3 V).
- **Pinos × placa posicionada:** `etutti/firmware/slim/check_placa.py` lê `pcb/PINOS.md` e `pcb/principal/posicao_principal.json`: **21/21 pinos** na bola e na rede certas; os mais longos (estimativa Manhattan): I²S_TX 59, BCLK 55, LRCLK 53 mm (o SGTL5000 está no pé da placa), OUT_R1 46 mm; **par USB 36 mm** em linha reta. `check_pins.py` 15/15 e `check_teclas.py` 32/32 seguem ok.

## R5SL — pinos × placa

Refeito `check_placa.py` depois do LED na face de cima: **21/21 pinos** na bola e na rede certas; os mais longos: I²S_TX 59, BCLK 55, LRCLK 53, OUT_R1 46 mm; par USB 47,7 / 46,4 mm (Manhattan; 36 mm em linha reta, aceito). Nada muda no firmware: os pinos do LED (R/G) são os mesmos. Com a BAK de 950 mAh (se for a substituta) a autonomia cai a ~7,7 h.

## R6SL — LED e pico de consumo

LED do anel: 0805 bicolor vermelho/verde-amarelo, **mesmos pinos: 13 (LED_R, D8) e 5 (LED_G, H3)**, mesma polaridade (ânodos nos pinos, cátodos em GND); `check_placa.py` 21/21 depois do reposicionamento. Pico de consumo para a BAK: ~250 mA a 3,3 V, ~325 mA na bateria (< 475 mA, 68 %); autonomia com a BAK ~7,7 h.

## R8SL — portão F-1: o instrumento completo (26 nov 2026)

Sketch `etutti/firmware/slim/slim.ino`, uma só fonte, **duas versões**. O motor de som foi **copiado** do `etutti_synth` (que continua congelado).

| Versão | Para quê | Compilar |
|---|---|---|
| **Produção** | Slim: RT1062 chip-down = Teensy 4.1 | `arduino-cli compile --fqbn teensy:avr:teensy41:usb=midi,speed=396 etutti/firmware/slim` |
| **Bancada** (`SLIM_BANCADA`, liga sozinho no `teensy40`) | Teensy 4.0 do J + Audio Board Rev D, sem placa Slim | `arduino-cli compile --fqbn teensy:avr:teensy40:usb=midi,speed=396 etutti/firmware/slim` (força: `-DSLIM_BANCADA=0/1`) |
| Medição (temporária) | CPU/memória/pico na serial | cópia da pasta com `#define SLIM_BENCH_PRINT 1` na primeira linha, `usb=serialmidi`, lida em `COM3` por `System.IO.Ports.SerialPort` |

Gravar: `arduino-cli upload -p <porta de board list> --fqbn ...` (depois do upload a Teensy fica 10-20 s no bootloader, `PID_0478`, e volta como `VID_16C0&PID_0485` "eTutti").

### O que foi feito
1. **Som:** acordeão com **palhetas amostradas** (`ReedSampler`, 4 ranks, 8 vozes; `reed_sampler.h` copiado), velocidade = pressão do fole (`accordionLevel` 24 dB + `accordionBrightness` com passa-baixas 700 Hz-16 kHz), envoltória de fole (ataque 24 ms, soltura 82 ms), reverb leve. **Registros** na ordem do knob (SPEC 4) com os nomes do J: 1 L Bassoon, 2 LM **Bandoneon**, 3 M **Clarinet**, 4 MM **Violin**, 5 MH **Oboe**, 6 LH **Organ**, 7 H **Piccolo** (máscara CC 26: 1 = 16', 2 = 8' M1, 4 = 8' M2, 8 = 4'). **As amostras (`reed_samples.cpp/.h`, licenciadas) estão em `etutti/firmware/slim/.gitignore`** (confirmado com `git check-ignore`); sem elas o mesmo sketch compila com as tabelas sintetizadas (compilado e conferido: 7,8 KB de dados em vez de 1,2 MB).
2. **Teclado:** varredura das 4 réguas (595 + TMAG5253, OUT_R1..R4) como na R3SL; nota ligada em 45 %, desligada em 30 %, velocity logarítmica; repouso medido na partida (16 quadros) e **fundo aprendido por tecla, guardado na EEPROM** (gravação só 5 s depois de parar de tocar; CC 14 recalibra). Linha 4 repete notas da 1: `noteHolders` (a nota só começa na primeira tecla e só para na última). Sem placa não foi exercitado.
3. **Knobs (TMAG5273 0x35 / 0x22):** 7 posições a 45° com **histerese** (8°), zona morta entre 7 e 1 mantém a última, **posição guardada na EEPROM** (vale na partida); volume contínuo (filtro de 1 polo, `codec.volume`, CC 7); chave Hall (pino 25) + latch SET/KILL; desligamento automático (15 min sem uso, ou bateria < 3,3 V por 5 s, só sem USB). Sensor que não responde: nada trava, é tentado de novo a cada 1 s e o LED fica vermelho rápido. Ângulos de referência (`REG_A0`, `VOL_A_*`) seguem **provisórios** (dependem de como o chip fica na placa).
4. **LED em ânodo comum (R7SL):** pinos 13 (R) e 5 (G) **ligam em nível BAIXO**, apagam em ALTO; pino solto (reset, alta impedância) = apagado, porque o ânodo está no +3V3 e não há caminho ao GND. Estados: verde breve a cada 2 s (ligado, parado), verde (tocando), laranja (lendo as teclas ≥ 0,6 s e **carregando**), vermelho lento (**bateria baixa**), vermelho rápido (**erro de sensor**: codec, régua ou knob mudos).
5. **USB:** MIDI "eTutti" (`name.c`) e **Full Speed forçado**. **Achado:** o gancho da V4 (`USB1_PORTSC1 |= PFSC` em `startup_late_hook`) **não funciona** no core 1.62: o gancho roda 300 ms depois do `usb_init()`, o host já enumerou em High Speed (medido na bancada: PSPD = 2). O Slim faz um **desconectar suave** (RS = 0, PFSC, 60 ms, RS = 1): o host enumera de novo, agora a 12 Mbit/s (medido: PSPD = 0, "eTutti" estável). A V4 deveria ganhar a mesma correção (fora do escopo).
6. **Bancada:** troca varredura, knobs e energia por simulados: um padrão automático percorre os **7 registros e um 8º segmento com os 4 ranks juntos** (7 s cada: arpejo de 4 notas, velocity 30-127, depois 8 notas ao mesmo tempo), manda os mesmos Note On/Off e CC 26 pela USB, e também toca o Note On que chegar por MIDI (CC 7 = volume; volume fixo de 0,35 por segurança). Sensores ausentes, bateria e latch não são lidos nem pulsados.

### Medido no Teensy 4.0 do J (396 MHz, amostras reais, `usb=serialmidi` com `SLIM_BENCH_PRINT`)
- **Som:** cada um dos 7 registros e o segmento "4 ranks" saíram no mixer final (`AudioAnalyzePeak`, pico por segundo): L 0,13, LM 0,18, M 0,16, MM 0,16, MH 0,17, LH 0,19, H 0,12, 4 ranks 0,21 (escala 1,0; margem ampla, sem clip). Pelo fone **não ouvi** (sem ouvido aqui): o que está confirmado é o sinal no mixer, o codec respondendo (`codecOk`) e a enumeração; **J: ouvir os 7 registros no fone**.
- **CPU de áudio (`AudioProcessorUsageMax`, 396 MHz):** 8 notas, registros de 1-2 ranks: **13-19 %**; **pior caso (8 notas, 4 ranks): 29,8 %** (a 600 MHz ficaria ~20 %). Antes do reverb e do bellows serem iguais aos da eTuttino (12 %/20 % a 600 MHz): confere.
- **Blocos de áudio:** pico **8** de 60 reservados (`AudioMemory(60)`; podem baixar para ~24).
- **Memória (relatório do compilador):** produção Teensy 4.1: flash código 78,7 KB + dados 1,21 MB (as amostras), RAM1 61,9 KB de variáveis (+75 KB de código), RAM2 22,4 KB; livre para arquivos 6,8 MB. Bancada Teensy 4.0: código 72,6 KB + dados 1,21 MB, RAM1 60,0 KB, RAM2 22,4 KB.
- **USB:** Full Speed (PSPD 0), enumera como "eTutti" (MIDI), estável.

### Checks (portão F-1)
`check_pins.py` 15/15, `check_teclas.py` 32/32, `check_placa.py` 21/21: **passaram** (os dois últimos leram `posicao_principal.json` atual). Ambas as versões compilam sem avisos (produção 4.1 e bancada 4.0; mais a de produção sem as amostras).

### Desvios e limites
- Velocidade de produção compilada a **396 MHz** (a conta de consumo da R2SL usa isso); 600 MHz só se a CPU pedir.
- O código real de varredura, knobs, latch, LED de carga/bateria e EEPROM das teclas **compila mas não rodou** (a placa não existe); na bancada só rodam som, USB, LED (pino 13 da 4.0 é o LED da placa, com lógica invertida) e registros simulados.
- Não há tom/instrumentos extras nem tremolo (CC 27) no Slim: só o acordeão clássico seco; a página `/etutti/` ainda não conhece o Slim.
- A Teensy do J ficou gravada com a **bancada usb=midi** (versão final).

### Perguntas para o design
Nenhuma nova. Para a eletrônica: confirmar que o LED fica apagado com os dois pinos em alta impedância (ânodo no +3V3 e só os cátodos nos pinos), e o nível do pino 25 na partida por USB.
