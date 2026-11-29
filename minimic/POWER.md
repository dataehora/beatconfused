# Liebling (Batschauer) — Orçamento de corrente (R3MIC, E2)

# Liebling (Batschauer) — Orçamento de corrente, **R4MIC (E6, 29 nov 2026)** (prevalece sobre as seções abaixo)

Caso base R4MIC: RP2350A a 153,6 MHz, **TLV320ADC5120** (2 analógicos + 2 PDM), 2 × Primo EM297M1Z1, 2 × IM72D128V01, medidor e barra como na V1 (E1c).

| Bloco | Pior caso (mA) | Origem |
|---|---|---|
| Pior caso empilhado da V1 (E1c, brilho médio) | 92,3 | E1c abaixo |
| TLV320ADC5120: 2 canais analógicos, AVDD 3,3 V (AREG interno), PLL ligada, 48 kHz: **12,3 mA** (ficha); + 2 canais PDM e I2C ≈ 2,7 | +15,0 | ficha + estimativa |
| 2 × Primo (600 µA máx. cada) | +1,2 | ficha Primo |
| 2 × IM72D128V01 (0,98 mA típ. cada) no lugar de 2 × VV01 (0,43) | +1,2 | ficha (E1) |
| leitura PDM por PIO a 3 MHz deixa de existir (agora TDM de 4 slots) | ≈ −0,5 | estimativa |
| **Total, pior caso empilhado** | **≈ 109 mA** | conta |

Limite declarado 150 mA: sobram ≈ 41 mA. Acima dos 100 mA do USB padrão: o limite de LED do firmware (≤ 55 mA, E1b) continua valendo.
**LDO XC6206** (3,3 V, só o que não é LED a 5 V): ≈ 62 mA no pior caso, P = (5,25 − 3,3) × 0,062 ≈ 0,12 W < 0,25 W; Tj ≈ 74 °C a 25 °C (θJA ≈ 400 K/W, E1).
Rail analógico `+3V3A` (conversor, cápsulas, MEMS): R302 10 Ω (queda 0,15 V a 15 mA) + C306 10 µF; o conversor aceita AVDD de 3,0 V ao mínimo.
Números regeneráveis: `pcb/ganho_r4.py`, `pcb/custo_r4.py`; contexto em `ELETRONICA.md` E6.

---


**Atende:** SPEC **R3MIC** (2 × IM72D128 + RP2040, medidor de 12 LEDs diretos + barra de ganho de 15 LEDs em charlieplex), meta **≤ 100 mA** do VBUS.
**Data:** 28 nov 2026. Números marcados como na `ELETRONICA.md`: **ficha**, **loja**, **conta**, **estimativa**.
Fontes: datasheet RP2040 (tabela 658, figura 173), W25Q16JV (ICC), IM72D128V01 e VV01 (corrente por clock), XC6206 (Pd, Iq), páginas de LED da loja (Vf).

## Resultado

| | Corrente do VBUS | Sobra para 100 mA |
|---|---|---|
| **Pior caso empilhado** (todos os máximos de ficha ao mesmo tempo, medidor todo aceso, ganho em 2 LEDs), variante A | **97,4 mA** | **2,6 mA (2,6 %)** |
| Idem, variante B (verde + SAT a 5 V pelo ULN2003A, LEDs a ≈ 2 mA) | **94,6 mA** | **5,4 mA** |
| **Pior caso realista** (RP2040 a 2/3 da carga máxima, flash com cache, medidor todo aceso) | **57,5 mA** | **42,5 mA** |
| Varredura de partida (15 LEDs de ganho, medidor apagado), pior caso | 69,9 mA | 30,1 mA |

**Fecha ≤ 100 mA, mas o pior caso empilhado fecha por pouco** (2,6 mA). Regra de projeto proposta: **a soma das correntes de LED, tudo aceso, ≤ 36 mA** (pior Vf), e o firmware limita o brilho médio (PWM) se precisar. Com os valores abaixo, a variante B tem uma folga um pouco maior e tira ≈ 22 mA do LDO.

## Premissas e valores

- **Tudo vem do VBUS de 5 V por um LDO linear** (XC6206): a corrente do VBUS é a do 3,3 V (mais Iq de 1 µA, ficha) mais a dos LEDs ligados ao 5 V.
- **Clock do sistema 125 MHz**; PDM a 3,072 MHz (conta; com 2,4 MHz e 120 MHz sobram ≈ 1,6 mA).
- **USB:** a Type-C anuncia ≥ 500 mA para um dispositivo USB 2.0 (regra da especificação, conta); 100 mA é meta própria da SPEC. O descritor declara 50 unidades (100 mA).
- **Capacitância no VBUS:** 10 µF na entrada do LDO (conta; a regra de partida a quente da USB é ≤ 10 µF).

### Consumo sem os LEDs

| Bloco | Pior caso (mA) | Típico de uso (mA) | Origem |
|---|---|---|---|
| RP2040 DVDD (núcleo, 125 MHz, 2 núcleos a plena carga) | **37** | 25 | ficha fig. 173 (leitura do gráfico ±2 mA): 29-37 mA; típico = 2/3 do máx. (conta). A 144 MHz seriam ≈ 43 |
| RP2040 IOVDD (pads, PDM, QSPI) | 4,3 | 1,2 | ficha, tabela 658 (BOOTSEL) |
| RP2040 USB_VDD (PHY) | 2,0 | 1,4 | ficha, tabela 658 |
| Flash W25Q16JV, leitura | **18** | 4 | ficha: ICC3 6 mA típ. e 18 mA máx. a 80 MHz (o clock do flash é ≈ 62 MHz); gravação 20/25 mA ocorre só 3 s depois de mexer no ganho |
| 2 × IM72D128VV01 a 3,072 MHz | 1,05 | 0,86 | ficha: 525 µA máx. e 430 típ. por microfone |
| (2 × V01 no lugar) | (2,24) | (1,96) | ficha: 1 120 / 980 µA por microfone → **+1,2 mA** |
| LDO XC6206, Iq | 0,003 | 0,001 | ficha |
| **Subtotal sem LEDs** | **62,35** | **32,5** | conta |

### LEDs — variante A (medidor direto nos GPIOs a 3,3 V, resistor 330 Ω)

Corrente por LED = (VOH − Vf) / R, com VOH ≈ 3,2 V (conta) e Vf nos limites da loja:

| LED | Qtd | Vf (loja) | mA por LED (Vf mín. → máx.) | Pior caso (mA) | Típico (mA) |
|---|---|---|---|---|---|
| Vermelho 0805 | 2 | 1,6-2,6 V | 4,8 → 1,8 | 9,7 | 7,3 |
| Amarelo 0805 | 3 | 1,8-2,4 V | 4,2 → 2,4 | 12,7 | 10,0 |
| Verde "Emerald" 0805 | 6 | **2,6-3,1 V** | 1,8 → 0,3 | 10,9 | 6,4 |
| Azul 1206 (SAT) | 1 | 3,1 V | ≈ 0,6 | 0,6 | 0,3 |
| **Medidor, todo aceso** | 12 | | | **33,9 ≈ 34** | 24,0 |
| Barra de ganho: 2 LEDs (meio degrau) a 0,5 mA médios | 2 | | | 1,0 | 1,0 |
| Barra de ganho: 15 LEDs (varredura de partida, medidor apagado) | 15 | | | 7,5 | 7,5 |

Os 6 verdes e o azul recebem **menos de 2 mA** e variam de 6 vezes entre unidades (a folga de tensão é de 0,1 a 0,6 V): **o orçamento fecha, mas o brilho é o problema**, não a corrente.

**Pior caso empilhado A:** 62,35 + 33,9 + 1,0 = **97,3 ≈ 97,4 mA**. **Realista A:** 32,5 + 24,0 + 1,0 = **57,5 mA**.

### LEDs — variante B (6 verdes + SAT a 5 V por ULN2003A, resistor 680 Ω; vermelho e amarelo diretos a 3,3 V com 680 Ω)

| Grupo | Qtd | mA por LED | Pior caso (mA) | Onde passa |
|---|---|---|---|---|
| Verde + azul pelo ULN2003A, lado baixo, VCE(sat) ≈ 0,9 V, R = 680 Ω | 7 | 2,2 (Vf 2,6) → 1,5 (Vf 3,1) | 15,4 | **VBUS direto (5 V)**, não passa pelo LDO |
| Entradas do ULN2003A (2,7 kΩ internos a 3,3 V) | 7 | ≈ 0,7 | 4,9 | 3,3 V (a ficha do ULN é de memória, **conferir**) |
| Vermelho (2) + amarelo (3), R = 680 Ω | 5 | 2,4 → 2,1 | 10,9 | 3,3 V |
| **Subtotal LEDs de medidor** | | | **31,2** | |
| Barra de ganho: 2 LEDs | | | 1,0 | 3,3 V |

**Pior caso empilhado B:** 62,35 + 31,2 + 1,0 = **94,6 mA**. A corrente pelo LDO é 62,35 + 4,9 + 10,9 + 1,0 = **79,2 mA**, contra 97,4 mA na A.

## LDO: dissipação (conta)

| | Variante A | Variante B |
|---|---|---|
| Corrente no LDO, pior caso | 97,4 mA | 79,2 mA |
| P = (5,25 V − 3,3 V) × I | **0,19 W** | **0,154 W** |
| Limite (ficha, Pd em SOT-23) | 0,25 W | 0,25 W |
| Tj a 25 °C de ambiente (θJA ≈ 400 K/W, deduzido do Pd) | ≈ 101 °C | ≈ 87 °C |
| Tj a 40 °C de ambiente | ≈ 116 °C | ≈ 102 °C |

O pior caso A fica a 76 % do limite da ficha e perto de 125 °C no sol dentro do carro (celular em live ao ar livre). A variante B ou o TLV75533 (SOT-23-5) dão folga. A ficha do XC6206 só dá Pd, não dá θJA; o número é dedução.

## Pontos para a E3 e o firmware

1. **Regra de LED:** soma das correntes dos LEDs, tudo aceso, ≤ **36 mA** no pior caso de Vf (hoje: A = 34, B = 31). O firmware pode reduzir o PWM do medidor se a corrente medida subir (não há sensor de corrente na placa; é regra de projeto, não medição).
2. **PDM a 2,4 MHz, sysclk 120 MHz:** −1,6 mA no pior caso (conta), −1 dB de SNR (ficha). Já pedido ao firmware na `ELETRONICA.md`.
3. **Gravação do ganho** (flash 20-25 mA por ≈ 1-4 ms por página, ficha): ocorre 3 s depois da última mudança, mesma ordem de grandeza da leitura; incluída no pior caso (18 mA de leitura < 25 mA de gravação: **+ 7 mA nesse instante**, que ainda cabe: 97,4 + 7 = 104 mA nos poucos milissegundos, só se tudo mais estiver no máximo). **Mitigar:** gravar com o medidor em baixo brilho ou entre varreduras.
4. **Medir na Fase 2:** corrente real no VBUS (microamperímetro) com e sem LEDs, em 3 celulares; temperatura do LDO em ambiente de 40 °C.
5. **Capacitores:** 10 µF na entrada do LDO (limite de partida a quente) e 10 µF na saída (+ 100 nF por pino do RP2040).

## Perguntas para o design

1. A variante B (ULN2003A, 5 V para verde e SAT) é aceitável em área e ordem das cores na placa de 72 × 22 mm, ou o design prefere tudo a 3,3 V (variante A, brilho desigual no verde e no azul)?
2. O medidor deve atingir o brilho máximo (≈ 3 mA/LED) o tempo todo, ou o firmware pode usar brilho de ≈ 2 mA com PWM sem desagradar o J? A diferença é de ≈ 10 mA no pior caso.
3. Vale gastar 0,02-0,30 US$ por placa num LDO melhor (TLV75533, SOT-23-5) só para ganhar folga térmica e de ruído, ou fica o XC6206 Basic?

---

# E1b — Orçamento de corrente com LEDs de brilho igual e forte (SPEC R3MIC §10 itens 10-12)

**Data:** 28 nov 2026. **Atende:** R3MIC §10-10 (medidor de 12 LEDs fortes e iguais; barra de ganho branca com metade do brilho) e §10-12 (tensão dos LEDs). Números marcados como no `ELETRONICA.md` (E1b, seção 4 tem as candelas e os resistores): **ficha / loja / conta / estimativa**. Esta seção **substitui** os valores de LED das variantes A e B acima; o consumo sem LEDs continua o da tabela acima.

## Premissas (conta, ver `ELETRONICA.md` E1b 4.2)
- Medidor: **12 LEDs a ≈ 100 mcd cada**, a 5 V (VBUS) por **2 × ULN2003A** (lado baixo, PWM nas entradas), um resistor por cor. Correntes por LED: vermelho 10,0 mA (×2), amarelo 11,7 mA (×3), verde 1,15 mA (×6), azul SAT 5,0 mA (×1). **Todo aceso: 67,0 mA**, que **não passa pelo LDO**.
- Entradas do ULN2003A: ≈ 0,7 mA por canal ligado a 3,3 V (conta; ficha do ULN de memória): **8,4 mA** com os 12 acesos, **passam pelo LDO**.
- Barra de ganho (charlieplex a 3,3 V, R = 150 Ω por pino, 1 a 2 LEDs acesos, meio brilho = 0,69 mA médios): **≤ 2,3 mA** instantâneos.
- Consumo sem LEDs: **62,35 mA** (RP2040 a 125 MHz, pior caso), **64,7** (133 MHz), **70,7** (153,6 MHz: +0,29 mA/MHz, ficha fig. 173, ± 2 mA); típico 32,5 / 34,8 / 40,8. **RP2350A: sem ficha lida**, ordem de 25-35 mA (medir; não entra na conta).

## Resultado

| Caso | Corrente do VBUS | vs 100 mA | vs 150 mA |
|---|---|---|---|
| **Pior caso empilhado**, RP2040 125 MHz, medidor todo aceso a 100 mcd | 62,35 + 67,0 + 8,4 + 2,3 = **140,1 mA** | **excede 40 %** | cabe, sobra 10 mA |
| idem, RP2040 153,6 MHz | 70,7 + 67,0 + 8,4 + 2,3 = **148,4 mA** | excede | **fecha por 1,6 mA** |
| idem, T = 60 mcd (medidor todo aceso 40,2 mA, entradas 8,4) | 62,35 + 40,2 + 8,4 + 2,3 = **113,3 mA** | excede 13 % | cabe |
| **Com limite de firmware: LED total ≤ 55 mA**, RP2040 153,6 MHz | 70,7 + 55 + 8,4 + 2,3 = **136,4 mA** | excede | **cabe, sobra 13,6 mA** |
| idem, RP2040 125 MHz | **128,1 mA** | excede | cabe, sobra 21,9 mA |
| **Realista** (RP2040 125 MHz típico 32,5; barra até −6 dBFS = 9 LEDs: 6 verdes + 3 amarelos = 7,0 + 35,1 = 42,1 mA; entradas 6,3; ganho 1,0) | **≈ 82 mA** (87 a 153,6 MHz) | cabe | cabe |
| Varredura de partida (15 brancos um a um, medidor apagado) | 62,35 + 2,3 = ≈ 65 mA | cabe | cabe |

**Conclusão: o limite de 100 mA do USB não fecha com LEDs fortes e iguais, nem com o firmware limitando o brilho (o pior caso sem LEDs já é 62 mA).** Duas saídas, que o J escolhe:

1. **Declarar bMaxPower = 150 mA** (75 unidades no descritor) **e o firmware limitar a corrente total de LED a 55 mA**: o limite só atua nos degraus 11 e 12 do medidor (todo aceso 67 mA × 0,82; com o meter até o degrau 10, 52 mA, nada é limitado) e **aplica o mesmo fator às quatro cores**, de modo que o brilho continua igual entre elas. Margem no pior caso: **13,6 mA a 153,6 MHz**.
2. **Declarar 200 mA** (100 unidades) e **não** limitar: pior caso 148 mA, margem de 52 mA, o brilho nunca cai.

Em qualquer caso o dispositivo **mede no hardware** a corrente real na Fase 2 (microamperímetro no VBUS, 3 celulares) antes de fixar o número. **Risco de compatibilidade:** a Type-C anuncia ≥ 500 mA (USB 2.0) com resistor de 5,1 kΩ no CC (conta, regra da especificação); mas **iPhone/iPad com acessório de áudio podem aplicar um limite de corrente próprio (valor não conferido)**: testar na Fase 2 com 150 mA; a saída de segurança é T = 40 mcd (≈ 27 mA de LED).

## LDO (variante recomendada: LEDs do medidor a 5 V)
- Corrente no LDO: 62,35 (sem LEDs) + 8,4 (entradas dos ULN) + 2,3 (ganho) = **73,1 mA** (RP2040 125 MHz) a **81,4 mA** (153,6 MHz). P = (5,25 − 3,3) × I = **0,143 a 0,159 W** (conta), **57 a 64 % do limite de 0,25 W** da ficha; Tj ≈ 82 a 89 °C a 25 °C de ambiente (θJA ≈ 400 K/W, dedução do Pd). **Melhor que a variante A (0,19 W), sem trocar o XC6206.**
- **Dissipação nos ULN2003A:** Vce(sat) ≈ 0,8 V × 67 mA = ≈ 54 mW no total (cada pacote < 40 mW): desprezível.
- Capacitores como antes (10 µF na entrada do LDO e na saída; limite de partida a quente da USB).

## Pontos para a E3 e o firmware
1. **Tabela de brilho por cor em flash** (ganho por cor): igualar as 4 cores medindo na Fase 2; o firmware só **reduz** (PWM), não aumenta.
2. **Corrente total de LED ≤ 55 mA** é regra de firmware (não há sensor de corrente): calcular por LED aceso × corrente da cor e escalar o PWM.
3. **Barra de ganho:** PWM 30-100 % por fase (conta), buffer de entrada desligado nas linhas em alta impedância do charlieplex (`gpio_set_input_enabled(false)`), exigência do erratum RP2350-E9 se o RP2350A for escolhido.
4. **Entradas do ULN2003A** dos 12 LEDs a 3,3 V: ≈ 0,7 mA cada; se o firmware usar PWM em alta frequência, a corrente média cai com o duty.
5. **bMaxPower** do descritor (UAC2): 75 (150 mA) ou 100 (200 mA), decisão do J.

## Perguntas para o design (E1b)
1. O medidor pode ser a **5 V por 2 × ULN2003A** (≈ 10,3 × 6,4 mm cada em SOIC-16, ou 6,4 × 5,0 mm em TSSOP-16 Extended) mais 12 resistores na face dos LEDs? (Sem isso, o brilho forte e igual não sai de GPIO a 3,3 V.)
2. **150 mA declarados com limite de 55 mA de LED**, ou **200 mA sem limite**? E o J aceita o teste com iPhone na Fase 2?
3. O SAT passa a **0805 azul (KT-0805B, 100 mcd)** no lugar do 1206?

---

# E1c — Orçamento de corrente com RP2350A a 153,6 MHz e LEDs de brilho médio (SPEC R3MIC §10 itens 13 a 15)

**Data:** 28 nov 2026. **Substitui** as tabelas de corrente do RP2040 e dos LEDs fortes (E1b) acima; os números de LED da E1b (strong) ficam como referência de "brilho forte". Convenção: **ficha / loja / conta / estimativa**. Resistores, mcd e PWM por cor: `ELETRONICA.md`, E1c seção 3.

## Premissas (conta)
- **RP2350A:** regulador chaveado interno, núcleo a 1,1 V. **Ficha, tabela 1446 (3,3 V):** CoreMark, um núcleo, 150 MHz: **38,7 mW**; hello_usb: **52,7 mW** ⇒ **11,7 a 16 mA** no 3,3 V. **Para os dois núcleos, PIO, DMA e USB a 153,6 MHz adoto 25 mA no pior caso (estimativa, a medir) e 15 mA típico.**
- **Flash W25Q16JV:** 18 mA de leitura (ficha, máx.), 4 mA típ.; **2 microfones VV01:** 1,05 mA (ficha, máx.) / 0,86 típ.; **XC6206:** Iq 3 µA.
- **Sem LEDs: 44,0 mA pior caso, 20 mA típico.** (O RP2040 gastava 62,35 / 32,5 mA.)
- **LEDs do medidor a 5 V (VBUS) pelo ULN2003A:** pior caso **44,1 mA** (VBUS 5,25 V, Vf mínima, sem PWM); nominal **35,4 mA**; igualado por PWM **30,3 mA**.
- **Entradas do ULN2003A:** 12 × ≈ 0,26 mA = **3,1 mA** (4,7 kΩ em série; ficha do ULN de memória).
- **Barra branca (charlieplex, 330 Ω por pino):** ≤ **1,1 mA** instantâneos.

## Resultado

| Caso | Corrente do VBUS | vs 150 mA | vs 100 mA |
|---|---|---|---|
| **Pior caso empilhado, brilho médio** | 44,0 + 44,1 + 3,1 + 1,1 = **92,3 mA** | **sobram 57,7 mA** | sobram 7,7 mA |
| Pior caso, brilho **forte** (≈ 100 mcd; LED pior caso ≈ 77 mA) | ≈ **125 mA** | sobram 25 mA | **passa 25 mA** |
| **Realista, médio** (típico 20; barra a 9 LEDs: 6 verdes + 3 amarelos igualados 18,7 mA; entradas 2,3; brancos 0,5) | **≈ 41 a 43 mA** | sobram ≈ 107 mA | sobram ≈ 57 mA |
| Realista, forte | ≈ 65 mA | sobram 85 mA | sobram 35 mA |
| Varredura de partida (15 brancos um a um, medidor apagado) | 44,0 + 1,1 = ≈ 45 mA | sobram 105 mA | sobram 55 mA |

**Conclusões (SPEC §10-15):**
1. **No brilho médio o pior caso empilhado é 92 mA: cabe até em 100 mA**; com **150 mA declarados** a folga é de **58 mA**. Não passa do limite em nenhum caso.
2. **O limite de 55 mA de LED por firmware da E1b não é mais necessário** (o medidor tem no máximo 44 mA). O **orçamento de 150 mA aguentaria ≈ 130 mcd por LED** (conta: (150 − 44,0 − 3,1 − 1,1) = 101,8 mA de LED, contra 77 mA para 100 mcd), então o brilho médio **não** está no limite de 150 mA: sobra margem para subir.
3. **bMaxPower:** declarar **75 (150 mA)** como o J decidiu; 100 mA só seria honesto se o RP2350A medir ≤ 25 mA no pior caso (a medir na Fase 2).

## LDO (3,3 V)
- Corrente no 3,3 V: RP2350A 25 + flash 18 + mics 1,05 + entradas ULN 3,1 + brancos 1,1 = **48,3 mA**; P = (5,25 − 3,3) × 0,0483 = **0,094 W** (conta), **38 % do limite de 0,25 W** do XC6206; Tj ≈ 63 °C a 25 °C de ambiente (θJA ≈ 400 K/W, dedução do Pd). **Melhor que as variantes A (0,19 W) e B (0,15 W)**; o LDO de 200 mA continua suficiente.
- **ULN2003A:** 0,8 V × 44 mA = ≈ 35 mW; desprezível.
- Capacitores: 10 µF na entrada do LDO (limite de partida a quente da USB) e saída; a E1c lista os 4,7 µF do regulador do RP2350A.

## Pontos para a E3 e o firmware
1. **PWM por cor** igualando em ≈ 45 mcd (vermelho 100 %, amarelo 80 %, verde 72 %, azul 88 %), tabela em flash; **só reduz**.
2. **Barra branca:** PWM ≈ 33-100 % por fase e **buffer de entrada desligado nas linhas em Hi-Z** (E9).
3. **Medir na Fase 2:** corrente real no VBUS (microamperímetro) com o RP2350A a 153,6 MHz, 2 núcleos, USB UAC2, em 3 celulares, **inclusive iPhone** (limite de acessório da Apple **não conferido**); temperatura do LDO.
4. Se o J quiser o brilho forte: nenhum limite de firmware é necessário (125 mA no pior caso); o orçamento de corrente não é o fator limitante, e sim o brilho percebido.

## Perguntas para o design (E1c)
1. Brilho **médio** (50 mcd) fica a 92 mA no pior caso; o orçamento de 150 mA aguentaria ≈ 130 mcd. O J mantém o médio?
2. O ULN2003A ×2, os 12 resistores de LED e os 12 de entrada (4,7 kΩ) cabem na face dos LEDs (placa de 22 mm)? (E1c, seção 3.2)
3. Um **iPhone** com USB-C aceita 150 mA declarados? (teste da Fase 2)
