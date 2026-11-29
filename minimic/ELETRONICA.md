# Liebling (Batschauer) — Eletrônica, E1 (peças) e E2 (custo e energia); **E6 (R4MIC) no topo**

**Atende:** SPEC **R3MIC** (versão A: 2 × IM72D128 PDM + RP2040), blocos R3MIC §7 (ajustes às tarefas) e §12 da R2MIC.
**Data das consultas:** 28 nov 2026. **Nada foi comprado nem encomendado** (Fase 1). **A seção E1c (RP2350A, GCT em 1,0 mm, LEDs médios, fornecimento; SPEC §10-13 a 16) está depois da E1b e prevalece sobre ela.** **A seção E1b (plugue, VV01, calço, LEDs iguais, RP2350A; SPEC §10) está no fim deste arquivo e corrige dois pontos deste texto: o resistor do charlieplex e o clock de 153,6 MHz (o item 6 do resumo vale só até 133 MHz).**
**Autor:** agente `mic-eletronica`. Só escrevi em `minimic/pcb/`, `minimic/ELETRONICA.md` e `minimic/POWER.md`.

**Convenção dos números:** **ficha** = datasheet do fabricante (citado); **loja** = biblioteca de peças da JLCPCB/LCSC no dia
da consulta (preço, estoque, Basic/Extended); **conta** = cálculo meu a partir de fichas/lojas; **estimativa** = sem cotação nem ficha.
Consulta de preço repetível: `python minimic/pcb/consulta_jlc.py "<busca ou código>"` e `python minimic/pcb/custo_e2.py`
(curl na biblioteca da JLCPCB, 2 s entre pedidos; resultados em `minimic/pcb/build/`).


# E6 — R4MIC: esquema com duas vias (Primo + IM72D128V01) e conversor TLV320ADC5120 (29 nov 2026)

**Atende:** SPEC **R4MIC** (bloco de 29 nov), tarefa E6. **Prevalece sobre tudo abaixo** no que trata de captação, conversor, pinos, energia e custo; o resto (plugue, LEDs, RP2350A, flash, cristal, ESD, botões) continua como na E3/E4c. **Nada foi roteado, comprado ou cotado no portal.** A V1 (R3MIC) fica congelada: `pcb/schematic.py`, `pcb/kicad/`, `pcb/PINOS.md` e `pcb/bom_esquema.csv` não foram tocados.
**Arquivos novos:** `pcb/schematic_r4.py` (gera o esquema, roda o ERC e confere a netlist) → `pcb/kicad_r4/` (raiz + folhas P, U, **A**, L), `pcb/footprints_r4.py` (WQFN-20 do conversor e a cápsula Primo), `pcb/PINOS_R4.md` (contrato com o firmware), `pcb/bom_r4.csv`, `pcb/custo_r4.py`, `pcb/ganho_r4.py` (+ `build/r4/ganho_r4.md`).
**Resultado do esquema:** ERC **0 erros, 0 avisos**; netlist KiCad = declarada; tabela de GPIO (PINOS_R4.md) = netlist. 135 peças (129 na BOM), 107 redes, **34 tipos (10 Extended, 24 Basic)**; a V1 tinha 9 Extended.
**Fontes (29 nov):** fichas TI SBASA91A (TLV320ADC3120 e ADC5120, rev. A, jun 2021; li o PDF inteiro: pinos, registradores, elétricas, desenho RTE0020A), ficha Primo EM297M1Z1 (dez 2024; li o desenho em PNG), biblioteca de peças da JLCPCB (`consulta_jlc.py`), DigiKey (preço da Primo, página de busca).

## 6.1 Achados que mudam o projeto (leia primeiro)

| # | Achado | Efeito |
|---|---|---|
| 1 | **Com 2 canais analógicos + 2 PDM, o pino MICBIAS do conversor vira a entrada PDM** (ficha 8.3.9: "MICBIAS (configured as GPI2) and GPIO1 can be used as PDMDIN and PDMCLK … along with two-channel AIN recording"). IN2P/IN2M (pinos 3/4, que seriam GPI1/GPO1) ficam analógicos para a Primo R. Logo **o MICBIAS não existe nesta topologia** | As cápsulas se polarizam pelo +3,3 V analógico filtrado (100 Ω + 10 µF) por **RL = 2,2 k** (a ficha da Primo mede com 3 V e 2 kΩ: é o mesmo circuito). A divisão "o ADC lê os 4 sensores" da SPEC **fecha**, mas sem MICBIAS |
| 2 | **O PGA (0 a 42 dB, 0,5 dB) só atua nos canais analógicos** (ficha: o ganho de canal "não está disponível no caminho do microfone digital") | A barra de ganho do produto passa a ser **PGA da Primo + ganho digital do MEMS no DSP do RP2350A** (`ganho_MEMS = G − 12 dB`, para as duas vias ficarem no mesmo nível acústico na junção; ver 6.5). O MEMS leva o ganho **depois** da decimação, sem custo de ruído |
| 3 | **ADC5120 em vez do ADC3120:** mesmo WQFN-20 3 × 3, **mesmos pinos e mesmos endereços de registrador** (conferi 23 registradores nas duas fichas), SNR 107 dB (DRE desligado, 0 dB) contra 106, até 119 dB com DRE; **estoque 581 na JLCPCB (C5183767, US$ 2,46 a 100 un.)** contra **37 do ADC3120 (C2875075, US$ 3,86)** | **Escolhido: TLV320ADC5120.** O ADC3120 fica como alternativa pino a pino (o mesmo esquema serve; só muda o código LCSC). O DRE (realce de faixa dinâmica) **não** se usa: ele muda o ganho sozinho e atrapalharia o cruzamento |
| 4 | **A Primo é single-ended de dois fios; ligo-a em entrada diferencial "com terra sensado":** HOT → 1 µF → IN P; o pad GND da cápsula (`CAPG_x`) → 1 µF → IN M, e esse mesmo fio vai ao plano por **um resistor de 0 Ω ao lado da cápsula** (R332/R342). O conversor mede a diferença e rejeita o ruído de terra entre a cápsula e o chip (fundo de escala 2 Vrms diferencial contra 1 Vrms single-ended, ficha) | Cada cápsula pede 2 trilhas paralelas até o conversor (HOT e CAPG); roteamento: par curto, longe dos LEDs e do plugue |
| 5 | **O RP2350A é o mestre do TDM:** 153,6 MHz / 25 = **6,144 MHz = 128 × 48 kHz exatos** (o PIO divide o clock do sistema); o conversor é escravo e gera sozinho o PDM de 3,072 MHz (PLL interna). Tudo fica síncrono ao clock do RP2350A | O PDM deixa de ser lido por PIO a 3 MHz (sai o `pdm.pio` da V1); o PIO só recebe 4 slots × 32 bits por quadro. O jitter de FSYNC/BCLK vem do PIO (determinístico) |
| 6 | A **errata do MEMS**: o V01 (não o VV01) consome 0,98 mA cada | +1,2 mA; os graves do V01 caem −3 dB em 20 Hz, o passa-altas de 25 Hz do DSP já remove abaixo disso |
| 7 | **A cápsula Primo é entregue sem STEP e com desenho sem cotas** (só Ø10, 4,5 e P.C.D. 4,86). Os pads HOT/GND (cunhas de ~1,3 × 1,6 mm a ~2,1 mm do eixo) foram **lidos da imagem a 20 px/mm**, ± 0,1 mm | **Conferir com a cápsula na mão antes de fabricar** (Pergunta 1). O footprint já traz o recorte Ø6 da placa com lingueta para os pads (Edge.Cuts) |

## 6.2 O circuito (o que está em `kicad_r4/`)

| Bloco | Peças | Notas |
|---|---|---|
| Conversor | **U7 TLV320ADC5120IRTER** (C5183767, Extended), AVDD 3,3 V com AREG interno (`SLEEP_CFG` bit 7 = 1), IOVDD 3,3 V | AVDD no rail analógico `+3V3A`: R302 10 Ω + C306 10 µF + C307 100 nF. AREG: 10 µF + 100 nF; DREG: 10 µF + 100 nF; VREF: 1 µF (todos da ficha). IOVDD: 100 nF. SDOUT por R313 33 Ω |
| Entradas | IN1 = Primo L, IN2 = Primo R | 2 × (RL 2,2 k + 100 Ω + 10 µF de polarização; 2 × 1 µF de acoplamento; 0 Ω de terra). Impedância de entrada 10 kΩ (a 2,5 kΩ padrão carregaria a cápsula de 1,4 kΩ); polo de 16 Hz por canal diferencial (não importa: abaixo de 150 Hz a via grave é o MEMS) |
| PDM | MK1 (L, SELECT a GND), MK2 (R, SELECT a VDD): **IM72D128V01XTMA1 (C5119248**, estoque 4 835, Extended) | uma linha de dados (`PDM_DATA` = pino 19) e o clock (`PDM_CLK` = pino 11 GPIO1, 3,072 MHz). MIC_VDD = +3V3A por 22 Ω + 10 µF + 1 µF e 100 nF por MEMS (como na V1). ch3 = borda de descida (MK1), ch4 = borda de subida (MK2) |
| TDM / I2C | RP2350A GPIO12/13/14 (BCLK, FSYNC, SDOUT) e GPIO26/27 (I2C1) | pull-ups 2,2 k ao +3V3. I2C 0x4E |
| Resto | USB, LDO, flash, cristal, medidor, barra de ganho, botões | **iguais à V1** (folhas P, U, L). O LDO XC6206 alimenta também o conversor (conta em 6.4) |

**Registradores que o firmware usa (verificados nas duas fichas, a configuração real ainda não rodou):** `SW_RESET 0x01`; `SLEEP_CFG 0x02 = 0x81` (AREG interno, sai do sono); `ASI_CFG0 0x07` (TDM, 32 bits); `ASI_CH1..4 0x0B..0x0E` = slots 0..3; `PDMCLK_CFG 0x1F` (DIV 0 = 3,072 MHz); `PDMIN_CFG 0x20`; `GPIO_CFG0 0x21` (GPIO1_CFG = 4: PDMCLK); `GPI_CFG0 0x2B` (GPI2_CFG = 5: PDMDIN2 para canais 3 e 4); `CH1_CFG0 0x3C` / `CH2_CFG0 0x41` (analógico diferencial, microfone, CA, 10 kΩ); `CH1_CFG1 0x3D` / `CH2_CFG1 0x42` (ganho, passos de 0,5 dB nos bits 7-1); `IN_CH_EN 0x73 = 0xF0`; `ASI_OUT_CH_EN 0x74 = 0xF0`; `PWR_CFG 0x75` (ADC e PLL ligados, **MICBIAS desligado**). Detalhe no relatório do firmware (F4, `FIRMWARE.md`).

## 6.3 Pinos do RP2350A (`PINOS_R4.md` é o contrato; 24 de 30 GPIO usados)

| GPIO | Pino QFN | Função | Rede |
|---|---|---|---|
| 0-11 | 2-15 | medidor (PWM, 5 V pelos 2 ULN2003A) | `METER_PWM0..11` (igual à V1) |
| **12** | 16 | **TDM BCLK (saída PIO, 6,144 MHz)** | `I2S_BCLK` |
| **13** | 17 | **TDM FSYNC (saída PIO, 48 kHz)** | `I2S_FSYNC` |
| **14** | 18 | **TDM SDOUT do conversor (entrada PIO)** | `I2S_SDOUT` |
| 16-20 | 27-32 | charlieplex da barra de ganho (igual à V1) | `CP_IO1..5` |
| 21 / 22 | 33 / 34 | botões − / + | `BTN_DN`, `BTN_UP` |
| **26 / 27** | 40 / 41 | **I2C1 SDA / SCL** (pull-up 2,2 k) | `I2C_SDA`, `I2C_SCL` |
| 15, 23-25, 28, 29 | — | livres (E9: saída em baixo ou buffer de entrada desligado) | — |

Os três pinos do TDM são consecutivos (12-13-14), como o PIO prefere; o GPIO12/13 ocupam os mesmos pinos físicos que o CLK/DADO do PDM na V1 (menos mudança no posicionamento).

## 6.4 Energia (conta; o `POWER.md` ganhou a seção R4MIC)

| Bloco | Pior caso (mA) | Origem |
|---|---|---|
| Pior caso empilhado da V1 (E1c, RP2350A a 153,6 MHz, medidor todo aceso a brilho médio) | 92,3 | `POWER.md` E1c |
| + TLV320ADC5120: 2 canais analógicos 12,3 mA (ficha, AVDD 3,3 V, PLL ligada, 48 kHz) + 2 canais PDM e I2C ≈ 2,7 (estimativa) | **+15** | ficha + estimativa |
| + 2 cápsulas Primo (600 µA máx. cada) | +1,2 | ficha |
| + 2 × IM72D128V01 no lugar de 2 × VV01 | +1,2 | ficha (0,98 contra 0,43 mA típico) |
| − leitura PDM por PIO a 3 MHz (agora só TDM 4 slots) | ≈ −0,5 | estimativa |
| **Pior caso empilhado R4MIC** | **≈ 109 mA** | conta |

Cabe nos **150 mA declarados** (sobram ≈ 41 mA) e **não** cabe nos 100 mA do USB padrão sem limitar o brilho: o firmware já tem o limite de LED (≤ 55 mA, E1b). **LDO:** a corrente do XC6206 (tudo menos os LEDs a 5 V) é ≈ 60-65 mA, dissipação (5,25 − 3,3) × 0,065 ≈ 0,13 W < 0,25 W; Tj ≈ 77 °C a 25 °C de ambiente (θJA ≈ 400 K/W). **Ruído de alimentação:** o conversor e as cápsulas ficam num rail filtrado (10 Ω + 10 µF, polo 1,6 kHz; 100 Ω + 10 µF por cápsula, polo 160 Hz). **O ruído do chaveamento do RP2350A (regulador interno de 1,1 V, 2 MHz) é o risco de roteamento nº 1** (Pergunta 4).

## 6.5 Estrutura de ganho (conta; `ganho_r4.py` → `build/r4/ganho_r4.md`)

Cápsula: −32 dB re 1 V/Pa → **25,1 mV rms a 94 dB SPL**; ruído próprio **2,82 µV(A)** (S/N 79 dB(A)); 115 dB SPL = 0,282 V rms. Conversor: fundo de escala diferencial **2 Vrms a 0 dB**, dividido pelo ganho; ruído de entrada **8,9 µV a 0 dB e 4,0 µV a 12 dB** (da ficha: SNR 107 dB e 102 dB, DRE desligado, 10 kΩ). **Acima de 12 dB a ficha não dá o número; assumi 3,0 µV (estimativa).**

| Ganho PGA | Primo a 94 dB SPL | Primo clipa em | SNR da cadeia da Primo | ruído equivalente | ganho digital do MEMS |
|---|---|---|---|---|---|
| 0 dB | −38 dBFS | 132 dB SPL (a cápsula limita em 115) | 68,6 dB(A) | 25,4 dB(A) SPL | −12 dB |
| **12 dB (padrão)** | −26 dBFS | 120 dB SPL | **74,2 dB(A)** | **19,8 dB(A) SPL** | 0 dB |
| 18 dB | −20 dBFS | 114 dB SPL (**abaixo** dos 115 da cápsula) | 74,9 | 19,1 | +6 dB |
| 24 dB | −14 dBFS | 108 dB SPL | 75,7 | 18,3 | +12 dB |
| 42 dB | +4 dBFS (clipa em 90 dB SPL) | 90 dB SPL | 75,7 | 18,3 | +30 dB |

- O **conversor custa à Primo** de 3 dB (acima de 24 dB de ganho) a 10 dB (0 dB) dos 79 dB(A) da ficha; em 12 dB a cadeia fica em **74,2 dB(A)**, 5 dB melhor que o MEMS (72 dB(A), 22 dB(A) SPL). Ou seja: **o ganho de 12 dB ou mais compensa; a 0 dB o conversor domina o ruído** (a barra de ganho "0 dB" é a pior posição para o SNR, mas é a que serve a fontes muito fortes).
- **Os dois sensores se igualam em nível acústico quando G = 12 dB** (Primo −26 dBFS contra MEMS −26 dBFS a 94 dB SPL; −32 dB re 1 V/Pa e −26 dBFS são os números das fichas): por isso o ganho digital do MEMS é G − 12 dB e o padrão de fábrica (+12 dB, como na V1) é o ponto de sensibilidade igual.
- A cápsula (115 dB SPL máx.) **satura antes do conversor** a partir de G ≈ 17 dB; o SAT do medidor deve olhar a cápsula e o MEMS e acender com o primeiro que clipar (F4).
- **Nota de fase conferida na E7 (R5MIC 3):** centro acústico da cápsula (z 5,5; y 11,5) a **9,6 mm** da porta do MEMS (z 0; y 3,6) = **28 µs, 1,52° em 150 Hz, 3,03° em 300 Hz**; erro da soma de duas vias iguais **−0,0008 dB em 150 Hz** (−0,003 dB em 300 Hz); uma amostra de atraso (7,15 mm de caminho) vale 1,125° em 150 Hz: o `delay_mems` cobre o desalinhamento todo (`ROTEAMENTO_R4.md` 3-3).
- O atraso de grupo da via analógica e o da via PDM do conversor **podem diferir** (não li esse número na ficha); a diferença de fase **entre as vias** no cruzamento de 150 Hz é ajustada no DSP (atraso de alinhamento ajustável, F4) e medida na Fase 2.

## 6.6 BOM e custo por placa (conta; `custo_r4.py` → `build/custo_r4.md`)

BOM em `pcb/bom_r4.csv` (129 linhas de peça; muda em relação à V1: **ADC5120, 2 × V01 (no lugar dos VV01), 2 × Primo e os passivos do conversor e das cápsulas**). A Primo **não** é montada pela JLCPCB (peça avulsa, DigiKey, solda manual; SPEC R4MIC 5).

| | **10 placas** | **100 placas** |
|---|---|---|
| Peças JLCPCB por placa (preço de tabela da faixa do pedido, ADC5120 + 2 V01 incluídos) | 14,08 | 11,15 |
| 2 × Primo EM297M1Z1 (DigiKey: US$ 11,52 a 1 un., 7,26 a 100; **9,5 a 10 un. é estimativa**) | 19,00 | 14,52 |
| Taxas do pedido por placa (modelo da V1: Standard, duas faces, raio-X) + 1 tipo Extended a mais | 13,0-15,0 + 0,31 | 2,0 + 0,03 |
| PCB, ENIG, preta fosca, 72 × 22 mm (estimativa da E4b) | 1,0-4,0 | 0,4-1,2 |
| **Total por placa montada (conta)** | **≈ US$ 47 a 52** | **≈ US$ 28 a 29** |
| …sem a Primo (para o teto de US$ 20 a 100 un. da SPEC) | ≈ 28 a 33 | **≈ 13,6 a 14,4** |

- A estimativa do Chat era 51-57 (10 un.) e 30-33 (100 un.): a conta dá **um pouco menos** (a V1, no mesmo modelo, dá 23-28 e 10-11 contra os 24-29 e 12-13 da E4b, que incluíam GCT, raio-X e a consignação do VV01).
- **O teto de US$ 20 a 100 un. (sem a Primo) fecha com folga (≈ 14).** O que domina a 100 un. é a Primo (14,5 de 28).
- **Estoque:** ADC5120 581 (JLCPCB): **cobre 100 placas, não 500**; o ADC3120 (37) só cobre protótipo. IM72D128V01XTMA1 4 835 (2 418 placas). A Primo: prazo de fábrica 15 semanas (DigiKey), **conferir o estoque**.
- **Ainda não cotei no portal** (nem tenho a cotação da montagem das duas faces com o ADC WQFN-20 e a LGA do MEMS): os números acima são de tabela; as taxas e a PCB são as estimativas da E4b.

## 6.7 Riscos e incertezas

1. **Pads da Primo lidos da imagem** (± 0,1 mm) e o recorte Ø6 com lingueta: sem a peça na mão, o footprint é provisório.
2. **Land pattern do WQFN-20** transcrito do desenho TI (passo 0,5 mm, cantos em L, pad térmico 1,4 × 1,4); precisão de leitura ≈ 0,03 mm. Conferir contra o STEP/EasyEDA do C5183767 antes de rotear.
3. **Borda de amostragem do PDM nos canais 3 e 4:** a ficha só descreve `PDMDIN1_EDGE` (canais 1/2); assumi que os canais 3/4 seguem (3 = descida, 4 = subida). Se vier trocado, **trocar os SELECT dos MEMS** resolve (L ↔ R); só se prova em hardware.
4. **Ruído de roteamento:** o regulador chaveado do RP2350A e os LEDs a 5 V (ULN2003A) ficam a menos de 40 mm das entradas de microfone (placa de 72 × 22 mm): o plano de posicionamento (D7) afasta o conversor e as capsulas do indutor L1 e dos LEDs.
5. **Ruído do conversor acima de 12 dB:** o valor de 3 µV é estimativa; a medição real pode ser pior (a ficha só mede 0 e 12 dB), o que reduziria o SNR da cadeia de 75,7 para ≈ 72-74 dB(A).
6. **A fase entre a Primo (cardioide) e o MEMS (omni):** a junção de 150 Hz é do DSP; a medição com os dois sensores é da Fase 2 (SPEC).
7. **Refusão da Primo:** eletreto em geral não vai ao forno (SPEC R4MIC 5). Pergunta a `eigyo@primocorp.co.jp` **não foi enviada** (precisa do J).
8. **ADC5120 contra ADC3120:** li as duas fichas (pinos, endereços de registrador, elétricas e a seção de PDM + analógico, que tem o mesmo texto); a diferença é o DRE e o ruído. As tabelas de bits que o firmware usa foram lidas na ficha do ADC3120 e os endereços conferidos na do ADC5120; **nada rodou em hardware**.

## E6 — Perguntas para o design

1. **A Primo na mão (ou o desenho cotado):** os pads HOT/GND e o recorte de Ø6 do `EM297M1Z1_Primo` foram lidos da imagem. Há uma cota na ficha em tamanho real, ou o J mede a cápsula (paquímetro) antes de eu fechar o footprint?
2. **Altura:** a cápsula tem 4,5 mm, de costas na placa de 1,0 mm: topo a 5,5 mm acima do cobre; compatível com a luva E1 (D7)?
3. **Zona do recorte Ø6:** o recorte pede **a face de trás livre** em Ø6 atrás de cada cápsula (SPEC 6); a face de baixo da V1 tinha o RP2350A e passivos nas pontas? O D7 precisa liberar essas duas zonas.
4. **Onde fica o conversor e o regulador do RP2350A em relação às cápsulas?** (risco 4; é do D7/E7 do posicionamento.)
5. **ADC5120 em vez do ADC3120:** aprovado? (mesma peça, pinos e registradores; mais barata e com 15 × mais estoque; só o DRE é diferente e não será usado.)
6. **Teto sem a Primo:** US$ 14 a 100 un. cabe nos 20 da SPEC; o J quer usar a folga (≈ US$ 6) para algo (um LED, um conector, um segundo conversor)?

---

---

## Resumo (o que decidir primeiro)

| # | Achado | Efeito |
|---|---|---|
| 1 | **IM72D128VV01 (11 Hz) está com estoque 0 na JLCPCB/LCSC** (loja, 28 nov); a V01 (20 Hz) tem 4 837 un. na JLCPCB. Distribuidor: Element14 mostra 2 300 un. (NZ) e 3 645 (MY); Future Electronics 0 em estoque, prazo 30 semanas, MOQ 5 000 | **Risco nº 1.** A meta R3MIC "−3 dB em ≤ 15 Hz" só é possível com a VV01 (a V01 já está −3 dB em 20 Hz, só no sensor) |
| 2 | Os plugues USB-C **machos de placa com eixo no plano da placa** que a JLCPCB lista (JXTCONN MBB008 e MAB169, tipo "clamp plate") são desenhados para **placa de 0,80 mm** (ficha). **Não existe nenhum para 1,2 mm** na biblioteca. Os machos de 1,2 mm/THT que achei são **verticais** (eixo perpendicular à placa) | A SPEC fixa 1,2 mm. **Pergunta nº 1 ao design:** placa de 0,8 mm? |
| 3 | O plugue "clamp" tem terminais **nas duas faces**; a montagem Economic solda **uma face só** | A face de baixo do plugue (e as pernas da carcaça) fica à mão, ou montagem Standard (duas faces) |
| 4 | O **verde 0805 Basic** (KT-0805G) é "Emerald 525 nm", **Vf 2,6-3,1 V**; azul e branco também ~3 V. Com GPIO a 3,3 V sobra de 0 a 0,6 V | O brilho do verde/azul/branco com resistor direto no GPIO varia muito. Proposta: lado baixo a 5 V com **ULN2003A (Basic)** para verde + SAT |
| 5 | O canal R (SELECT = VDD) sai com **DC de −40 dBFS** (L: −80 dBFS), ficha | O primeiro LED do medidor (−42 dBFS) acende até o bloqueio de DC assentar. Pedido ao firmware |
| 6 | O clock PDM de 3,072 MHz **não sai exato** de um cristal de 12 MHz (PLL do RP2040) | Sugestão: **2,4 MHz com sysclk de 120 MHz** (÷ 50 = 48 kHz exato), −1 dB de SNR. Pedido ao firmware |
| 7 | Soma dos máximos de ficha, medidor todo aceso: ≈ 98 mA (fecha por 2 mA); uso realista ≈ 58 mA (ver `POWER.md`) | Fecha ≤ 100 mA, mas com margem fina no pior pior caso |
| 8 | Custo de peças por placa (conta, VV01): **US$ 6,59 a 10 un. e 5,88 a 100 un.**; com taxas de pedido e PCB (estimativa): **≈ US$ 10,7-13,9 (10 un.) e ≈ 6,6-7,9 (100 un.)** | Dentro do alvo da SPEC (≤ US$ 10 por placa montada em lote de 100). Com V01: +US$ 0,77 a 100 un. |

---

## E1 — Peças conferidas na fonte

### E1.1 Microfone: IM72D128 (e fallback IM69D130)

Fontes: datasheet **IM72D128V01** v1.01 (2022-05-05, PDF do LCSC `…/b44a2e9f4223ecf8b5b0d8417b7f8e21.pdf`, é o V01 apesar de ligado ao código da VV01);
datasheet **IM72D128VV01** rev. 1.1 (2025, versão em chinês no site da Infineon `infineon-im72d128v-datasheet-cn.pdf`; a Infineon diz que o original em inglês é o documento de controle);
página da peça na JLCPCB (`jlcpcb.com/partdetail/C5119248` e `C36405960`); Element14 e Future Electronics (via busca).

| Item | **IM72D128V01** | **IM72D128VV01** | IM69D130 (fallback) |
|---|---|---|---|
| SNR a 3,072 MHz | 72 dB(A) (ficha) | **71,5** dB(A) (ficha) | 69 dB(A) (ficha, via distribuidor; não li o PDF) |
| SNR a 2,4 MHz / 1,536 MHz | 71,5 / 68 (ficha) | 70,5 / 70 (ficha) | — |
| AOP (10 % THD) | 128 dB SPL (ficha) | 128 dB SPL (ficha) | 130 dB SPL (ficha, via distribuidor) |
| Sensibilidade | −36 dBFS a 94 dB SPL, ±1 dB (ficha) | idem (ficha) | — |
| **Queda de graves (−3 dB)** | **20 Hz** (ficha) | **11 Hz** (ficha); limites a 10 Hz: −1,5/−4,5 dB (ficha) | tabela: −5 dB a 25 Hz, −1,5 dB a 60 Hz (ficha parcial) |
| Corrente a 3,072 MHz, VDD 1,8 V | 980 típ. / 1 120 máx. µA (ficha) | **430 típ. / 525 máx.** µA (ficha) | ~980 µA (de memória, não conferido) |
| Corrente a 2,4 MHz | 820 / 945 µA (ficha) | 390 µA (ficha; máx. não lido) | — |
| Alimentação | 1,62-3,6 V (ficha) | 1,62-3,6 V (ficha) | — |
| Clock PDM aceito | 2,9-3,3 MHz (alto desempenho), 2,0-2,6 MHz, 1,2-1,65, 0,45-0,85 MHz (ficha) | 2,9-3,4; 1,9-2,6; 1,17-1,70; 0,73-1,02 MHz (ficha) | — |
| Partida | 20 ms (±0,5 dB) / 50 ms (±0,2 dB) após VDD e clock; tom ocioso (1010…) em 3 ms (ficha) | idem (ficha) | — |
| PSR | −80 dBFS com 100 mVpp (200 Hz-20 kHz); −86 dBFS(A) a 217 Hz (ficha) | idem (ficha) | — |
| Encapsulamento | PG-LLGA-5-3, **4 × 3 × 1,2 mm**, porta **por baixo** (furo na placa Ø 0,8 mm recomendado) (ficha) | idem (ficha) | LGA-5 4 × 3 mm |
| Pinagem | 1 DATA, 2 VDD, 3 CLOCK, **4 SELECT**, 5 GND (anel redondo com a porta) (ficha) | 1 DATA, 2 VDD, 3 CLOCK, **4 LR**, 5 GND (ficha) | — |
| SELECT / LR | GND = canal "DATA1": dado na **borda de descida** do clock; VDD = "DATA2": borda de **subida**; fora do seu turno a saída fica em alta impedância (dois microfones dividem uma linha) (ficha) | idem | — |
| DC de saída | **SELECT em GND: −80 dBFS; em VDD: −40 dBFS** (ficha, §3.4) | idem | — |
| Capacitores (ficha) | 1 µF perto do VDD "para melhor SNR" e 100 nF; resistor de ~100 Ω em série na saída é opcional | idem | — |
| Reflow | MSL 1, pico 260 °C; **não aplicar vácuo na porta, não lavar, sem ultrassom** (ficha) | idem | — |
| **JLCPCB** | **C5119248**, Extended, SMT **Economic e Standard**, dificuldade "High", MSL 1 (loja, página da peça) | **C36405960**, Extended, SMT Economic e Standard (loja) | **C536262** (V01), Extended |
| **Estoque JLCPCB** | **4 837** (loja) | **0** (loja) | 992 (loja) |
| **Preço JLCPCB, 10 / 100 un.** | US$ 2,6476 / 2,0505 (loja) | US$ 1,7224 / 1,6650 (loja, **mas estoque 0, o preço é de tabela**) | US$ 2,6312 / 2,0144 (loja) |
| Distribuidor | — | Element14: 2 300 (NZ) e 3 645 (MY) em estoque; Future: estoque 0, 30 semanas, MOQ 5 000 a US$ 1,44 (busca, a reconferir) | — |
| Global Sourcing | a página da peça não indica | não indica (estoque 0 = não montável hoje) | — |

**Leituras.**
- O sensor **não** limita o bayan: a fundamental E1 (41 Hz) cai −0,9 dB com a V01 e −0,3 dB com a VV01 (conta: passa-altas de 1ª ordem com corte em 20 e 11 Hz).
  A 15 Hz a V01 já está em ≈ −4,4 dB e a VV01 em ≈ −1,9 dB (conta). **Só a VV01 permite a meta R3MIC (−3 dB em ≤ 15 Hz na cadeia)**, e mesmo ela fica sem folga (o bloqueio de DC de 3 Hz do firmware soma ≈ −0,2 dB a 15 Hz).
- A VV01 é **2,3 vezes mais econômica** (0,43 contra 0,98 mA) e **0,5 dB pior em SNR** (71,5 contra 72 dB(A)); para 2 mics isso poupa ≈ 1,1 mA (conta). Preço de tabela também menor (−US$ 0,9 por sensor a 10 un.).
- **Dois microfones numa linha:** a ficha mostra exatamente essa ligação (Figura 11 da V01): CLOCK comum, DATA comum, **um em GND e o outro em VDD**. O RP2040 amostra a mesma linha nas duas bordas do clock. Não há risco de colisão (um fica em alta impedância enquanto o outro dirige).
- **Porta por baixo:** o furo Ø 0,8 mm atravessa a placa; a espuma Ø 10 vai **na face oposta à do microfone** (informação para o design e para a E4).
- **Estoque (risco nº 1):** a peça de que a meta precisa (VV01) **não pode ser montada hoje pela JLCPCB**. Caminhos, do mais simples ao mais caro: (a) **V01 no primeiro lote** (estoque 4 837, +US$ 1,85 por placa a 10 un. e +0,77 a 100, conta; perde as metas de 15 Hz, os graves do bayan continuam bons); (b) esperar o estoque da VV01 na JLCPCB (não há previsão na loja); (c) comprar a VV01 em distribuidor e enviar à JLCPCB como peça consignada, ou soldar em casa (ar quente; LLGA 4 × 3 mm, MSL 1). **Decisão do J, só na Fase 2.**
- IM69D130 serve de plano B (estoque 992, mesma classe de preço, mesmo encapsulamento), mas **perde 0,5 dB em ruído e tem pior resposta em graves** (−5 dB a 25 Hz): fica como último recurso.

### E1.2 Microcontrolador, flash e cristal

Fontes: LCSC/JLCPCB (loja); datasheet RP2040 (Raspberry Pi, `pip-assets.raspberrypi.com/…RP-008371-DS-2-rp2040-datasheet.pdf`, tabela 658 e figura 173);
datasheet W25Q16JV (LCSC `…00c0cda1ff35fc6f66162467dae0bd73.pdf`).

| Peça | Código | Pacote (loja) | Classe | Estoque | US$ 10 un. / 100 un. (por unidade) | Observação |
|---|---|---|---|---|---|---|
| **RP2040** | **C2040** | LQFN-56 (7×7) | **Extended** | 89 457 | 1,0023 / 0,8580 | −20…+85 °C (loja). Só este código tem estoque; os outros (C2961140, C2761095…) têm 0. Footprint pretendido: QFN-56 7×7, passo 0,4, pad térmico ≈ 3,2 mm: **conferir contra o EasyEDA na E3** |
| Flash **W25Q16JVSNIQ** (16 Mbit, QSPI) | **C2456211** | SOIC-8 | Extended | 20 354 | 0,9695 / 0,7234 | **SNIQ = SOIC-8 150 mil (corpo 3,9 mm)**, não 208 mil (o "SSIQ" é 208 mil). Footprint `SOIC-8_3.9x4.9mm_P1.27mm`. ICC de leitura: 6 mA típ. / **18 mA máx.** a 80 MHz; 8/20 mA a 104 MHz; gravação/apagamento 20/25 mA (ficha) |
| Flash Basic (plano B de classe) | C97521 W25Q128JVSIQ | SOIC-8-208mil | **Basic** | 61 499 | 1,8701 / (ver `custo_e2`) | 128 Mbit, **208 mil** (footprint diferente). Basic, mas +US$ 0,59 por placa a 10 un. (o tipo Extended dilui em 10 placas) |
| **Cristal 12 MHz** | **C9002** YXC X322512MSB4SI | SMD3225-4P | **Basic** | 491 332 | 0,0901 / 0,0711 | ±10 ppm, CL 20 pF, **ESR 80 Ω** (loja). A recomendação da Raspberry Pi é um cristal de ESR baixo (o ABM8-272 do Pico): **ESR 80 Ω é a dúvida desta escolha**; conferir no capítulo de cristal do datasheet do RP2040 antes da E3 (risco baixo/médio, resistor de 1 kΩ em série na saída) |

**RP2040, consumo (ficha, tabela 658 e figura 173):** "popcorn" DVDD 10,9 típ./16,6 máx. mA, IOVDD 24,8/35,5 mA (o programa de teste liga muitos pinos); modo BOOTSEL: DVDD 9,4/14,7, IOVDD 1,2/4,3, **USB_VDD 1,4/2,0 mA**. Figura 173 (FFT nos dois núcleos): DVDD ≈ 29-37 mA a 125 MHz, inclinação ≈ 0,29 mA/MHz (**leitura do gráfico, ±2 mA**).

### E1.3 LDO 3,3 V e filtro dos microfones

A ficha dos microfones diz: PSR de −80 dBFS com 100 mVpp (conta: o ruído de uma fonte de 50 µV rms entra a −137 dBFS, muito abaixo do piso de −108 dBFS do sensor). O que pesa é a **ondulação de baixa frequência** que o próprio RP2040 e os LEDs fazem no 3,3 V, não o ruído do regulador.

| LDO | Código | Pacote | Classe | Estoque | US$ 10 / 100 | Notas |
|---|---|---|---|---|---|---|
| **XC6206P332MR (Torex)** — **escolha** | **C5446** | SOT-23 (3 pinos) | **Basic** | 461 517 | 0,1334 / 0,1068 | 200 mA, queda ≈ 250 mV a 100 mA, VIN até 6,0 V, Iq 1 µA típ.; **Pd 250 mW em SOT-23**; **PSRR ruim: ≈ 30 dB a 1 kHz e ≈ 15-20 dB a 3-10 kHz** (ficha, figura 11). **Pinagem SOT-23: 1 = VSS, 2 = VOUT, 3 = VIN** (ficha; armadilha: não é a de outros LDOs) |
| TLV75533PDBVR | C404027 | SOT-23-5 | Extended | 63 040 | 0,12 / ~0,09 | 500 mA, ruído e PSRR bem melhores (de memória; não li a ficha) |
| RT9013-33GB | C47773 | SOT-23-5 | Extended | 306 433 | 0,1351 / — | idem |
| TPS7A2033 | C2862740 | SOT-23-5 | Extended | 65 181 | 0,2035 / — | ultrabaixo ruído, mais caro |

**Escolha: XC6206 (Basic) + filtro RC só para os microfones.** Argumento (conta): com a PSRR de 30 dB a 1 kHz, uma ondulação de 20 mV no 3,3 V (carga dos LEDs e do núcleo) vai a ≈ 20 mV no microfone; o filtro **R = 22 Ω (C25092, Basic) + C = 10 µF (C19702, Basic)** põe o polo em ≈ 720 Hz (≈ −3 dB a 720 Hz, −20 dB a 7 kHz) com queda de apenas ≈ 44 mV de corrente de 2 mA, mais o **1 µF + 100 nF por microfone** que a ficha recomenda. Os dois microfones usam o mesmo filtro. Se a medição na Fase 2 mostrar ruído de alimentação audível, troca-se o LDO pelo TLV75533 (+US$ 0,30 por placa a 10 un.; pino a pino não: SOT-23-5, outro footprint).
**Calor:** pior caso de carga ≈ 98 mA com VBUS de 5,25 V: 0,19 W (conta), abaixo dos 250 mW da ficha, mas com Tj ≈ 100 °C a 25 °C de ambiente (θJA ≈ 400 K/W deduzido de Pd). **Ver `POWER.md` e a proposta de tirar os LEDs verde/azul do 3,3 V.**

### E1.4 Plugue USB-C macho (o ponto mecânico)

Requisito: eixo no plano da placa, na borda de 72 mm, carcaça metálica, pernas soldadas; montável pela JLCPCB.
Fontes: desenhos dos fabricantes (PDFs do LCSC), páginas das peças na JLCPCB (`partdetail`).

A biblioteca da JLCPCB tem pouquíssimos conectores **machos**. A busca por "Type-C male" devolve sobretudo **fêmeas** com o campo "Gender" errado na loja (por exemplo, C3151751 SHOU HAN GTJB040 e C3039321 aparecem como "male", mas a ficha mostra que o primeiro é tomada de chapa e o segundo, macho vertical). **Li os desenhos** dos candidatos:

| Peça | Código | Tipo (ficha) | Placa | Retenção da carcaça | Comprimento externo | Classe, estoque, US$ 10 un. / 120 un. | Conclusão |
|---|---|---|---|---|---|---|---|
| **JXTCONN TYPE-C-MBB008** | **C53432944** | macho de **chapa (clamp)**, 24 contatos, USB 2.0, 5 A | **0,80 ± 0,05 mm**; entalhe na borda da placa **6,25 mm × 0,65 mm**; 24 terminais a 0,5 mm, pernas SMD | **laser weld 100 N mín.; carcaça 15 kgf (≈ 147 N) de extração** (ficha) | 10,25 ± 0,08 mm, plugue 8,25 × 2,4 mm | Extended, 245, US$ 0,4183 / 0,3134 | **Escolha** (a mais firme que achei em plano) |
| JXTCONN TYPE-C-MAB169 | C53432943 | macho de chapa, **16 contatos**, 3 A | 0,80 ± 0,05 mm; contorno de placa em degraus (7,90 / 7,20 / 6,50 mm, 6,30 mm de profundidade) | carcaça **50 N mín.** | 10,25 mm | Extended, 155, US$ 0,3631 (1 un.) / 0,2868 (50) | Funciona (USB 2.0 + CC), **3 vezes menos firme** na ficha e estoque menor |
| Hanbo MC-239 / BXCONN TYPE-C-24P-GON-LT | C3039321 / C54444662 | macho **vertical** (eixo ⟂ à placa), 11,1 mm de altura, pernas THT | 0,8 ± 0,1 mm (ficha) | 4 pernas THT + terminais THT: o mais firme mecanicamente | 11,1 mm | Extended, 374 / 371 | **Não serve** ao conceito "queixo" em linha (o plugue sairia perpendicular à placa) |
| SHOU HAN GTJB040 e outras "clamp plate" | C3151751 etc. | **fêmea** (tomada) | — | — | — | — | descartadas (são receptáculos) |

**Achados que mudam o projeto (perguntas ao design, abaixo):**
1. **Placa de 0,8 mm, não 1,2 mm.** Nenhum macho de chapa da biblioteca é para 1,2 mm (conta/ficha: MBB008 e MAB169 pedem 0,80 ± 0,05 mm). A JLCPCB faz 0,8 mm sem sobretaxa de 2 camadas (conferir na cotação). A rigidez de 72 × 22 × 0,8 mm é o que o estudo de alavanca do design precisa checar.
2. **Duas faces.** O plugue de chapa tem terminais de contato (12 por face no MBB008) e pernas da carcaça **em cima e embaixo**. Economic solda **uma face**; a outra metade (e as pernas) ficam à mão, ou Standard (duas faces, preparação e estêncil em dobro, conta ≈ +US$ 10). **Pergunta à JLCPCB (DFM) na Fase 2.**
3. **Corrente de contato.** O MBB008 tem 24 contatos mas só usamos VBUS, GND, D+, D−, CC (A5). No plugue **a B5 é VCONN**: o resistor Rd de 5,1 kΩ vai **só no CC (A5)**; B5 fica sem conexão (conta, regra do USB Type-C para dispositivo com plugue; **conferir na E3**).
4. **Resistência mecânica real não foi medida.** A ficha dá a retenção da carcaça, não a da solda sobre uma placa de 0,8 mm sob alavanca de 36 mm. **Teste de Fase 2** (puxar/torcer em 5 placas); a mitigação barata é epóxi/adesivo no plugue ou mais pontos de solda.

### E1.5 Botões táteis SMD baixos (− e +)

| Peça | Código | Corpo | Altura | Força | Classe | Estoque | US$ 10 / 100 | |
|---|---|---|---|---|---|---|---|---|
| **TS-1187A-B-A-B (XKB)** | **C318884** | SMD-4P 5,1 × 5,1 mm | **1,5 mm** | 1,6 N | **Basic** | 620 598 | 0,0197 / 0,0150 | **Escolha** (loja) |
| ALPS SKRPACE010 | C139797 | 4,2 × 3,2 mm | 2,5 mm | 2,6 N | Extended | 129 150 | 0,0665 / 0,054 | alternativa mais compacta, mais alta e Extended |

Conferir o footprint de 4 pinos (SPST, 2 + 2 ligados) com o EasyEDA na E3.

### E1.6 LEDs

Fonte: loja (JLCPCB/LCSC, parâmetros do fabricante). Todos os códigos de 0603/0805/1206 conferidos pelo encapsulamento da loja.

| Uso | Peça | Código | Pacote | Classe | Estoque | Vf (loja) | I típ. (loja) | US$/un. 10 / 100 |
|---|---|---|---|---|---|---|---|---|
| Barra de ganho, branco | KT-0603W (KENTO) | **C2290** | 0603 | **Basic** | 2 217 933 | 2,6-3,1 V | 5 mA (360 mcd, lente amarela) | 0,0123 / 0,0083 |
| Medidor verde (6) | KT-0805G (KENTO), "Emerald" 525 nm | **C2297** | 0805 | **Basic** | 2 817 615 | **2,6-3,1 V** | 5 mA (430 mcd) | 0,0165 / 0,0128 |
| Medidor amarelo (3) | KT-0805Y | **C2296** | 0805 | **Basic** | 388 163 | 1,8-2,4 V | — (175 mcd) | 0,0149 / 0,0149 |
| Medidor vermelho (2) | NCD0805R1 (Nationstar) | **C84256** | 0805 | **Basic** | 3 408 947 | 1,6-2,6 V | 25 mA máx. (195 mcd) | 0,0134 / 0,0134 |
| SAT azul | KT-1206B (KENTO) | **C72691** | **1206** | **Extended** | **1 102** | **3,1 V** | 5 mA (30-70 mcd) | 0,0212 / 0,0212 |
| (alternativa SAT 0805 azul) | KT-0805B | C2293 | 0805 | Extended | 38 816 | 3,1 V | 5 mA (100 mcd) | — |

**Achados:**
- Todos os LEDs são **Basic exceto o azul**: o azul custa **um tipo Extended (US$ 3,09 por pedido)**. Não existe azul Basic na biblioteca (busquei 0603, 0805 e 1206). Estoque do KT-1206B é **baixo (1 102)**, suficiente para ≤ 1 100 placas (risco baixo).
- **O verde Basic não é verde comum** (525 nm, InGaN): Vf 2,6-3,1 V. Os GPIOs do RP2040 sobem a 3,3 V (VOH ≈ 3,2 V com 4 mA, conta): sobram **0,1 a 0,6 V** para o resistor, a corrente varia de ≈ 0,3 a 1,8 mA com R = 330 Ω e o brilho dos 6 verdes seria desigual. Branco (2,6-3,1 V) e azul (3,1 V) têm o mesmo problema. Vermelho (1,6-2,6 V) e amarelo (1,8-2,4 V) estão bem a 3,3 V (≈ 3-4 mA com 330 Ω).
- **Proposta (E3 decide):** acionar **verde (6) + SAT azul (1) = 7 LEDs** pelo lado baixo a **5 V** com um único **ULN2003A SOIC-16 (C7512, Basic, 7 canais, 382 345 em estoque, US$ 0,1447 a 1 un.; 0,0934 a 150)**: o brilho passa a não depender da Vf, o LDO deixa de carregar essa corrente e o custo é ≈ +US$ 0,15/placa. Vermelho e amarelo (5) ficam direto nos GPIOs. **Branco da barra de ganho:** continua por charlieplex a 3,3 V (resistor de 1 kΩ, ≈ 0,3-0,6 mA com Vf 2,6-2,9 V; "fraco", como a SPEC quer, mas varia ± 2:1, **medir na Fase 2**).
  Custos e área: um SOIC-16 (≈ 10 × 4 mm) cabe na faixa de 22 mm; **pergunta 3 ao design**.

### E1.7 Barra de ganho: charlieplexing × 2 × 74HC595

| | Charlieplex (5 pinos) | 2 × 74HC595 |
|---|---|---|
| Peças | **5 resistores** (1 kΩ, Basic) | 2 CI SO-16 **Basic** (C5947, 430 704 em estoque, US$ 0,0749 a 50 un.) + **15 resistores** |
| GPIOs | 5 (de ≈ 9 livres, conta) | 3 (SER, SRCLK, RCLK) |
| Custo adicional por placa | ≈ US$ 0,007 | ≈ US$ 0,17 (conta: 2 × 0,0944 a 10 un. + 10 resistores a mais) |
| Área na placa | mínima | 2 × SO-16 (10 × 4 mm cada) + 10 resistores: pesa em 72 × 22 mm |
| Brilho | multiplexado 1/5: pico 5 × a média; Vf do branco ≈ 2,7 V a 3,3 V deixa pouca folga | corrente estática por LED, mesma folga de Vf |
| Firmware | varredura periódica (timer/PIO), 5 fases | PIO/SPI, estático |
| Fantasma | possível se a varredura atrasar; **dois vizinhos acesos = fases diferentes**, sem problema | nenhum |

**Conclusão (E1; a E3 confirma):** **charlieplex**, pela área e por zero CI; o 74HC595 é viável (Basic, mesmo encapsulamento de todo o resto) e fica como plano B se o brilho do charlieplex a 3,3 V não servir. Ambos ficam sem folga de tensão para o branco: a Fase 2 mede.

### E1.8 Conferência código LCSC × encapsulamento × footprint pretendido

| Ref | Código | Pacote da loja | Footprint pretendido | Estado |
|---|---|---|---|---|
| MK1, MK2 | C36405960 / C5119248 | LLGA-5 / SMD-5P (4 × 3 × 1,2) | footprint próprio da ficha (pads da Fig. 13) | **conferido contra a ficha**; checar o EasyEDA por `cpl_jlc.py` na E4 |
| U1 | C2040 | LQFN-56 (7×7) | QFN-56 7×7, passo 0,4, EP 3,2 | a conferir (E3); C2961140 diz "QFN-56-EP" mas tem estoque 0 |
| U2 | C2456211 | SOIC-8 | SOIC-8 3,9 mm (150 mil) | **SNIQ = 150 mil** (ficha) |
| Y1 | C9002 | SMD3225-4P | cristal 3,2 × 2,5 | ok |
| U3 | C5446 | SOT-23 (3 pinos) | SOT-23, **1 = GND, 2 = OUT, 3 = IN** | **pinagem conferida na ficha** |
| J1 | C53432944 | SMD (clamp) | footprint próprio do desenho | **conferido contra o desenho; placa 0,8 mm** |
| SW1-2 | C318884 | SMD-4P 5,1 × 5,1 | 5,1 × 5,1, 4 pinos | ok |
| LEDs | C2290 / C2297 / C2296 / C84256 / C72691 | 0603 / 0805 / 0805 / 0805 / 1206 | idem | **conferido** (anotado na loja) |
| Passivos | C25104, C11702, C25744, C25905, C25092, C25100 (0402); C1525, C52923, C1555 (0402); C19702 (0603) | 0402 / 0603 | idem | **conferido**; ATENÇÃO: valores dos códigos "0402WGF…" são lidos como 3 dígitos + multiplicador (C25092 = 22 Ω, **não** 220 Ω; C25104 = 330 Ω) |
| (opc.) U4 ESD | C2687116 USBLC6-2SC6 | SOT-23-6 | SOT-23-6 | ok |
| (opc.) U5 ULN2003A | C7512 | SOIC-16 | SOIC-16 3,9 mm | ok |

---

## E2 — Custo por placa, montagem Economic

Convenção de custo (conta, `minimic/pcb/custo_e2.py`, preços por faixa da loja a 28 nov, pedido total = qtd por placa × N):
**Extended = US$ 3,09 por tipo por pedido** (cotação de 18 nov da Student V3, repetida), **preparação Economic 8,24**, **estêncil 1,55** (idem); SMT/nitrogênio **3,20** (cotação de 18 nov) ou ≈ 0,0017 US$/junta × 290 juntas × N (**estimativa**, valor lembrado, não conferido).
PCB 72 × 22 mm, 2 camadas, preta fosca, ENIG: **sem cotação**; a JLCPCB cobra "≈ US$ 20 por m²" de ENIG (busca, página de ajuda, data incerta), o que é pouco em 15,8 cm²; o resto (placa, engenharia) vem da cotação, **não feita**. **Estimativa: US$ 10-40 total a 10 un.; US$ 40-120 a 100 un.**

### BOM por placa (VV01, plugue MBB008, charlieplex, medidor direto nos GPIOs)

| Ref | Peça | LCSC | Qtd | Classe |
|---|---|---|---|---|
| MK1-2 | IM72D128VV01 | C36405960 | 2 | **Ext** |
| U1 | RP2040 | C2040 | 1 | **Ext** |
| U2 | W25Q16JVSNIQ | C2456211 | 1 | **Ext** |
| J1 | plugue JXTCONN MBB008 | C53432944 | 1 | **Ext** |
| D27 | LED 1206 azul (SAT) | C72691 | 1 | **Ext** |
| R-usb | 0402 27 Ω (D+, D−) | C25100 | 2 | **Ext** |
| Y1 | 12 MHz | C9002 | 1 | Basic |
| U3 | XC6206 3,3 V | C5446 | 1 | Basic |
| SW1-2 | tátil TS-1187A | C318884 | 2 | Basic |
| D1-15 | LED 0603 branco | C2290 | 15 | Basic |
| D16-21 | LED 0805 verde | C2297 | 6 | Basic |
| D22-24 | LED 0805 amarelo | C2296 | 3 | Basic |
| D25-26 | LED 0805 vermelho | C84256 | 2 | Basic |
| R | 330 Ω ×12, 1 kΩ ×6, 10 kΩ ×2, 5,1 kΩ ×1, 22 Ω ×1 (0402) | C25104, C11702, C25744, C25905, C25092 | 22 | Basic |
| C | 100 nF ×12, 1 µF ×4 (0402); 10 µF ×3 (0603); 22 pF ×2 (0402) | C1525, C52923, C19702, C1555 | 21 | Basic |

**6 tipos Extended** (IM72D128, RP2040, flash, plugue, LED azul, 27 Ω) e **16 tipos Basic**; 79 peças por placa (conta). A tabela completa com preço de cada linha está em `minimic/pcb/build/custo_e2.md` (regerável).

### Custo (conta, US$)

| | **10 placas** | **100 placas** |
|---|---|---|
| Peças por placa (loja, VV01 a preço de tabela) | **6,59** | **5,88** |
| Tipos Extended × 3,09 | 18,54 | 18,54 |
| Preparação 8,24 + estêncil 1,55 | 9,79 | 9,79 |
| SMT (3,20 fixo, ou por junta) | 3,20-4,85 | 3,20-49,3 |
| **Taxas do pedido** | 31,5-33,2 | 31,5-77,6 |
| **Taxas por placa** | 3,15-3,33 | 0,32-0,78 |
| **Montada sem PCB, por placa** | **9,74-9,92** | **6,20-6,66** |
| PCB por placa (estimativa) | 1,0-4,0 | 0,4-1,2 |
| **Total por placa (estimativa)** | **≈ 10,7-13,9** | **≈ 6,6-7,9** |

Alvo da SPEC (§13 R2MIC): **≤ US$ 10 por placa montada em lote de 100** → **atendido com folga (≈ 6,6-7,9)**; a 10 placas o alvo não é atendido (≈ 10,7-13,9) por causa das taxas fixas. O valor mais incerto é a PCB (ENIG + preta fosca) e o SMT por junta: **cotar no portal antes da Fase 2**.

### Variações (diferença por placa, conta)

| Opção | 10 un. | 100 un. |
|---|---|---|
| **V01 no lugar da VV01** (estoque na JLCPCB hoje; só 20 Hz) | **+1,85** | **+0,77** |
| Plugue MAB169 (16 P) no lugar do MBB008 | −0,06 | −0,09 |
| ESD USBLC6-2SC6 a mais (1 tipo Extended) | +0,36 | +0,07 |
| Flash Basic W25Q128JVSIQ no lugar da W25Q16 (−1 tipo Extended) | +0,59 | +0,72 |
| LDO TLV75533 (Extended) | +0,30 | +0,02 |
| ULN2003A (Basic) + 7 resistores a mais (não está na tabela do script; estimativa) | ≈ +0,17 | ≈ +0,12 |

### Basic × Extended: onde cada Extended vem de

IM72D128, RP2040, flash QSPI, plugue e LED azul **não têm equivalente Basic** (busquei flash Basic: só a 128 Mbit/208 mil, mais cara; azul: nenhum; plugue: nenhum; microfone: único). O **27 Ω** é Extended em 0402 e 0603; com 22 Ω (Basic C25092) cairia um tipo (US$ 3,09 por pedido), mas a Raspberry Pi pede 27 Ω nas linhas USB e **não conferi** que 22 Ω basta (risco baixo; E3 decide).

### Estoque (risco por peça, ≤ 100 placas)

| Peça | Estoque na JLCPCB | Cobre | Risco |
|---|---|---|---|
| **IM72D128VV01** | **0** | **0 placas** | **ALTO** |
| IM72D128V01 | 4 837 | 2 418 placas | baixo |
| Plugue MBB008 | 245 | 245 placas | **médio** (≤ 245 placas por lote) |
| Plugue MAB169 | 155 | 155 placas | médio |
| LED azul KT-1206B | 1 102 | 1 102 placas | baixo |
| RP2040, flash, LDO, tudo mais | ≥ 20 000 | — | baixo |

---

## Riscos, em ordem

1. **Estoque do IM72D128VV01 = 0** (JLCPCB e LCSC). Sem ele a meta de graves (≤ 15 Hz) não fecha; com a V01 (estoque 4 837) tudo fecha menos esse número. Sem as duas, não há placa.
2. **Plugue em linha só para placa de 0,8 mm**, e com terminais nas duas faces (montagem Economic cobre uma). A SPEC pede 1,2 mm.
3. **Brilho dos LEDs a 3,3 V** (verde, branco, azul): variação grande; resolver com 5 V (ULN2003A) ou aceitar a variação e medir.
4. **Cristal de ESR 80 Ω** (loja) contra o que o RP2040 pede: conferir antes de fechar o esquema.
5. **DC do canal R** a −40 dBFS e clock PDM não exato (itens do firmware, abaixo).
6. **Calor do LDO** (0,19 W de 250 mW) no pior pior caso; some se os 7 LEDs saírem do 3,3 V.
7. Número de **juntas/SMT** e o preço da PCB (ENIG, preta fosca) são estimativas: cotar.

## Pedidos ao firmware (para o relatório da integração; não editei nada do firmware)

1. **Clock PDM:** 3,072 MHz exatos não saem de um cristal de 12 MHz (a conta de PLL do RP2040 não tem solução inteira: 122,88 e 147,456 MHz). Opção: **PDM a 2,4 MHz com sysclk de 120 MHz (÷ 50)** → 48 kHz exatos, no intervalo "alto desempenho" 2,0-2,6 MHz, **−1 dB de SNR** (ficha: VV01 70,5 contra 71,5 dB(A)), −1,5 mA no RP2040 e −40 µA por microfone. A 3,0 MHz (sysclk 144 MHz) dá OSR 62,5: não inteiro.
2. **DC offset:** L = −80 dBFS, R = −40 dBFS (ficha). O bloqueio de DC de 3 Hz (τ ≈ 53 ms) leva ≈ 0,4 s para assentar; o medidor não deve acender o LED de −42 dBFS nesse intervalo (a varredura de partida cobre).
3. **Partida do microfone:** 20 ms (±0,5 dB) a 50 ms (±0,2 dB) depois do VDD e do clock; o tom ocioso dura 3 ms. Não mostrar medida antes de 50 ms.
4. **Resolução de ganho:** 1,5 dB por toque sobre 24 bits não pede nada de hardware.

## Perguntas para o design

Respostas necessárias antes da E3 (esquema) e da E4 (posicionamento).

1. **Espessura da placa: 0,8 mm ou 1,2 mm?** Os machos USB-C em linha com a placa que a JLCPCB monta (MBB008 e MAB169) pedem **0,80 ± 0,05 mm**. Em 1,2 mm só existe plugue vertical (eixo perpendicular). O estudo de alavanca precisa dizer se uma placa de 72 × 22 × 0,8 mm segura 6-8 g a 36 mm do plugue sem flexionar demais (R3MIC §1, D1).
2. **Entalhe e contorno do plugue na borda de 72 mm:** MBB008 pede entalhe de **6,25 mm × 0,65 mm** centrado no plugue (desenho do fabricante); o plugue tem 8,25 mm de largura e **10,25 mm de comprimento** além da borda. Confirmar com o contorno do `pcb_envelope.json`.
3. **LEDs a 5 V com ULN2003A?** Para o brilho do verde (6) e do SAT azul (1) não depender da Vf, proponho um **ULN2003A SOIC-16** (≈ 10 × 4 mm) na face da placa, perto do medidor. Cabe na faixa de 22 mm e na ordem das cores? Ou o design prefere LEDs só a 3,3 V e aceita brilho desigual?
4. **Face dos microfones e da espuma:** porta por baixo, furo Ø 0,8 mm, **microfone e todos os componentes na mesma face (Economic)**, espuma Ø 10 na face oposta. Confirmar que a face dos componentes é a de trás ou a da frente do conceito.
5. **Plugue com terminais nas duas faces:** aceitar solda manual dessa metade (Fase 2) ou pagar montagem Standard? Se o J preferir, pergunto à JLCPCB (DFM) na Fase 2.
6. **V01 ou VV01 no primeiro lote?** A meta de 15 Hz só fecha com a VV01, hoje sem estoque; a V01 monta já e custa +US$ 0,77 por placa a 100 un. (conta). Decisão do J.
7. **SAT em 1206:** o KT-1206B (30-70 mcd a 5 mA, Vf 3,1 V) é o único azul 1206 com estoque (1 102). Aceita o 0805 azul (KT-0805B, 100 mcd, estoque 38 816) se o brilho do 1206 não bastar?

Fontes (todas consultadas em 28 nov 2026): datasheets IM72D128V01 (LCSC) e IM72D128VV01 rev. 1.1 (Infineon); RP2040 datasheet (Raspberry Pi); W25Q16JV (Winbond via LCSC); XC6206 (Torex via LCSC); desenhos JXTCONN TYPE-C-MBB008 e MAB169, Hanbo MC-239, BXCONN TYPE-C-24P-GON-LT (LCSC); páginas `jlcpcb.com/partdetail/…`; biblioteca de peças da JLCPCB (API `selectSmtComponentList`); Element14, Future Electronics e Octopart (via busca; Octopart bloqueado). Scripts: `minimic/pcb/consulta_jlc.py`, `minimic/pcb/custo_e2.py`.


---

# E1b — plugue, VV01, calço e espuma, LEDs iguais, RP2350A

**Atende:** SPEC **R3MIC**, §10 itens 1 a 12 (decisões do J de 28 nov: placa de 1,6 mm, plugue soldado pela JLCPCB, sem cola, VV01 no projeto, conceito "pronta da JLCPCB", LEDs de brilho igual, estudo de margem de processamento).
**Data das consultas:** 28 nov 2026. **Nada foi comprado, encomendado ou cotado em portal.** Só li `minimic/`; só escrevi em `minimic/pcb/` (scripts de consulta já existentes), `minimic/ELETRONICA.md` e `minimic/POWER.md`.
Convenção: **ficha** = datasheet/desenho do fabricante; **loja** = JLCPCB/LCSC/distribuidor no dia; **conta** = cálculo meu; **estimativa** = sem ficha nem cotação.
Desenhos lidos desta vez (renderizados e conferidos à vista): JXTCONN MBB008, GCT USB4155 (rev. A1, 2021), XUNPU TYPEC-955-ARP24, Same Sky UP32-C-H-G-SMT-3 / UP32-C-F-G-FL / UP32-C-V-G-TH, Assmann A-USBC-32M1-EG-xST01, guia "Hardware design with RP2350" (Raspberry Pi).

## E1b — Resumo

| # | Achado | Efeito |
|---|---|---|
| 1 | **Nenhum plugue USB-C macho em linha para placa de 1,6 mm existe** nos catálogos que li (JXTCONN, XUNPU, GCT, Same Sky, Assmann, Würth): todos pedem **0,8 mm** (JXTCONN, XUNPU, Würth, UP32-FL/TH) ou **0,8 a 1,0 mm** (GCT USB4155, Same Sky UP32-SMT-3). Os que a JLCPCB tem em estoque: MBB008 e MAB169 (0,80 ± 0,05), XUNPU 955 (0,80), GCT USB4155-03-C (0,8-1,0; **só Standard, com gabarito, dificuldade alta**) | A decisão "1,6 mm + plugue soldado pela JLCPCB" **não fecha com peça de catálogo**. O J precisa escolher (ver 1.4) |
| 2 | O plugue sai **9,6 mm (MBB008) a ≈ 12,5 mm (GCT) além da borda da placa**, não 6,65 mm | Com o plugue inserido ≈ 6,5 mm no celular, a placa fica a **≈ 3,1 mm (MBB008) a ≈ 6 mm (GCT)** do corpo do celular: muda alavanca, calço e a imagem de "queixo" (design) |
| 3 | VV01: DigiKey **0 em estoque, prazo 30 semanas** (loja, hoje); element14 NZ/MY mostrou 2 300 e 3 645 (busca; não consegui reabrir a página). Caminho: **Global Sourcing da JLCPCB (a conferir no portal, 9-20 dias úteis)** ou **consignação** (US$ 85 por pedido + taxas) | +≈ US$ 0,2 a +1,6 por placa a 100 un.; a 10 un. dobra o custo da placa (consignação); **Economic provavelmente não serve** (a ajuda da JLCPCB não diz) |
| 4 | Calço e espuma: **a JLCPCB não monta nada macio** (a biblioteca de SMT não tem gaxeta nem espuma). Única brecha: a ajuda de peças consignadas cita "acessórios extras (arruelas, porcas) montados em conjunto" a US$ 0,078 por peça | **Exceção explícita** ao "pronta da JLCPCB" (seção 3) |
| 5 | LEDs de brilho igual a ≈ 100 mcd: **67 mA** com o medidor todo aceso (conta), contra 34 mA da variante A. Pior caso empilhado **≈ 140-148 mA**: **o limite de 100 mA não fecha**. Proposta: **declarar 150 mA** (bMaxPower = 75) **e o firmware limitar a corrente total de LED a 55 mA** | `POWER.md` reescrito (seção E1b lá) |
| 6 | **Correção ao E1:** com um resistor por pino (charlieplex padrão) o LED branco passa por **2 resistores em série**: com 1 kΩ a corrente é ≈ 0,05-0,3 mA (quase apagado), não 0,3-0,6 mA. Resistor certo: **≈ 150 Ω por pino** (seção 4) | LEDs brancos a 3,3 V ficam com ±2:1 de brilho de placa para placa |
| 7 | **RP2350A é viável e mais seguro que o RP2040 a 153,6 MHz**: 150 MHz é a especificação; 153,6 MHz fica **2,4 % acima** (o RP2040 a 153,6 fica 15,5 % acima de 133). Custo: **+US$ 0,6 a 0,9 por placa a 10 un., +0,5 a 0,6 a 100 un.** (chip + indutor Extended + capacitores). Exige o **cristal ABM8-272 (ESR ≤ 50 Ω)** e atenção ao **erratum E9** (corrigido do A3 em diante; o estoque da JLCPCB não informa o stepping) | Seção 5 |
| 8 | **Correção ao E1 (item 6 do resumo):** 3,072 MHz **exatos saem de 12 MHz com sysclk de 153,6 MHz** (VCO 768 MHz, ÷ 5; plano de clock do `clock_plan.py` do firmware). O que não sai exato é a 133 MHz e a 150 MHz | idem |

---

## 1. Plugue USB-C macho para placa de 1,6 mm

### 1.1 O que a ficha diz (espessura de placa aceita)

| Peça | Código JLCPCB | Tipo | Placa (ficha) | Fonte |
|---|---|---|---|---|
| **JXTCONN TYPE-C-MBB008** | C53432944 | "clamp plate" (a placa entra entre duas fileiras de terminais; 24 terminais nas **duas faces**) | **0,80 ± 0,05 mm** | desenho do fabricante |
| JXTCONN TYPE-C-MAB169 | C53432943 | idem, 16 contatos | **0,80 ± 0,05 mm** | desenho (E1) |
| XUNPU TYPEC-955-ARP24 | C2895018 | idem (desenho: layout "t = 0,80 ± 0,05", componente na face de cima) | **0,80** | desenho |
| **GCT USB4155-03-C** | C5183853 | "edge mount", 2 fileiras de terminais **numa face só** + 2 abas de carcaça em furo oblongo | **0,8 a 1,0 mm** (± 0,05) | desenho rev. A1 |
| Same Sky UP32-C-H-G-SMT-3-P24-TR | (JLCPCB C9900336629, estoque 0) | idem, horizontal | **0,8 ou 1,0 mm** | ficha 09/12/2024 |
| Same Sky UP32-C-F-G-FL-1 / -3 e UP32-C-V-G-TH | — | com flange / vertical | **0,80** | fichas |
| Assmann A-USBC-32M1-EG-KST01 | C20642710 (estoque 0) | "straddle" | desenho sem nota de espessura (cota 0,80 ± 0,15 na região dos terminais; **não consegui confirmar a espessura**) | desenho |
| Würth (plugue) | — | — | 0,80 mm; **trava por parafuso** para placa de 1,6 mm (busca) | busca, não li a ficha |

**Mid-mount / sandwich e entalhe de borda:** os dois tipos que existem são (a) o "clamp plate" com **entalhe de borda** (MBB008: entalhe de 6,25 × 0,65 mm) e (b) o "edge mount" da GCT/Same Sky. **Nenhum é para 1,6 mm.** O motivo físico é a fenda de 0,8 mm entre as duas fileiras de terminais: numa placa de 1,6 mm a borda não entra. Para 1,6 mm só encontrei a trava por parafuso da Würth (muda o conceito) e receptáculos (fêmeas), não plugues.

### 1.2 Comparação dos candidatos que a JLCPCB tem

| | MBB008 | MAB169 | XUNPU 955 | GCT USB4155-03-C |
|---|---|---|---|---|
| Placa | 0,8 | 0,8 | 0,8 | **0,8-1,0** |
| Comprimento externo | 10,25 ± 0,08 (frente até a borda de trás do corpo; **9,6 além da borda da placa**, conta: 10,25 − 0,65 do entalhe) | 10,25 (mesma linha) | 12,55 ± 0,3 (carcaça + corpo, desenho) | carcaça 12,50 ± 0,2 + corpo 2,50 + aba 1,0; **≈ 12,5 além da borda** (conta, leitura do desenho) |
| Casca (largura × espessura) | 8,25 × 2,40 | 8,25 × 2,40 | 8,25 × 2,40 | 8,25 × 2,40 |
| Retenção | carcaça **15 kgf de extração**; ponto de solda a laser **100 N mín.** (ficha) | carcaça **50 N mín.** (ficha) | n/d (ficha só dá força de inserção 2 kgf) | n/d (duas abas de carcaça em furo) |
| Pernas | 4 de carcaça + 24 terminais SMD (12 por face) | idem, 16 | idem | 24 terminais numa face + 2 abas |
| Estoque JLCPCB | 245 | 155 | **1 765** | 165 |
| Preço 10 / 100 un. | US$ 0,4183 / 0,3134 (a 120) | 0,29 (50) / 0,254 (120) | 0,6217 / 0,438 | 1,7077 / 1,268 |
| Classe / montagem (loja, página da peça) | Extended; **Economic e Standard**, sem aviso de dificuldade | Extended | Extended | Extended; **só Standard**, "gabarito necessário", dificuldade **alta** |
| Biblioteca JLCPCB | sim | sim | sim | sim |

**Duas faces e Economic/Standard.** O MBB008 tem terminais nas duas faces; a JLCPCB anuncia "Economic e Standard" sem dizer como solda a face de baixo. **Não sei** se a Economic realmente monta as duas faces desse conector. Se exigir Standard: **+≈ US$ 10 a 25 por pedido** (estimativa: segunda fase de máquina e estêncil em dobro; sem cotação). O GCT, de uma face só, **exige Standard** (a loja diz). Pergunta ao portal/DFM na Fase 2.

### 1.3 Recomendação

**Com a decisão atual (1,6 mm) não há plugue recomendável**: nenhum aceita 1,6 mm.

Se o J ceder na espessura, a escolha é entre:
- **A) 1,0 mm + GCT USB4155-03-C (C5183853):** única peça da biblioteca que aceita 1,0 mm; terminais numa face; **Standard** (+ US$ 10-25 por pedido, estimativa); estoque 165 (cobre 165 placas); US$ 1,27 a 100 un. Retenção sem número de ficha; carcaça mais longa (12,5 mm além da borda). Flexão da placa de 1,0 mm (conta: tensão ∝ 1/t², deflexão ∝ 1/t³ sobre o `FIT_CHECK`): **2 N na ponta = 0,85 mm e ≈ 161 MPa** (a de 1,6 mm dá 63 MPa; o admissível que o design adotou é 100 MPa).
- **B) 0,8 mm + JXTCONN MBB008 (C53432944):** a mais firme na ficha (15 kgf de carcaça), a mais curta (9,6 mm além da borda), barata, Economic/Standard. Flexão (mesma conta): **2 N na ponta = 1,65 mm e ≈ 252 MPa**: **falha** o critério do design.
- **C) 1,6 mm só com uma língua de 0,8 mm** (fresagem de profundidade controlada na ponta): a JLCPCB **não oferece** (não confirmei no portal), e o conjunto não viria "pronto da JLCPCB".
- **D) 1,6 mm com mini-placa de 0,8 mm do plugue** presa à placa principal por meios-furos (castelo): são duas placas, a solda final fica fora da JLCPCB (exceção), e a junção de meios-furos é frágil sob a alavanca. **Não recomendo.**
- **E) Plugue vertical** (Hanbo MC-239, BXCONN, pernas THT firmes, 0,8 ± 0,1 mm de nota): o eixo fica perpendicular à placa; **destrói o conceito "queixo em linha"**. Descartado.

**Minha recomendação:** **A (1,0 mm + GCT USB4155-03-C)** é a única que a JLCPCB monta *e* cabe numa espessura maior que 0,8; custa Standard e deixa o design com uma placa 1,0 mm que **precisa de nova checagem de flexão**. Se o J mantiver 1,6 mm, é preciso abrir mão de "plugue soldado pela JLCPCB" (soldar a mini-placa fora) ou aceitar a opção C num fabricante com fresagem de profundidade. **Decisão do J.**

### 1.4 Números finais para o `gerar_envelope.py` (e o que reconciliar)

O design supôs **entalhe 9,24 × 2,6 mm e 6,65 mm para fora**; eu disse **6,25 × 0,65 e 10,25**. A conta correta, do desenho:
- **O entalhe de 9,24 × 2,6 é o do receptáculo**, não do plugue. O MBB008 pede **entalhe de 6,25 mm (largura, com tolerância de + 0,1) × 0,65 mm (profundidade)**, centrado, na borda; a casca de 8,25 mm de largura fica **fora** do entalhe, sobre as duas faces da placa.
- **Para fora:** 10,25 é o comprimento total do plugue; a borda da placa entra 0,65 no plugue, então **9,60 mm além da borda** (MBB008). O 6,65 mm do design é a **casca padrão de um plugue de cabo**, que não existe em plugue de placa.

| Parâmetro (`plug`) | MBB008 (0,8 mm), valor para o envelope | GCT USB4155 (1,0 mm), valor para o envelope |
|---|---|---|
| `notch` x | 32,875 a 39,125 (6,25 centrado em 36; folga + 0,1 total) | sem entalhe (usar `outline_no_notch`) |
| `notch` y | 0 a 0,65 | — |
| casca | 8,25 × 2,40, centrada em z = metade da espessura | idem |
| para fora da borda | **9,60** | **≈ 12,5** (conta) |
| `leg_pad_zone` | x 31,7 a 40,3 (8,45 de solda + 0,15), y 0 a 4,7 (desenho: 4,65) | x 31,3 a 40,7 (7,40 entre furos + 2 × 1,0), y 0 a 3,0 (furos a 1,7-2,5 da borda, conta) |
| passo dos terminais | 0,50; 12 por face, vão de 5,50 (A12-A1) | 0,50, vão de 5,50; 2 furos oblongos de 1,0 × 1,8 nas pontas |
| zona sem nada | pads de terminal de cada face a 0,25 da borda da casca | idem |

**O que o design precisa mudar:** (a) trocar o entalhe 9,24 × 2,6 por 6,25 × 0,65 (ou nenhum, no GCT); (b) a saliência de 6,65 mm vira **9,6 a 12,5 mm**: o centro de massa e o braço de alavanca do estudo mudam (o peso fica ≈ 3 a 6 mm mais longe do celular), a folga placa-celular deixa de ser "0 a 0,55" e passa a **≈ 3 a 6 mm** (a placa não encosta no celular; o calço de 0,5 mm do §2.5 do `FIT_CHECK` perde o sentido nessa posição: ver seção 3), e a capinha de 2-3 mm deixa de ser problema; (c) refazer a flexão na espessura escolhida; (d) as coordenadas do `leg_pad_zone` acima.

---

## 2. Como comprar o IM72D128VV01XTMA1

Estado (loja, 28 nov): LCSC e JLCPCB **0** (C36405960); **DigiKey 0 em estoque, prazo de fábrica 30 semanas**, cut tape US$ 2,80 (1) / 2,132 (10) / 1,921 (25) / 1,649 (100) / 1,495 (250) / 1,441 (500), carretel de 5 000 a 1,177; Future Electronics 0, 30 semanas, MOQ 5 000; element14 Cingapura/NZ/MY: 2 300 e 3 645 em estoque (**busca, não consegui reabrir a página; reconferir**).

| Caminho | Como se pede | Custo extra (loja da JLCPCB, conta) | Prazo | Montagem |
|---|---|---|---|---|
| **1. Global Sourcing da JLCPCB** | Parts Manager → Order Parts → Global Sourcing, buscar `IM72D128VV01XTMA1`, escolher fornecedor, pagar em 1 h; a peça fica na sua biblioteca de peças; **não é enviada a você**. Revisão 1-3 dias úteis; a JLCPCB **cancela se a peça "não for montável"** | Sem taxa de frete; **taxa por peça solta de US$ 0,017 por pino (≤ 5 pinos) ≈ US$ 0,085 por microfone, ≈ 0,17 por placa**; a taxa de inspeção de US$ 20 é para chaves, fusíveis, conectores e baterias (não deve valer para microfone); preço da peça "pode diferir um pouco" do da DigiKey | **9 a 20 dias úteis** depois da revisão; **e só se algum fornecedor da lista tiver estoque** (DigiKey tem 0) | **Não sei** se vale em Economic: a ajuda não diz (verificar no portal; sem acesso à conta, não testei) |
| **2. Consignação (você compra e envia)** | Comprar no element14 (ou DigiKey, quando chegar estoque), enviar à JLCPCB com etiqueta do pedido | **US$ 85 por pedido** (1-50 códigos; US$ 70 por 50 + 15 de manuseio, "peças consignadas do exterior"); peça solta (fora de fita/carretel): **US$ 0,142 + 0,017 por pino ≈ 0,227 por microfone**; frete e alfândega por sua conta; a ajuda diz que peças consignadas só se combinam com peças de Global Sourcing, **nunca com estoque da JLCPCB do mesmo código**; a JLCPCB **não testa** nem responde por peça consignada | compra (1 semana se for estoque em MY/NZ) + frete + conferência | idem: **não sei** se Economic aceita (Standard é a suposição segura) |
| **3. Solda manual** (ar quente ou chapa quente com pasta e o estêncil da própria placa) | Plano B da Fase 2, até ≈ 10 placas | só tempo; MSL 1; **não lavar, não aspirar a porta, sem ultrassom** (ficha); fluxo pode entrar na porta pelo furo de baixo | dias | **fora da JLCPCB: exceção ao "pronta"** |
| **4. V01 (20 Hz) no primeiro lote** | já está no estoque (4 837) | **+US$ 1,85 (10 un.) / +0,77 (100 un.) por placa** (E2) | imediato | Economic |

**LGA de 4 × 3 mm, solda à mão:** são 5 pads (ficha: PG-LLGA-5-3, porta por baixo, furo de Ø 0,8 mm). É viável para poucas placas com pasta e chapa quente, e **é arriscado em volume**: o furo acústico exposto recebe fluxo, não se lava, e não há inspeção de junta (sem vista lateral). Para 10 placas aceitável; para 100 **não**.

**Efeito no custo por placa** (BOM de peças E2: US$ 6,59 a 10 un.; 5,88 a 100 un., VV01 a preço de tabela da JLCPCB, **que não vale com estoque 0**):

| | 10 placas (25 sensores: 20 + 5 de reposição) | 100 placas (205 sensores: 200 + 5) |
|---|---|---|
| Sensor a preço DigiKey (loja) | 2 × 1,921 = 3,84 contra 3,44 na tabela: **+0,40** | 2 × 1,495 = 2,99 contra 3,33: **−0,34** |
| Global Sourcing (sem fornecedor confirmado): taxa por pino | **+0,17** | **+0,17** |
| Consignação: taxa de US$ 85 / N + peça solta | **+8,5 + 0,45 = +8,95** | **+0,85 + 0,45 = +1,30** |
| Frete da peça até Shenzhen (estimativa US$ 30-60 por remessa) | **+3 a 6** | **+0,3 a 0,6** |
| **Total extra** (conta, sem o possível Standard) | **GS ≈ +0,6; consignação ≈ +12 a +15** | **GS ≈ −0,2 a +0,2; consignação ≈ +1,3 a +1,6** |
| Possível Standard no lugar de Economic | **+1 a +2,5** | **+0,1 a +0,25** |

**Recomendação:** (1) **pedir primeiro a cotação de Global Sourcing** (não custa nada checar, mas exige login: **o J precisa dar o OK e a conta**; não fiz); se a JLCPCB aceitar a peça e algum fornecedor tiver estoque, é o caminho mais barato e "pronto da JLCPCB". (2) Se não, **consignação com compra no element14 (MY/NZ) e envio direto à JLCPCB** a partir de 100 placas (extra ≈ US$ 1,5 por placa); a 10 placas a consignação **não compensa** (≈ US$ 13 por placa): usar a V01 ou o plano 3 (solda manual dos 20 sensores) na Fase 2. (3) A **escolha Economic × Standard** fica em aberto até o portal responder; orçar Standard por segurança.

---

## 3. Calço macio de 0,5 mm e espuma Ø10 sem cola

**O que a JLCPCB monta:** SMT de componentes elétricos da biblioteca. A busca na biblioteca por "rubber bumper", "foam gasket", "sponge", "acoustic foam", "rubber foot", "silicone pad", "anti-slip" não devolveu **nenhuma peça montável** (só chapas de silicone de 15 a 16 US$ por folha, sem montagem). Não existe peça SMD macia nem espuma na biblioteca. A única brecha na ajuda é a taxa de **US$ 0,078 por peça** para "acessórios extras (arruelas, porcas) montados em conjunto" no serviço de peças consignadas: **perguntar ao suporte** se aceitam montar uma luva de espuma e um anel de silicone enviados por consignação (custo adicional da consignação: US$ 85 por pedido). **Sem essa resposta, os dois itens são EXCEÇÃO explícita ao "pronta da JLCPCB".**

### 3.1 Espuma Ø10 sem cola (porta por baixo; espuma na face oposta à dos componentes)

| Opção | Como prende | Feito por | Avaliação |
|---|---|---|---|
| **a) Luva de espuma (capa de ponta)**: bloco de espuma de célula aberta de PU, 14 × 22 mm, com uma fenda de 1,0-1,6 mm (a espessura da placa) em que a ponta da placa entra | atrito e compressão da própria espuma; a luva cobre as duas faces da ponta; a face de cima precisa de um rebaixo de 1,2 mm para o microfone | mão (usuário ou embalagem) | **recomendada**: zero furos, zero cola, serve aos dois lados (L e R), as 3 pares por embalagem continuam valendo |
| b) Espuma com dois pinos de 1,0 mm em furos ao lado da porta | atrito do pino no furo (furo metalizado com anel dourado) | mão | exige 2 furos por microfone e a espuma "em duas peças"; perde área acústica |
| c) Anel de silicone ou borracha elástica em volta da ponta | tensão elástica sobre duas ranhuras de borda | mão | seguro mas cobre a ponta da placa; mais caro que (a) |
| d) Espuma colada | — | — | **proibido** (SPEC §10-2) |

**Recomendação: (a).** Pergunta ao design: reservar na ponta (x 0 a 12 e 60 a 72, toda a altura) um volume livre de peças altas além dos 1,0 mm do microfone; nenhum LED, botão ou serigrafia obrigatória dentro de 12 mm da borda.

### 3.2 Calço macio de 0,5 mm entre a placa e o celular

Com o plugue de 9,6 mm (ou 12,5 mm), **a placa não encosta no celular** (folga de ≈ 3 a 6 mm), então um calço de 0,5 mm na **borda da placa** não toca o celular. O calço só faz sentido **no plugue**, na boca da porta do celular:

| Opção | Como prende | Feito por | Avaliação |
|---|---|---|---|
| **a) Colar de silicone em volta da casca**: anel plano em forma de pista (8,25 × 2,40 por dentro, interferência de 0,1 mm; 0,5 mm de espessura × 1,5 mm de largura), colocado a ≈ 6,3 mm da ponta | elasticidade do silicone sobre a casca (sem cola); o anel fica na boca da porta e **amortece a folga de 0,16 mm do receptáculo** (a causa do balanço de 1,7°) | mão (desliza pela frente do plugue) | **recomendada** e mais barata; também veda poeira |
| b) Tira de silicone ou espuma de 0,5 mm na borda da placa | precisa de cola ou de ranhuras | mão | só valeria se o plugue fosse curto; não aplicável |
| c) Elevação do cobre ou máscara na borda | integrada | JLCPCB | não é macia: só um batente de 0,1 mm; **não serve** ao amortecimento |

**Recomendação: (a).** É uma peça de silicone solta (não montada pela JLCPCB) que acompanha a placa na embalagem (ou o suporte aceita montá-la como "acessório"). Se o J não quiser nenhuma peça solta, o balanço de 1,7° fica e vale o filtro < 15 Hz do firmware (E1 e `FIT_CHECK` §2.4).

### 3.3 Exceções ao "pronta da JLCPCB" (para o J decidir)

1. **Luva de espuma** (2 por placa) e **colar de silicone** do plugue: não montáveis pela JLCPCB. Pergunta ao suporte: aceitam montar como acessório consignado? Se não, ficam como peças que o J/usuário encaixa (zero ferramentas).
2. **Plugue em 1,6 mm:** sem peça de catálogo (seção 1.3).
3. **VV01:** só pronta se o Global Sourcing da JLCPCB a aceitar (seção 2).
4. **Montagem Economic:** provavelmente inviável (plugue de duas faces; VV01 por Global Sourcing/consignação).

---

## 4. LEDs: brilho FORTE e IGUAL no medidor, brancos com metade

### 4.1 Peças e candelas (loja, LCSC/JLCPCB; corrente de ensaio da loja ou **hipótese** marcada)

| LED | Código | mcd (loja) | Corrente de ensaio | Vf (loja) | Classe |
|---|---|---|---|---|---|
| Vermelho 0805 NCD0805R1 | C84256 | 195 | **não dada (campo "25 mA" é o máximo)**: **hipótese 20 mA** | 1,6-2,6 V | Basic |
| Amarelo 0805 KT-0805Y | C2296 | 175 | **não dada**: **hipótese 20 mA** | 1,8-2,4 V | Basic |
| Verde 525 nm KT-0805G | C2297 | 430 | 5 mA | 2,6-3,1 V | Basic |
| **Azul 0805 KT-0805B (SAT)** | C2293 | 100 | 5 mA | 3,1 V | Extended |
| Azul 1206 KT-1206B (SAT atual) | C72691 | 30-70 | 5 mA | 3,1 V | Extended |
| Branco 0603 KT-0603W (ganho) | C2290 | 360 | 5 mA | 2,6-3,1 V | Basic |

Para igualar a intensidade luminosa percebida uso a candela (já é fotométrica, ponderada pelo olho), com escala linear mcd ∝ I (hipótese). **Antes do E3 é preciso ler as fichas de Kento e Nationstar para as correntes de ensaio do vermelho e do amarelo**; o resultado abaixo muda proporcionalmente.

### 4.2 Conta: alvo T = 100 mcd por LED do medidor (corrente a 5 V, resistor por cor)

| Cor | LEDs | I para 100 mcd (conta) | Resistor (E24) | I real (conta; VBUS 5,0 V; Vce(sat) do ULN 0,8 V; Vf típico) | mcd real |
|---|---|---|---|---|---|
| Vermelho | 2 | 100/195 × 20 = **10,3 mA** | 220 Ω | 10,0 mA | ≈ 97 |
| Amarelo | 3 | 100/175 × 20 = **11,4 mA** | 180 Ω | 11,7 mA | ≈ 102 |
| Verde | 6 | 100/430 × 5 = **1,16 mA** | 1,3 kΩ | 1,15 mA | ≈ 99 |
| Azul 0805 (SAT) | 1 | 100/100 × 5 = **5,0 mA** | 220 Ω | 5,0 mA | ≈ 100 |
| **Medidor todo aceso** | 12 | | | **67,0 mA** | |
| Branco (ganho, **metade = 50 mcd**) | 15 (1-2 acesos) | 50/360 × 5 = **0,69 mA** por LED aceso | 5 × ≈ 150 Ω | 0,6-1,8 mA (ver 4.3) | 40-120 |

Variação (conta): VBUS de 4,75 a 5,25 V muda a corrente de **−14 a +11 % (vermelho), −17 a +17 % (verde), −22 a +22 % (azul)**; Vf dentro do lote ± 0,1 V acrescenta ± 5 a 10 %. **Igualdade de ± 20 % entre cores é o que se pode prometer sem calibração.** O firmware pode **só reduzir** o brilho por cor (PWM) para igualar depois de medir a placa com um fotômetro ou câmera na Fase 2: **tabela de ganho por cor em flash (peça ao firmware)**. Observação: mcd igual não garante "brilho igual" ao olho para o azul de 465 nm; medir.

Se o J quiser **menos corrente**: T = 60 mcd dá 40,2 mA (todo aceso); T = 150 mcd dá 100 mA. A alavanca mais eficaz é **trocar o vermelho e o amarelo por modelos de maior eficiência** (a loja mostra 175-195 mcd a 20 mA contra 430 mcd a 5 mA do verde: o vermelho/amarelo comem 52 dos 67 mA). Procurar na E3 vermelho/amarelo 0805 Basic ≥ 400 mcd.

### 4.3 As três opções de tensão (SPEC §10-12)

| | (a) tudo a 3,3 V, LEDs de Vf baixa | **(b) verde+azul+(agora) todo o medidor a 5 V por ULN2003A** | (c) driver de corrente constante |
|---|---|---|---|
| Como | GPIO → R → LED | **5 V → R → LED → ULN2003A (dreno) ← GPIO (PWM)** | MBI5024GP-TD (C42422039, SSOP-24, 16 canais, 3-45 mA por R externo, 3 GPIO + OE) |
| Brilho igual | **impossível**: verde 525 nm e azul têm Vf 2,6-3,1 / 3,1 V contra VOH ≈ 3,2 V (folga 0,1-0,6 V): corrente 0,3 a 1,8 mA, 6:1 | **± 20 %** (conta acima), por cor | **± 5 %** (independente de Vf), mas **uma só corrente para os 16 canais** (R único); a cor se acerta só pelo PWM de OE ou pela varredura do firmware |
| LEDs de Vf baixa | verde "amarelado" **KT-0805YG** (C2292, 576 nm, Vf 1,8-2,4 V, 70 mcd a 20 mA, **Extended**, estoque 32 353) fecha a 3,3 V, mas **é lima-amarelado, vizinho do amarelo de 596 nm**: perde a distinção verde/amarelo do medidor | n/a | n/a |
| Peças | 12 resistores | **2 × ULN2003ADR (C7512, SOIC-16, Basic, US$ 0,093 a 150 un., estoque 382 252) + 12 resistores** | MBI5024GP-TD: **Extended** (US$ 0,62 a 10 un., 0,4676 a 100, estoque 2 127) + 1 R; mais um ULN ou 2º driver para as outras cores |
| Área (placa de 22 mm de largura) | 0 | **2 × SOIC-16 ≈ 10,3 × 6,4 mm (conta)** cada, **ou TSSOP-16 ULN2003APWR (C126289, Extended) ≈ 6,4 × 5,0 mm**, mais 12 resistores 0402 | SSOP-24 ≈ 9 × 6 mm |
| Corrente de entrada (GPIO, a 3,3 V) | direta (3-10 mA nos vermelhos) | ≈ 0,7 mA por canal ligado ((3,3 − 1,4)/2,7 kΩ; **ficha do ULN de memória, conferir**) | — |
| Custo por placa | ≈ US$ 0,005 | **+US$ 0,19 + 12 R (≈ 0,01)** | **+US$ 0,62 + 3,09/N de tipo Extended** |

**Recomendação: (b)**, com o medidor inteiro (12 canais, 2 ULN2003A) a 5 V. **Os LEDs vermelho e amarelo não podem sair direto do GPIO**: a 10-11 mA por pino, 5 pinos somam 51 mA no IOVDD do RP2040 (o limite por pino é 12 mA; o total do IOVDD não li na ficha). **O SAT azul passa a 0805 (C2293, 100 mcd)**: o 1206 (30-70 mcd a 5 mA) é pouco para ficar com 100 mcd. **Pergunta ao design (§4):** achar 2 × 10,3 × 6,4 mm (ou 2 × 6,4 × 5,0 mm em TSSOP) e os 12 resistores na face dos LEDs, com o contorno de 22 mm; o SAT em 0805 (menor).

**Barra de ganho branca (3,3 V, charlieplex), conta corrigida.** Num charlieplex com um resistor por pino, a corrente passa por **dois resistores em série** (o do pino que sobe e o do que desce). Com **1 kΩ** (E1) a corrente é (3,2 − 0,05 − Vf)/2 kΩ = 0,17 mA (Vf 2,8 V) e **quase zero a 3,0 V**: errado. Com **R = 150 Ω** por pino: (3,15 − Vf)/300 Ω, com Vf de baixa corrente ≈ 2,45-2,95 V (um LED branco desce ≈ 0,15-0,2 V de 5 mA para 1 mA; **hipótese**) → **0,67 a 2,3 mA** instantâneo. Para meio brilho (50 mcd = 0,69 mA contínuo), o firmware usa **PWM 30-100 %** por fase; dois LEDs vizinhos acesos (meio passo) dividem o tempo em 50 %. **A variação de ± 2:1 de placa para placa fica** (a folga de tensão é de 0,2 a 0,7 V); se a Fase 2 medir mais que isso, **opção (c)** (MBI5024 a 5 V para os 15 brancos, 3 mA e PWM de OE a 25 %), ao custo de um chip SSOP-24 e de um tipo Extended. Os 5 resistores de 150 Ω são Basic (código a conferir na E3).

---

## 5. RP2040 × RP2350A: margem de processamento (UAC2)

O J pediu folga com UAC2 e celulares modernos. O firmware mede a CPU; aqui está o hardware.

### 5.1 Quatro configurações

| | RP2040 a 133 MHz | RP2040 a 153,6 MHz | RP2350A a 150 MHz | RP2350A a 153,6 MHz |
|---|---|---|---|---|
| Na especificação | **sim** (133) | **não: +15,5 %** (autorizado pelo J; tensão do regulador interno 1,15 V, a conferir na Fase 2) | **sim** (150, ficha) | **+2,4 %** (conta; pouco acima) |
| Chip (JLCPCB) | **C2040**, LQFN-56 7 × 7, Extended, **89 462** em estoque, **US$ 1,0023 (10) / 0,858 (100)** | idem | **C42411118 "RP2350A"**, QFN-60-EP 7 × 7, passo 0,4, Extended, **5 652** em estoque, **US$ 1,2369 (10) / 1,1663 (100)** | idem |
| Diferença de preço do chip (conta) | — | — | **+0,235 (10) / +0,308 (100)** por placa | idem |
| Clock exato de 12 MHz (conta) | 133,0 MHz (VCO 1596, ÷ 6 ÷ 2); **3,072 MHz não é exato**: PIO ÷ 43,29 fracionário, **jitter de ± 7,5 ns** | **153,6 MHz (VCO 768, ÷ 5): 3,072 MHz = ÷ 50 exato, 48 kHz exatos; USB 48 MHz exato** (PLL separada) | 150 MHz (VCO 1500, ÷ 5 ÷ 2): **3,072 não é exato** (÷ 48,83); a 3,0 MHz o decimador de 64 daria 46,875 kHz | **153,6 MHz (VCO 1536, ÷ 5 ÷ 2, ou 768 ÷ 5): 3,072 MHz exato**; **VCO ≤ 1600 MHz (RP2350: limite de memória, conferir)** |
| Peças novas no esquema | — | — | **ver 5.2** | idem |
| Consumo do núcleo | ≈ 0,29 mA/MHz acima de 125 MHz (ficha, fig. 173, ± 2 mA): **+2,3 mA (133) / +8,3 mA (153,6)** sobre os 37 mA a 125 MHz | idem | **sem ficha lida**: ordem de 25-35 mA no total em 150 MHz com o regulador chaveado (de memória; **medir**) | idem |

**Conta honesta:** o RP2040 a 153,6 MHz é a única opção em que **3,072 MHz saem exatos com 12 MHz sem jitter**, mas roda **15,5 % acima da ficha**. O RP2350A a 150 MHz está **na especificação**, mas 3,072 MHz fica fracionário (jitter de ± 6,7 ns); **a 153,6 MHz o RP2350A tem 3,072 MHz exatos com só 2,4 % de excesso**. As duas margens de CPU do `FIRMWARE.md` (59 % a 153,6 MHz com 2 canais no M0+) são do RP2040: o M33 do RP2350A tem multiplicador de 64 bits e instruções DSP; **quanto cai a carga é medida pelo firmware (F1b)**, não por mim.

### 5.2 O que muda no esquema e na BOM do RP2350A

Do guia "Hardware design with RP2350" (ficha, lido):
- **Regulador chaveado interno de 1,1 V**: precisa de **L1 = Abracon AOTA-B201610S3R3-101-T** (3,3 µH, 0806, **com ponto de polaridade**, em fita alinhada) **C42411119** (JLCPCB: Extended, **4 727** em estoque, **US$ 0,3135 (1) / 0,2481 (50) / 0,1849 (500)**); a Raspberry Pi diz que **o indutor tem que estar na direção certa** e que a **falta do arranjo recomendado é por conta e risco do projetista**. **C6, C7 e C9 = 4,7 µF 0402** (Basic C23733, US$ 0,0075), **R3 = 33 Ω** (Basic C25105) e filtro RC no VREG_AVDD (33 Ω + 4,7 µF).
- **Cristal: ABM8-272-T3** (12 MHz, **ESR ≤ 50 Ω**, CL 10 pF, 2 × 15 pF, **1 kΩ em série**, ficha do guia). JLCPCB **C20625731**, Extended, 6 134 em estoque, **US$ 0,327 (50)**. O cristal da E1 (YXC C9002, Basic, **ESR 80 Ω**) **excede o ESR de 50 Ω** que o guia diz ter ajustado ao resistor de 1 kΩ; o guia avisa que "qualquer desvio exige testes extensos". **Troca recomendada para os dois chips** (+0,26 por placa, +3,09 de tipo Extended por pedido).
- **USB:** 27 Ω em D+ e D− (ficha do guia; sem pull-ups externos). Igual ao RP2040.
- **Flash:** QSPI, W25Q16JV como já está; **R de 1 kΩ do QSPI_SS ao botão de boot** como no RP2040 (de memória do guia; conferir). Sem flash interno no RP2350A (o RP2354A tem).
- **Footprint:** QFN-60 7 × 7, passo 0,4, pad térmico; o do RP2040 é QFN-56 7 × 7: **mesma área de pouso**, pinagem diferente; 30 GPIO como no RP2040. **A BOM e o esquema do RP2040 não reaproveitam o pad do chip.**
- **Custo (conta):** chip +0,235 (10) / +0,308 (100); indutor ≈ 0,28 (10) / 0,22 (100); 3 caps + 33 Ω ≈ +0,025; **+1 tipo Extended (indutor) = +3,09/N = +0,31 (10) / +0,03 (100)**; **total ≈ +0,85 (10) / +0,58 (100)** por placa, **mais** o cristal ABM8-272 (+0,26 + 0,31/0,03). Conta: **≈ +1,1 (10) / +0,9 (100)** com o cristal. O RP2040 também ganharia o cristal (+0,57 / +0,29).

### 5.3 Erratas conhecidas que importam (fontes: Hackaday e Hackster sobre o datasheet; **não li o apêndice de erratas do datasheet**)

- **RP2350-E9 (corrente de fuga em GPIO com o buffer de entrada ligado e a tensão do pino entre os níveis lógicos; reproduzido com e sem pull-down; o pino "gruda" em ≈ 2 V):** presente no **A2**; **corrigido em hardware no A3**; o **A4 só tem correções de bootrom**. **O estoque da JLCPCB (C42411118) não diz o stepping**: pedir ao suporte (ou ler a marcação da primeira unidade). Para **este projeto:** os botões já têm **pull-up externo de 10 kΩ** (BOM E2) e o nível é sempre alto (3,3 V) ou baixo (0 V), nunca intermediário: **sem efeito**; as 5 linhas do **charlieplex** em alta impedância devem usar **`gpio_set_input_enabled(pino, false)`** (buffer de entrada desligado) em vez de "entrada com buffer": **sem efeito**; a linha DATA do PDM é guiada pelo sensor: **sem efeito** (só um instante de alta impedância entre os dois sensores; fuga, não falha).
- **Clock:** **não encontrei erratum do cristal ou do PLL**; o guia exige o cristal ABM8-272 (acima). **Verificar o apêndice de erratas** (E2, bootrom, SIO etc.) **antes de fechar**.
- O boot por USB do RP2350 também pressupõe **12 MHz** (como o RP2040): **não usar 12,288 MHz**.

### 5.4 Conclusão

**RP2350A é viável e dá a folga que o J quer, com o hardware mais "dentro da ficha" a 153,6 MHz (+2,4 %) do que o RP2040 (+15,5 %), por ≈ US$ 1 a mais por placa a 10 un. e ≈ 0,9 a 100 un.** (inclui indutor Extended e o cristal ABM8-272). Não há erratum de GPIO que atinja charlieplex ou botões **se** o charlieplex desligar o buffer de entrada e os botões mantiverem o pull-up externo. As condições: **(1)** confirmar o stepping (A3 ou A4) com a JLCPCB, **(2)** aceitar o indutor polarizado e o layout de referência do regulador (o roteamento precisa copiar o da Raspberry Pi), **(3)** trocar o cristal. **Se o J preferir não pagar isso, o RP2040 a 153,6 MHz fica**, com o excesso de 15,5 % já autorizado e a margem de CPU do F1 (59 %) que o firmware vai refinar com UAC2. **Recomendação: RP2350A**, decidida **antes do E3** (o esquema é outro).

---

Fontes E1b (todas em 28 nov 2026): desenhos JXTCONN MBB008 (LCSC), XUNPU TYPEC-955-ARP24 (LCSC), GCT USB4155 rev. A1 (components.ru), Same Sky UP32 (cuidevices.com), Assmann ASS 9265 CO; DigiKey (UP32, USB4155-03-C, A-USBC-32M1, IM72D128VV01XTMA1); páginas `jlcpcb.com/partdetail/…` (C5183853, C53432944, C18077640); ajudas da JLCPCB "How to use JLCPCB Global Sourcing Parts Service" e "Consignment part terms conditions"; guia RP-008280-DS-2 "Hardware design with RP2350" (Raspberry Pi); Hackaday/Hackster (erratum E9 e steppings A2/A3/A4); WebSearch (Würth, JAE, Hackaday sobre USB-C em PCB de 1,6 mm). Scripts: `minimic/pcb/consulta_jlc.py`.

## E1b — Perguntas para o design

1. **Espessura e plugue (seção 1.3).** Nenhum plugue em linha aceita 1,6 mm. Escolher **A (1,0 mm + GCT USB4155-03-C, Standard)**, **B (0,8 mm + MBB008, falha o critério de flexão)** ou **abrir mão do plugue soldado pela JLCPCB**. Qual espessura o estudo de flexão deve usar (a 1,0 mm dá ≈ 161 MPa com 2 N na ponta, conta)?
2. **Saliência do plugue:** usar **9,6 mm** (MBB008) ou **≈ 12,5 mm** (GCT) em vez de 6,65; refazer o centro de massa, o braço de alavanca, a folga placa-celular (**3 a 6 mm**) e a imagem de "queixo". Trocar o entalhe de 9,24 × 2,6 por **6,25 × 0,65** (MBB008) ou nenhum (GCT). Dimensões em 1.4.
3. **Espuma (3.1):** concorda com a **luva de espuma** (volume livre de 12 × 22 mm em cada ponta, sem peça alta nem serigrafia obrigatória)? **Calço (3.2):** concorda com o **colar de silicone em volta do plugue** (peça solta) no lugar do calço na borda da placa?
4. **Área para o medidor a 5 V (4.3):** 2 × ULN2003A (SOIC-16 ≈ 10,3 × 6,4 mm, ou TSSOP-16 ≈ 6,4 × 5,0 mm, Extended) + 12 resistores na face dos LEDs. Onde? E o **SAT em 0805** (no lugar do 1206).
5. **SPEC §9 (corrente):** declarar **bMaxPower = 150 mA** (75) com o firmware limitando a corrente total de LED a **55 mA** (ver `POWER.md`, seção E1b)? Isso é decisão do J e do firmware, e depende de um teste com **iPhone** (a regra de corrente de acessório da Apple **não conferi**).
6. **RP2350A (5.4):** aprovar a troca antes do E3. O firmware (F1b) fecha a conta de CPU; o design só precisa saber que o contorno e o tamanho do chip não mudam (QFN-60 7 × 7 contra QFN-56 7 × 7), mas entra **1 indutor 0806** perto do chip.
7. **Exceções** (3.3): listar para o J decidir qual aceita (luva, colar, plugue em 1,6 mm, VV01, Economic).


---

# E1c — RP2350A, plugue GCT em 1,0 mm, LEDs de brilho médio, fornecimento

**Atende:** SPEC **R3MIC**, §10 itens **13 a 16** (RP2350A a 153,6 MHz; placa de 1,0 mm com GCT USB4155-03-C montado pela JLCPCB em Standard; LEDs de brilho médio perto do limite de 150 mA declarados; lista de fornecimento). Complementa a E1b: onde esta seção discorda da E1b, **vale esta**.
**Data das consultas:** 28 nov 2026. **Nada foi comprado, cotado em portal ou feito com login.** Escrevi só em `minimic/pcb/` (nada novo), `ELETRONICA.md`, `POWER.md` e `FORNECIMENTO.md`.
Convenção: **ficha** = datasheet/desenho; **loja** = JLCPCB/LCSC/DigiKey no dia (e a ajuda de preços da JLCPCB); **conta** = cálculo meu; **estimativa** = sem ficha nem cotação.
Lido agora: datasheet completo do RP2350 (build 2025-07-29, 90 mil linhas, cópia do LCSC), guia "Hardware design with RP2350", desenho GCT USB4155 rev. A1 (renderizado e medido), ajuda "PCB assembly price" da JLCPCB.

## E1c — Resumo

| # | Achado | Efeito |
|---|---|---|
| 1 | **O RP2350A faz a corrente cair:** o regulador chaveado interno entrega o núcleo a 1,1 V; a ficha mede **38,7 mW totais (CoreMark, um núcleo, 150 MHz)** e 52,7 mW com USB ativo, ou **11,7 a 16 mA a 3,3 V** (ficha, tabela 1446). O RP2040 gastava 43 mA só no núcleo e nos pads (linear) | Sem LEDs, o pior caso cai de 62 mA (RP2040) para **≈ 44 mA** (conta, os dois núcleos, flash 18 mA de ficha) |
| 2 | **GCT USB4155: o plugue sai exatamente 12,50 ± 0,20 mm além da borda da placa** (confirmado na cota e no contorno tracejado do desenho); a casca tem **8,25 × 2,40**; a placa **não leva entalhe** (o plugue fica sobre a borda reta). Placa de 1,0 mm cabe (faixa 0,8-1,0) mas **no limite superior**; a tolerância de espessura da JLCPCB pode estourar | números finais em 2.3 |
| 3 | JLCPCB, página da peça (loja): **Standard, "gabarito necessário", dificuldade alta, 165 em estoque**. A ajuda diz que o gabarito custa **US$ 8,21 cada, 2 gabaritos = US$ 16,42 para 1 a 29 placas** (loja); não há taxa separada de "dificuldade" | Standard custa: preparação **25,56** + estêncil **8,21** + alimentador **1,53 por tipo de peça, Basic e Extended** (29 tipos = **44,4**) + raio-X **por QFN/LGA** (3 por placa) |
| 4 | **Brilho médio (≈ 50 mcd no medidor, ≈ 25 mcd nos brancos): 44 mA no pior caso de LED** (conta), 35 mA nominal; **pior caso empilhado ≈ 92 mA**, **sobram ≈ 58 mA contra 150 mA**. Mesmo o brilho forte (100 mcd) fecha em ≈ 125 mA. **O limite de LED de 55 mA do firmware não é mais necessário** | seção 3 e `POWER.md` |
| 5 | Com o RP2350A, **o orçamento de 150 mA aguentaria ≈ 130 mcd por LED** do medidor; o J escolheu médio | o J pode subir o brilho sem mexer no USB |
| 6 | Resistores todos **Basic** (470, 330, 2,2 k, 4,7 k): 390 Ω, 430 Ω e 2,7 kΩ são Extended (loja) | 0 tipos Extended novos nos resistores |
| 7 | **E9 só afeta o stepping A2** (ficha, apêndice de erratas); **A3 corrige em hardware** e o **A4 é a versão de produção** (ficha, tabela 7). A marcação do chip traz o stepping ("A2", "A3" ou "A4") | plano de 4 camadas em 1.4; o hardware e o firmware já ficam seguros mesmo em A2 |
| 8 | **Custo por placa (conta; estimativa nas taxas):** ≈ **US$ 24 (10 un.), ≈ 12 (100 un.), ≈ 9 (500 un.)**, com Standard, GCT, VV01 consignado a 100 un.: **o alvo de ≤ US$ 10 a 100 un. não fecha** (dominam o raio-X, o plugue GCT e a consignação do VV01) | seção 5 |

---

## 1. BOM com o RP2350A (153,6 MHz) e plano de GPIO

### 1.1 Peças novas ou trocadas (códigos JLCPCB; estoque e preço = loja, 28 nov)

| Ref | Peça | LCSC | Pacote | Classe | Estoque | US$ 10 / 100 un. | Notas |
|---|---|---|---|---|---|---|---|
| U1 | **RP2350A** | **C42411118** | QFN-60-EP 7 × 7, passo 0,4 | Extended | **5 652** | 1,2369 / 1,1663 | MSL 1 (ficha 14.7); stepping a confirmar (1.4) |
| U2 | W25Q16JVSNIQ (flash, igual à E1) | C2456211 | SOIC-8 150 mil | Extended | 20 354 | 0,9695 / 0,7234 | o guia RP2350 lista W25Q16JV como flash suportada (§3.3) |
| Y1 | **ABM8-272-T3** 12 MHz, ESR ≤ 50 Ω, CL 10 pF | **C20625731** | 3225-4P | Extended | 6 134 | 0,327 (a 50) | troca do YXC C9002 (ESR 80 Ω, fora da recomendação) |
| C(Y) | 15 pF NP0 × 2 (cristal) | C1548 | 0402 | Basic | 1 268 028 | 0,0019 | guia: 2 × 15 pF |
| R(Y) | **1 kΩ série no XOUT** | C11702 | 0402 | Basic | 24,9 M | 0,0011 | guia |
| L1 | **Abracon AOTA-B201610S3R3-101-T** 3,3 µH, com ponto de polaridade | **C42411119** | 0806 | Extended | 4 727 | 0,2481 (a 50) / 0,1849 (a 500) | **o indutor é obrigatório e polarizado** (guia); ver 1.3 |
| C6, C7, C9 | **4,7 µF** × 3 (VREG_VIN, saída do regulador, VREG_AVDD) | C23733 | 0402 | Basic | 4,99 M | 0,0075 | guia |
| R3 | **33 Ω** (filtro RC do VREG_AVDD, com C9) | C25105 | 0402 | Basic | 3,7 M | 0,0008 | guia |
| C(dec) | 100 nF × 12 (6 IOVDD, 3 DVDD, ADC_AVDD, USB_OTP_VDD, QSPI_IOVDD) | C1525 | 0402 | Basic | 27,8 M | 0,0007 | **estimativa de contagem**: um por pino de alimentação da ficha; **conferir contra o esquema do guia (Apêndice A) na E3** |
| R(USB) | 27 Ω × 2 (D+ e D−) | C25100 | 0402 | **Extended** | 558 650 | 0,0012 | ficha do guia (27 Ω "para atender à impedância USB"); 22 Ω Basic (C25092) **não é o valor da ficha** |
| SW(BOOT) | pad de teste em QSPI_SS + **1 kΩ** | C11702 | 0402 | Basic | — | — | guia: 1 kΩ entre QSPI_SS e o botão de boot; **10 kΩ de pull-up no QSPI_SS é opcional com o W25Q16JV** (guia: "o flash já puxa para cima") |
| TP | RUN, SWCLK, SWDIO, GND, 3V3, BOOT | — | pads | — | — | — | |

O resto da BOM (LDO C5446, microfones C36405960, plugue, botões C318884, LEDs) está na tabela de 1.5. **Diferença de custo do RP2350A sobre o RP2040 (conta, a 10 / 100 un.): chip +0,235 / +0,308; L1 +0,28 / +0,22; 3 × 4,7 µF, R3, 15 pF ×2, 1 kΩ, cristal: +0,30 / +0,29 (já com o ABM8-272); 1 tipo Extended novo (L1) e 1 (ABM8-272): + 6,14 por pedido (Economic) ou +2 × 1,53 (Standard).**

### 1.2 Pinagem QFN-60 (ficha, figura 2, pinagem confirmada)

| Pino | Nome | Ligação neste projeto |
|---|---|---|
| 1, 11, 20, 30, 38, 45 | IOVDD | 3,3 V + 100 nF |
| 6, 23, 39 | DVDD | 1,1 V (saída do regulador) + 100 nF |
| 44 | ADC_AVDD | 3,3 V + 100 nF |
| 46 | VREG_AVDD | 3,3 V pelo filtro 33 Ω + 4,7 µF |
| 47 | VREG_PGND | GND de potência (ligar só no GND do chip, como o guia) |
| 48 | VREG_LX | L1 3,3 µH (polaridade conforme o ponto) |
| 49 | VREG_VIN | 3,3 V + 4,7 µF |
| 50 | VREG_FB | saída do regulador (1,1 V) |
| 51 / 52 | USB_DM / USB_DP | 27 Ω em cada linha |
| 53 | USB_OTP_VDD | 3,3 V + 100 nF |
| 54 | QSPI_IOVDD | 3,3 V + 100 nF |
| 55 / 56 / 57 / 58 / 59 / 60 | QSPI_SD3 / SCLK / SD0 / SD2 / SD1 / SS | W25Q16JV |
| 21 / 22 | XIN / XOUT | ABM8-272 + 2 × 15 pF; 1 kΩ série no XOUT |
| 24 / 25 / 26 | SWCLK / SWDIO / RUN | pads de teste |
| 2 a 5, 7 a 10, 12 a 15 | GPIO0-11 | **meter: 12 entradas dos ULN2003A (PWM)** |
| 16 / 17 | GPIO12 / GPIO13 | **PDM CLK / DATA** |
| 18 / 19 | GPIO14 / GPIO15 | livres (UART de depuração) |
| 27, 28, 29, 31, 32 | GPIO16-20 | **charlieplex (5 pinos, sem PWM de hardware)** |
| 33 / 34 | GPIO21 / GPIO22 | **botões − e +** (pull-up externo de 10 kΩ) |
| 35, 36, 37, 40-43 | GPIO23, 24, 25, 26-29 | livres (26-29 também ADC) |

**PWM sem par n e n + 16 no mesmo canal (ficha: GPIO n e n + 16 caem no mesmo canal de PWM; sem coincidência dentro dos 30 GPIOs do QFN-60):** o meter usa GPIO0-11 (fatias 0 a 5, canais A/B distintos); **nenhum dos pares GPIO16-27 deles (os "n + 16") usa PWM** (o charlieplex e os botões são estáticos ou por temporizador/PIO). Os 4 GPIOs livres em que o PWM não colide com o meter são 14, 15, 28, 29. **Total usado: 21 de 30** (12 meter + 2 PDM + 5 charlieplex + 2 botões).

### 1.3 O que muda no esquema

- **Regulador interno** do RP2350A: indutor L1, três 4,7 µF, R3 e o filtro do VREG_AVDD (seção 1.1); **layout de referência da Raspberry Pi** (o guia: a polaridade do indutor importa e "quem não usa o exemplo corre o risco").
- **VCO a 12 MHz:** FBDIV de 63 a 133 (ficha, 8.1; VCO de 756 a 1596 MHz); **153,6 MHz = VCO 1536 MHz (FBDIV 128) ÷ 5 ÷ 2** (conta), ou VCO 768 (FBDIV 64) ÷ 5 ÷ 1. **O clock máximo "nominal" é 150 MHz (ficha)**, +2,4 % aceito pelo J. **3,072 MHz exatos = ÷ 50.**
- **USB e erratum E12:** o guia exige que **clk_sys seja ≥ 10 % maior que clk_usb (48 MHz)** quando o USB está ativo: 153,6 MHz = 3,2 × (ok).
- **PIO e DMA:** os errata **E5 e E8** (ambos até o A4) tratam de CHAIN_TO do DMA: o PDM usa DMA em anel; **não usar transferências de comprimento zero nem ABORT em canal encadeado** (para o firmware). O **E4** (acesso ao barramento trava se o núcleo 1 dorme com clock cortado): **não pôr o núcleo 1 em sono profundo**.

### 1.4 Errata E9 e como confirmar o stepping

**Ficha (apêndice de erratas):** E9 = corrente de fuga ≈ 120 µA em GPIO de entrada (buffer ligado, saída desligada) quando a tensão do pino fica entre VIL e VIH; **o pino "gruda" em ≈ 2,2 V**; **o pull-down interno não vence**, o **pull-up interno funciona**; **desligar o buffer de entrada elimina a fuga**; um pull-down externo de **≤ 8,2 kΩ** vence. **Afeta só o A2** (A3 corrige no hardware; A4 é a versão de produção; tabela 7). Outros errata do QFN-60: **E3 (GPIO_NSMASK) só no A2**, sem uso aqui.

**Plano para este projeto (vale mesmo em A2):**
1. **Charlieplex (GPIO16-20):** nos estados em alta impedância, **`gpio_set_input_enabled(pino, false)`** (pico-sdk): sem E9.
2. **Botões (GPIO21, 22):** **pull-up externo de 10 kΩ** (o nível é 3,3 V ou 0 V, nunca intermediário); o pull-up interno também funciona (ficha). Sem E9.
3. **PDM DATA (GPIO13):** conduzido pelos sensores; só alguns ns de alta impedância entre os dois sensores: fuga, não falha.
4. **GPIOs livres:** configurar como **saída em nível baixo** ou com o **buffer de entrada desligado**; nunca flutuando como entrada.
5. **Confirmar o stepping do estoque da JLCPCB (C42411118):** (a) a **marcação do chip diz "RP2350A0" + "A2", "A3" ou "A4"** (ficha 14.4); **pedir ao suporte da JLCPCB uma foto da marcação do lote** antes do pedido, ou conferir na primeira peça recebida; (b) **a primeira placa da Fase 2** lê o registrador CHIP_ID/REVISION por SWD (o firmware já faz por ser o primeiro teste); (c) o pior caso, A2, não bloqueia nada (itens 1 a 4).

### 1.5 BOM completa por placa (quantidades; classe; estoque da JLCPCB)

| Grupo | Peça (LCSC) | Qtd | Classe |
|---|---|---|---|
| MCU | RP2350A (C42411118) | 1 | Extended |
| Flash | W25Q16JVSNIQ (C2456211) | 1 | Extended |
| Cristal | ABM8-272-T3 (C20625731) | 1 | Extended |
| Indutor | AOTA-B201610S3R3-101-T (C42411119) | 1 | Extended |
| Microfones | IM72D128VV01XTMA1 (C36405960, **estoque 0**) | 2 | Extended (Global Sourcing) |
| Plugue | GCT USB4155-03-C (C5183853, estoque 165) | 1 | Extended |
| LED azul (SAT) | KT-0805B (C2293) | 1 | Extended |
| 27 Ω USB | C25100 | 2 | Extended |
| LDO | XC6206P332MR (C5446) | 1 | Basic |
| ULN2003ADR | C7512 | 2 | Basic |
| LEDs 0805 | vermelho NCD0805R1 (C84256) × 2, amarelo KT-0805Y (C2296) × 3, verde KT-0805G (C2297) × 6 | 11 | Basic |
| LED branco 0603 | KT-0603W (C2290) | 15 | Basic |
| Botões | TS-1187A (C318884) | 2 | Basic |
| Resistores 0402 | 470 Ω (C25117) × 3 [2 vermelhos, 1 azul]; 330 Ω (C25104) × 8 [3 amarelos + 5 do charlieplex]; 2,2 kΩ (C25879) × 6 [verdes]; 4,7 kΩ (C25900) × 12 [série das entradas dos ULN]; 1 kΩ (C11702) × 3; 10 kΩ (C25744) × 3; 5,1 kΩ (C25905) × 1 [CC]; 22 Ω (C25092) × 1 [filtro dos mics]; 33 Ω (C25105) × 1 | 38 | Basic |
| Capacitores | 100 nF (C1525) × 16; 1 µF (C52923) × 4; 15 pF (C1548) × 2; 4,7 µF 0402 (C23733) × 3; 10 µF 0603 (C19702) × 3 | 28 | Basic |
| **Tipos** | **8 Extended + 21 Basic = 29** | | |

---

## 2. Plugue GCT USB4155-03-C com placa de 1,0 mm

### 2.1 O que o desenho do fabricante diz (rev. A1, 12 abr 2021, lido e medido)

- **Contorno:** casca de aço **8,25 ± 0,03 (largura) × 2,40 ± 0,03 (espessura)**; **comprimento da ponta ao degrau de trás: 12,50 ± 0,20 mm**; corpo traseiro **8,80 de largura**, 2,90 de altura (com os ganchos), **7,40 ± 0,20 entre as abas**; trecho sobre a placa **2,50 mm** + gancho de **1,00 mm** (cota "2,50" e "1,00" do corte). **Placa: 0,8 a 1,0 mm, tolerância de layout ± 0,05**.
- **Layout recomendado** (todas as cotas a partir da **linha "PCB Edge"**, a borda reta da placa; positivo = para dentro da placa, negativo = para fora):
  - **Fileira B** (B1-B12): pads de **0,30 de largura** (passo 0,50, 12 pads, vão de 5,50 de centro a centro), de **y = 0,20 a 1,00** (0,8 de comprimento).
  - **Fileira A** (A1-A12): mesmos pads, de **y = 1,70 a 2,50**, deslocados de 0,25 em x em relação à B (cota "0,25").
  - **Abas da carcaça (2):** pads oblongos de **1,0 de largura × 1,8 de comprimento**, **centrados em x = ± 3,70** (7,40 entre eles), de **y = 1,30 a 3,10** (centro a 2,30); furo oblongo (**≈ 0,50 de largura**, cota "2x 0,50") dentro. **A largura de 0,5 mm do furo pode ficar abaixo do mínimo de fresagem de furo oblongo da JLCPCB (não conferi o mínimo: ≥ 0,65 mm de memória)**: perguntar ao suporte ou ao DFM.
  - **Contorno do componente (tracejado):** de **y = +1,07 a −12,55**; 8,8 de largura nos primeiros ≈ 5,9 mm e 8,25 no resto.
- **Altura (corte A-A):** o eixo do plugue fica ≈ **0,15 mm acima da face de cima da placa**; o gancho desce até **1,30** abaixo do eixo (leitura das cotas 0,15 / 0,90 / 1,30; **o STEP não foi lido**): com uma placa de 1,0 mm, a casca vai de **−1,05 a +1,35 mm** em relação à face de cima da placa (conta).
- **Montagem:** **uma face só** (fileiras A e B na face de cima da placa); aba da carcaça entra no furo oblongo e é soldada.
- **Entrega:** fita e carretel com **tampa de pick-and-place (cap)** de 9,85 × 16,35; perguntar à JLCPCB se a tampa sai depois do reflow (ficha: "Cap information").
- **Força:** inserção 5 a 20 N, extração 8 a 20 N (ficha); retenção da solda das abas: **sem número** (a ficha da carcaça dá só os 8 a 20 N do USB).

### 2.2 JLCPCB solda no Standard? Gabarito, dificuldade, quantidade

| Item | Valor | Fonte |
|---|---|---|
| Classe e montagem | **Extended; "SMT Assembly [Fixture Required]"; PCBA Standard Only; dificuldade Alta**; MSL 1 | loja, `jlcpcb.com/partdetail/GCT-USB4155_03C/C5183853` |
| **Economic** | **não** (só Standard) | loja |
| Estoque | **165** (JLCPCB); DigiKey (CAD): 26 131 em estoque | loja, 28 nov |
| Preço | US$ 2,0554 (1) / **1,7077 (10)** / 1,4911 (30) / **1,268 (100)** na JLCPCB | loja |
| **Gabarito (fixture)** | a ajuda cita gabarito para peça cujo **centro de gravidade fica fora da placa**: **o plugue sai 12,5 mm**. **US$ 8,21 por gabarito; 1 a 29 placas = 2 gabaritos = US$ 16,42** (faixas maiores: "escalonadas", não li) | loja (ajuda de preços da JLCPCB) |
| Taxa de "dificuldade" | **não há linha própria** na ajuda; o texto diz que montagem difícil "é avaliada depois" (pode haver cobrança extra no pedido) | loja |
| **Peças por pedido** | **1 por placa**; **máximo de 165 placas por pedido** com o estoque de hoje; para mais, **Global Sourcing do mesmo código não se mistura com o estoque da biblioteca (ajuda)**: usar todo o lote por Global Sourcing, ou dividir em pedidos ≤ 165 | conta |
| Raio-X | **US$ 1,64 por peça (1-10 peças) até 0,082 (3 001+)** para QFN e sem terminais visíveis (RP2350A e os 2 microfones): **3 peças por placa** | loja |

**Standard completo, por pedido (conta; a ajuda é de 28 nov e pode mudar):** preparação 25,56 + estêncil 8,21 + alimentador 1,53 × 29 tipos = 44,37 + gabarito 16,42 + mão-de-obra manual 3,58 + juntas (0,0016 × ≈ 350 por placa) + raio-X por peça. **10 placas ≈ US$ 98 + raio-X (≈ US$ 30 a 49) + juntas 6 = ≈ 134 a 153 por pedido, ou ≈ US$ 13 a 15 por placa** (estimativa nas faixas intermediárias do raio-X); **100 placas ≈ US$ 98 + 25 a 75 (raio-X 300 peças a ≈ 0,1 a 0,25) + 56 = ≈ 180 a 230, ≈ US$ 2 por placa**; **500 placas** ≈ 98 + 100 a 250 (raio-X) + 280 + gabaritos maiores = ≈ US$ 0,9 por placa (estimativa).

### 2.3 Números para o `gerar_envelope.py` (frame do contrato: y = 0 na borda do plugue, y para baixo = para dentro da placa; **y do desenho acima é invertido**)

| Chave | Valor |
|---|---|
| `board.thickness` | **1,0** (faixa do plugue: 0,8 a 1,0; **a JLCPCB tem tolerância de espessura ± 0,1 mm (de memória, a conferir): pedir ± 0,05 ou testar com amostras**) |
| `board.outline` | **sem entalhe** (`outline_no_notch`); remover o de 9,24 × 2,6 |
| `plug.id` | J1 em x = 36 |
| `plug.shell` | **8,25 (x) × 2,40 (z)**; eixo a **0,15 acima da face de cima** (conta) |
| `plug.exposed_length_from_board_edge` | **12,50** (ponta até a linha "PCB Edge"); tolerância ± 0,20 |
| `plug.box` | x **31,6 a 40,4** (8,8 de largura), y **−12,55 a +3,10** (+ gancho de 1,0 até **+3,50**) |
| `plug.leg_pad_zone` | x **31,6 a 40,4**, y **0 a 3,5**: **nenhuma peça, nenhuma serigrafia, sem cobre de outra rede** |
| pads | fileira B: y **0,20 a 1,00**; fileira A: y **1,70 a 2,50**; **12 pads de 0,30 × 0,8, passo 0,50**, vão de 5,50 (x = 36 ± 2,75), A deslocada 0,25 |
| abas (pads oblongos) | **1,0 × 1,8** em x = **36 ± 3,70**, y **1,30 a 3,10**; furo oblongo ≈ 0,5 |
| **inserção no celular** | **12,5 mm de casca**, contra a profundidade do receptáculo (≈ 6,5 a 6,9, ASSUMIDO pelo `FIT_CHECK`) e o mínimo de **6,55 mm** que o desenho GCT cita ("6.55 min.") |
| **folga placa-celular** | **12,5 − profundidade inserida ≈ 5,6 a 6,0 mm** (conta): a placa **não encosta** no celular; capinha de até **≈ 5,9 mm** de espessura na boca da porta ainda deixa o plugue entrar até 6,55 mm |

**O que o design precisa mudar:** (a) **espessura 1,0**; (b) tirar o entalhe; (c) saliência **12,5**; (d) pads e zona acima; (e) a flexão com a placa de 1,0 mm e o braço de ≈ 12,5 + 11 mm de centro de massa (a E1b deu ≈ 161 MPa com 2 N na ponta para a placa de 1,0 mm; agora o braço é maior); (f) reavaliar o colar de silicone (E1b 3.2) na boca da porta, que fica a ≈ 6,3 mm da ponta.

---

## 3. LEDs a brilho médio, ULN2003A e PWM (SPEC §10-15)

### 3.1 Resistores (todos Basic) e correntes (conta; VBUS 5,0 V; Vce(sat) do ULN 0,8 V; Vf típica na corrente de uso)

| Cor | LED (LCSC) | mcd (loja, ensaio a ...) | Resistor | I típ. | mcd bruto | PWM para igualar a ≈ 45 mcd | I eq. | I pior (5,25 V, Vf mín.) |
|---|---|---|---|---|---|---|---|---|
| Vermelho ×2 | C84256 | 195 (20 mA, **hipótese**) | **470 Ω** (C25117) | 4,68 mA | 46 | 100 % | 4,68 | 6,1 |
| Amarelo ×3 | C2296 | 175 (20 mA, **hipótese**) | **330 Ω** (C25104) | 6,36 mA | 56 | 80 % | 5,1 | 8,0 |
| Verde ×6 | C2297 | 430 (5 mA, loja) | **2,2 kΩ** (C25879) | 0,73 mA | 63 | 72 % | 0,52 | 0,84 |
| Azul 0805 ×1 (SAT) | C2293 | 100 (5 mA, loja) | **470 Ω** (C25117) | 2,55 mA | 51 | 88 % | 2,24 | 2,87 |
| **Medidor, todo aceso** | 12 | | | **35,4 mA (sem PWM)** | | | **30,3 mA (igualado)** | **44,1 mA (pior caso, sem PWM)** |
| Barra branca ×15 | C2290 | 360 (5 mA) → 25 mcd = **0,35 mA médios por LED aceso** | **330 Ω** por pino (C25104; caminho de 660 Ω) | 0,30 a 1,06 mA a 100 % (Vf 2,95 a 2,45 V) | 22 a 76 | **PWM ≈ 33-100 %** | 0,35 | 1,1 |

**Brilho:** o PWM só **reduz**; o firmware iguala as cores a ≈ 45 mcd (o vermelho é o mais fraco com 470 Ω: 46 mcd); isso fica ≈ 10 % abaixo dos 50 mcd pedidos, **aceitável** ou usar 430 Ω (Extended) no vermelho. **As correntes de ensaio do vermelho e do amarelo não aparecem na loja: 20 mA é hipótese** (E3 lê as fichas). A variação do VBUS (4,75 a 5,25 V) muda o verde ± 16 %, o azul ± 22 %, o vermelho ± 11 %.
**Barra branca:** a variação de **Vf (2,6-3,1 V, loja) contra os 3,15 V de folga** deixa a corrente de 0,30 a 1,06 mA (**3,5 : 1**) entre placas; o firmware não sabe a Vf, então **a barra branca nominal fica em ≈ 25 mcd com ± 2 : 1 de placa para placa** (a opção (c) da E1b, um MBI5024, seria a correção).

### 3.2 ULN2003A

- **2 × ULN2003ADR (C7512)**, 5 V no catodo comum de saída; os LEDs ficam entre o resistor (ao +5 V) e a saída do ULN; **COM (pino 9) sem ligação**. Entradas: GPIO0-5 → U4 canais 1-6 (verdes); GPIO6 → U4 canal 7 + GPIO7-8 → U5 canais 1-2 (amarelos); GPIO9-10 → U5 canais 3-4 (vermelhos); GPIO11 → U5 canal 5 (azul); **2 canais livres**.
- **Resistor em série com cada entrada: 4,7 kΩ** (C25900), para cada canal consumir **≈ 0,26 mA** do GPIO a 3,3 V ((3,3 − 1,4)/(2,7 k + 4,7 k); **ficha do ULN de memória, conferir**) em vez de 0,7 mA: **3,1 mA** com os 12 acesos, contra 8,4 mA sem o resistor. A 5 mA de coletor sobra corrente de base (conta).
- **Dissipação:** 0,8 V × 44 mA = ≈ 35 mW no pior caso.
- **PWM:** 12 canais de PWM do RP2350A em GPIO0-11, frequência ≥ 1 kHz (sem cintilação; **a depender do firmware**); a corrente média no ULN cai com o duty.

### 3.3 Diga se passa ou sobra contra 150 mA (RP2350A a 153,6 MHz)

| Caso | Corrente do VBUS | vs 150 mA |
|---|---|---|
| **Pior caso empilhado, brilho médio** (sem LEDs 44,0 + LED 44,1 + entradas ULN 3,1 + brancos 1,1) | **92,3 mA** | **sobram 57,7 mA** |
| Pior caso, brilho **forte** (T = 100 mcd; LED pior caso ≈ 77 mA; E1b) | ≈ 125 mA | sobram 25 mA |
| **Realista, médio** (RP2350A típico 15 + flash 4 + mics 0,9 + 9 LEDs: 6 verdes e 3 amarelos (23,5 mA sem PWM, 18,7 igualado) + entradas 2,3 + brancos 0,5) | **≈ 43 mA** | sobram 107 mA |
| Realista, forte | ≈ 65 mA | sobram 85 mA |

**O limite de 55 mA de LED da E1b não é mais necessário** (em médio, no máximo 44 mA; em forte, 77 mA com os 25 mA de folga). O **orçamento de 150 mA aguentaria até ≈ 130 mcd por LED** do medidor no pior caso empilhado. **Conclusão para o J:** com o RP2350A, **100 mA ainda fecha no brilho médio (92 mA, sobram 8)**; **150 mA declarados dá folga para brilho forte** sem limite de firmware. Detalhes e LDO em `POWER.md` (seção E1c).

---

## 4. Fornecimento

`minimic/FORNECIMENTO.md` (novo) traz as tabelas A (não vem montado), B (Global Sourcing e consignação), C (tipos Extended), D (estoque baixo e risco de substituição) e E (o que informar nos orçamentos).

---

## 5. Custo por placa (conta; estimativa nas taxas e no PCB)

BOM de peças: E2 (US$ 6,59 a 10 un., 5,88 a 100 un.) **+ RP2350A e periféricos (+0,83 / +0,79) + GCT no lugar do MBB008 (+1,29 / +0,95) + 2 ULN (+0,19) + resistores e SAT 0805 (+0,05)** = **≈ US$ 8,95 (10) / 7,86 (100)**; a 500 un. ≈ 7,2 (preços por faixa de 500; estimativa).
Taxas do pedido Standard (2.2): **≈ 13-15 (10), ≈ 2,0 (100), ≈ 0,9 (500)** por placa. PCB 1,0 mm, ENIG, preta fosca: **1 a 4 (10), 0,4 a 1,2 (100), 0,3 a 0,8 (500)** (estimativa, sem cotação). VV01 por consignação: **+12 a 15 (10), +1,3 a 1,6 (100), ≈ +0,5 (500)** (E1b, conta).
**Total ≈ US$ 24 a 29 (10, VV01 por Global Sourcing) ou 35 a 43 (10, VV01 por consignação), 12 a 13 (100), 9 a 10 (500)**: **o alvo de ≤ US$ 10 a 100 un. (SPEC §13) não fecha** (Standard, raio-X, GCT e VV01 consignado); a 500 un. ele quase fecha.

---

Fontes E1c (28 nov 2026): datasheet RP2350 (build 2025-07-29; pinagem, tabela 7 de steppings, 14.4, 14.9.7, apêndice de erratas E1-E28, 8.1 PLL), guia "Hardware design with RP2350" (RP-008280-DS-2), desenho GCT USB4155 rev. A1 (components.ru), ajuda JLCPCB "PCB assembly price", `jlcpcb.com/partdetail/GCT-USB4155_03C/C5183853`, API da biblioteca da JLCPCB (`consulta_jlc.py`), LCSC (`wmsc.lcsc.com`), DigiKey.

## E1c — Perguntas para o design

1. **Plugue GCT 12,5 mm:** o contrato precisa dos números de 2.3 (saliência 12,5, sem entalhe, 1,0 mm, zona sem peças x 31,6-40,4 × y 0-3,5). A placa fica a ≈ 6 mm do celular; **a imagem de "queixo" continua?**
2. **Espessura 1,0 mm:** a faixa do plugue vai de 0,8 a 1,0 e a JLCPCB tem tolerância de ± 0,1 mm (de memória): topa testar amostras antes do lote, ou quer pedir ± 0,05 mm (pode ter sobretaxa)?
3. **Flexão:** com o braço ≈ 12,5 mm + centro de massa a 11 mm e a placa de 1,0 mm, refazer o estudo (a E1b deu ≈ 161 MPa com 2 N na ponta).
4. **Furos oblongos de 0,5 mm** do plugue: a JLCPCB pode recusar (mínimo de fresagem de furo oblongo ≥ 0,65 mm, de memória). Pergunto ao DFM na Fase 2, ou o design afasta o desenho?
5. **Área:** 2 × ULN2003ADR (SOIC-16, ≈ 10,3 × 6,4 mm cada, ou TSSOP-16 Extended de 6,4 × 5,0), mais 12 resistores de entrada (4,7 kΩ), 12 resistores de LED e o indutor 0806 do RP2350A, na face dos LEDs.
6. **Brilho:** como o orçamento de 150 mA aguentaria ≈ 130 mcd, o J quer **médio (50 mcd)** mesmo assim? Não há ganho de corrente a poupar (92 mA contra 100 mA ainda cabe).
7. **Fornecimento (FORNECIMENTO.md):** o J aceita luva de espuma e colar de silicone como peças soltas, e Global Sourcing do VV01 e do GCT (a partir de 165 placas)?


---

# E3 — Esquema KiCad (versão A, R3MIC)

**Atende:** SPEC **R3MIC** §10 itens 13 a 17 (RP2350A a 153,6 MHz; placa de 1,0 mm e plugue GCT USB4155-03-C; LEDs de brilho médio; **3 N de sobrevivência na ponta aceitos; cobre sólido de GND como padrão**) e a BOM da E1c. **Data:** 28 nov 2026. **Nada foi comprado nem encomendado.** Só escrevi em `minimic/pcb/`, `ELETRONICA.md` e `pcb/PINOS.md`.
**Convenção:** **ficha** = datasheet/desenho (lido nesta sessão); **loja** = JLCPCB/LCSC; **conta** = cálculo meu.

## E3.1 O que foi gerado (nada à mão)

`python minimic/pcb/schematic.py` (CPython puro + `kicad-cli`) escreve, em `minimic/pcb/kicad/`: `liebling.kicad_sch` (raiz) + 4 folhas (**P** Processador, **U** USB e energia, **M** Microfones, **L** LEDs e botões), `liebling.kicad_sym`, `sym-lib-table`, `fp-lib-table`, `liebling.pretty/` (4 footprints nossos, de `footprints.py`), e em `minimic/pcb/`: `bom_esquema.csv`, **`PINOS.md`** (o contrato com o firmware, gerado da mesma tabela de GPIO e **conferido contra a netlist**), `build/liebling_netlist.net`, `build/liebling_erc.json`, `build/partes.json`.

| Verificação | Resultado |
|---|---|
| **ERC** (`kicad-cli sch erc`, todas as severidades) | **0 erros, 0 avisos, 0 exclusões** |
| Netlist do KiCad × minha lista (cada rede e cada pino) | **igual** (87 redes, 108 símbolos: 102 na BOM + 6 pontos de teste) |
| Tabela de GPIO do `PINOS.md` × pinos do U1 na netlist | **igual** (30 GPIO: 21 usados + 9 livres) |
| Footprint de cada peça × pinos do símbolo (nomes dos pads lidos do `.kicad_mod`) | **todos presentes** |
| Campo **"Codigo" = código LCSC** em todas as peças (e "LCSC", "Montagem") | sim (pontos de teste sem código) |

## E3.2 Circuito (resumo)

- **RP2350A (U1, C42411118, QFN-60-1EP 7 × 7):** pinagem da ficha (figura 2). IOVDD ×6, ADC_AVDD, USB_OTP_VDD, QSPI_IOVDD em +3V3; DVDD ×3 e VREG_FB em **DVDD_1V1** (saída do regulador interno: **L1 AOTA-B201610S3R3 de 3,3 µH** entre VREG_LX e DVDD_1V1, **3 × 4,7 µF** (VREG_VIN, saída, VREG_AVDD), **33 Ω + 4,7 µF** no VREG_AVDD); **11 × 100 nF** (um por pino de alimentação; 53 e 54 dividem um, como o guia).
- **Flash W25Q16JVSNIQ (U2)** nos pinos QSPI (SD0/DI, SD1/DO, SD2/WP, SD3/HOLD, SCLK, SS); **R103 1 kΩ do QSPI_SS ao pad BOOT** (guia: botão de boot).
- **Cristal ABM8-272-T3 (Y1):** 2 × 15 pF, **1 kΩ em série no XOUT**.
- **USB (folha U):** plugue **GCT USB4155-03-C (J1)**: **Rd 5,1 kΩ só no CC A5**; **D+/D− nas linhas A6/A7** (B6/B7, B5 (VCONN), SBU e os 8 pares SuperSpeed ficam **sem ligação**, como num cabo USB 2.0); ESD **USBLC6-2SC6 (U6)** no D+/D−/VBUS; **27 Ω** em série (R202/R203); carcaça (2 abas) a GND. **LDO XC6206 (U3)** de VBUS (10 µF na entrada e na saída).
- **Microfones (folha M):** **MK1 = L** (SELECT, pino 4, a **GND**: dado na **borda de descida** do clock, DC de saída −80 dBFS), **MK2 = R** (SELECT a **VDD**: borda de **subida**, DC −40 dBFS). **Decisão:** MK1 fica na ponta esquerda do contorno (`MK_L`, x = 6,5) e MK2 na direita (`MK_R`, x = 65,5); o canal R é o de DC alto (−40 dBFS), como o `FIRMWARE.md` espera. **Filtro RC:** 22 Ω + 10 µF (polo ≈ 720 Hz) + 1 µF e 100 nF por microfone; CLK em GPIO12 e DATA (linha única) em GPIO13.
- **Medidor (folha L):** **12 LEDs a 5 V** (VBUS) por **2 × ULN2003A** (U4 canais 1-7: M1-M7; U5 canais 1-5: M8-M12; entradas 6 e 7 do U5 a GND). Resistores (E1c, todos Basic): **verde 2,2 kΩ ×6, amarelo 330 Ω ×3, vermelho 470 Ω ×2, SAT azul 0805 470 Ω ×1**; **4,7 kΩ em série com cada entrada** (0,26 mA do GPIO); PWM em GPIO0-11.
- **Barra de ganho:** **15 LEDs brancos 0603 em charlieplex a 3,3 V, 5 pinos (GPIO16-20), 1 × 330 Ω por pino** (o LED passa por dois: 660 Ω, correção da E1b); anodos comuns G1-G4 (GPIO16), G5-G8 (17), G9-G12 (18), G13-G15 (19), de modo que vizinhos do mesmo grupo possam acender juntos (meio passo).
- **Botões:** 2 × TS-1187A (GPIO21 −, GPIO22 +), **pull-up externo de 10 kΩ** (E9).
- **Pontos de teste (pads D 1 mm):** +3V3, GND, SWCLK, SWDIO, RUN, BOOT.
- **Furos e símbolos mecânicos: nenhum** (a placa não tem furos de montagem; o envelope do design não pede).

## E3.3 Peças e footprints (conferidos)

BOM do esquema (`bom_esquema.csv`): **102 peças, 30 tipos: 9 Extended + 21 Basic** (a E1c dava 8 Extended: o **USBLC6-2SC6 (C2687116) entra**, "ESD se couber": **+US$ 1,53 por pedido (Standard) e ≈ +0,07 a 0,36 por placa**). Footprints: KiCad (QFN-60-1EP 7 × 7 EP 3,4 × 3,4, SOIC-8 e SOIC-16 de 3,9 mm, SOT-23, SOT-23-6, cristal 3225-4P, R/C 0402/0603, LED 0603/0805, pad de teste) e **4 nossos** (`footprints.py`, desenhados das fichas lidas agora):

| Footprint | Fonte (ficha) | Números |
|---|---|---|
| `USB4155-03-C_Plug_GCT` (J1) | desenho GCT rev. A1, folha 2 | origem = centro do plugue sobre a **borda da placa** (+y para dentro); **24 pads 0,30 × 0,80**, passo 0,50: **fileira B y 0,20-1,00, fileira A y 1,70-2,50**, B deslocada 0,25; **2 abas "SH" 1,0 × 1,8 em x = ±3,70, y 1,30-3,10** com furo oblongo 0,5 × 1,2; corpo 12,5 mm para fora (−y) |
| `IM72D128_LLGA-5_4x3_Infineon` (MK1, MK2) | datasheet IM72D128V01 fig. 12-13 | origem = centro da porta; pads **0,75 × 0,45** em x = ±0,85, **y = 1,48 e 2,18**; **pino 1 em (−0,85; 2,18)** (marca "Pin1" da figura 13), 2 acima dele, 3 em (+0,85; 2,18), 4 em (+0,85; 1,48); pino 5 (GND) = **anel R0,58-R1,04 em volta da porta**: aqui **pad PTH Ø 2,08 com furo Ø 0,8** (a porta); corpo **3 (x) × 4 (y)**, centro a 0,68 da porta |
| `SW_TS-1187A_5.1x5.1_XKB` (SW1, SW2) | desenho XKB "P.C.B layout" | **4 pads 1,0 × 0,75 em x = ±3,0, y = ±1,875** (7,0 × 4,5 por fora); A-B e C-D ligados por dentro |
| `L_AOTA-B201610S3R3_Abracon` (L1) | ficha Abracon rev. A | 2 pads **1,0 × 1,6**, centros a ±1,0 |

## E3.4 Contrato com o firmware (`pcb/PINOS.md`)

A tabela completa (pino QFN-60, canal de PWM, nível e pull) está no arquivo. Resumo: **GPIO0-11** medidor M1-M12 (PWM0A…PWM5B, **nenhum par n / n + 16 em uso no mesmo canal**), **GPIO12** PDM CLK, **GPIO13** PDM DATA, **GPIO16-20** charlieplex, **GPIO21/22** botões −/+; livres: 14, 15, 23-29. Inclui o plano **E9** (buffer de entrada desligado nas linhas Hi-Z do charlieplex; pull-up externo nos botões; GPIO livres como saída baixa), as erratas **E12, E5/E8, E4** para o firmware e a ordem das cores e resistores do medidor.

## E3.5 Pontos a verificar (riscos) e divergências com o design (`pcb_envelope_v2.json`)

1. **Pinos do microfone × pads (risco real):** o datasheet mostra a vista de baixo (figura 12) com a porta embaixo e o footprint (figura 13) com a porta em cima; numerei os pads pela **figura 13 literal** (pino 1 no canto marcado "Pin1"; 2 ao lado dele, mais perto da porta; 3 e 4 na coluna da direita). Os pinos DATA, VDD, CLOCK e SELECT estão numa grade 2 × 2: **um erro de lado inverteria CLOCK e DATA**. **Confirmar na E4, com `cpl_jlc.py` contra o footprint EasyEDA do C36405960 (números dos pads), antes de rotear.**
2. **Orientação do corpo do microfone:** o envelope tem `body: [4,3]` (4 em x); o footprint é **3 em x × 4 em y** com a porta no topo: **girar 90°** no posicionamento ou o design inverter o corpo.
3. **O TS-1187A é 5,1 × 5,1 mm, não 3,4 × 2,6** (o envelope usa 3,4 × 2,6 e pads 4,2 × 3,4): pads a **±3,0 × ±1,875** (7,0 × 4,5 por fora), **1,6 mm de altura**. A 16 e 56 mm os botões cabem, mas ocupam **7,6 × 5,8 mm** com a área de segurança.
4. **Altura do microfone:** ficha **1,2 ± 0,1 mm**; o envelope usa 1,0.
5. **Plugue GCT:** `exposed_length` 12,5 ✓, abas em x = ±3,7 ✓ (o envelope tem y = 2,1; o desenho dá **2,2 de centro**, y 1,30-3,10). **Altura do eixo:** li o corte A-A como **0,15 mm acima da face de cima** (o envelope dá `plug_shell_z` −0,7 a 1,7 numa placa de 1,0; pelas cotas fica ≈ −0,05 a +2,35): **pegar o STEP** do GCT para fechar. O furo oblongo de **0,5 mm** pode ficar abaixo do mínimo da JLCPCB (≥ 0,65 mm, de memória).
6. **Indutor L1 polarizado:** o ponto branco fica no canto superior direito da vista de cima da ficha; **qual extremo vai ao VREG_LX tem que ser copiado do layout de referência da Raspberry Pi** (o guia diz que importa; não consegui ler o desenho). Marquei o lado do ponto na serigrafia do footprint (pad 2).
7. **Capacitor de 4,7 µF (C23733, 0402):** tensão e dielétrico (CL05A475MP5NRNC, 10 V X5R) não lidos; com 3,3 V e a queda por polarização o valor efetivo é ≈ 2 a 3 µF; o guia usa 4,7 µF nominais. Aceitável, a conferir na E4.
8. **Cobre sólido de GND** (SPEC §10-17): o esquema não depende; fica para o roteamento (plano em F.Cu e B.Cu, 2 camadas).
9. **Alturas (ficha) para o design:** SOIC-16 e SOIC-8 **1,75 mm máx.**, botão **1,6**, microfone **1,2**, indutor **1,0**, QFN-60 e LEDs 0,5 a 1,0 (conferir), carcaça do plugue **2,4**.

## E3.6 Áreas (para o posicionamento, E4)

| Peça | Corpo (mm) | Mancha com terminais (mm) | Observação |
|---|---|---|---|
| U4, U5 ULN2003A (SOIC-16) | 9,9 × 3,9 | **10,3 × 6,0** | 2 peças |
| U1 RP2350A (QFN-60) | 7 × 7 | 7,5 × 7,5 | 1 peça |
| U2 flash (SOIC-8) | 4,9 × 3,9 | 5,3 × 6,0 | |
| Y1 cristal 3225 | 3,2 × 2,5 | 3,2 × 2,5 | perto do U1 (XIN/XOUT) |
| L1 indutor | 2,0 × 1,6 | 3,0 × 1,6 | encostado no VREG_LX (U1 pinos 48-50) |
| U3 LDO (SOT-23), U6 ESD (SOT-23-6) | 2,9 × 1,3 / 2,9 × 1,6 | 3,0 × 2,5 / 3,0 × 2,8 | perto do J1 |
| SW1, SW2 | 5,1 × 5,1 | 7,6 × 5,8 | ver E3.5-3 |
| 62 passivos 0402 (38 R + 24 C) | 1,0 × 0,5 | 1,6 × 0,9 | |
| 27 LEDs (12 de 0805, 15 de 0603) | | | posições do envelope |

**Área de peças que o envelope não prevê** (2 ULN2003A, U1, U2, cristal, indutor, LDO, ESD, 62 passivos): ≈ **330 mm²** de manchas com terminais (conta), sem folgas, numa placa de 72 × 22 mm (1 584 mm²) que já leva LEDs, botões e as pontas dos microfones: **o design precisa liberar ≈ 20 × 22 mm** (face dos componentes única) ou espalhar as peças atrás do medidor.

## E3 — Perguntas para o design

1. **Onde ficam o RP2350A, o flash, o cristal, o indutor, o LDO, o ESD e os 2 ULN2003A?** O envelope só tem LEDs, botões e microfones. Preciso de ≈ 330 mm² de manchas com terminais (E3.6), e nenhuma peça nos 12,5 mm do plugue (zona sem peças x 31,6-40,4 × y 0-3,5).
2. **Botões TS-1187A:** o corpo é 5,1 × 5,1 (não 3,4 × 2,6); a 16 e 56 mm continua a posição? A altura é 1,6 mm.
3. **Microfones:** corpo 3 × 4 mm (girar o envelope em 90°), altura 1,2 mm, porta em baixo, MK1 = L à esquerda e MK2 = R à direita: confirma?
4. **GCT:** o STEP do plugue (altura do eixo sobre a placa de 1,0 mm) e o furo oblongo de 0,5 mm: o design aceita pedir 0,65 mm ao fabricante (muda o pad) ou testar com amostras?
5. **Orientação do ponto do indutor L1 (E3.5-6):** o design tem a imagem do layout de referência da Raspberry Pi? Senão a orientação é decidida no posicionamento com o guia.
6. **Altura total:** a mais alta é o plugue (carcaça de 2,4 mm) e o botão de 1,6 mm acima da placa; as luvas de espuma (6,5 mm no envelope) tocam o SOIC-16 (1,75 mm) se invadirem a faixa dos microfones: o design mantém o volume livre da luva só nas pontas (x 0-12 e 60-72)?

---

# E4 — Posicionamento (portão P), versão A, R3MIC

**Atende:** SPEC **R3MIC** §10 itens 13 a 17, `design/pcb_envelope.json` v2.1 e `design/arte_d3.json`. **Data:** 28 nov 2026. **Nada foi roteado, comprado nem cotado em portal.** O relatório completo, com as tabelas, está em **`minimic/POSICIONAMENTO.md`**; aqui o resumo.

## E4.1 Resultado

- **`minimic/pcb/build_board.py`** (KiCad 10 python) lê o esquema/netlist da E3 e o envelope e escreve `kicad/liebling.kicad_pcb` (72 × 22 × **1,0 mm**, 2 camadas, contorno do design), `liebling.kicad_pro` (classes de rede, regras mínimas da JLCPCB), `liebling.kicad_dru` (regras de exclusão), `build/posicionamento.json` e `posicionamento.svg`, e roda o DRC com paridade.
- **Posicionou as 108 peças** (102 na BOM + 6 pontos de teste): as fixas do envelope (plugue GCT, microfones girados ±90°, 12 LEDs do medidor, 15 da barra, 2 botões TS-1187A em 17,1 e 54,9 × 14,3) e as livres por busca em grade de 0,05 mm, com as zonas (luvas x < 13,3 e x > 58,7; plugue; furo acústico; flexão x 22-50, y 0-12 sem cerâmico nem cristal) como regras.
- **DRC: 0 erros, 0 avisos de posicionamento; paridade com o esquema: 0.** Só aparecem as **231 ligações ainda sem trilha** (esperado: não se roteou). Zonas de **GND sólido declaradas em F.Cu e B.Cu**, sem pour.

## E4.2 Cabe?

**Numa face só, NÃO**; em duas faces, sim.

| | |
|---|---|
| Área livre em cima depois do que o design fixa | **504 mm²** (conta) |
| Área que as peças livres pedem (pátios com folga de 0,2) | **540 mm²**: **faltam ≥ 36 mm²** |
| Maior retângulo livre em cima | **25,4 × 4,05 mm** |
| Pátio do RP2350A / de cada ULN2003A (SOIC-16) | **8,29 × 8,29** / **7,49 × 10,49 mm**: não cabem |
| Busca "tudo em cima" | cabem todas **menos U1, U4 e U5** |

**Botão menor ajudaria?** Devolve ≈ 38 mm² (a área que falta), **mas não abre um retângulo de 8,3 × 8,3 mm para o RP2350A: não resolve.** Opções: **(A, adotada) duas faces**: U1, U4, U5, U2, Y1, L1 e 22 passivos (31 peças) embaixo, **+US$ 25,56 + 8,21 por pedido na JLCPCB (loja)** ≈ +34; (B) o design libera um bloco de ≈ 9 × 9 mm; (C) ULN2003A em TSSOP-16 + botão menor (economiza ≈ 60 mm², o U1 continua sem lugar); (D) aumentar o contorno.

## E4.3 Regras de projeto (JLCPCB, 2 camadas, 1,0 mm)

Largura mínima 0,15 / padrão 0,2; folga 0,15; **potência 0,4**; LED 0,25; USB 0,25; PDM 0,2; **via 0,6 / furo 0,3**; furo a furo 0,5; **cobre à borda 0,2 na regra** (os pads B do plugue GCT estão a 0,20 mm da borda pelo desenho do fabricante; o resto fica a ≥ 0,3 mm pelo posicionamento).

## E4.4 Numeração dos pads do IM72D128VV01 e correção no plugue

- **Microfone: confirmado.** Comparei com o footprint EasyEDA do **C36405960** (método do `cpl_jlc.py` da Student V01): os pads 1 a 4 casam por número com **erro 0,00 mm**. O footprint da E3 é o da EasyEDA girado 180° (as figuras 12 e 13 do datasheet são a mesma peça vista de lados opostos); CLOCK no pino 3, DATA no 1 e SELECT no 4 estão certos. **Rotação no CPL: MK1 = 270°, MK2 = 90°** (KiCad: +90° e −90°).
- **Plugue GCT: a comparação achou um erro na E3** (fileira A espelhada e deslocada): corrigido, **A1 à esquerda** (x = −2,875 + 0,5(n−1)), **B1 à direita**, fileiras a ±0,125 do centro, **abas em x = ±3,70, y = 2,30**; agora o encaixe com o footprint EasyEDA do **C5183853** dá erro **0,00 mm** (giro 180°).
- **CPL e BOM provisórios:** `build/liebling_cpl_provisorio.csv` (102 peças: 71 em cima, 31 em baixo) e `liebling_bom_provisoria.csv` (31 tipos), pelo encaixe dos pads da EasyEDA (`baixa_easyeda.py`, `cpl_jlc.py`); erro máximo 0,40 mm (LDO).

## E4.5 Figuras

`build/render_top.png`, `render_bottom.png` (kicad-cli, a de baixo com o x espelhado) e **`build/posicionamento.svg`** (as duas faces, pátios, pads, zonas e caixas da arte D3).

## E4.6 Riscos

Montagem de **duas faces** (+≈ US$ 34 por pedido); **USB 27 Ω a 9-11 mm** do U1; desacopladores do U1 na face oposta (atrás dos pinos); **orientação do ponto do indutor L1** a copiar do layout de referência da Raspberry Pi; sem modelos 3D; D3 (silkscreen e marca) fica para a E5.

## E4 — Perguntas para o design

1. **Duas faces** (+≈ US$ 34 por pedido) ou **abrir geometria** (um bloco de ≈ 9 × 9 mm para o U1 e colunas de 7,5 × 10,5 para os ULN2003A, ou aumentar o contorno)?
2. **Botão:** TS-1187A 5,1 × 5,1 (padrão) ou menor? O menor devolve área, mas não resolve o U1.
3. **Plugue:** atualizar `plug` com as abas em **y = 2,3** e as fileiras de pads a ±0,125 mm do centro (o envelope tem y = 2,1).
4. **Microfones:** giro de 90° (corpo de 4 mm em x, pads para o centro), MK1 = L e MK2 = R: confirma?
5. **Altura:** ULN2003A e flash têm 1,75 mm na face de baixo; ela encosta no celular ou na espuma? A marca "Liebling" (cobre exposto, em cima) fica a ≈ 1 mm do U1 (em baixo): tudo bem?
6. **Portão P:** o **"aprovado" do J** libera o roteamento (E5), o silkscreen D3 e o pour de GND.

**O portão P espera o "aprovado" do J.**

---

# E4b — Três posicionamentos (V1, V2, V2-TSSOP) com modelos 3D, sem rotear

**Atende:** SPEC **R3MIC** §10 itens 13 a 24, `design/pcb_envelope.json` v3, `design/arte_d4.json` e `FIT_CHECK.md` D4. **Data:** 28 nov 2026. **Nada foi roteado, comprado nem cotado em portal.** O relatório completo (tabela V1 × V2 × V2-TSSOP, riscos, perguntas) está em **`minimic/POSICIONAMENTO.md`**; aqui o resumo.

## E4b.1 Resultado

| | V1 | V2 | V2-TSSOP |
|---|---|---|---|
| Tamanho | **72 × 22 mm** | **72 × 31,25 mm** (mínimo, folga 0,25 mm entre pátios) | **72 × 30,75 mm** (mínimo) |
| Peças por face (a montar) | cima 32 / baixo 70 | cima 102 / baixo 0 | cima 102 / baixo 0 |
| Montagem JLCPCB | duas faces (+≈ US$ 34 por pedido) | uma face | uma face (+US$ 0,26 por placa do TSSOP Extended) |
| DRC | 0 erros e 0 avisos de posicionamento (231 ligações sem trilha, esperado) | idem | idem |
| Paridade com o esquema | 0 | 0 | 0 |
| Braço do empurrão (D4: profundidade − 2 mm) | ≈ 20 mm | ≈ 29,25 mm (+46 %) | ≈ 28,75 mm (+44 %) |

- **`pcb/build_board.py --variante V1|V2|V2-TSSOP [--profundidade D] [--sufixo S]`** gera `kicad/liebling_<v>.kicad_pcb` (+ `.kicad_pro`, `.kicad_dru`, o empilhamento preto fosco/ENIG e os modelos 3D), roda o DRC com paridade (numa cópia, porque a paridade exige o esquema com o mesmo nome; para a V2-TSSOP a cópia leva os campos TSSOP-16 do U4/U5) e escreve `build/posicionamento_<v>.json` e `.svg`. **`--busca`** acha a menor profundidade que empacota. **`--explora`** testou 24 posições e giros do RP2350A na V1.
- **Tamanho mínimo da V2:** achado **31,25 mm (SOIC-16)** e **30,75 mm (TSSOP-16)**, com folga de 0,25 mm; o D4 estimou 30,0 e 28,5. **A causa:** o pátio do RP2350A (8,29 mm) dita a profundidade da tira de componentes; **o TSSOP só economiza 0,5 mm**. Com mais folga, `liebling_v2_folgado` e `liebling_v2_tssop_folgado` (72 × 33,5 mm): desacopladores do U1 a 3,3 mm em média (contra 4,7 mm nas mínimas).
- **O que se resolveu (E4):** na V1 os **27 Ω do USB e o Rd do CC ficam a 2 a 3 mm dos pads do plugue**; RP2350A e cristal a 6,3 mm; desacopladores a 4,2 mm em média (máx. 6,4). **O que não:** na V2 os 27 Ω ficam a 8,8 e 9,8 mm do plugue (a legenda "GAIN dB", a barra de ganho e a linha dourada ocupam a frente do plugue); desacopladores a 4,7 mm em média (máx. 7,7).

## E4b.2 Modelos 3D e renders

- **Baixados da EasyEDA por código LCSC** (`pcb/baixa_modelos.py`, 5 pedidos a 20 s, sem 403): **TS-1187A (C318884), plugue GCT (C5183853), microfone (C36405960), RP2350A (C42411118) e indutor (C42411119)**; `pcb/modelos_kicad.py` põe cada um no referencial do footprint pelo encaixe dos pads (erro 0,00 a 0,125 mm). Pasta `minimic/pcb/modelos/` fora do git (`minimic/pcb/.gitignore`). Os outros vêm da biblioteca do KiCad; **nenhuma peça virou caixa**.
- **`pcb/renders.py <v>`** gera, com `kicad-cli pcb render` (preto fosco, ENIG, fundo preto), `build/<v>_cima.png`, `_baixo.png`, `_perspectiva.png`, `_perspectiva_baixo.png`, e exporta `liebling_<v>.step` e `.glb`. **O TS-1187A aparece nos renders.** Para `v1`, `v2`, `v2_tssop`, `v2_folgado` e `v2_tssop_folgado`.
- **CPL e BOM provisórios por variante:** `pcb/cpl_jlc.py <v>`, em `build/liebling_<v>_cpl_provisorio.csv` e `_bom_provisoria.csv` (erro de encaixe ≤ 0,40 mm; TSSOP-16 do ULN2003A **C126289 Extended**, pads da EasyEDA confirmados).
- `pcb/check_distancias.py <v>` imprime as distâncias de desacopladores, cristal e 27 Ω.

## E4b.3 Riscos

Ver `POSICIONAMENTO.md` §5-6: desacopladores a 4 a 8 mm dos pinos; ponto do indutor L1; V1 com 70 peças de até 1,75 mm embaixo; V2 com alavanca +45 %; abas do GCT em y = 2,3 (o envelope tem 2,1); marca ENIG e silkscreen só na E5.

## E4b — Perguntas para o design

1. **V1, V2 ou V2-TSSOP?** A V2-TSSOP é a menor de uma face (72 × 30,75, +US$ 0,26 por placa); a V1 é a menor e a mais forte, com duas faces (+≈ US$ 34 por pedido). A V2 pede novo estudo de alavanca.
2. **Linha dourada na V2:** pode ser aberta junto do RP2350A (≈ 1 mm de profundidade)?
3. **Legenda "GAIN dB" (y 4,1 a 5,3):** pode sair da frente do plugue para os 27 Ω ficarem a ≈ 3 mm do GCT na V2?
4. **Envelope:** abas do GCT em y = 2,3 e pads das fileiras a ±0,125 mm do centro.
5. **V1:** a face de baixo (SOIC de 1,75 mm) pode tocar o celular, a espuma ou a capinha?

**O roteamento só começa quando o J pedir.**

---

# E4c — V1 escolhida: ajustes de posicionamento pedidos pelo D5, sem rotear

**Atende:** SPEC §10 item 25 (V1), `FIT_CHECK.md` D5, `pcb_envelope.json` v4, `arte_d5.json`, `d5_resultados.json`. **Data:** 28 nov 2026. **Nada foi roteado, comprado nem cotado.** Só a V1 foi regenerada; V2 e V2-TSSOP ficam arquivadas. Os números e o que não coube estão em **`POSICIONAMENTO.md`, seção 0**.

- **(1) Flash U2** fora da faixa de flexão: agora em (28,0; 16,0). **U3 e U6** (SOT-23) a **11,6 e 12,3 mm** do canto de máxima tensão do plugue (eram 3,5 e 8,0), em (52,3; 3,0) e (52,3; 7,6) na face de baixo. **Custo:** o ESD fica a 15,6 mm dos pads D+/D− do plugue.
- **(2) Luva:** margem de 0,55 mm adicionada na face de baixo (x < 13,85 e x > 58,15 sem peça): **C104 e C117 em x ≥ 14,0**; todas as peças de baixo a ≥ 0,57 mm da linha da luva (a mais próxima, U1, que passou de x = 17,6 para 18,0).
- **(3)** folga entre pátios **0,260 mm** (≥ 0,25), **27 Ω do USB a 2,1 e 2,8 mm do plugue**, RP2350A ↔ cristal 6,3 mm, desacopladores a 4,2 mm em média (máx. 6,4): iguais ao E4b.
- **(4)** pads reais do TS-1187A (x 13,6-20,6 e 51,4-58,4, y 4,75-9,25): 0,30 mm da luva, **0,17 mm do pad ao `+42`**, 0,23 mm do LED M10 à marca ENIG.
- **(5) DRC: 0 erros e 0 avisos de posicionamento (231 ligações sem trilha), paridade 0.** Regerados: CPL e BOM provisórios, renders 3D (topo, fundo, 2 perspectivas), `liebling_v1.step`/`.glb`, `posicionamento_v1.svg`. Novo `pcb/check_folgas_v1.py` confere luva, flexão, canto do plugue, pads reais e serigrafia.

## E4c — Perguntas para o design

1. O **ESD (U6) a 15,6 mm** dos pads do plugue é aceitável para ficar ≥ 10 mm do canto de máxima tensão, ou prefere o ESD perto do conector e a tensão cuidada com o cobre sólido?
2. O **flash a ≈ 10 mm do RP2350A** (antes ≈ 9) tem algum problema para a faixa de flexão ou só para o roteamento (E5)?
3. Posso seguir para o roteamento quando o J pedir, com a V1 como está?

**O roteamento só começa quando o J pedir.**
