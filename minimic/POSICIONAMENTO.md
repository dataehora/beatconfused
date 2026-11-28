# Liebling (Batschauer) — Posicionamento (E4, portão P), R3MIC

**Atende:** SPEC **R3MIC** §10 itens 13 a 17; `design/pcb_envelope.json` v2.1 e `design/arte_d3.json` (D3). **Data:** 28 nov 2026.
**Autor:** agente `mic-eletronica`. **Nada foi roteado, comprado, cotado em portal ou commitado.** Convenção: **ficha** (datasheet/desenho), **loja** (JLCPCB/LCSC), **conta** (cálculo meu).

> **O portão P espera o "aprovado" do J.** Não há trilha nem cobre derramado na placa; só as peças, o contorno, as zonas declaradas e as regras.

## 1. Resposta curta: cabe?

**Em UMA face só (a de cima), não cabe. Em duas faces, cabe, com DRC limpo.**

| Medida (conta, grade de 0,05 mm, face de cima fora das luvas) | Valor |
|---|---|
| Área livre na face de cima depois do que o design fixa (plugue, microfones, 27 LEDs, 2 botões TS-1187A, textos e marca D3, luvas) | **504 mm²** |
| Área que as peças livres pedem (pátios com 0,2 mm de folga: ULN2003A ×2, RP2350A, flash, cristal, indutor, LDO, ESD, 62 passivos) | **540 mm²** → **faltam ≥ 36 mm²** (e o espaço está em pedaços) |
| **Maior retângulo livre** na face de cima | **25,4 × 4,05 mm** (x 33,3 a 58,7; y 7,4 a 11,45) |
| Pátio do **RP2350A** (QFN-60) | **8,29 × 8,29 mm** (não cabe: o retângulo livre tem 4,05 de altura) |
| Pátio de cada **ULN2003A** (SOIC-16) | **7,49 × 10,49 mm** (não cabe) |
| Tentativa de pôr TUDO em cima (busca automática) | **cabem todas, menos U1, U4 e U5** |

**Os três que faltam são justamente as três peças grandes**; os 62 passivos e as outras ICs cabem em cima. Tirar os botões do caminho **não resolve** (sem SW1 e SW2 o maior retângulo livre sobe só para 25,4 × 4,8 mm; sem SW1 abre-se uma coluna de ≈ 7,4 × 13,7 mm, 0,1 mm mais estreita que o pátio do ULN2003A). Um **botão menor** (por exemplo o ALPS SKRPACE010, 4,2 × 3,2 mm, C139797, Extended, 2,5 mm de altura) devolve ≈ 38 mm² (a área que falta), mas **continua sem abrir um retângulo de 8,3 × 8,3 mm para o RP2350A**: **o botão menor ajuda a área, não a geometria; não basta**.

### Opções (para o J decidir)

| # | Opção | O que muda | Custo/risco |
|---|---|---|---|
| **A** (adotada neste posicionamento) | **Duas faces**: RP2350A, flash, cristal, indutor, 2 ULN2003A e os 15 passivos delas (31 peças) vão à face de baixo; tudo o mais fica em cima | a JLCPCB monta **duas faces na Standard** | **+US$ 25,56 de preparação + US$ 8,21 de estêncil por pedido (loja, ajuda "PCB assembly price", 28 nov)** ≈ +US$ 34 por pedido: +3,4 por placa a 10 un., +0,34 a 100 un. |
| B | Liberar um bloco de ≈ 9 × 9 mm em cima para o U1 (e a coluna de 7,5 × 10,5 para cada ULN) | o design move a barra de ganho, os botões ou a marca D3 | mexe na arte aprovada |
| C | ULN2003A em TSSOP-16 (C126289, Extended, pátio ≈ 7,4 × 5,4 mm) + botão menor | economiza ≈ 60 mm², mas **o U1 continua sem lugar em cima** | +1 tipo Extended; não fecha a face única |
| D | Aumentar o contorno (por exemplo, 72 × 30 mm) | muda a "placa-queixo" e a flexão | só se o J aceitar |

**Recomendo a A**: as peças da face de baixo são só IC grande e passivos de apoio, longe do plugue e dos LEDs.

## 2. O que foi posicionado (`pcb/build_board.py`; KiCad 10 python)

- **Contorno:** 72 × 22 mm (envelope: chanfros 3 mm na frente e 1,5 mm atrás), **espessura 1,0 mm**, 2 camadas.
- **Fixas do envelope** (face de cima): **J1** GCT em (36; 0) (origem na borda; 12,5 mm para fora); **MK1 (L)** em (6,5; 11) girado **+90°** e **MK2 (R)** em (65,5; 11) girado **−90°** (corpo de 4 mm em x, pads voltados ao centro); **M1-M12** (0805) em y = 6,3; **G1-G15** (0603 a 90°) em y = 15,5; **SW1** (17,1; 14,3) e **SW2** (54,9; 14,3) TS-1187A 5,1 × 5,1.
- **Livres:** na face de cima, **U6 (ESD)** (45; 2,11) e **U3 (LDO)** (49,6; 2,11) ao lado do plugue; resistores do medidor, charlieplex, pull-ups e os passivos dos microfones espalhados nas faixas livres; na face de baixo: **U1 (36; 16,4)**, **U4 (17,4; 16,4)**, **U5 (54,8; 16,4)**, **U2 flash (26,6; 17,4)**, **Y1** (42,25; 14,25), **L1** (41,5; 19,75) e 22 passivos (a lista completa em `pcb/build/posicionamento.json`).

### Peças na face de baixo e por quê (31 peças a montar + pontos de teste TP2-TP5)

U1, U4, U5 (não cabem em cima: seção 1); **U2, Y1, L1** (precisam ficar a ≤ 4 mm dos pinos do U1: SPI do flash, XIN/XOUT, VREG_LX); **C101, C102, C105, C106, C107, C112, C113, C114** (desacoplamento e cristal, mesma face do U1); **R102** (série do cristal); **R413-R424** (os 12 resistores de 4,7 kΩ da entrada dos ULN2003A, entre os GPIO e os ULN); **R429** (charlieplex), **R201, R301, C202** (sobrou lugar em baixo). Os outros desacopladores do U1 (C103, C108, C110, C111, C115, C116, C117, R101, R103) ficaram **em cima, logo atrás dos pinos do U1 (0 a 2 mm no plano, com via através da placa)**: a face de baixo ao redor do U1 enche por causa da regra "sem capacitor cerâmico nem cristal em x 22 a 50, y 0 a 12".

## 3. Regras de projeto escritas (`kicad/liebling.kicad_pro` e `.kicad_dru`)

| Item | Valor | Justificativa |
|---|---|---|
| Largura mínima / padrão | 0,15 / **0,2** mm | JLCPCB faz 0,127; 0,15 dá folga; os pads do QFN-60 (0,2 de largura, passo 0,4) pedem 0,15 de folga |
| Folga | **0,15** mm | idem |
| **Potência** (VBUS, +3V3, DVDD_1V1, VREG_AVDD, MIC_VDD) | **0,4** mm | 150 mA declarados; sobra muito |
| **LED** (MA*, MC*) | 0,25 mm | até 6,4 mA |
| USB (D+/D−) | 0,25 mm | FS 12 Mb/s, curto, sem impedância controlada |
| PDM | 0,2 mm | |
| Via | **0,6 / furo 0,3** mm | mínimo da JLCPCB em 2 camadas (furo ≥ 0,3; anel ≥ 0,15) |
| Furo a furo | 0,5 mm | JLCPCB |
| **Cobre à borda** | **0,2** mm na regra do projeto | **os pads da fileira B do plugue GCT ficam a 0,20 mm da borda, pelo desenho do fabricante**; o resto fica a ≥ 0,3 mm porque o posicionamento já respeita 0,3 |
| Zonas de GND sólido | **declaradas em F.Cu e B.Cu** (não derramadas; pour só depois de rotear), conexão térmica, folga 0,15 | padrão do J |
| Áreas de regra (rule areas) | `luva_L` (x < 13,3), `luva_R` (x > 58,7): **sem peça, exceto MK1 e MK2**; `zona_plugue` (x 30,5-41,5, y 0-3,5): só o J1; `FLEX_COPPER` (x 22-50, y 0-12): **sem capacitor nem cristal** nas duas faces; `sem_via_flexao` (x 28-44, y 2,5-8): **sem via**; `furo_acustico_*` (r 0,7 em volta das portas): sem cobre | envelope v2.1 |

## 4. Verificações

| Item | Resultado |
|---|---|
| **DRC** (`kicad-cli pcb drc --schematic-parity`, todas as severidades) | **0 erros; 0 avisos de posicionamento**; só **231 "ligações não conectadas"** (a rede ainda sem trilhas: esperado) |
| **Paridade com o esquema** | **0** diferenças (os 108 símbolos ligados por caminho/uuid; todas as redes iguais) |
| Pátios sem sobreposição; todas as peças a ≥ 0,3 mm da borda (exceto os pads da fileira B do J1) | sim |
| Regras da luva, do plugue, de flexão | sem violação |

## 5. IM72D128VV01: numeração dos pads **confirmada**

O datasheet mostra a vista de baixo (figura 12: porta embaixo, pino 1 em cima à esquerda) e o footprint (figura 13: porta em cima, "Pin1" em baixo à esquerda). Comparei com o **footprint EasyEDA do C36405960** (método do `cpl_jlc.py` da Student V01): os pads 1 a 4 casam **por número, erro de 0,00 mm**, com o footprint da E3 **girado 180°** (a vista de baixo é a imagem espelhada; o footprint do KiCad e o da EasyEDA concordam em que o pino 1 é o mais longe da porta). Então a numeração da E3 está **certa** (CLOCK no pino 3, DATA no 1, SELECT no 4). **Giro no CPL: MK1 = 270°, MK2 = 90°** (a coluna "Rotation" do CPL provisório); no KiCad os dois ficam com +90° e −90° (corpo de 4 mm em x, pads para o centro).

**Correção ao footprint do plugue GCT (a mesma comparação achou o erro):** na E3 a fileira A estava espelhada e deslocada de 0,125 mm. O certo (EasyEDA C5183853, erro 0,00 mm depois da correção, giro 180°): **A1 à esquerda** (x = −2,875 + 0,5(n−1)) e **B1 à direita** (x = 2,875 − 0,5(n−1)), fileiras deslocadas ±0,125 do centro; **abas "SH" em x = ±3,70 e y = 2,30** (o envelope tem y = 2,1). Corrigido em `footprints.py`.

## 6. CPL e BOM provisórios

`pcb/build/liebling_cpl_provisorio.csv` (102 peças, 71 em cima e 31 em baixo) e `liebling_bom_provisoria.csv` (31 tipos). Cada peça com pads da EasyEDA tem posição e giro achados pelo encaixe dos pads (erro máximo 0,40 mm, no LDO; ICs e LEDs ≤ 0,26 mm); os passivos 0402/0603 usam a origem e a orientação do KiCad (simétricos). **Provisórios**: mudam se o J mover algo e depois do roteamento.

## 7. Riscos e pontos fracos do posicionamento

1. **A face de baixo** exige **montagem de duas faces** (+≈ US$ 34 por pedido; seção 1). Se o J não aceitar, é preciso abrir a geometria (opções B ou D).
2. **USB:** os resistores de 27 Ω (R202, R203) ficaram a 9 a 11 mm do U1, em cima (perto do plugue); o guia da Raspberry Pi os quer perto do chip. Para USB Full Speed curto não é crítico, mas **a E5 pode trocar a face deles**.
3. **Desacopladores do U1 na face oposta** (atrás dos pinos, com via): aceitável, mais indutância que na mesma face.
4. **Indutor L1:** **orientação do ponto a copiar do layout de referência da Raspberry Pi** (não consegui ler a figura do guia).
5. **Botão 5,1 × 5,1:** com o pátio de 7,2 × 5,4 cabem a 17,1 e 54,9, a 0,3 mm das luvas e dos LEDs vizinhos (nada sobra).
6. **Foam:** as luvas (6,5 mm de altura) só tocam o plugue e os microfones; nenhuma peça fica em x < 13,3 ou x > 58,7 (regra).
7. **Cobre sólido de GND:** zonas declaradas; a flexão (SPEC §10-17) fica garantida só depois do pour.
8. **3D:** os modelos 3D das peças não estão ligados (as renderizações mostram corpos genéricos), só os pads e os contornos.

## 8. Figuras e arquivos

- `minimic/pcb/build/render_top.png`, `render_bottom.png` (kicad-cli; a vista de baixo é a da placa virada: o x aparece espelhado) e **`posicionamento.svg`** (as duas faces, pátios, pads, zonas e caixas de arte D3).
- `minimic/pcb/build_board.py` (gera a placa), `cpl_jlc.py` (CPL/BOM provisórios), `baixa_easyeda.py` (pads da EasyEDA), `footprints.py` (corrigido), `kicad/liebling.kicad_pcb`.

## Perguntas para o design

1. **Duas faces** (opção A, ≈ +US$ 34 por pedido na JLCPCB) ou **abrir geometria** (B ou D)? O U1 e os 2 ULN2003A não cabem em cima de jeito nenhum com a arte D3 como está.
2. **Botão:** o TS-1187A 5,1 × 5,1 (padrão) ou um menor? O menor **devolve área, mas não resolve o U1**; só vale a pena se o J quiser folga extra ou abrir o bloco de 9 × 9 mm.
3. **Plugue:** o envelope tem as abas do GCT em y = 2,1; o desenho e a EasyEDA dão **2,3** e as fileiras de pads deslocadas de ±0,125 mm do centro. Atualizar o `plug` (zona de pads x 31,6 a 40,4, y 0 a 3,5 continua válida).
4. **Microfones:** corpo girado em 90° (3 mm em y), pads voltados para o centro, MK1 = L e MK2 = R: confirma?
5. **Altura:** nada em cima ultrapassa 1,75 mm fora o plugue (2,4 mm acima do eixo); em baixo, os ULN2003A e o flash têm 1,75 mm: a face de baixo encosta no celular? A espuma e a luva só cobrem as pontas.
6. **Silkscreen e marca (D3):** entram na E5 (depois do roteamento), com os textos "sem peça embaixo": a marca "Liebling" em cobre exposto fica a ≈ 1 mm do U1? (o U1 está em baixo, a marca em cima.)

**O portão P espera o "aprovado" do J.**
