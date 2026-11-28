# Liebling (Batschauer) — Fechamento da Fase 1 (28 nov 2026)

Autor: sessão do Code com os agentes `mic-eletronica`, `mic-design` e o firmware (`mic-firmware`, rodado como agente genérico).
Destino: o J, para voltar ao Chat e pesquisar mais do conceito antes de continuar. **Nada foi comprado, cotado em portal ou roteado.**

## 1. Onde estamos em uma página

- **Produto:** microfone USB-C estéreo de uma placa só, plug and play no celular, ganho por 2 botões com barra de 15 LEDs brancos, medidor de nível de 11 LEDs + SAT azul. Sem case. Marca em ENIG.
- **Versão fechada: A, variante V1.** Placa **72 × 22 × 1,0 mm**, máscara preta fosca, ENIG, **duas faces** (interface na frente, eletrônica atrás), plugue GCT USB4155-03-C no centro do lado maior, 2 × IM72D128VV01 (PDM) nas pontas sob luvas de espuma, **RP2350A** a 153,6 MHz, UAC2 24 bits/48 kHz, 150 mA declarados.
- **Etapas feitas:** conceito (SPEC R3MIC), peças (E1/E2/E1b/E1c), esquema (E3, ERC 0/0), posicionamento V1 (E4/E4b/E4c, DRC 0/0, **portão P aprovado**), contorno e mecânica (D1/D1b/D4/D5), arte e acabamento (D3/D6, **opção C escolhida**), firmware (F1 a F3: compila, DSP provado bit a bit no PC).
- **Não feito, de propósito:** roteamento (o J só pede explicitamente), arte final dentro da placa (E5), Gerbers/BOM/CPL de fabricação, qualquer compra (Fase 2).

## 2. Decisões do J (resumo; texto completo na SPEC §10)

| Tema | Decisão |
|---|---|
| Versões | só a A; B (eletreto Ø9,7) e C (diafragma grande Ø16) **congeladas**; PUI AOM-6738P-R descartada |
| Chip | RP2350A, 153,6 MHz (2,4 % acima de 150), cristal ABM8-272-T3 |
| Placa | 72 × 22 × 1,0 mm; plugue GCT (12,5 mm de saliência, placa a ≈ 6 mm do celular); 3 N de sobrevivência na ponta aceitos; cobre sólido de GND |
| Faces | **V1: duas faces** (≈ +US$ 34 por pedido); V2 (72 × 31,25) e V2-TSSOP arquivadas |
| Layout | plugue em cima; **barra de ganho + botões logo abaixo**; marca no meio; **medidor embaixo**; marca toda em ENIG: "Liebling" e "BATSCHAUER.AUDIO" |
| LEDs | medidor com brilho médio e igual entre cores (≈ 45 mcd); barra de ganho branca com metade do brilho; SAT azul 0805 sem frase de aviso; 5 V com 2 × ULN2003A |
| Ganho | 0 a +42 dB em passos de 1,5 dB; último valor guardado; mudo de 50 ms no arranque (também na barra de ganho) |
| Firmware | pico por amostra, pico-sdk, UAC2, descritor 150 mA, `PDM_SLOT0_IS_LEFT = 0` (L = MK1, R = MK2), charlieplex a 25 % |
| Compra | nada antes de o J validar versão final e orçamento (Fase 2) |
| Acabamento | **opção C** (D6) |
| Roteamento | **só quando o J pedir** (também na memória do projeto) |

## 3. Números que importam

- **Peças:** 102 (32 em cima, 70 embaixo, mais 6 pontos de teste); 30 tipos (9 Extended, 21 Basic).
- **Corrente:** pior caso 92,3 mA, realista ≈ 43 mA, limite declarado 150 mA.
- **CPU (estimativa por contagem de instruções, sem hardware):** folga ≈ 73 % (núcleo 1) e ≈ 66 % (núcleo 0).
- **Graves:** −3 dB em ≈ 11,7 Hz com o sensor; −0,32 dB em 41 Hz (E1 do bayan); ondulação ≤ 0,155 dB até 16 kHz.
- **Mecânica:** massa ≈ 6,3 g; com cobre sólido, 94 MPa com 2 N na ponta (placa lisa: 161 MPa); trinca a ≈ 2,9 N na ponta lisa ou ≈ 4,9 N com o cobre.
- **Custo por placa montada (conta, sem cotação):** 10 un. ≈ US$ 24 a 29 (35 a 43 por consignação) mais ≈ 3,4 das duas faces; 100 un. ≈ 12 a 13; 500 un. ≈ 9 a 10. **O alvo de ≤ US$ 10 a 100 un. da SPEC não fecha.**

## 4. Riscos e incertezas (o que pesquisar ou provar)

1. **IM72D128VV01 sem estoque** na JLCPCB/LCSC; só Global Sourcing ou consignação (prazo e custo ≈ +US$ 0,6 a 15 por placa conforme o lote). Plano B: V01 (queda em 20 Hz em vez de 11 Hz). Sem a VV01, a meta de −3 dB em ≤ 15 Hz não fecha.
2. **UAC2 em celulares:** o suporte do Android (e do iPhone USB-C) a UAC2 de 24 bits **não foi verificado em aparelho**; só se prova na Fase 2. O firmware já tem as duas ideias (UAC1/UAC2) documentadas.
3. **150 mA no iPhone:** o limite de corrente de acessório não foi conferido.
4. **Plugue GCT:** só aceita até 1,0 mm; estoque 165 na JLCPCB (faltam 335 para 500 placas); "gabarito, dificuldade alta"; Standard apenas; furos oblongos de 0,5 mm podem ser recusados; retenção das abas (25 N por aba) é **suposta**.
5. **ESD a 15,6 mm** dos pads do plugue (menos proteção que perto do conector); flash a ≈ 10 mm do RP2350A (só roteamento).
6. **RP2350A:** stepping desconhecido (A2, A3, A4; a errata E9 é do A2); indutor L1 polarizado, orientação a copiar do layout de referência da Raspberry Pi.
7. **PDM no PIO:** o dado chega 130 ns depois da borda contra tDV ≤ 100 ns do sensor (margem a confirmar no chip); consumo e ciclos reais só com hardware.
8. **Luva de espuma:** retenção estimada ≈ 1,4 N; a JLCPCB não monta peça macia (luva e colar de silicone são peças soltas, fornecedor a definir); folga ao botão 0,30 mm no pior caso.
9. **SAT:** o limiar do sensor (−4,6 dBFS) é uma constante a calibrar com alto-falante a 128 dB SPL.
10. **Posicionamento:** folga mínima entre pátios de 0,26 mm (apertado); tolerância de espessura da placa (± 0,1 mm padrão contra 0,8 a 1,0 do plugue).

## 5. Perguntas de conceito para o Chat pesquisar (sugestão)

- **Mercado e posição:** concorrentes de microfone USB-C para celular (preço, SNR, estéreo, medidor); vale a promessa "qualidade de estúdio" ou "o melhor para bayan no celular"?
- **Sensor:** o IM72D128 continua o melhor para graves de bayan a este preço? E um estéreo AB fixo de 59 mm basta, ou vale um padrão cardioide (dois sensores em linha)? Ruído do sensor contra o ruído de uma sala doméstica (30 a 40 dB(A)).
- **Compatibilidade:** quais celulares/versões aceitam UAC2 de 24 bits sem driver; apps de gravação que desligam o processamento do sistema (Android "UNPROCESSED", iOS modo de medição).
- **Custo:** como baixar de US$ 12 a 13 a 100 un. (uma face só? plugue mais barato? menos LEDs?) e que preço de venda sustenta.
- **Mecânica:** o "queixo" a 6 mm do celular aguenta uso em pau de selfie? Alternativas de plugue para placa de 1,6 mm; cabo curto em vez de placa rígida.
- **Regulatório:** CE/FCC/UKCA e RoHS para um produto USB vendido (a placa tem rádio? não, mas tem clock a 153,6 MHz e o USB).
- **Marca:** BATSCHAUER.AUDIO e "Liebling" (verificar nomes e domínios).

## 6. Mapa de arquivos (a partir de `minimic/`)

| O que | Onde |
|---|---|
| Conceito e decisões | `SPEC.md` (bloco R3MIC no topo; decisões em §10 itens 13 a 27) |
| Relatórios | `ELETRONICA.md` (E1 a E4c), `POWER.md`, `FIRMWARE.md` (F1 a F3), `FIT_CHECK.md` (D1 a D6), `POSICIONAMENTO.md`, `FORNECIMENTO.md` |
| Esquema e placa (KiCad) | `pcb/kicad/liebling.kicad_sch` (+ folhas P/U/M/L), `pcb/kicad/liebling_v1.kicad_pcb` e `.kicad_pro` |
| Contrato do contorno e da arte | `design/pcb_envelope.json` (v4), `design/arte_d6_C.json` (acabamento escolhido), `design/arte_d5.json` |
| Pinos | `pcb/PINOS.md` |
| Firmware | `firmware/liebling/` (CMake/pico-sdk), `firmware/sim/` (simulação e provas) |
| Provisórios de fabricação | `pcb/build/liebling_v1_cpl_provisorio.csv`, `liebling_v1_bom_provisoria.csv`, `liebling_v1.step/.glb` |
| Imagens e páginas | `design/liebling_v1.html`, `design/liebling_v1_posicionamento.html`, `design/liebling_fase1.html`, `design/img/` (acabamento A a D), `pcb/build/*.png` |
| Prompt histórico para o Code | `PROMPT-R3MIC.md` |

Máquina do J: toolchains portáteis em `C:\Users\julia\pico\` (pico-sdk 2.3.1, Arm GNU 14.2, CMake, Ninja, picotool, MinGW-w64, ≈ 2,5 GB); modelos STEP da EasyEDA em `pcb/modelos/` (fora do git).

## 7. Como retomar

1. Mudanças de conceito: o Chat edita a `SPEC.md` (nova revisão RnMIC com "Mudanças desde a versão anterior"); o Code não edita a SPEC.
2. Para continuar o projeto sem mudar o conceito: **E5** coloca a arte da opção C na placa e cria as zonas de cobre; só depois, **se o J pedir explicitamente**, o agente `roteamento` roteia (critério: DRC 0 erros e 0 avisos, 0 ligações faltando, paridade 0, GND sólido, sem trilha abaixo da mínima).
3. **Fase 2 (compras)** só depois de o J validar a versão final e o orçamento: pedir os orçamentos (lista em `FORNECIMENTO.md`: Global Sourcing do VV01 e do GCT, luva e colar), pedir foto da marcação do RP2350A, gravar o UF2 (BOOTSEL ou SWD), calibrar o SAT, testar em celulares.
4. As memórias do projeto no Code dizem: responder em português; commit/PR/merge sem pedir; **nunca rotear o Liebling antes de o J pedir**.

## 8. Linha para o Chat

"Liebling V1 fechada na Fase 1: SPEC R3MIC atendida até o portão P aprovado, acabamento opção C, firmware compilando, nada roteado e nada comprado; riscos principais: VV01 sem estoque, UAC2 não verificado em celular, plugue GCT limitado a 1,0 mm, custo ≈ US$ 12 a 13 a 100 un.; ver `minimic/FECHAMENTO.md`."
