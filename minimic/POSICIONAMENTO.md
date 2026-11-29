# Liebling — Posicionamento R4MIC (portão P, 29 nov 2026)

**O posicionamento do caso base R4MIC está no relatório `FIT_CHECK.md`, seção D7 (no topo), e nos arquivos `pcb/kicad_r4/liebling_r4.kicad_pcb`, `pcb/build/r4/posicionamento_r4.svg` e `design/pcb_envelope_v5.json`.** As seções abaixo são as da V1 (R3MIC), congeladas. **Portão P: aprovação do J pendente; nada foi roteado.**

Resumo: placa 72 × 22 × 1,0 mm com chanfros de 3,5; **MC1/MC2 (Primo)** nos eixos (6,5; 11,5) e (65,5; 11,5), **MK1/MK2 (IM72D128V01)** com porta em (6,5; 3,6) e (65,5; 3,6), recorte Ø6 atrás de cada cápsula; **U7 (TLV320ADC5120)** em (36; 12) na face de baixo; 135 pegadas colocadas (34 em cima, 95 embaixo, 6 pontos de teste), DRC sem violações e paridade 0 (287 ligações por fazer), folga mínima de pátios 0,26 mm.

---

# Liebling (Batschauer) — Posicionamento (E4b, portão P), R3MIC

**Atende:** SPEC **R3MIC** §10 itens 13 a 24; `design/pcb_envelope.json` **v3** e `design/arte_d4.json` (D4: plugue no centro, barra de ganho e botões em y = 7,0, marca no meio, medidor em y = 17,2). **Data:** 28 nov 2026.
**Autor:** agente `mic-eletronica`. **NADA foi roteado, comprado, cotado em portal ou commitado.** Convenção: **ficha** (datasheet/desenho), **loja** (JLCPCB/LCSC), **conta** (cálculo meu).
Este arquivo **substitui** o da E4 (a placa única de duas faces com o layout D3). O que a E4 achou continua valendo (RP2350A, ULN2003A e flash não cabem numa face só com a interface na frente; a numeração dos pads do IM72D128 está certa).

> **O roteamento só começa quando o J pedir. O portão P espera o "aprovado" do J** sobre o posicionamento da V1 (seção 0).

## 0. E4c: V1 escolhida, ajustes pedidos pelo D5 (28 nov)

**Decisão do J: V1** (72 × 22 mm, interface na frente, todo o resto atrás, duas faces). V2 e V2-TSSOP ficam **arquivadas** (os arquivos `liebling_v2*`, `build/*v2*` não foram regenerados). **Nada foi roteado.** Regerado só o V1: `kicad/liebling_v1.kicad_pcb`, `build/liebling_v1_cpl_provisorio.csv`, `liebling_v1_bom_provisoria.csv`, `v1_cima.png`, `v1_baixo.png`, `v1_perspectiva.png`, `v1_perspectiva_baixo.png`, `liebling_v1.step`, `liebling_v1.glb`, `posicionamento_v1.svg` e `posicionamento_v1.json`. Obstáculos de serigrafia e marca agora de **`design/arte_d5.json`** (números do ganho em y = 10,0, "Liebling" 0,3 mm abaixo) e pads reais do TS-1187A (**x 13,6 a 20,6 e 51,4 a 58,4, y 4,75 a 9,25**, que são os do footprint desde a E3).

| Pedido do D5 | Antes (E4b) | Agora (E4c) | Fica |
|---|---|---|---|
| **(1) Flash U2 fora da faixa de flexão** (x 22-50, y 0-12) | U2 em (27; 7,75), **dentro** da faixa | **U2 em (28,0; 16,0)**, pátio x 24,3 a 31,7, y 13,3 a 18,9: **fora** (a regra de peça da zona de flexão agora vale também para ele) | o flash fica a ≈ 10 mm do RP2350A (a E4b tinha ≈ 9): QSPI de ≈ 8 a 12 mm; C112 a 1,8 mm |
| **(1) U3 (LDO) e U6 (ESD) longe do canto de máxima tensão do plugue** (cantos de baixo da zona de pads, (31,3; 3,5) e (40,7; 3,5)) | U6 (43,9; 2,11) e U3 (48,5; 2,11): **3,5 e 8,0 mm** do canto | **U6 em (52,3; 3,0) e U3 em (52,3; 7,6)**: **11,6 e 12,3 mm** do canto (≥ 10 mm), x > 50 (fora da faixa de flexão) | o ESD fica a **15,6 mm** dos pads A6/A7 do plugue e o LDO a 19,4 mm (só VBUS): o ESD perde proximidade ao conector para ganhar distância do ponto de maior tensão |
| **(2) C104 e C117 fora da borda da luva** (x ≥ 13,85) | a 0,24 mm no pior caso | **margem de 0,55 mm adicionada à luva na face de baixo** (x < 13,85 e x > 58,15 sem peça): C117 e C104 passam de x 13,54 para ≥ 14,0; **todas as peças de baixo a ≥ 0,57 mm da linha de 13,3/58,7** (a mais perto: U1, 0,57 mm; C301 0,69; C305 0,70; C117 0,71) | **U1 foi de x = 17,6 para 18,0** (pátio a 13,855) |
| **(3) Folga de 0,25 mm entre pátios** | 0,257 mm | **0,260 mm** (fora os pares fixos do envelope) | |
| **(3) 27 Ω do USB perto do GCT** | 2,1 e 2,8 mm | **2,1 (R202) e 2,8 mm (R203)**; Rd do CC (R201) a 1,9 mm | |
| **(3) RP2350A e cristal juntos** | 6,3 mm | **6,3 mm** (Y1 em (18,85; 19,2), girado 180°) | |
| **(3) Desacopladores junto aos pinos** | máx. 6,4, média 4,2 mm | **máx. 6,4, média 4,2 mm** (C105 e C109 a 6,3 e 6,4 mm; C101-C104 a 1,5 a 3,1 mm) | |
| **(4) TS-1187A com o pad real** | — | pads 13,6-20,6 e 51,4-58,4 × 4,75-9,25; **0,30 mm** do pad à linha da luva (13,3 e 58,7); **0,17 mm** do pad 3 do botão da direita ao texto `+42`; **0,23 mm** do pad do LED M10 à marca "BATSCHAUER.AUDIO" em ENIG; textos de dBFS a 0,22 mm dos pads M1, M10, M12 | iguais aos do D5 |
| **(5) DRC / paridade** | 0 / 0 | **DRC: 0 erros, 0 avisos de posicionamento** (só as 231 ligações sem trilha); **paridade 0** | |

**Posições finais das peças grandes (face de baixo):** U1 (18,0; 13,0) rot 180°; U2 (28,0; 16,0); U4 (35,75; 16,25); U5 (54,0; 16,0); Y1 (18,85; 19,2) rot 180°; L1 (16,4; 7,55); U6 (52,3; 3,0); U3 (52,3; 7,6). Os 62 passivos e os 6 pontos de teste em `build/posicionamento_v1.json`.

**O que não coube / o que sobra:**
- **O ESD (U6) fica longe do plugue (15,6 mm).** Não há lugar a menos de ≈ 10 mm do canto de tensão que ao mesmo tempo seja a ≤ 10 mm dos pads A6/A7 sem entrar na zona do plugue (y 0-3,5), na faixa de flexão ou sob a luva; o que se ganha em tensão se perde em proteção contra descarga: pergunta E4c-1 abaixo.
- **O flash passa a ≈ 10 mm do RP2350A**, 1 mm a mais; QSPI a 133 MHz com 2 camadas e GND sólido aceita, mas o roteamento deve ser curto e sem vias.
- **U3 e U6 ficam embaixo do botão da direita** (x 51 a 56, face de baixo): só a face de baixo, sem conflito de pads, mas **a 2,3 mm da luva** (≥ 0,57 mm de folga com a margem nova).

## 1. As três variantes, lado a lado (E4b, arquivadas; a V1 vale com os números da seção 0)

`minimic/pcb/build_board.py --variante V1|V2|V2-TSSOP` (KiCad 10 python) gera cada placa a partir do esquema da E3 e do envelope v3. As posições da interface vêm do envelope; as peças livres foram posicionadas por busca (grade de 0,05 mm, folga entre pátios **≥ 0,25 mm**, bordas a ≥ 0,3 mm).

| | **V1** (interface na frente, resto atrás) | **V2** (tudo na frente, ULN2003A SOIC-16) | **V2-TSSOP** (ULN2003A em TSSOP-16) |
|---|---|---|---|
| **Tamanho** | **72 × 22 mm** | **72 × 31,25 mm** (mínimo que coube) | **72 × 30,75 mm** (mínimo que coube) |
| **Área da placa** (com chanfros) | **1 573 mm²** | **2 239 mm²** (+42 %) | **2 203 mm²** (+40 %) |
| Estimativa do D4 (para comparar) | 22,0 | 30,0 (justo) / 30,5 (folgado) | 28,5 / 29,0 |
| **Arquivos** | `kicad/liebling_v1.kicad_pcb` | `kicad/liebling_v2.kicad_pcb` | `kicad/liebling_v2_tssop.kicad_pcb` |
| Versões com mais folga | — | `liebling_v2_folgado` (72 × 33,5 mm) | `liebling_v2_tssop_folgado` (72 × 33,5 mm) |
| **Peças em cada face** (a montar; + 6 pontos de teste) | **cima 32** (plugue, 2 microfones, 27 LEDs, 2 botões); **baixo 70** (+ 6 pontos de teste) | **cima 102**, baixo 0 (+ 6 pontos de teste em cima) | **cima 102**, baixo 0 (+ 6 pontos de teste em cima) |
| **Faces montadas pela JLCPCB** | **duas** | **uma** | **uma** |
| **DRC** (`kicad-cli pcb drc`, todas as severidades) | **0 erros, 0 avisos** de posicionamento; só **231 ligações não roteadas** (esperado) | idem | idem |
| **Paridade com o esquema** | **0** | **0** | **0** (esquema da variante: U4/U5 TSSOP-16) |
| **Folga mínima entre pátios** (fora os pares fixos do próprio envelope) | **0,257 mm** | **0,272 mm** | **0,260 mm** |
| Desacopladores do U1 (distância no plano, pino ↔ capacitor) | máx. **6,4**, média **4,2 mm** | máx. **7,7**, média **4,7 mm** | máx. **7,7**, média **4,7 mm** |
| RP2350A ↔ cristal | **6,3 mm** | 6,8 mm | 6,6 mm |
| 27 Ω do USB ↔ pads do plugue | **2,1 e 2,8 mm** (resolvido) | 8,8 e 9,8 mm | 8,8 e 9,8 mm |
| **Custo extra de montagem** (loja, ajuda "PCB assembly price", 28 nov) | **+US$ 25,56 de preparação + 8,21 de estêncil por pedido** (duas faces) ≈ **+US$ 34 por pedido** (+3,4 por placa a 10 un.; +0,34 a 100 un.) | nenhum (uma face) | nenhum na montagem; ULN2003A TSSOP-16 **C126289, Extended**, US$ 0,2413 (50 un.) contra 0,1103 do SOIC-16 C7512 Basic: **+US$ 0,26 por placa** (conta); mesmo número de tipos, então sem taxa de tipo a mais na Standard |
| **Preço do PCB** | a mesma faixa de preço que as outras: as três cabem em 100 × 100 mm (conferir na cotação; estimativa) | idem | idem |
| **Risco mecânico** (braço do empurrão na borda livre, conta com a convenção do D4: profundidade − 2 mm) | **≈ 20 mm** (referência) | **≈ 29,25 mm (+46 %)**: a força em cada aba do GCT sobe na mesma proporção (do D4: 16,6 N para ≈ 24 N com 2 N na borda) | **≈ 28,75 mm (+44 %)** |
| Modelos 3D, renders, STEP/GLB | `build/v1_*.png`, `liebling_v1.step/.glb` | `build/v2_*.png`, `liebling_v2.step/.glb` | `build/v2_tssop_*.png`, `liebling_v2_tssop.step/.glb` |

### O que a comparação diz

- **O tamanho mínimo da V2 é ditado pelo RP2350A**, não pelo ULN2003A: o pátio dele é 8,29 × 8,29 mm e a tira abaixo da linha dourada (y = 21,45) pede 8,29 + 2 × 0,25 + 0,3 de borda + 0,45 de margem da linha. **Trocar o ULN2003A por TSSOP-16 só economiza 0,5 mm (31,25 para 30,75)**, não os 1,5 mm estimados no D4; o D4 usou outra folga e o empacotador dele era mais otimista. Se o J abrir a linha dourada junto do U1 (ou a subir), a V2 pode perder ≈ 1 mm.
- **V1 é a única que cabe em 72 × 22.** Custo: **duas faces na JLCPCB** (≈ +US$ 34 por pedido) e todas as 70 peças livres na face de baixo (passivos a 4 a 6 mm dos pinos).
- **V2 e V2-TSSOP** montam numa face só, mas a **placa cresce 40 %** e a alavanca do plugue piora em ≈ 45 % (risco: a flexão e a retenção do plugue pedem novo estudo de alavanca; não fiz). Com a placa de 1,0 mm e os 3 N de sobrevivência aceitos, o design decide se isso é tolerável.
- **Mais folga na V2 (72 × 33,5 mm):** os desacopladores do U1 ficam a 3,3 mm em média (máx. 6,5): `liebling_v2_folgado` e `liebling_v2_tssop_folgado`.

## 2. O que foi posicionado

**Interface (do envelope v3, igual nas três):** J1 GCT em (36; 0), 12,5 mm para fora; MK1 (L) em (6,5; 11) e MK2 (R) em (65,5; 11), girados ±90° (corpo de 4 mm em x, pads para o centro); **barra de ganho G1-G15** em y = 7,0 (x = 22 a 50, passo 2,0, 0603 a 90°); **TS-1187A** em (17,1; 7,0) e (54,9; 7,0); **medidor M1-M12** em y = 17,2 (x = 15,925 a 56,075); textos e marcas de `arte_d4.json` e a linha dourada a 0,55 mm da borda como obstáculos (peças ≥ 0,3 mm de qualquer um).

**V1 (face de baixo; posições da E4b, ajustadas na E4c, seção 0):** U1 RP2350A em **(18,0; 13,0), girado 180°** (fora da zona de flexão em x, para os capacitores do lado dos pinos VREG/QSPI caberem em y < 12; a busca de 24 posições pelo melhor resultado de desacoplamento escolheu esta), 2 × ULN2003A, flash, cristal, indutor, ESD e LDO, e **todos os passivos**. Os 27 Ω e o CC de 5,1 kΩ ficam **a 2 a 3 mm dos pads do plugue** (logo abaixo da zona de 3,5 mm do plugue), resolvido. **ESD a 7,2 mm; LDO a 14,8 mm do plugue** (só VBUS).

**V2 / V2-TSSOP (face de cima):** a **tira abaixo de y = 22** leva o U1 (centro), o flash, o cristal, o indutor, os 2 ULN2003A e os passivos de apoio ao redor; o resto dos passivos ocupa as bolsas livres entre a arte. **Os 27 Ω ficam a 8,8 e 9,8 mm do plugue**, **não** a 2 mm: a zona do plugue, a legenda **"GAIN dB" (y 4,1 a 5,3)**, a barra de ganho (y 5,8 a 8,2) e a linha dourada não deixam nenhum lugar a menos de ≈ 8 mm dos pads (pergunta 3).

**Regras (iguais às da E4):** largura mínima 0,15 / padrão 0,2; potência 0,4; via 0,6/0,3; folga 0,15; cobre à borda 0,2 na regra (os pads B do GCT estão a 0,20 mm da borda); zonas de GND sólido declaradas em F.Cu e B.Cu, sem pour; áreas de regra: luvas (x < 13,3 e x > 58,7, y 0 a 23,2: **na V2 a tira abaixo de y = 23,2 fica fora da luva**), zona do plugue (y 0 a 3,5), FLEX_COPPER (x 22-50, y 0-12: sem capacitor nem cristal), sem via em y 2,5 a 8 e x 28 a 44, furos acústicos.

## 3. Modelos 3D e renders

- **Modelos baixados da EasyEDA pelo código LCSC** (5 pedidos, 20 s de intervalo, sem 403; STEP em `minimic/pcb/modelos/`, que fica fora do git): **TS-1187A (C318884, 1,5 MB; aparece nos renders, com a carcaça e o êmbolo)**, **plugue GCT USB4155 (C5183853)**, **microfone IM72D128VV01 (C36405960)**, **RP2350A (C42411118; o KiCad não tem o QFN-60)** e o **indutor AOTA (C42411119)**. Cada STEP foi posto no referencial do footprint pelo encaixe dos pads da EasyEDA nos do KiCad (erro 0,00 a 0,125 mm; `modelos_kicad.py`). Os demais (SOIC, TSSOP, SOT-23, cristal, LEDs, 0402/0603) usam os modelos da biblioteca do KiCad. **Nenhuma peça virou caixa**; os pontos de teste não têm modelo (só o pad).
- **Renders (kicad-cli `pcb render`, máscara preta fosca e acabamento ENIG do empilhamento, fundo preto):** `build/<v>_cima.png`, `<v>_baixo.png`, `<v>_perspectiva.png`, `<v>_perspectiva_baixo.png` para `v1`, `v2`, `v2_tssop`, `v2_folgado` e `v2_tssop_folgado`. **STEP e GLB** de cada placa (`build/liebling_<v>.step`, `.glb`, 15 e 7 MB).
- **SVG de posicionamento** (pátios, pads, zonas, textos da arte): `build/posicionamento_<v>.svg`. A marca em ENIG e a serigrafia ainda não estão no 3D (D4 → E5).

## 4. CPL e BOM provisórios (por variante)

`build/liebling_<v>_cpl_provisorio.csv` e `liebling_<v>_bom_provisoria.csv` (102 peças, 31 tipos), pelo encaixe dos pads da EasyEDA (`cpl_jlc.py <v>`; erro máximo ≤ 0,40 mm; passivos simétricos pela origem do KiCad). A numeração do IM72D128VV01 foi **confirmada** (erro 0,00 mm, giro 270° em MK1 e 90° em MK2) e o footprint do GCT, **corrigido na E4** (fileiras A e B); o TSSOP-16 do ULN2003A (C126289) também encaixa. **Provisórios:** mudam com o roteamento.

## 5. O que mudou de risco desde a E4

| Risco | E4 | E4b |
|---|---|---|
| Face única | não cabia (U1, U4, U5) | **cabe na V2 e na V2-TSSOP**, ao custo de **+8,75 a +11,5 mm de profundidade**; V1 mantém as duas faces |
| 27 Ω perto do plugue | a 9 a 11 mm | **V1: 2 a 3 mm (resolvido)**; V2: 9 a 10 mm (a legenda "GAIN dB" e a barra de ganho ocupam a frente do plugue) |
| Cristal ↔ RP2350A | 6 mm | 6,3 (V1) a 6,8 mm (V2); aceitável, não ideal (o guia pede o cristal junto do chip) |
| Desacopladores | alguns atrás dos pinos, em outra face (via) | **na mesma face**, mas a 4 a 6 mm (média) dos pinos; **o mais crítico (pino com margem de 2 mm) fica a 6,4 a 7,7 mm** |
| Alavanca / flexão | placa de 72 × 22 | **V2: braço +45 %**; V1 igual |
| Montagem | duas faces (+≈ US$ 34) | V1 igual; V2/V2-TSSOP **uma face** |
| Modelo 3D | sem modelos | **com modelos** (TS-1187A incluído) |

## 6. Riscos que ficam

1. **Todos os desacopladores a 4 a 8 mm** dos pinos: com 2 camadas e GND sólido o laço é maior que o do guia da Raspberry Pi (≈ 1 a 2 mm no layout de referência); pode ser necessário trocar a face de alguns na E5 ou ganhar profundidade (V2 folgado: média 3,3 mm).
2. **Indutor L1:** orientação do ponto a copiar do layout de referência da Raspberry Pi (a figura do guia não foi lida).
3. **V1:** 70 peças na face de baixo com 1,75 mm de altura (SOIC); a luva de espuma e a face de baixo encostam em quê? (a luva só cobre x < 13,3 e x > 58,7).
4. **V2:** a linha dourada a 0,55 mm da borda e a faixa FLEX (x 22-50, y 0-12) tiram espaço onde estavam os desacopladores; **flexão e retenção do plugue pioram (+45 % de braço)**.
5. **Plugue:** abas do GCT em y = 2,3 (o envelope ainda tem 2,1) e pads das fileiras a ±0,125 mm do centro.
6. **Marca e silkscreen** (cobre exposto ENIG, textos) ainda não entram no CPL nem no 3D.

## Perguntas para o design

1. **Qual das três?** V1 (72 × 22, duas faces, +≈ US$ 34 por pedido), V2 (72 × 31,25) ou V2-TSSOP (72 × 30,75, +US$ 0,26 por placa). Minha leitura: **a V2-TSSOP é a única de uma face com menos de 31 mm**; a V1 é a menor e a mais forte; a decisão depende do estudo de alavanca da V2 (braço ≈ 28,75 mm).
2. **Linha dourada na V2:** pode ser aberta ou deslocada junto do RP2350A (ganha ≈ 1 mm de profundidade)?
3. **Legenda "GAIN dB" (y 4,1 a 5,3) e a frente do plugue:** pode subir ou mudar de lugar para os 27 Ω do USB ficarem a ≈ 3 mm do GCT na V2?
4. **Abas do plugue em y = 2,3** e fileiras de pads a ±0,125 mm: atualizar o envelope.
5. **V1:** a face de baixo, com SOIC de 1,75 mm, pode tocar o celular, a espuma ou a capinha? Ou preciso limitar a altura (ULN2003A em TSSOP-16 na V1 também: 1,2 mm)?
6. **Marca em ENIG:** nenhuma peça fica a menos de 0,3 mm das caixas da marca; a faixa dourada de 0,55 mm junto da borda na V2 passa a conviver com as peças da tira?

**Perguntas da E4c (V1):**
- **E4c-1.** O ESD a 15,6 mm dos pads do plugue (para ficar a ≥ 10 mm do canto de máxima tensão) é aceitável, ou o ESD volta para perto do conector e a tensão fica por conta do cobre sólido?
- **E4c-2.** O flash a ≈ 10 mm do RP2350A (antes ≈ 9) e fora da faixa de flexão preocupa só o roteamento (E5)?

**O roteamento só começa quando o J pedir.**
