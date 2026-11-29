# Liebling (Batschauer), FIT_CHECK, D7 (R4MIC) no topo; antes R3MIC, versão A

**Seção D7 (R4MIC, 29 nov) logo abaixo: prevalece sobre o resto.**

# D7 — R4MIC: posicionamento das duas vias (portão P), contorno ENIG da zona e luva E1 (29 nov 2026)

**Atende:** SPEC **R4MIC**, tarefa D7. **Prevalece sobre a V1 (R3MIC) abaixo no que trata das pontas, dos microfones e da face de baixo.** **Nada foi roteado, comprado ou cotado. O portão P (aprovação do J do posicionamento) está pendente.**
**Arquivos:** `pcb/posiciona_r4.py` (KiCad python; deriva de `build_board.py`) → `pcb/kicad_r4/liebling_r4.kicad_pcb` (+ `.kicad_pro`, `.kicad_dru`) e `pcb/build/r4/posicionamento_r4.json/.svg`, `liebling_r4_drc.json`, `r4_top.png`, `r4_bottom.png` (kicad-cli); `design/gerar_d7.py` → `design/arte_d7.json` (arte C do D6 + contorno ENIG da zona) e `design/pcb_envelope_v5.json` (o contrato D7 → E7: poses finais, cápsulas, MEMS, luva, alturas); `design/luva_e1.py` → `design/img/luva_e1.stl/.json` (luva E1 em CAD); `design/render_realista/cena_r4.py` + `mapas_r4.py` + `design/render_r4.sh` (renders Blender); `design/img/r4/*.png`.
**Modelos 3D usados:** IM72D128: **STEP real da Infineon** (o J o tem em `Área de Trabalho/IM72D128/`; **não está no repositório**, como o resto dos modelos de fabricante); `render_r4.sh` o lê pela variável `IM72_STEP`. **Primo EM297M1Z1: sem STEP oficial**, modelada pelo desenho da ficha (Ø10 × 4,5, roseta frontal de 19 furos, tampa traseira com 11 aberturas no P.C.D. 4,86). **TLV320ADC5120: sem modelo na biblioteca do KiCad e sem STEP baixado**: caixa 3 × 3 × 0,75 (**falta o STEP; a EasyEDA tem o do C5183767, mas as consultas a ela foram deixadas para quando o J autorizar**). Plugue, botões, LEDs, passivos, RP2350A, indutor: modelos da biblioteca do KiCad (`--subst-models`) como na V1.

## 7.1 Resultado em uma tabela

| | |
|---|---|
| Placa | 72 × 22 × 1,0 mm, **chanfros de 3,5 mm nos quatro cantos** (acabamento C do D6; a V1 do E4 tinha 1,5/3,0), duas faces |
| Peças | 129 montadas (34 em cima, 95 embaixo) + 6 pontos de teste embaixo; **135 pegadas, todas colocadas** |
| DRC (com paridade com o esquema R4) | **0 violações**, paridade 0; 287 ligações por fazer (esperado: nada foi roteado) |
| Folga mínima entre pátios | **0,26 mm** (a mesma da V1: apertado) |
| Colocação | a busca da V1 (grade de 0,05 mm, âncoras e metas por rede), com U1/U2/U3/U4/U5/U6 nas âncoras da E4c e **U7 (ADC) no centro da face de baixo (36; 12)**; funcionou na primeira rodada |

## 7.2 As duas vias em cada ponta (o que o J pediu)

| Ponta | Cápsula Primo (face de cima) | MEMS IM72D128V01 (face de cima, porta pela placa) | Recorte traseiro |
|---|---|---|---|
| esquerda (L) | MC1, eixo **(6,5; 11,5)**, Ø10 × 4,5, pads **para o lado do plugue** (HOT em x + 1,2, GND em x − 1,1, y − 1,75 do eixo) | MK1, **porta em (6,5; 3,6)**, corpo 4 × 3 virado para x +, na faixa entre a cápsula e a borda do plugue | Edge.Cuts **Ø6** com lingueta de 4,4 mm que carrega os pads; keepout de 3,4 mm de raio na face de baixo |
| direita (R) | MC2, eixo **(65,5; 11,5)**, mesma orientação | MK2, **porta em (65,5; 3,6)**, corpo virado para x − | idem |

- A cápsula e a porta do MEMS ficam no **mesmo x** (6,5 e 65,5): o par estéreo de 59 mm vale para as duas vias. A cápsula está 1,5 mm da borda da placa e **1,5 mm do contorno ENIG (x = 13)**; o corpo do MEMS fica **0,87 mm do chanfro do contorno** e 0,8 mm do pátio da cápsula.
- **Faces livres:** na frente, nada sobre a cápsula (a roseta de furos fica a 5,5 mm da face da placa); atrás, a zona das luvas (x < 13,3 e x > 58,7) já é proibida a peças nas duas faces (E4c), e o recorte Ø6 fica a 3,4 mm de qualquer cobre ou peça. A tampa traseira da cápsula e o anel de aberturas são visíveis, de baixo, pelo recorte (render `rear`).
- A face de baixo: **5 mm de plugue e 44 mm de eletrônica**; o ADC fica a 12 mm do plugue, **entre o RP2350A (x 18) e o ULN2003A**: o indutor L1 do regulador chaveado está a 19 mm dele (risco de ruído, ver E6 6.7-4).

## 7.3 Contorno ENIG da zona (item 7 da SPEC) aplicado à arte

`gerar_d7.py arte` parte do `arte_d6_C.json`: **remove os dois anéis ENIG do MEMS** (dois polígonos de Ø6,4) e **soma duas polilinhas** (`gold_zone_lines`): `(9,5; 0,7) → (13; 4,2) → (13; 17,8) → (9,5; 21,3)` e a espelhada em x → 72 − x, largura 0,4 mm = a do filete da borda. "L" e "R" ficam. A serigrafia do footprint do MEMS antigo sai com o footprint; o footprint da Primo traz só um ponto de pino. O posicionamento marca os trechos retos do contorno como proibidos a peças (0,45 mm de folga).

## 7.4 Luva E1 (reta), modelada

`design/luva_e1.py` (CadQuery): bloco de **x − 1,3 a 13,0, y − 1,3 a 23,3, z − 2,6 a 8,1** (14,3 × 24,6 × 10,7 mm), cantos de ponta R3, arestas R1,2; **fenda da placa** de 0,8 mm (z 0,1 a 0,9, até x − 0,1: parede de ponta de 1,2 mm); **bolsão da cápsula Ø10,5 e canal aberto para o plugue** (a luva entra de x = 13 para a ponta e a cápsula de 4,5 mm passa pelo canal), **canal do MEMS** de 3,6; **2,6 mm de espuma acima da cápsula e 2,6 mm abaixo da placa**. Volume **2 834 mm³** (≈ 0,09 g a 30 kg/m³, estimativa), 1 sólido. A espuma é peça solta (a JLCPCB não monta).

## 7.5 Renders (uma ponta com espuma E1, a outra sem)

`design/img/r4/r4mic_top_espuma_E1.png` (vista de cima, 2400 × 1200), `r4mic_persp_espuma_E1.png` (perspectiva do lado do plugue), `r4mic_close_espuma_E1.png` (a cápsula e o MEMS da ponta direita, sem espuma), `r4mic_rear_espuma_E1.png` (face de baixo, girada em torno do eixo longo: **a ponta com espuma aparece à direita**). Cycles/CPU, Blender 5.3 (Steam). Placa: GLB do KiCad + mapas de ENIG/serigrafia da arte D7. A face de baixo é máscara preta (sem arte).

## 7.6 O que não está resolvido (sem inventar)

1. **Pads da Primo lidos da imagem** (± 0,1 mm): o recorte e a lingueta dependem deles.
2. **Inserção da luva sobre a cápsula de 4,5 mm** depende do canal e de a espuma real ceder: só se prova com uma amostra de espuma (nada foi comprado).
3. **Altura da luva (10,7 mm)** contra a folga do celular e de capinha: não conferida (a E1 da V1 tinha 6,5 mm).
4. A **retenção** da luva (≈ 1,4 N na V1) mudou: a fenda é a mesma, a cápsula no canal só guia; a estimativa refeita fica para o protótipo.
5. **Cápsula a 1,5 mm da borda**: o anel de furos da roseta frontal fica a 5 mm do eixo; a roseta é central, não há risco acústico, mas a **folga de 0,25 mm no canal** é do CAD, não de peça.
6. **Os 0,26 mm de folga mínima** entre pátios são os mesmos da V1; com o ADC e 11 passivos a mais a face de baixo continua fechando. Sem mais espaço: **qualquer peça nova obriga a aumentar a placa**.
7. **STEP do ADC e das passivas 0402** são da biblioteca do KiCad ou caixa; o render de baixo é ilustrativo.

## D7 — Perguntas para o design

1. **Portão P:** o J aprova o posicionamento (as duas vias nas pontas, ADC no centro de baixo, contorno 3,5 mm)? Só depois o agente `roteamento` pode ser chamado, e só se o J pedir.
2. **Altura da luva E1** (10,7 mm) é aceitável para o uso no celular? Quer uma E1 mais baixa com a cápsula descoberta (a espuma acima da cápsula é 2,6 mm; menos que 1,5 mm perde proteção)?
3. **Os pads da Primo:** há uma cota na ficha em tamanho real, ou o J mede a cápsula (paquímetro, régua de 0,1 mm) para fecharmos o footprint?
4. **Placa de 72 × 22 ou maior?** O ADC e os 11 passivos cabem com 0,26 mm entre pátios; um segundo conversor, um LED ou uma proteção ESD a mais **não** cabem.
5. A cápsula de **Ø10 a 1,5 mm da borda** e a **lingueta de 4,4 mm** (placa de 1,0 mm) são mecanicamente aceitáveis? (o recorte tira ≈ 19 mm² de placa em cada ponta; flexão a revisar no E5).

---

> **Atenção: a seção "D1b" no fim deste arquivo (placa de 1,0 mm, plugue GCT, SPEC §10 itens 13 a 16) vale sobre as seções 0 a 9 abaixo.**

Agente: `mic-design`. Revisão atendida: **R3MIC** (só a A; B e C congeladas). Data: 28 nov 2026. Nada foi comprado, medido em peça real nem
conferido em celular: tudo abaixo é conta de projeto, com as premissas marcadas **ASSUMIDO** (a Fase 2 as troca por medição).
Arquivos: `minimic/design/pcb_envelope.json` (contrato), `gerar_envelope.py`, `estudo_alavanca.py` / `estudo_alavanca.json`, figuras em `minimic/design/img/`.
Referência de posições: `proto_r3.py` (aprovado; não foi editado).

## 0. Resumo

1. **Espessura recomendada: 1,6 mm** (a SPEC diz 1,2). 1,2 mm resiste ao uso normal, mas a junção plugue-placa, não a casca do plugue, é o elo fraco
   na direção fraca (empurrão de lado, na espessura): com 1,2 mm cada perna recebe 14 N num empurrão de 2 N na borda livre; com 1,6 mm, 11 N, e a
   tensão da PCB com 2 N na ponta cai de 112 para 63 MPa. Custa +1,1 g (6,4 para 7,5 g). **É um pedido de mudança na SPEC** (ver §9, pergunta 1).
2. **Folga placa-celular: não contar com encostar.** A geometria do plugue (6,65 mm) deixa a borda da placa a 0 a 0,55 mm do celular nu (nominal 0,15):
   é o plugue que decide, e encostar não ajuda contra o empurrão de lado (o braço de apoio é a espessura da placa, 1,2 mm). Mirar **0,5 mm**.
3. **Capinha:** com plugue de 6,65 mm e inserção mínima de 5,0 mm (ASSUMIDO), a capinha na borda da porta pode ter **até ~1,6 mm** (fina). Capinha de 2 mm
   pede plugue de ≥ 7,0 mm de comprimento externo; de 3 mm, ≥ 8,0 mm. Rebaixos maiores na capinha, só medindo.
4. **Largura 72 mm** serve a celulares de 66 a 79 mm: a placa passa até 3 mm de cada lado nos compactos (66 mm) e fica até 3,5 mm mais estreita por lado nos largos (79 mm); do 70 ao 77 mm a diferença é de −0,7 a +2,8 mm por lado.
5. **Riscos principais:** junção do plugue (ver 1), folga de 0,16 mm do receptáculo que deixa a placa balançar ±1,7° (±0,3 mm no microfone: ruído de manuseio),
   plugue do protótipo desenhado com o tamanho do *receptáculo* (8,94 x 3,26) e não o do plugue real (8,25 x 2,40), anel dourado do microfone tocando os cantos do encapsulamento.

## 1. Contrato `pcb_envelope.json` (formato)

Dono: design. A eletrônica **lê**; mudança é pedida no relatório. Gerado por `gerar_envelope.py` (só stdlib), com `img/envelope.svg` de conferência.

**Quadro:** origem no canto superior esquerdo da placa, vista de cima (face de componentes = F.Cu); **x** para a direita (0..72); **y para baixo** (0..22),
o mesmo sentido do KiCad, **sem espelhar**; y = 0 é o lado do plugue; z = 0 é a face de baixo, 1,2 a de cima (plugue centrado em z = 0,6). Peças na face de
baixo: espelhar só em x.

| chave | conteúdo |
|---|---|
| `board` | tamanho 72 x 22, espessura 1,2 (alternativa `thickness_alternative` = 1,6), `outline` (com entalhe, 12 vértices) e `outline_no_notch`, chanfros 3 (frente) e 1,5 (atrás), cobre a ≥ 0,3 da borda, área 1548,7 mm2, máscara preta fosca, ENIG |
| `plug` | J1 no centro x = 36; envelope 8,94 x 3,26 (conservador), 6,65 mm para fora da borda, 2,5 dentro; `notch` x 31,38 a 40,62, y 0 a 2,6 (folga 0,15 por lado); `leg_pad_zone` x 30,9 a 41,1, y 0 a 4,2 |
| `mics` | MK_L (6,5; 11), MK_R (65,5; 11): 59 mm entre si, a 6,5 das pontas; corpo 4 x 3; furo acústico Ø1,8 (do protótipo, a E1 confirma); anel dourado r 3,2 x 0,3; espuma Ø10 x 3 |
| `leds_meter` | M1..M12 (x = 15,9 + 3,65 i; y = 6,3): 11 de 0805 (6 verde, 3 amarelo, 2 vermelho) + M12 azul 1206 "SAT", com `dbfs`, `label`, `meaning` |
| `leds_gain` | G1..G15 (x = 21,5 + 29/14 i; y = 15,5): 0603 branco girado 90 graus, `gain_db` = 3 i (0 a +42) |
| `buttons` | SW_DN (16; 15,5) e SW_UP (56; 15,5), corpo 3,4 x 2,6, pads estimados 4,2 x 3,4 |
| `keepouts` | espuma (sem peça, sem silk, sem peça alta), furo acústico (sem cobre de outra rede), zona do plugue (sem peça, sem silk), zona de flexão (sem cerâmico/cristal/peça grande, x 26 a 46, y 0 a 6), cobre à borda 0,3 |
| `gold` | anéis dos microfones, linha de contorno (0,22 mm, 0,8 da borda, polilinha), marca "Liebling" (caixa), faixa do plugue |
| `silkscreen_proposal` | textos de D3 (altura 1,0, largura 0,8, traço 0,15), com posição do centro |
| `heights` | LED 0,6/0,7, botão 1,6, microfone 1,0, espuma 3,0 acima da placa, **altura total 4,2 mm** |

Estado: posições de LEDs, botões e microfones são **definitivas** (as do protótipo aprovado); tamanhos de pads são **estimados** (a eletrônica troca pelo footprint real).

![contorno](design/img/envelope.svg)

## 2. Estudo da alavanca do plugue no centro

Eixos: o plugue entra no celular ao longo de −v (do lado y = 0 da placa); a placa fica no plano do corpo do celular, com a face larga (72 mm) paralela às costas.
**Direção fraca** = carga na espessura da placa (de lado); **forte** = carga no plano da placa (o plugue tem 8,25 mm nesse sentido: sem problema).

### 2.1 Massa (conta)

| item | g |
|---|---|
| FR-4, 1548,7 mm2 x 1,2 mm x 1,85 g/cm3 | 3,44 |
| cobre, 2 camadas x 35 um x 50 % de cobertura | 0,49 |
| 27 LEDs a 0,015 | 0,41 |
| 2 botões a 0,10 | 0,20 |
| RP2040 0,10 + flash 0,03 + LDO 0,03 + 2 microfones 0,02 | 0,20 |
| ~60 passivos a 0,003 | 0,18 |
| cristal, máscara/ENIG/solda, 2 espumas | 0,05 + 0,15 + 0,06 |
| **placa sem plugue (1,2 mm)** | **5,17** |
| plugue USB-C metálico (ASSUMIDO 0,9 a 1,5) | 1,2 |
| **total com 1,2 mm** | **6,4 g** (faixa 5,5 a 7,5; pior caso usado nas contas: 8 g) |
| **total com 1,6 mm** | **7,5 g** (placa 6,31 + plugue 1,2) |

### 2.2 Cargas (definidas e justificadas)

Centro de massa a **11 mm** da borda do plugue (plugue na borda, resto simétrico; botões e microfones puxam um pouco para a frente), mais **0,5 mm** de folga placa-celular.

| caso | força | braço até a junção | porquê |
|---|---|---|---|
| peso, celular deitado (placa horizontal, direção fraca) | 0,08 N (8 g x 1 g) | 11,5 mm | com o celular em pé e o plugue embaixo o peso é **axial** (0,08 N contra a retenção do USB-C, de 8 N ou mais, de memória): sem momento |
| balanço do pau de selfie, 10 g | 0,79 N | 11,5 mm | aceleração de um balanço forte |
| **empurrão leve na borda livre: carga de projeto** | **2 N** (~0,2 kgf) | 20 mm | roçar na roupa, no estojo, na estante |
| empurrão forte na borda livre: carga de sobrevivência | 5 N (~0,5 kgf) | 20 mm | apoiar a mão, encostar na parede |
| empurrão na ponta (microfone), x = 70 | 2 N e 5 N | torque de 34 mm em torno do eixo do plugue | o pior para a flexão da placa e para o torque na junção |

### 2.3 Resultados

**Casca do plugue** (8,25 x 2,40, parede 0,25, ASSUMIDO aço/latão encruado, escoamento 200 MPa): Z = 4,23 mm3, momento de escoamento 846 N.mm.
Nos casos acima o momento vai de 0,9 a 100 N.mm: **tensão de 0,2 a 24 MPa, ~12 % do escoamento no pior**. A casca não é o problema.

**Junção plugue-placa** (4 pernas soldadas, 2 por face da placa, binário com braço = espessura + 0,2 mm; capacidade ASSUMIDA 25 N por perna THT, 8 N por perna SMD):

| caso | momento (N.mm) | força por perna, 1,2 mm | 1,6 mm | margem THT 1,2 / 1,6 | margem SMD 1,2 / 1,6 |
|---|---|---|---|---|---|
| peso (1 g) | 0,9 | 0,3 N | 0,3 N | 78 / 100 | 25 / 32 |
| balanço 10 g | 9,0 | 3,2 N | 2,5 N | 7,8 / 10,0 | 2,5 / 3,2 |
| **empurrão 2 N na borda livre** | 40 | **14,3 N** | **11,1 N** | **1,75 / 2,25** | **0,56 / 0,72** |
| empurrão 5 N na borda livre | 100 | 35,7 N | 27,8 N | 0,70 / 0,90 | 0,22 / 0,29 |
| empurrão 5 N na ponta (torque, 7 mm entre pares de pernas) | 170 | 12,1 N | 12,1 N | 2,1 / 2,1 | 0,66 / 0,66 |

Leitura: **pernas SMD não servem** (falham já em 2 N); com 4 pernas THT a carga de projeto passa com margem 1,75 (1,2 mm) ou 2,25 (1,6 mm), e a de sobrevivência
(5 N) fica no limite em ambas (margem 0,7 e 0,9), por isso o §2.6 propõe um reforço de montagem. O empurrão máximo que a junção THT aguenta na borda livre é **3,5 N com 1,2 mm e 4,5 N com 1,6 mm**.

**Flexão da própria PCB** (grelha de vigas 0,5 mm, `estudo_alavanca.py`; E = 17 GPa, engastada no contorno do entalhe: melhor caso; validada contra viga em balanço, razão 0,91; tensão nominal, sem fator de concentração, que nos cantos do entalhe é ~2,5):

| carga | 1,2 mm: deflexão / tensão | 1,6 mm: deflexão / tensão |
|---|---|---|
| peso (1 g) | 0,003 mm / 0,7 MPa | 0,001 mm / 0,5 MPa |
| 10 g | 0,025 mm / 6,7 MPa | 0,013 mm / 4,6 MPa |
| 2 N na borda livre (x = 36) | 0,07 mm / 36 MPa | 0,03 mm / 20 MPa |
| 5 N na borda livre | 0,18 mm / 89 MPa | 0,08 mm / 50 MPa |
| **2 N na ponta (x = 70)** | **0,49 mm / 112 MPa** | **0,21 mm / 63 MPa** |
| 5 N na ponta | 1,24 mm / 280 MPa | 0,52 mm / 157 MPa |

O admissível adotado é 100 MPa (FR-4 rompe a ~350 a 450 MPa na flexão; descontados cobre, fadiga e concentração). Com 1,2 mm um empurrão de 2 N **na ponta** já passa disso; com 1,6 mm não. A primeira frequência de flexão de cada
asa é ~480 Hz (1,2 mm) ou ~670 Hz (1,6 mm): o peso (0,003 mm) não flexiona a placa, mas a asa e o microfone da ponta captam vibração de manuseio acima de ~480 Hz; abaixo disso a placa se move como corpo rígido sobre o plugue.

### 2.4 Folga do receptáculo (o que mais pode incomodar o músico)

Receptáculo 2,56 mm contra casca 2,40: **0,16 mm de folga** em 5,5 mm de inserção, ou seja inclinação livre de **1,7 graus**: **0,65 mm na borda livre e 0,33 mm no microfone**, antes de qualquer esforço
chegar à junção. Isso é folga, não flexão: a placa estala e balança, e o microfone ouve. Mitigações a pedir (§9): um calço macio de 0,5 mm entre a borda da placa e o celular (que também pré-carrega o plugue) ou aceitar o ruído e filtrar abaixo de 15 Hz no firmware.

### 2.5 Encostar no celular ou ficar a 0,5 a 1 mm?

- **Encostar não ajuda na direção fraca:** a borda da placa (1,2 mm) como apoio dá um braço de 0,6 mm; o empurrão de lado continua inteiro na junção. Só ajuda no plano da placa, onde já sobra margem.
- **Encostar prende na borda arredondada** do celular e nos relevos da capinha: a placa fica inclinada e a carga entra pela quina da PCB (máscara lasca) e pelo celular.
- O plugue de 6,65 mm contra um receptáculo de 6,1 a 6,9 mm de profundidade (ASSUMIDO) deixa a placa a **0 a 0,55 mm** (nominal 0,15). A folga sai do plugue, não do desenho da placa.
- **Recomendação:** mirar **0,5 mm** de folga nominal (plugue exposto de 6,65 a 7,0 mm; mais longo só se a capinha pedir). uma folga de 1 mm leva a inserção a ~5,6 mm e soma +4 % de momento. Sem silicone: a SPEC fechou "nenhum case, nem faixa"; o calço de 0,5 mm do §2.4 é pergunta, não decisão.

### 2.6 Espessura: 1,2 ou 1,6 mm?

**1,6 mm.** O ganho é real mas não resolve tudo: -22 % de força nas pernas, -44 % na tensão da PCB com 2 N na ponta, -57 % de deflexão, +40 % na frequência da asa; o preço é +1,1 g (+18 %, ainda dentro dos 6 a 8 g da SPEC) e a placa de 1,6 é a espessura **padrão** da JLCPCB (sem custo extra; a 1,2 mm também não há extra para 2 camadas).
A E1 precisa conferir se o plugue meio-montado em entalhe aceita 1,6 (muitos aceitam de 1,0 a 1,6). O contrato traz a espessura em um só parâmetro (`board.thickness`, `thickness_alternative`).
**Reforço de montagem proposto para a sobrevivência de 5 N** (a gestão decide): um filete de epóxi ou cola UV na junção plugue-placa (passo de montagem, sem peça), ou um plugue com abas largas soldadas nas duas faces.

![alavanca](design/img/alavanca.png)

## 3. Folga para capinha e profundidade do rebaixo

Modelo: a placa fica **do lado de fora da capinha**, a borda a `tc` da superfície do celular (`tc` = espessura da capinha na borda da porta); o plugue só entra pela abertura. Inserção efetiva = mín(D_porta, L_plugue − tc),
com D_porta = 6,5 mm (6,1 a 6,9, ASSUMIDO) e inserção mínima de 5,0 mm (ASSUMIDO; contatos e retenção; a Fase 2 mede).

| capinha na borda da porta | plugue 6,65 | 7,5 | 8,5 |
|---|---|---|---|
| nu (0) | 6,5 | 6,5 | 6,5 |
| 1,0 (fina) | 5,65 ok | 6,5 | 6,5 |
| 1,5 | 5,15 ok (no limite) | 6,0 | 6,5 |
| 2,0 | 4,65 **não** | 5,5 ok | 6,5 |
| 2,5 | 4,15 **não** | 5,0 ok | 6,0 |
| 3,0 (reforçada) | 3,65 **não** | 4,5 **não** | 5,5 ok |

- **Capinha máxima com o plugue de 6,65: 1,65 mm** (6,65 − 5,0). Para uma capinha de 2 mm o plugue deve sair 7,0 mm ou mais; de 3 mm, 8,0 mm ou mais.
- **Profundidade mínima do rebaixo** que o plugue exige: o plugue de 6,65 mm **não tem rebaixo próprio**: ele precisa de uma abertura de 8,5 x 3,5 mm na capinha (casca 8,25 x 2,40 com folga) e de **no mínimo 5,0 mm de caminho livre** a partir da boca do receptáculo. Em capinha de 2 mm faltam 0,35 mm de inserção (4,65 contra 5,0): a capinha tem de ser rebaixada 0,35 mm em volta da porta, ou o plugue sair 7,0 mm.
- A **abertura da capinha** de muitas capas (12 a 14 x 6 a 7 mm) aceita o plugue; as que fecham a porta (com tampa) não aceitam.
- A placa de 72 x 22 não entra na abertura: **capinha com a borda de baixo arredondada ou com lábio** deixa a borda da placa tocar só num ponto; por isso a folga de 0,5 mm do §2.5.

![capinha](design/img/capinha.png)

## 4. Largura de 72 mm contra os celulares

Larguras **de memória** (±1 mm; a Fase 2 mede). Placa centrada no plugue; porta no centro do celular (ASSUMIDO; ±1 mm em alguns modelos, ver a coluna de deslocamento).

| celular | largura | sobra por lado (celular − placa) sem capinha | com capinha de 1 mm |
|---|---|---|---|
| compacto (64 a 68) | 66 | −3,0 | −2,0 |
| Pixel 8 / Galaxy S24 | 70,6 | −0,7 | +0,3 |
| iPhone 15/16 | 71,6 | −0,2 | +0,8 |
| Pixel 9 | 72,0 | 0,0 | +1,0 |
| Galaxy S24+ | 75,9 | +1,95 | +2,95 |
| Pixel 9 Pro XL | 76,6 | +2,3 | +3,3 |
| iPhone Pro Max | 77,6 | +2,8 | +3,8 |
| Galaxy S Ultra | 79,0 | +3,5 | +4,5 |

Negativo = a placa sai mais larga que o celular. O pior caso estético é o compacto (placa 3 mm para fora de cada lado). Do 70 ao 77 mm, a placa vai de 0,7 mm mais larga a 2,8 mm mais estreita por lado: sem problema mecânico.
A espessura do celular (7 a 9 mm) deixa a placa no meio (3,4 a 4,4 mm de cada face): as peças e a espuma (4,2 mm de altura total contados da face de baixo) ficam rente ou abaixo da face do celular nos de 7,5 mm ou mais; só um celular fino de ~6,8 mm teria a espuma 0,1 mm acima.

![largura](design/img/largura.png)

## 5. D3 (preliminar): LEDs, serigrafia e arte

### 5.1 Cor x número x significado (conferido contra a SPEC §3)

`proto_r3.py` (LEVELS, MEANING) **confere** com a SPEC nas 12 linhas:

| LED | cor | dBFS | significa |
|---|---|---|---|
| M1 a M6 | verde | −42, −36, −30, −24, −20, −16 | baixo, baixo, baixo, baixo, bom, bom |
| M7 a M9 | amarelo | −12, −9, −6 | forte (alvo dos picos do bayan) |
| M10 | vermelho | −3 | limite |
| M11 | vermelho | 0 | no teto |
| M12 | azul, "SAT" | (sem número) | saturou: pisca ~8 Hz por ~2 s e os dois vermelhos piscam junto |

Barra de ganho: 15 posições de 3 dB, 0 a +42; os rótulos 0, +12, +24, +36, +42 caem nos LEDs 1, 5, 9, 13, 15 (conta: 3 x índice), **certo**.

### 5.2 Texto sobre pad, texto sobre texto, tamanho (rodado por `gerar_envelope.py`; pads estimados, a eletrônica refaz com o footprint real)

**Do protótipo**, estimando a largura dos textos: **2 conflitos**:
1. "BATSCHAUER" (y 13,9) bate na descida do "g" de "Liebling" (descida até 13,4): texto sobre texto.
2. "BATSCHAUER" (x 14,7 a 22,8, y 13,2 a 13,9) fica sobre os pads do botão "−" (x 13,9 a 18,1, y 13,8 a 17,2): **texto sobre pad**.

**Ajustes de serigrafia necessários (todos entram na proposta do `pcb_envelope.json`):**

| # | ajuste | por quê |
|---|---|---|
| S1 | marca "Liebling" 1,0 mm para cima (linha de base 12,7 → 11,7) e "BATSCHAUER" no centro y = 13,0 | tira o texto de cima do "g" e dos pads do botão; a marca continua a ≥ 2,5 mm da fileira de LEDs do medidor |
| S2 | **todas as letras de 1,0 mm de altura, 0,8 de largura, traço 0,15** (o protótipo usa 0,7 mm de altura: abaixo do mínimo de serigrafia da JLCPCB) | legibilidade e fabricação |
| S3 | "SAT" com 1,2 mm de altura, centrado sobre M12 (já no protótipo) | o único texto do alerta |
| S4 | **anel dourado do microfone com raio 3,2 mm** (o do protótipo, 2,4, passa pelos cantos do encapsulamento 4 x 3, que estão a 2,5 mm do centro) | o anel tocaria os pads do microfone; dentro da espuma de raio 5 mm cabe |
| S5 | meter M11 (0805, x = 52,4) e M12 (1206, x = 56,05) com 3,65 mm de passo: **folga de 0,15 mm** entre pads (envelope estimado 2,95 e 4,05) | mínimo da JLCPCB para pads é ~0,15; pedir à eletrônica 0,3 mm a mais (SAT para x = 56,3), ou footprint de 1206 mais estreito |
| S6 | `LEVEL dBFS` e `GAIN dB`: não estão na lista de serigrafia mínima da SPEC §5 (número, +, −, L, R, SAT) | manter ou tirar: pergunta |
| S7 | o protótipo desenha a faixa dourada de 9 x 2,5 sobre o entalhe: é a área de solda do plugue, **não arte** | a eletrônica não a trata como marca |

Pontos que **estão certos**: números do medidor (3 mm de largura estimada contra 3,65 de passo), rótulos de ganho (4,1 mm entre "+36" e "+42"), "L" e "R" (y 19,4, longe da espuma e do chanfro), "−" e "+" (y 18,6, a 0,9 mm dos pads dos botões), a linha dourada a 0,8 da borda (≥ 0,4 mm de qualquer texto).
Nenhum texto fica sobre pad na **proposta** (0 conflitos). Figura: ![serigrafia](design/img/serigrafia_conferencia.svg)

### 5.3 Arte
Linha dourada de 0,22 mm: abertura de máscara de 0,22 e cobre de 0,22 sobre a máscara preta; sem problema com o mínimo da fábrica (máscara a ≥ 0,1), mas a linha **não deve cruzar os pads do plugue** (ela fica aberta ±5,4 mm do centro, 0,9 mm do entalhe). Marca em cobre: caixa 12 x 2,9 mm em x 14,5 a 26,5, y 9,5 a 12,4.

## 6. D2 (espuma Ø10 x 3), nota

Nada muda na altura (4,2 mm contados da face de baixo, a espuma é o ponto mais alto) nem na posição: Ø10 centrado no furo a 1,5 mm da borda esquerda e da direita (nenhum LED a menos de 3,4 mm; o botão mais perto fica a 8,4 mm do centro da espuma). **Pergunta à eletrônica:** a face do som do IM72D128 (o protótipo põe o microfone e a espuma na face de cima; se a porta for inferior, o furo atravessa a placa e a espuma vai do lado do som). A zona "sem peça, sem silk" Ø10 está no contrato.

## 7. Pedidos à eletrônica (o que o contorno exige)

1. Ler `pcb_envelope.json`: **contorno com entalhe** de 9,24 x 2,6 no centro do lado de 72 mm; plugue **no meio da espessura** (z = 0,6), 6,65 mm para fora da borda.
2. **Plugue: 4 pernas THT** (não SMD: falha a 2 N) e que aceite 1,6 mm; casca 8,25 x 2,40 (o envelope 8,94 x 3,26 do protótipo é o do receptáculo); comprimento externo ≥ 6,65 (7,0 se possível, para capinha de 2 mm). Pads grandes, filete de solda dos dois lados.
3. **Zona de flexão** x 26 a 46, y 0 a 6: sem capacitor cerâmico, sem cristal, sem peça grande; trilhas largas; **cantos do entalhe com raio 0,3 mm** (concentração de tensão ~2,5).
4. Pads reais de botões, LEDs e microfone no lugar dos estimados; refazer a conferência de serigrafia (`gerar_envelope.py`) com eles.
5. M11 e M12 a mais de 0,2 mm de pad a pad (S5).
6. Espessura: **ver pergunta 1**; deixar `thickness` como parâmetro.

## 8. Riscos

| risco | gravidade | o que fazer |
|---|---|---|
| junção do plugue (empurrão de lado) | média/alta | 1,6 mm + 4 pernas THT + (opcional) filete de cola; teste de empurrão na Fase 2 |
| folga do receptáculo balança a placa (1,7 graus, ±0,3 mm no microfone) | média | calço macio de 0,5 mm (pergunta) ou filtro < 15 Hz; medir ruído de manuseio na Fase 2 |
| inserção na capinha de 1,65 mm ou mais | média | plugue mais longo (7,0 a 8,0 mm) se a gestão quiser atender capinha comum de 2 a 3 mm |
| anel dourado tocando os pads (S4) | baixa | raio 3,2 mm (já no contrato) |
| tamanho do plugue (envelope de 8,94 x 3,26 do protótipo) | baixa | usar o do datasheet; o contrato é conservador |
| celulares com a porta fora do centro ou com tampa/lábio na capinha | baixa | medir 3 celulares na Fase 2 |

Tudo aqui é conta; **nenhuma peça real foi medida** (Fase 1).

## 9. Perguntas para o design/gestão

1. **Espessura 1,6 mm no lugar de 1,2** (a SPEC §1 diz 1,2)? Recomendo 1,6 (§2.6); a gestão atualiza a SPEC ou mantém 1,2 sabendo da margem menor da junção (1,75 em vez de 2,25 contra o empurrão de projeto).
2. **Reforço de montagem** na junção do plugue (filete de epóxi/cola UV), para sobreviver a empurrão de 5 N? Ou aceitamos 4 N de limite?
3. **Calço macio de 0,5 mm** entre a borda da placa e o celular (adesivo, sem caixa), para pré-carregar o plugue e matar o balanço de 1,7 graus? A SPEC §8 proibiu "case e faixa de silicone"; um calço adesivo de espuma é outra coisa, mas é decisão do J.
4. **Capinha:** queremos atender capinha comum de 2 a 3 mm (plugue de 7,0 a 8,0 mm de comprimento externo) ou só capinha fina de até 1,6 mm (plugue de 6,65 mm)? É a E1 que acha a peça.
5. **Serigrafia:** manter `LEVEL dBFS`, `GAIN dB` e `BATSCHAUER`, que a SPEC §5 não lista (a lista diz "número, +, −, L, R, SAT")?
6. Para a **eletrônica (mic-eletronica)**: a porta do IM72D128 é superior ou inferior (muda a face da espuma e o furo acústico)? O furo Ø1,8 do protótipo é só do protótipo.
7. As larguras de celular acima são de memória: o J quer que a Fase 2 meça 3 celulares reais (um estreito, um largo e um com capinha comum) antes de fixar plugue e espessura?

---

# D1b, decisões do J (SPEC §10 itens 13 a 16): placa de 1,0 mm, plugue GCT USB4155-03-C

Revisão: **R3MIC**, versão A, com as decisões 13 a 16 (RP2350A, 1,0 mm, brilho médio, SAT em 0805, luvas, colar). **Esta seção vale sobre as anteriores** (§0 a §9 acima, do D1 de 1,2/1,6 mm, ficam como histórico: o entalhe, os 6,65 mm de plugue e a folga de 0 a 0,55 mm deixam de valer).
Arquivos novos: `design/estudo_alavanca_v2.py` e `.json`, `design/gerar_envelope_v2.py`, `design/pcb_envelope.json` (**versão 2**; a v1 está em `design/pcb_envelope_v1.json`), figuras `design/img/envelope_v2.svg`, `alavanca_v2.png`, `flexao_v2.png`, `mapa_tensao_v2.png`, `luva_colar_v2.png`, `serigrafia_conferencia_v2.svg`.

## D1b.1 O que foi suposto (a eletrônica confirma; tudo é parâmetro nos scripts e no JSON)

| suposição | valor | origem |
|---|---|---|
| saliência do plugue além da borda | **12,5 mm** | E1b (conta do desenho rev. A1) |
| zona de pads e abas | x 31,3 a 40,7, y 0 a 3,0 | E1b |
| dois furos oblongos | 1,0 x 1,8 mm, **7,4 mm centro a centro, y = 2,1** | E1b dá 1,7 a 2,5 da borda: o centro é **suposto** |
| casca | 8,25 x 2,40, **centrada na espessura (z = 0,5)** | suposto |
| corpo + aba sobre a placa | 2,5 + 1,0 = **3,5 mm** (keepout y 0 a 3,5, x 30,5 a 41,5) | suposto |
| massa do plugue | **1,4 g** (1,0 a 1,8) | suposto |
| capacidade de cada aba soldada | **25 N** (a ficha do GCT não dá retenção) | suposto |
| 24 terminais SMD (0,5 mm de passo, uma face) | **não contam** na resistência | conservador |
| profundidade do receptáculo | 6,5 mm (6,1 a 6,9) | suposto (igual ao D1) |
| furo acústico do IM72D128VV01 | Ø0,8, porta por baixo, **no centro do encapsulamento** | ficha lida pelo E1b; posição suposta |

## D1b.2 Alavanca (placa 1,0 mm, plugue de 12,5 mm, placa a ~6 mm do celular)

**Massa:** FR-4 2,91 g + cobre 0,49 + 27 LEDs 0,41 + botões 0,20 + RP2350A, flash, LDO, ULN2003A e 2 microfones 0,33 + ~75 passivos 0,23 + cristal 0,05 + máscara/ENIG/solda 0,15 + 2 luvas 0,12 = **placa 4,9 g**; com o plugue (1,4 g) **6,3 g** (pior caso nas contas: 8 g). O colar de silicone pesa 0,1 g e fica no plugue.
**Centro de massa:** a 11 mm da borda da placa (placa simétrica em y), ou seja **17 mm da boca da porta** do celular (6 mm de folga + 11); o conjunto placa+plugue, a ~13 mm da boca.
**O que a saliência longa muda e o que não muda:** o momento na junção plugue-placa é `F x braço até a seção da junção` (equilíbrio da seção): **não depende de quanto plugue há nem do apoio no celular**; o braço até a borda livre continua ~20 mm. O que cresce é o momento **na boca da porta** (+6 mm de braço): 52 N.mm com 2 N e 130 N.mm com 5 N na borda livre, o que dá 12 e 31 MPa na casca (Z = 4,23 mm3, escoamento ~200 MPa): **a casca não é o problema**. A massa do plugue (1,4 g a 6 mm) quase não pesa: 0,008 N.

| caso | F | momento na junção (N.mm) | na boca (N.mm) | força em cada uma das 2 abas | margem (25 N) |
|---|---|---|---|---|---|
| peso 1 g, celular deitado | 0,08 N | 0,9 | 1,3 | 0,4 N | 70 |
| balanço do pau de selfie, 10 g | 0,79 N | 8,6 | 13,3 | 3,6 N | 7,0 |
| **empurrão 2 N na borda livre (projeto)** | 2 N | 39,8 | 51,8 | **16,6 N** | **1,5** |
| empurrão 5 N na borda livre (sobrevivência) | 5 N | 99,5 | 129,5 | 41,5 N | 0,60 |
| empurrão 2 N na ponta (torque, abas a 7,4 mm) | 2 N | 68 | n/a | 9,2 N | 2,7 |
| empurrão 5 N na ponta | 5 N | 170 | n/a | 23,0 N | 1,09 |

Com **só 2 abas** (no D1 eram 4 pernas) a junção aguenta, com a capacidade suposta de 25 N por aba, **3,0 N na borda livre e 5,4 N na ponta**: a carga de projeto (2 N) passa com margem 1,5; a de sobrevivência de 5 N na borda **não passa** (0,6). Sem cola e sem epóxi não há reforço de junção: a margem é a da solda das abas, que precisa ser **medida na Fase 2** (teste de empurrão no protótipo). Peso e balanço (até 10 g) passam folgados.

**Balanço livre no receptáculo:** folga de 0,16 mm em 5,5 mm de inserção = 1,67 graus; com a placa a 6 mm dá **0,49 mm no microfone e 0,81 mm na borda livre** (no D1: 0,33 e 0,65): a saliência longa **piora** o balanço em ~50 %.

**Efeito do colar de silicone** (arruela de 0,5 mm de espessura e 1,5 mm de largura, interior 8,25 x 2,40, a 6,3 mm da ponta, silicone 40 Shore A suposto, E = 2 MPa):
- rigidez angular 552 N.mm/rad: ao fechar a folga de 1,67 graus devolve **16 N.mm**, o equivalente a um empurrão de **0,6 N na borda livre**. **Amortece o balanço, não o elimina**, e **não reduz** o momento na junção (equilíbrio da seção).
- **Risco:** rigidez axial 164 N/mm. Uma compressão de 0,05 mm já empurra o plugue para fora com 8 N (a retenção do USB-C é ~8 N ou mais, de memória) e 0,2 mm daria 33 N. A tolerância (profundidade 6,1 a 6,9; saliência ± 0,2) é maior que isso: **o colar tem de ser solto (desliza na casca por atrito), sem pré-carga**: ao plugar, a boca da porta o empurra até onde parar. Fixo em 6,3 mm da ponta ele limitaria a inserção a 6,3 − tc (capinha de 1,5 mm daria 4,8 mm, abaixo de 5,0).

**Capinha** (inserção = mín(6,5; 12,5 − tc); folga placa-capinha = 12,5 − 6,5 − tc):

| capinha na borda da porta | inserção | placa à superfície da capinha |
|---|---|---|
| nu | 6,5 | 6,0 (faixa 5,4 a 6,6 pelas tolerâncias) |
| 1,0 / 1,5 / 2,0 | 6,5 | 5,0 / 4,5 / 4,0 |
| 3,0 / 4,0 | 6,5 | 3,0 / 2,0 |
| 6,0 | 6,5 | 0 (a placa encosta) |

Com o plugue de 12,5 mm **a capinha deixa de ser problema**: tolera ~5,5 mm de espessura com 0,5 mm de folga (7,5 mm pela inserção de 5,0). O que sobra é a **abertura da capinha**: 8,5 x 3,5 mm para a casca e, para o colar não ficar preso do lado de fora, 11,5 x 5,7 mm (capinha de abertura justa segura o colar fora da porta: aceitável, é só um amortecedor). Largura de 72 mm contra 70 a 77 mm: **sem mudança** (§4).

![alavanca v2](design/img/alavanca_v2.png)

## D1b.3 Flexão da PCB de 1,0 mm: a conta do E1b está certa, e o critério pede dois níveis

**Confirmado:** a mesma grelha de vigas do D1 (malha 0,5 mm, E = 17 GPa, razão 0,91 contra viga em balanço), agora com a placa de 1,0 mm **sem entalhe e engastada na zona de pads do GCT (9,4 x 3,0 mm)**, dá com 2 N na ponta **0,89 mm e 161 MPa** (deformação 0,95 %), no canto da zona de pads (x = 40,8; y = 3,0): é o 161 MPa do E1b (112 x (1,2/1,0)²). Os outros casos, 1,0 mm:

| carga | deflexão | tensão nominal | deformação |
|---|---|---|---|
| peso 1 g | 0,007 mm | 1 MPa | 0,01 % |
| 10 g | 0,069 mm | 14 MPa | 0,09 % |
| 2 N na borda livre (x = 36) | 0,13 mm | 52 MPa | 0,31 % |
| 5 N na borda livre | 0,32 mm | 131 MPa | 0,77 % |
| **2 N na ponta (x = 70)** | **0,89 mm** | **161 MPa** | **0,95 %** |
| 5 N na ponta | 2,23 mm | 402 MPa | 2,36 % |

Para comparar, no mesmo engaste: 1,2 mm dá 112 MPa e 1,6 mm dá 63 MPa com 2 N na ponta (a decisão 14, porém, é 1,0 mm).

### 100 MPa é o critério certo?
Não como critério único. O 100 MPa do D1 foi a **resistência à flexão do FR-4 (345 a 415 MPa, catálogo) dividida por ~3,5** (cobre, fadiga, concentração de tensão), pensado para carga **repetida**. Separando:
- **Carga repetida** (manuseio, balanço de 10 g): 14 MPa. O FR-4 aguenta mais de 10^7 ciclos a ~40 % da resistência (~140 MPa): **vida infinita com folga enorme**.
- **Carga ocasional** (empurrão de 2 N na ponta, rara): vale a **resistência estática com coeficiente de segurança 2 e fator de concentração Kt ≈ 1,5** (a grelha de 0,5 mm já suaviza parte do canto): `σ_nominal x 1,5 ≤ 345/2 = 172`, ou seja **σ_nominal ≤ ~115 MPa**. A placa lisa de 1,0 mm (161) **não passa**; com cobre e pads (94 a 106) passa.
- **Deformação (o que racha cobre e juntas):** 0,95 % (lisa) contra 0,55 % (cobre + pads). O cobre de 35 um escoa a ~0,2 %: um evento não rompe nada, mas **nenhum capacitor cerâmico, cristal, trilha fina ou solda de peça deve ficar nessa região** (limite usual de capacitor cerâmico: 0,05 a 0,1 %).
- **Sobrevivência de 5 N na ponta:** 402 MPa (lisa) e 234 (melhor mitigação), ambos acima de 345/1,5 = 230: **a placa pode trincar no canto da zona de pads** com um empurrão de ~2,9 N na ponta (lisa) ou ~4,9 N (melhor mitigação). **Os 5 N não são garantidos em 1,0 mm, qualquer que seja a mitigação** sem mudar a espessura. Proponho trocar o requisito de sobrevivência por "não trinca com 3 N na ponta" (pergunta 1).

### Mitigações sem cola e sem mudar a espessura (mesma grelha; deformação máxima no engaste)

| cenário | 2 N na ponta: deflexão / tensão / deformação | 5 N na ponta: tensão | passa 115 MPa? |
|---|---|---|---|
| A) base: placa lisa | 0,89 mm / 161 MPa / 0,95 % | 402 | não |
| B) cobre sólido nas 2 faces na zona de flexão (x 22 a 50, y 0 a 12) | 0,69 / 106 / 0,62 % | 266 | **sim** |
| C) cobre sólido nas 2 faces **em toda a placa** (GND nas duas camadas) | 0,56 / 100 / 0,59 % | 251 | sim |
| D) pads/anéis maiores do plugue: ancoragem de 11 x 3,5 mm | 0,80 / 150 / 0,88 % | 374 | não |
| E) B + D | 0,62 / 99 / 0,58 % | 248 | sim |
| **F) C + D** | **0,50 / 94 / 0,55 %** | 234 | **sim** |

Premissa do cobre: o fator de rigidez (EI com cobre sólido nas duas faces ÷ EI típico de placa com ~35 % de cobre) é **1,6** (conta: núcleo de 0,93 mm de FR-4 mais duas folhas de 35 um a 0,48 mm do centro, E = 110 GPa); estimativa a confirmar medindo uma placa de teste.

- **Recomendo F (C + D):** **GND sólido nas duas faces em toda a placa que o roteamento deixar** e **anel de cobre de ≥ 1,5 mm em volta dos dois furos oblongos** (até y = 3,5), cantos dos pads com raio ≥ 0,3. O B sozinho já passa (106 MPa); C/F é o caminho mais barato (sem peça, sem espaço) e deixa 94 MPa.
- **Largura da ligação:** o engaste de 9,4 mm é o que o plugue dá; **não há "ligação" a alargar**, só os pads (D). Ganho pequeno (161 para 150).
- **Furos de alívio:** **não recomendo**: o canto crítico é de flexão pura de seção cheia; um furo tira material e piora. Quanto a **vias e furos** que estejam na faixa y = 3 a 6, devem **sair dela** (sem stitching ali).
- **Posição das peças pesadas:** não muda a tensão do empurrão, mas muda o centro de massa e o balanço: RP2350A, flash, ULN2003A, regulador, botões e capacitores grandes **perto da borda do plugue (y < 12) e no meio (x 20 a 52)**.
- **Nada de capacitor cerâmico, cristal ou fusível** na zona crítica (x 28 a 44, y 2,5 a 8) nem em linha com ela até a ponta.

![flexão](design/img/flexao_v2.png)
![mapa](design/img/mapa_tensao_v2.png)

## D1b.4 Luva de espuma e colar (sem cola)

**Luva** (espuma de PU de célula aberta, uma em cada ponta, por atrito): bloco **15 x 24 x 6,5 mm** (13,0 de fenda + 2,0 de parede de fundo; 24 de largura = 22 mm da placa + 1 mm de parede de cada lado); **fenda de 0,8 mm** para a placa de 1,0 mm (20 % de compressão); **3,0 mm de espuma sobre o furo**, na face de baixo; na face de cima, **rebaixo de 4,6 x 3,6 x 1,3 mm** para o microfone (1,0 mm), com parede de 2,5 mm. **Retenção suposta ~1,4 N** (pressão da espuma 10 kPa a 20 %, duas faces, atrito 0,5, 50 % da área): **baixa; a medir** na Fase 2 (se não prender, aumentar a compressão para 30 % ou o comprimento da fenda).
**Zonas (no JSON):** nada de LED, botão ou peça alta em x < 13,3 e x > 58,7 (fenda 13,0 + 0,3 de tolerância).
**Folgas medidas sobre o contrato:** luva a **0,6 mm do pad do botão** (estimado 4,2 x 3,4; 1,0 mm do corpo de 3,4 x 2,6), a **1,12 mm do pad do LED M1** e **1,18 mm do pad de M12 (SAT)**; ao texto mais próximo: `LEVEL dBFS` a 1,0 mm, marca a 1,2 mm, "SAT" a 1,3 mm. **O botão é o ponto apertado:** se a luva passar 0,3 mm da tolerância, toca no pad.
A luva cobre a ponta inteira e o chanfro de 3 mm; a serigrafia **L e R fica coberta** (pergunta 4).

![luva](design/img/luva_colar_v2.png)

## D1b.5 `pcb_envelope.json`, versão 2

Mesmo quadro (origem no canto superior esquerdo, y para baixo). **Mudanças:** `board.thickness` 1,0; `outline` sem entalhe (8 vértices); `plug` do GCT (saliência 12,5, 2 oblongos 1,0 x 1,8 em (32,3; 2,1) e (39,7; 2,1), zona de pads x 31,3 a 40,7 / y 0 a 3,0, `body_keepout` y 0 a 3,5, `assumptions`); `mics` com furo Ø0,8, porta e espuma por baixo; **SAT 0805** (M12 igual aos outros, passo 3,65: 0,7 mm de folga pad a pad; o S5 do D1 some); `foam_sleeves` com dimensões, zonas e folgas; `keepouts` (luvas, furos, plugue, **`FLEX_COPPER` x 22 a 50, y 0 a 12**: GND sólido nas duas faces, sem cerâmico nem cristal); `phone_interface` (6 mm, colar); `heavy_parts_advice`; `silkscreen` com todos os textos pedidos (altura 1,0 mm, traço 0,15, **sem frase de saturação**); `changes_since_v1`.
**Serigrafia v2:** a conferência dá **0 conflitos** (texto sobre pad, sobre texto, sobre o corpo do plugue, sobre o contorno dourado, sobre o anel): números do medidor **em y = 4,7** (entre o corpo do plugue, até 3,5, e os pads dos LEDs, a 5,6), BATSCHAUER em y = 13,0 e a marca 1,0 mm acima do protótipo (como no D1). Pads estimados; a eletrônica refaz com os footprints (`gerar_envelope_v2.py`).

![envelope](design/img/envelope_v2.svg)
![serigrafia](design/img/serigrafia_conferencia_v2.svg)

## D1b.6 Números que dependem da eletrônica

1. **Geometria real do GCT:** saliência (12,5), centros e y dos oblongos (7,4 e 2,1), corpo (3,5), massa e **retenção das abas** (25 N supostos por aba: toda a D1b.2 escala com isso).
2. **Pads reais** dos LEDs 0805, botões e microfone (hoje estimados) e a **posição do furo acústico** no encapsulamento do IM72D128VV01.
3. **Cobre sólido** nas duas faces e anéis maiores nos oblongos (F): confirmar com o roteamento que cabe; o fator de rigidez de 1,6 é estimado.
4. Se a Fase 2 medir retenção de aba abaixo de ~17 N, a carga de projeto de 2 N na borda livre deixa de passar (limite = 3,0 N x capacidade/25).

## D1b.7 Perguntas para o design/gestão

1. **Critério de flexão em dois níveis** (D1b.3): estático σ_nominal x 1,5 ≤ 172 MPa (~115 MPa) para a carga ocasional de 2 N na ponta, mais vida infinita para a repetida; e **o requisito de sobrevivência de 5 N na ponta relaxado para 3 N** (em 1,0 mm nenhuma mitigação sem mudar a espessura passa 5 N)? Ou a gestão prefere mudar a espessura (1,6 mm dá 63 MPa com 2 N e 157 MPa com 5 N na ponta)?
2. **Cobre sólido nas duas faces** (mitigação F) vira regra do roteamento (`FLEX_COPPER` e GND em toda a placa), com vias de stitching fora da faixa y 3 a 6?
3. **Colar de silicone solto** (sem pré-carga, desliza na casca) em vez de calço fixo: aceito? Pré-carga axial de 0,05 mm já ejeta o plugue com 8 N.
4. **Serigrafia L e R** fica coberta pelas luvas (x < 13,3): imprimir L/R nas próprias luvas, ou deslocar os textos (a zona de botões e LEDs não tem espaço)?
5. **Retenção da luva** (~1,4 N suposta) é baixa: aceitar, ou prender com um pino de 0,8 mm numa abertura da placa (a SPEC §10 fechou "sem cola"; furo não foi dito)?
6. Com 12,5 mm de plugue a **capinha deixa de limitar** (até ~5,5 mm). Registrar na SPEC?

---

# D3, arte da PCB (face de cima), R3MIC, SPEC §10 itens 13 a 17

Revisão: **R3MIC**, versão A. Arquivos novos: `design/gerar_arte_d3.py`, `design/arte_d3.json` (**o arquivo que a E4 importa**), `design/img/arte_face_cima.svg`, `design/img/arte_conferencia.json`, `design/fontes/LICENSE_STIX_OFL.txt`, `design/pcb_envelope_v2.json` (cópia da v2) e `design/pcb_envelope.json` agora em **versão 2.1** (só os botões e a serigrafia mudaram, ver D3.2).

## D3.1 A arte como dados

- **Marca "Liebling" em cobre exposto (ENIG):** polígonos com furos (as letras b e e) gerados do contorno da fonte **STIX General Bold Italic**, **SIL Open Font License 1.1**. **Nada foi baixado:** é a fonte que já acompanha o matplotlib instalado no venv do CadQuery (`matplotlib/mpl-data/fonts/ttf/STIXGeneralBolIta.ttf`); a licença está em `design/fontes/LICENSE_STIX_OFL.txt` (a OFL permite usar e embutir; a fonte não é redistribuída aqui, só os contornos das 8 letras). Tamanho de 3,5 mm, **x 21,0 a 33,05, y 8,85 a 12,01** (linha de base 11,3; as descidas do "g" chegam a 12,0). Regular e Bold Italic foram comparadas: na regular as pontas finas perdem 9,5 % da área num disco de 0,127 mm; na bold perdem **3,9 %** (1,8 % com 0,10 mm), só em pontas de serifa, o que cabe no mínimo de cobre de 0,127 mm da JLCPCB.
- **Contorno dourado** (polilinha, 0,22 mm, a 0,8 mm da borda, aberta a ±5,4 do centro), **anéis dourados** dos microfones (raio 3,2 mm no centro do traço, 0,3 de largura) e **chanfros** (`edge_cuts`: 1,5 mm no lado do plugue, 3 mm na frente, 8 vértices): copiados do contrato v2.
- **Serigrafia branca:** fonte de traços própria (script, sem licença de terceiros), **altura 1,0 mm, traço 0,16 mm**, em polilinhas por texto (`layers.F.Silkscreen.strokes`) e também como objetos de texto do KiCad (`kicad_text`: posição do centro, tamanho 0,8 x 1,0, espessura 0,16). Textos: `LEVEL dBFS`, `GAIN dB`, `BATSCHAUER`, os 11 números do medidor (-42 a 0) e `SAT`, os rótulos de ganho (0, +12, +24, +36, +42), `+`, `-`, `L`, `R`. **Sem frase de saturação.**
- **Camadas no JSON:** `edge_cuts`, `layers.F.Cu.exposed` (`brand`, `contour`, `mic_rings`), `layers.F.Mask` (a abertura de máscara é igual ao cobre exposto; nenhuma abertura sobre a serigrafia), `layers.F.Silkscreen`, e `inked_bboxes` (a caixa de tinta de cada texto, já com a meia largura do traço).
- **Conferência** (`img/arte_conferencia.json`, com a geometria real dos traços e a marca, não estimativas de texto): **0 conflitos** de texto sobre texto, texto sobre pad (estimado), texto sobre o corpo do plugue, sobre o contorno dourado, sobre o anel ou sobre a borda.

![arte](design/img/arte_face_cima.svg)

## D3.2 Cor x número x significado, outra vez, com a BOM E1c e o brilho

| posição (x) | LED / código | cor | dBFS (serigrafia) | significa | resistor | PWM para igualar (E1c) |
|---|---|---|---|---|---|---|
| M1 a M6 (15,9 a 34,2) | KT-0805G, C2297 | verde | -42, -36, -30, -24, -20, -16 | baixo, baixo, baixo, baixo, bom, bom | 2,2 kΩ | 72 % |
| M7 a M9 (37,8 a 45,1) | KT-0805Y, C2296 | amarelo | -12, -9, -6 | forte: alvo dos picos do bayan | 330 Ω | 80 % |
| M10, M11 (48,8 e 52,4) | NCD0805R1, C84256 | vermelho | -3, 0 | limite, no teto | 470 Ω | 100 % |
| M12 (56,05) | KT-0805B, C2293 | azul | texto "SAT" | saturou (pisca com os dois vermelhos) | 470 Ω | 88 % |
| G1 a G15 (21,5 a 50,5) | KT-0603W, C2290 | branco | 0, +12, +24, +36, +42 (G1, G5, G9, G13, G15) | 0 a +42 dB em passos de 3 dB | 330 Ω | ~33 a 100 % |

Conferido: **cor x número x significado batem com a SPEC §3 e com a BOM E1c** (6 verdes, 3 amarelos, 2 vermelhos, 1 azul; 15 brancos); a ordem física M1..M12 é a ordem dos GPIO0..11 (verdes 0-5, amarelos 6-8, vermelhos 9-10, azul 11); os 12 do medidor são **0805** (SAT agora igual aos outros). **Brilho:** os 12 do medidor ficam **iguais em ~45 mcd** (46 vermelho, 56 amarelo, 63 verde e 51 azul brutos, igualados por PWM; o vermelho é o limite e fica ~10 % abaixo dos 50 mcd pedidos); a barra branca fica em **~25 mcd, 56 % do medidor ≈ metade**, com a ressalva da E1c de ±2:1 de placa a placa na corrente dos brancos (sem controle de Vf). As correntes de ensaio do vermelho e do amarelo (20 mA) são hipótese da eletrônica.

**Achado do D3 (afeta o contrato):** a BOM E1c escolheu o botão **TS-1187A (C318884), 5,1 x 5,1 x 1,5 mm**, mas o protótipo e o contrato v2 desenhavam um botão de **3,4 x 2,6 mm**. Com 5,1 mm (envelope com as pernas **suposto** 6,3 x 6,3) o botão em x = 16 invade a luva (borda a 13,3) e bate em BATSCHAUER, em GAIN dB e no rótulo "−". **Ajuste feito no contrato 2.1:**
- botões em **(17,1; 14,3) e (54,9; 14,3)** (antes x = 16 e 56, y = 15,5); y = 14,3 para que o pad do botão (até y 17,45) não toque o rótulo "+42" (y 17,6 a 18,8);
- marca e BATSCHAUER passam a x = 21,0 (antes 14,5 e 14,7) e `GAIN dB` a x = 46 (antes 36);
- glifos `+` e `-` em y = 19,4.
Alternativa a decidir pela gestão e pela eletrônica: **um botão menor** (até ~3,9 x 3,0 mm, Basic) devolve as posições do protótipo.

## D3.3 A luva de espuma e a folga de 0,6 mm (botão e LED M1)

Luva: fenda de **13,0 mm de profundidade ± 0,3** (borda da luva em x = 13,3 no pior caso; o espelho, em x = 58,7).

| item | folga à luva (13,3) com o botão **em x = 16** (o do protótipo) | com o botão **em x = 17,1** (contrato 2.1) |
|---|---|---|
| botão TS-1187A, envelope suposto 6,3 | **−0,45 mm (invade)**: borda do pad em 12,85 | **0,65 mm** |
| botão, corpo de 5,1 | −0,25 mm (invade) | **1,25 mm** |
| pad do LED M1 (0805, 2,95 estimado) | 1,12 mm | 1,12 mm |
| pad do LED M12 (SAT) | 1,18 mm | 1,18 mm |
| texto `LEVEL dBFS` e números `-42`, `SAT` | 0,92 a 1,12 mm | 0,92 a 1,12 mm |

Conclusões:
1. **O LED M1 mantém folga de 1,1 mm** (acima dos 0,6 mm pedidos), com a luva de 13,0 mm.
2. **O botão TS-1187A de 5,1 mm NÃO mantém 0,6 mm em x = 16**: mover para **x ≥ 17,05** (propus 17,1) resolve e **a luva continua de 13,0 mm**. Se a eletrônica preferir manter o botão em x = 16, **a luva tem de ter fenda ≤ 11,9 mm** (11,95 = 16 − 3,15 − 0,6 − 0,3).
3. **Limite inferior da luva:** a espuma Ø10 em torno do microfone chega a x = 11,5; com a tolerância de 0,3 a fenda não pode passar de **11,8 mm** para baixo. A fenda de 11,8 a 11,9 mm é o piso e perde ~9 % da área de atrito (a retenção, já baixa, de ~1,4 N cai para ~1,3 N): **só encolher se o botão não puder sair de x = 16.**
4. O envelope das 4 pernas do botão (6,3 x 6,3) é suposto: se o footprint real for 0,3 mm maior de cada lado, o x mínimo do botão sobe para 17,35 (a 54,65 no outro lado; a folga ao último LED de ganho G15 cai a 0,33 mm).

## D3.4 O que a E4 precisa de mim (portão P): contorno, zonas, posições fixas e o que pode mover

Fonte: `design/pcb_envelope.json` (2.1) e `design/arte_d3.json`. Quadro: origem no canto superior esquerdo, y para baixo (KiCad), face de cima = F.Cu; z = 0 face de baixo.

**Parâmetros do contorno:** placa **72 x 22 x 1,0 mm** (tolerância pedida ± 0,05), 2 camadas, sem entalhe, polígono `board.outline` de 8 vértices (chanfro 1,5 mm no lado do plugue e 3 mm na frente), cobre a ≥ 0,3 mm da borda, máscara preta fosca, ENIG.

**Posições FIXAS (não mover):**
- plugue GCT em x = 36 (casca 8,25 x 2,40, 12,5 mm além da borda; pads A/B e abas conforme o desenho: B y 0,2 a 1,0; A y 1,7 a 2,5; abas 1,0 x 1,8 em x = 36 ± 3,7, y 1,3 a 3,1);
- microfones em (6,5; 11) e (65,5; 11): 59 mm entre si, furo Ø0,8, porta por baixo;
- os **12 LEDs do medidor** (M1..M12: x = 15,9 + 3,65 i; y = 6,3) e os **15 LEDs de ganho** (x = 21,5 + 29/14 i; y = 15,5);
- a **marca, o contorno dourado, os anéis** e a **serigrafia** (posições em `arte_d3.json`).

**Zonas de exclusão:**
- **luvas**: x < 13,3 e x > 58,7, a placa inteira (y 0 a 22): nenhuma peça além do microfone; nada alto;
- **corpo do plugue**: x 30,5 a 41,5, y 0 a 3,5 (suposto): sem peça e sem serigrafia;
- **furo acústico**: círculo r = 0,7 mm (Ø0,8 + 0,3): sem cobre de outra rede, sem via;
- **FLEX_COPPER** x 22 a 50, y 0 a 12: **GND sólido nas duas faces, sem capacitor cerâmico, cristal nem via em y 2,5 a 8, x 28 a 44**; LEDs e resistores podem ficar;
- a faixa dourada fica aberta junto ao plugue (a polilinha termina a ±5,4 do centro).

**O que a eletrônica PODE mover** (o design não fixa; o `pcb_envelope.json` dá só as restrições):
- **os 2 botões**, desde que fiquem em y ~ 13 a 15, x ≥ 17,05 (esquerdo) e ≤ 54,95 (direito), sem tocar a luva a menos de 0,6 mm, e que os glifos `+` e `-` acompanhem (ajuste do script);
- **tudo o que não é LED, botão, microfone, plugue ou arte:** RP2350A, flash, ULN2003A (2), LDO, cristal, indutor, resistores e capacitores: livres na região central x 14 a 58, **fora** dos pads e da serigrafia, **perto da borda do plugue (y < 12) e no meio** (centro de massa), e **na face de baixo** quando o roteamento pedir (a face de baixo é toda livre, exceto sob as luvas: x < 13,3 e x > 58,7 só tem a espuma de 3 mm sobre o furo);
- os **números do medidor** podem subir ou descer 0,3 mm se um pad exigir (hoje y = 4,7, entre o corpo do plugue e os pads dos LEDs).

**Pedidos de contrato à E4/eletrônica:**
1. confirmar o footprint do TS-1187A (envelope das pernas) e aceitar a mudança de posição dos botões (D3.2);
2. pads reais dos LEDs 0805 e 0603: rodar `gerar_arte_d3.py` outra vez (os pads estimados estão em `pcb_envelope.json`) e devolver a lista de conflitos;
3. o contorno dourado e os anéis são **cobre isolado** (sem rede) ou GND, à escolha da E3; a marca idem;
4. nenhuma abertura de máscara sobre serigrafia; a serigrafia **L** e **R** (x = 6,5 e 65,5, y = 19,4) fica **sob a luva**.

## D3.5 Perguntas para o design/gestão

1. **Botão:** mover o TS-1187A para x = 17,1 e 54,9 (contrato 2.1) ou trocar por um botão de até 3,9 x 3,0 mm para manter o desenho do protótipo?
2. A luva fica em **13,0 mm de fenda** (botões movidos) ou **11,9 mm** (botões onde estavam)?
3. **L e R** ficam sob a luva (invisíveis com ela posta): imprimir L/R na própria luva?
4. A marca em **fonte STIX Bold Italic** (OFL; já na máquina) serve, ou o J quer outra fonte (a E4 aceita qualquer polígono)?
5. O envelope das 4 pernas do TS-1187A (6,3 x 6,3) é suposição: a eletrônica o confirma com o footprint do KiCad.

---

# D4, novo layout da face de cima, marca em ENIG, variantes V1 e V2 (SPEC §10 itens 18 a 24)

Revisão: **R3MIC**, versão A. **Nada foi roteado** nem posicionado por trilhas; as posições de peças abaixo são só de empacotamento por área. Referência de layout: `design/img/referencia_layout_j.png` (respeitei o layout; os microfones continuam sendo os 2 IM72D128VV01 com luva).
Arquivos novos: `design/gerar_d4.py`, `design/arte_d4.json` (arte: marca em polígonos, contorno, anéis, serigrafia), `design/d4_resultados.json`, `design/pcb_envelope.json` (**versão 3**; a 2.1 ficou em `pcb_envelope_v2_1.json`), figuras `design/img/layout_v1.svg/.png`, `layout_v2.svg/.png`, `layout_v2_tssop.svg/.png`.

## D4.1 Novo layout da face de cima (72 x 22 x 1,0 mm, igual em V1 e V2 até y = 22)

| fileira | y (mm) | observação |
|---|---|---|
| plugue GCT e corpo | 0 a 3,5 | como está (zona sem peça nem silk) |
| `+` e `-` (glifos) | 2,4 | acima dos botões |
| `GAIN dB` | 4,7 | centrado em x = 36; 0,6 mm da zona do plugue |
| **barra de ganho**: 15 LEDs 0603 | **7,0** (pads 5,8 a 8,2) | **2,3 mm do corpo do plugue**; passo **2,0 mm**, x = 22 a 50 (era 2,07) |
| **botões TS-1187A** 5,1 x 5,1 nas pontas da barra | centro **(17,1; 7,0)** e **(54,9; 7,0)** | folga de 0,65 mm às luvas (13,3 e 58,7), 0,77 ao primeiro e último LED de ganho |
| números 0 / +12 / +24 / +36 / +42 | 9,4 | sob os LEDs G1, G5, G9, G13, G15 |
| marca "Liebling" | linha de base 12,9 (caixa y 10,45 a 13,61, x 29,97 a 42,03) | cobre exposto, centrada em x = 36 |
| marca "BATSCHAUER.AUDIO" | centro 15,2 (caixa y 14,13 a 16,27, x 21,68 a 50,32) | cobre exposto |
| **barra de feedback**: 11 LEDs + SAT, 0805 | **17,2** (pads 16,5 a 17,9) | x = 15,9 a 56,1, passo 3,65, **da esquerda para a direita, nível crescente** (-42 verde ... 0 vermelho, SAT azul) |
| números de dBFS e `SAT` | 18,7 | embaixo dos LEDs |
| `LEVEL dBFS` | 20,2 | embaixo dos números, centrado |
| contorno dourado | a **0,55 mm** da borda (era 0,8) | ajustado para a serigrafia de baixo ficar **dentro** do contorno (a ~0,55 mm da linha) |
| microfones L (6,5; 11) e R (65,5; 11), luvas | como estão | `L` e `R` em y = 19,4 sob a luva |

O botão é o limite horizontal (x 17,1 e 54,9). A barra de ganho ficou em **y = 7,0**, o que o J pediu ("em torno de 7 mm"): fica a 2,3 mm do corpo do plugue, fora da zona de pads e dentro da faixa de flexão (cobre sólido de GND, sem cerâmico).
**Conferência de serigrafia: 0 conflitos** (texto sobre texto, sobre pad estimado, sobre a zona do plugue, sobre o contorno dourado, sobre a borda; margem de 0,15 mm), com a caixa de tinta real de cada texto e das duas marcas.

![V1](design/img/layout_v1.png)

## D4.2 Marca toda em ENIG

- **"Liebling"**: STIX General Bold Italic (SIL OFL 1.1, a mesma de D3, já no matplotlib; nada baixado), tamanho 3,5 mm. Perda nas pontas finas por abertura morfológica: **1,8 % a 0,10 mm, 3,9 % a 0,127 mm, 7,9 % a 0,15 mm** (só pontas de serifa; o mínimo de cobre da JLCPCB é 0,127 mm, então vale o risco documentado no D3).
- **"BATSCHAUER.AUDIO"**: **letras desenhadas por script** (fonte de traços grossa, sem serifa, sem licença de terceiros), cap de 1,8 mm, **traço de 0,34 mm** em toda a extensão e pontas arredondadas: **sem perda de pontas finas** (traço duas vezes o mínimo de 0,15 mm). Convertida em polígonos (81 cápsulas que se sobrepõem na mesma rede; a E4 mescla na importação) e em polilinhas com largura. Não é a DIN da imagem de referência: é uma sans monolinear grossa; se o J quiser um desenho mais parecido, a alternativa OFL que já está na máquina é a Michroma (regular, larga), ainda não testada para ENIG.
- Todo o resto da serigrafia branca fica com altura 1,0 mm e traço 0,16 mm.

## D4.3 Variantes V1 e V2 (`pcb_envelope.json` v3, `variants`)

**V1 (interface na frente, resto atrás), 72 x 22 mm.** Face de cima = a arte acima. Face de baixo: tudo o mais (RP2350A, 2 x ULN2003A, flash, cristal, LDO, ESD, indutor, 62 passivos, 6 pontos de teste: 76 peças móveis, área de pátio **450 mm²** com os pátios que usei: 0402 1,9 x 1,0; 0603 3,0 x 1,5; QFN 8,29 x 8,29; SOIC-16 7,49 x 10,49; SOIC-8 7,4 x 5,4; cristal 3225 4,2 x 3,4). Área livre atrás (menos luvas, zona do plugue, FLEX x 22 a 50 y 0 a 12 e a borda de 0,3 mm): **644 mm²**. Empacotador por área: **as 76 peças cabem com 0,25 mm entre pátios**; com 0,5 mm, o empacotador guloso deixa 16 resistores de fora (utilização de 70 %): **cabe, mas apertado**, e a E4 precisa fazer à mão (já fez um parecido). Risco: face de baixo com peças de 1,75 mm de altura.

**V2 (todos os componentes na frente).** Com este layout a face de cima, até y = 22, tem **só 245 mm² livres** (depois de LEDs, botões, marca, textos, plugue, luvas, FLEX e a borda de 0,9 mm junto ao contorno dourado) contra **450 mm² de peças**: **não cabe em 72 x 22**. Acrescentei uma **tira de componentes abaixo do medidor** (a arte de y < 22 fica igual; o contorno dourado fecha com uma linha reta em y = 21,45); a tira usa toda a largura (as luvas de 24 mm cobrem só y -1 a 23).

| opção | D2 mínimo (pátios a 0,25 mm) | D2 com folga (0,5 mm) | área da placa |
|---|---|---|---|
| **ULN2003A em SOIC-16** (como hoje) | **30,0 mm** | **30,5 mm** | 72 x 30,5 = 2 185 mm² |
| **ULN2003A em TSSOP-16** (C126289, Extended, pátio 7,4 x 5,4) | **28,5 mm** | **29,0 mm** | 72 x 29,0 = 2 077 mm² |

O TSSOP reduz D2 em **1,5 mm** (de 30,5 para 29,0). Entrego as duas no JSON (`variants.V2.indicative_front_placement` e `..._tssop`, posições indicativas de empacotamento, sem roteamento) e nas figuras `layout_v2.png` (D2 = 30,5) e `layout_v2_tssop.png` (D2 = 29,0). A V2 mantém a largura de 72 e o plugue no centro.

![V2](design/img/layout_v2.png)
![V2 TSSOP](design/img/layout_v2_tssop.png)

## D4.4 Riscos

1. **V2 é uma placa 39 % maior em área (72 x 30,5):** o braço do empurrão na borda livre passa de 20 para ~28,5 mm: a força em cada aba do GCT sobe ~43 % (de 16,6 N para ~24 N com 2 N, margem de 1,5 para ~1,05 com os 25 N supostos), e o centro de massa vai de 11 para ~13-14 mm da borda: **a flexão e a retenção do plugue pioram na V2**; o 3 N na ponta (D1b) muda pouco (a asa fica mais larga). A V2 pede novo estudo de alavanca (não feito aqui).
2. **V1 é montagem em duas faces** (≈ + US$ 34 por pedido, E4) e a face de baixo fica apertada (utilização de 70 %).
3. **Marca em ENIG junto de peças:** na V1 a marca está em cima e não há peça sob ela; na V2 não há peça no cobre exposto (as peças ficam a ≥ 0,3 mm das caixas de texto).
4. O empacotamento é guloso (primeiro encaixe): um posicionamento à mão pode reduzir D2 em ~1 a 2 mm.
5. As luvas de 24 mm cobrem y -1 a 23: na V2 a tira abaixo de 23,2 fica fora da luva e **peças em x < 13,3 e x > 58,7 aparecem lá** (a luva não as cobre).
6. O botão TS-1187A está a 0,65 mm das luvas (envelope das pernas suposto); o `T_L`/`T_R` ficam sob a luva.

## D4.5 Perguntas para o design/gestão

1. **V1 (72 x 22, duas faces, +≈ US$ 34 por pedido) ou V2 (72 x 30,5 ou 29,0 com TSSOP)?** A V2 pede nova checagem de flexão.
2. **ULN2003A em TSSOP-16** (+1 tipo Extended) para a V2: vale 1,5 mm de profundidade?
3. **"BATSCHAUER.AUDIO":** a sans monolinear de traços grossos (0,34 mm) serve ou o J prefere outra fonte (testar a Michroma)?
4. O contorno dourado a **0,55 mm** da borda (era 0,8) passa para o J?
5. Na V2, a linha dourada fecha em y = 21,45 e a tira abaixo é "fora da frente": aceitável visualmente?

---

# D5, V1 escolhida: envelope v4, alturas e folgas da face de baixo, serigrafia com pads reais (SPEC §10 item 25)

Revisão: **R3MIC**, versão A. **V1 = 72 x 22 x 1,0 mm, interface na frente, resto atrás, duas faces.** Não roteei nada nem falei de trilhas. Fontes lidas (não alteradas): `pcb/kicad/liebling_v1.kicad_pcb`, `pcb/build/posicionamento_v1.json`, `POSICIONAMENTO.md`.
Arquivos novos: `design/gerar_d5.py`, `design/pcb_envelope.json` (**versão 4, só V1**), `design/pcb_envelope_v3.json` (cópia da v3), `design/pcb_envelope_v2_arquivo.json` (V2 e V2-TSSOP arquivadas), `design/arte_d5.json` (arte final: marca, serigrafia, contorno), `design/d5_resultados.json`, figuras `design/img/baixo_v1.png/.svg`, `corte_v1.png`, `serigrafia_cima_v1.svg`.

## D5.1 Envelope v4 (V1 única)

- **Plugue GCT, confirmado no KiCad e no desenho:** abas (pads oblongos 1,0 x 1,8, furo passante) em **x = 36 ± 3,7 e y = 2,3** (o contrato v3 dizia 2,1: corrigido); fileira **A** com centro em **x = 35,875 (−0,125)**, y 1,7 a 2,5; fileira **B** com centro em **x = 36,125 (+0,125)**, y 0,2 a 1,0; 12 pads de 0,3 x 0,8 em cada fileira, passo 0,5 (A1 à esquerda, B1 à direita). Estão em `plug.rows` e `plug.tabs`.
- **Posições finais V1:** `placement_v1` traz as 32 peças da frente (J1, 2 microfones, 27 LEDs, 2 botões) e as **76 de trás** (U1 em (17,6; 13,0) a 180 graus; U4 (30; 16); U5 (54; 16); U2 (27; 7,75); Y1 (18,45; 19,2); L1 (16; 7,55); U6 (43,9; 2,11); U3 (48,5; 2,11); 62 passivos; 6 pontos de teste) e uma tabela com caixa de pads e altura de cada uma. **0 poses divergentes** entre o KiCad e o `posicionamento_v1.json`.
- **Variante V1 única:** a chave `variants` saiu do envelope; V2 e V2-TSSOP ficam em `pcb_envelope_v2_arquivo.json`.
- **Ajuste por causa dos pads reais do TS-1187A (lidos do KiCad):** o pad vai de x 13,6 a 20,6 e de 51,4 a 58,4, y 4,75 a 9,25 (7,0 x 4,5 mm), maior que o envelope de 6,3 x 6,3 suposto no D3/D4. **Folga às luvas no pior caso: 0,30 mm** (0,60 nominal), não os 0,65 estimados.

## D5.2 Alturas e folgas da face de baixo (V1)

**Alturas usadas** (máximo de ficha de memória; as marcadas SUPOSTO a E4 confere): SOIC-16 1,75 (ULN2003A), SOIC-8 1,75 (flash), **RP2350A QFN-60 0,9 (SUPOSTO)**, **indutor AOTA 1,0 (SUPOSTO)**, cristal 3225 0,9 (SUPOSTO), SOT-23-6 1,45, SOT-23 1,3, 0603 0,95, 0402 0,6, resistor 0402 0,45. Soma-se **0,10 de solda e 0,10 de empenamento/espessura**: **a peça mais alta de baixo chega a 1,95 mm abaixo da face de baixo** (U4, U5, U2).

| contra o que | folga nominal | pior caso | como |
|---|---|---|---|
| **parede de baixo da luva** (3,0 mm, até 2,1 comprimida 30 %) | **1,15 mm** | **0,15 mm** | 3,0 − 1,85 nominal; 2,1 − 1,95 no pior caso. A placa deitada de costas na mesa apoia nas duas luvas: **nenhuma peça de baixo toca a mesa** |
| **luva, no sentido do comprimento** (a luva abraça a placa só em x < 13,3 e x > 58,7) | **nenhuma peça de baixo (nem de cima) está dentro da luva** | 0,24 mm das duas mais próximas | a peça de baixo mais perto da borda da luva (13,3 no pior caso, 13,0 nominal): **C104 e C117** (0402 de 0,6) a **0,24 mm** (0,54 nominal); depois C304/C305 a 0,37 (lado direito), **U1** a 0,45 (0,9 de altura), C301 a 0,47; o indutor L1 (1,0) a 1,2 e o **U5 (1,75) a 1,25** |
| **botão TS-1187A** (pad real) contra a luva | 0,60 mm | 0,30 mm | a espuma de 2,5 mm de altura fica ao lado do botão de 1,5: só encosta se a luva embarrigar; o êmbolo está a 5 mm da borda |
| **pad do LED M1 e M12** contra a luva | 1,5 mm (M1, pad a 14,5) | 1,2 mm | LEDs 0805 reais |
| **aba do plugue (sai ~0,5 mm + solda 0,3 pela face de baixo, SUPOSTO)** | a peça de baixo mais perto é o **R203 (0,45 de altura)**, a **0,92 mm** das abas | o mesmo | nenhuma peça fica sob o corpo do plugue (x 30,5 a 41,5, y 0 a 3,5) |
| **celular / capinha** | peça mais próxima da borda do plugue: **R430 a 0,80 mm** (0,45 de altura), U3 e U6 (SOT-23 de 1,3 e 1,45) a 0,86 mm | com a placa a 5,4 mm do corpo e a guinada do plugue (0,59 mm no canto), a distância da peça mais próxima a uma face plana é **5,6 mm** | capinha de **até ~5,6 mm** de espessura na boca da porta antes de a peça de baixo encostar (a de 5,9 do E1c vale sem peças de baixo); capinha comum (≤ 3 mm): **folga ≥ 2,6 mm** |
| **colar de silicone** (11,25 x 5,4 x 0,5, a ~6,2 mm da borda da placa) | nenhuma peça a menos de 5 mm | o mesmo | o colar fica sobre a casca do plugue, longe da placa |

**A luva abraça a placa (fenda de 0,8, parede de baixo de 3,0):** peça alta atrás **iria contra a espuma** se estivesse em x < 13,3 ou x > 58,7: **não há nenhuma** (as regras de luva do posicionamento valeram). O limite é a folga lateral de 0,24 a 0,30 mm do pior caso.
Toda a conta de altura é **de ficha de memória e de suposições marcadas**, não de medição; o pior caso empilha tolerâncias de forma pessimista.

![baixo](design/img/baixo_v1.png)
![corte](design/img/corte_v1.png)

## D5.3 Serigrafia da face de cima, conferida com os pads reais (98 pads do KiCad)

A conferência de D4 usava pads estimados; refeita com os **pads reais** achou **1 conflito**: o número `+42` (sob o LED G15) tocava o pad 3 do botão da direita (SW2). **Correção:** números do ganho em **y = 10,0** (antes 9,4) e "Liebling" 0,3 mm para baixo (linha de base **13,2**; caixa y 10,75 a 13,91; "BATSCHAUER.AUDIO" fica em 14,13 a 16,27). Resultado: **0 conflitos de texto sobre pad (real), sobre texto, sobre o contorno dourado, sobre a borda**; **menor folga: 0,17 mm** (`+42` ao pad 3 do SW2); a marca em ENIG fica a **0,23 mm** do pad mais perto. As posições novas estão em `pcb_envelope.json` (`silkscreen.texts`) e em `arte_d5.json`.
A figura `design/img/serigrafia_cima_v1.svg` mostra a arte sobre os pads reais.

## D5.4 Riscos

1. **U2 (flash SOIC-8, 1,75) está dentro da faixa de flexão (x 22 a 50, y 0 a 12)** em (27; 7,75), e **U3 e U6 (SOT-23) ficam a 3 a 8 mm do canto de máxima tensão** da zona de pads do plugue: com 2 N na ponta a deformação nesses pontos pode passar de ~0,3 % (D1b); a regra do cobre sólido de GND ajuda, mas o ideal é afastá-los da faixa (pedido à E4).
2. **C104 e C117 a 0,24 mm da borda da luva** no pior caso: pedir à E4 afastá-los 0,3 mm (x ≥ 13,85).
3. **Alturas de ficha de memória:** RP2350A 0,9, indutor 1,0 e cristal 0,9 são suposições; se o indutor for 1,5 a folga à parede de baixo cai em 0,5.
4. **Folga ao pior caso da parede de baixo é 0,15 mm** (espuma comprimida em 30 %, empenamento): aceitável, nenhuma peça toca a mesa nem a luva.
5. **Capinha:** as peças de baixo limitam a espessura a ~5,6 mm na boca da porta (nenhuma capinha comum chega perto).
6. Botão TS-1187A a 0,30 mm da luva no pior caso: se a luva embarrigar, a espuma encosta na lateral do botão (sem pressionar o êmbolo).

## D5.5 Perguntas para o design/gestão

1. A E4 pode afastar **C104 e C117** (e o **U2**, **U3**, **U6** da faixa de flexão) antes do portão P?
2. A luva de **3,0 mm** de parede de baixo é suficiente (folga pior caso de 0,15) ou subimos para 3,5 mm? (muda a altura total para 7,0 mm)
3. A E4 confirma as **alturas suposta** do RP2350A, do indutor e do cristal na ficha para fechar este estudo?

---

# D6, acabamento da face de cima: 4 opções (A atual; B, C, D = aproximações da imagem de referência)

Revisão: **R3MIC**, versão A, V1. Referência do J: `design/img/referencia_acabamento_j.png` (conceitual; vale **BATSCHAUER.AUDIO**, não "BATSCHAUR"). **Nada foi roteado e `pcb/kicad/liebling_v1.kicad_pcb` não foi alterado** (as cópias só para render estão em `pcb/build/liebling_v1_arteA..D.kicad_pcb`).
Arquivos novos: `design/acabamento_d6.py` (gera as opções), `design/arte_d6_A.json` a `_D.json` (arte de cada uma: polígonos de cobre exposto, linhas, serigrafia, contorno), `design/d6_resultados.json`, `pcb/acabamento_aplica.py` (KiCad python: aplica a arte numa cópia) e `pcb/acabamento_render.py` (renders claros; importa o `render_claro.py` sem alterá-lo). Figuras em `design/img/`: `acabamento_A..D.svg/.png`, `acabamento_comparacao.png`, `render_acabamento_A..D_cima.png`, `_cima_leds.png`, `_perspectiva.png`.

## D6.1 As quatro opções

| | A (atual, D5) | B refinada | C aproximada | D mais próxima |
|---|---|---|---|---|
| "BATSCHAUER.AUDIO" | traço 0,34 monolinear | **DejaVu Sans Bold comprimida a 85 %**, preenchida, cap 1,8 mm, 23,7 mm de largura | = B | = B |
| "Liebling" | STIX Bold Italic | igual | igual | igual |
| linhas separadoras (x 14 a 58) | não | **sim**, serigrafia 0,15 | sim, serigrafia 0,15 | sim, **cobre ENIG 0,2** |
| anéis dos microfones | fio r 3,2 x 0,3 | fio r 3,2 x 0,3 | **anel largo** Ø9,6 (largura 1,3) com **8 pontos Ø0,5** | = C |
| emblema LB + 3 ondas | não | não | **geométrico**: anel Ø5,2 + L e B (STIX Bold Italic) + 3 arcos de 0,3 | **ornamentado**: anel duplo (0,35 e 0,15) + 2 floreios de 0,15 |
| 5 almofadas douradas sob o plugue | não | não | não | **sim** (decorativas) e "GAIN dB" alinhado à esquerda |
| contorno dourado | 0,22 a 0,55 da borda | **0,35** a 0,65 | **0,40** a 0,70 | 0,40 a 0,70 |
| cantos chanfrados | 1,5 atrás / 3,0 frente | **4 x 3,0** | **4 x 3,5** | **4 x 4,0** |
| luva sobre os anéis | n/a | n/a | fecha (anel escondido) | **janela circular Ø10,4** na parede de cima |

![comparação](design/img/acabamento_comparacao.png)

**Viabilidade (ENIG/JLCPCB) e conferência, todas com 0 conflitos de texto sobre pad, sobre texto, sobre o contorno e sobre a marca** (rodado com os 98 pads reais da face de cima):
- **Cobre exposto:** letras de "BATSCHAUER.AUDIO" com haste de ~0,42 mm; perda nas pontas finas (abertura morfológica) **0,6 % a 0,127 mm e 1,0 % a 0,15 mm**. "Liebling" (STIX): 2,5 % e 4,4 %. Letras do emblema: 0,4 % e 1,5 %. **Linhas de 0,2 e 0,3 mm e anel com web de 0,4 mm** (anel 1,3 mm com furo de 0,5): acima do mínimo de 0,15 mm. **Floreios de 0,15 mm (D)** estão no limite e são frágeis; o filigrana da imagem (linhas ≤ 0,1 mm) **não é fabricável** em ENIG.
- **Serigrafia:** altura 1,0 mm, traço 0,16, linhas separadoras de 0,15 (no limite do mínimo de 0,15).
- **Cobre à borda:** contorno a **0,475 mm** (B) e **0,50 mm** (C, D) da borda (mínimo 0,3). **Folga ao pad:** cobre exposto ao pad mais perto **1,14 mm (B), 0,59 mm (C), 0,51 mm (D)**.
- **Cantos:** a peça mais perto de um chanfro fica a **≥ 8,1 mm** (os cantos estão sob as luvas, sem peça): **os chanfros de 3 a 4 mm não tocam nenhuma peça**; a área da placa cai de 1573 para 1566 (3,0), 1560 (3,5) ou 1552 mm² (4,0): flexão e massa praticamente iguais.
- **Luva:** nenhuma opção muda a luva de 13,3 mm, exceto a janela da D.

## D6.2 O que muda no layout (números em mm)

1. **Anel largo e a luva (item 1).** Anel de **raio interno 3,5 e externo 4,8** (largura 1,3, 8 pontos Ø0,5 no raio 4,15): fica a **0,8 mm dos pads do microfone** (que vão a 2,7 do centro) e **0,8 mm do contorno**; **ocupa x 1,7 a 11,3, y 6,2 a 15,8**, ou seja, **fica inteiro sob a luva (x < 13,3)**. Variantes:
   - **(i) só decorativo sob a luva:** zero custo; o anel só aparece sem a luva (foto de produto, luva tirada).
   - **(ii) luva com janela circular Ø10,4 na parede de cima (opção D):** **não afeta o vento nem a porta acústica**, porque a porta do IM72D128VV01 é **por baixo** (furo Ø0,8 atravessando a placa) e a espuma de 3 mm que protege o furo está na **parede de baixo**; a parede de cima só prende e protege o corpo do microfone. A janela tira ~85 mm² dos 286 da parede de cima (30 %): a retenção por atrito cai ~15 % (de ~1,4 N para ~1,2 N, a medir) e o microfone e o anel ficam **expostos a dedo e poeira**.
   - **(iii) anel menor fora da luva: não cabe.** O anel é centrado no microfone (x = 6,5); para ficar fora da luva (x ≥ 13,3) o microfone teria de estar a x ≥ 18,1, o que reduz os 59 mm entre microfones a ~36 mm (muda a SPEC).
2. **Linhas separadoras (item 2): cabem sem mover LEDs, botões nem plugue, só deslocando os números e a marca:**
   - números do ganho de **y = 10,0 para 9,0** (folga ao pad do LED cai de 1,2 para 0,22 mm; o `+42` vai 0,4 mm à esquerda para não tocar o pad do botão);
   - linha 1 em **y = 9,855** (0,2 mm de folga ao número e ao "Liebling");
   - "Liebling" com topo em 10,13 e linha de base **12,58** (era 13,2), caixa y 10,13 a 13,29;
   - "BATSCHAUER.AUDIO" em y 13,49 a 15,35 (era 14,13 a 16,27);
   - linha 2 em **y = 15,68**, a 0,74 mm do pad dos LEDs do medidor (y 16,5).
   Sem mover os números (y = 10,0) não cabe (folga de 0,17 mm onde precisa de 0,45). Pede mover só **textos e marca** (nenhuma peça).
3. **Emblema (item 3).** Geométrico: círculo Ø5,2 (anel 0,35) com **L e B serifados** (STIX Bold Italic, 3,0 mm de altura, sobrepostos) e **3 arcos** (raios 3,5; 4,2; 4,9, ±38 graus, 0,3 de largura) à direita: **ocupa x 20,0 a 27,6, y 10,14 a 15,34**. Como o texto "BATSCHAUER.AUDIO" (23,7 mm) não cabe à direita dele na posição atual, **o bloco marca desloca para a direita**: texto em **x 28,3 a 52,0** e "Liebling" centrado sobre ele (x 34,1 a 46,2); o emblema usa a região x 14 a 21 só em parte (começa em 20,0). A versão ornamentada (D) é a mesma com anel duplo e floreios de 0,15: **perda nas pontas 1,5 % a 0,15 mm** nas letras, mas os floreios de 0,15 estão no limite; uma ornamentação como a da imagem não sai em 0,15 mm.
4. **Fonte (item 4):** DejaVu Sans Bold (do matplotlib; licença Bitstream Vera/DejaVu, permissiva, sem restrição de uso nem de incorporação do contorno), comprimida a 85 %. A Michroma (OFL) em `etutti/hardware/student_v02/case/fontes/` existe, mas é regular e larga: não serve ao "bold condensada".
5. **Contorno e cantos (item 5):** contorno de 0,35 (B) ou 0,40 mm (C, D); chanfros nos 4 cantos: 3,0 / 3,5 / 4,0 mm; o `outline` do envelope passa de 8 vértices assimétricos a 8 simétricos (as luvas ganham cantos chanfrados, sem peça). A face interna da linha dourada fica a ≥ 0,3 mm das caixas de texto (o `LEVEL dBFS` é o mais perto).
6. **Almofadas sob o plugue (item 6):** **não são a zona de pads do GCT** (os pads A e B ficam sob o corpo do plugue, y 0,2 a 2,5, e os pads da imagem estão fora dele): **decidi tratá-las como decoração** (só na D): 5 retângulos ENIG de 1,6 x 0,9 em x = 31,2 a 40,8, passo 2,4, **y 4,05 a 4,95** (0,55 mm da zona do plugue, 0,85 dos LEDs), sem rede; o "GAIN dB" passa a x = 22 alinhado à esquerda. Risco: parecem contatos para o usuário.

## D6.3 Renders (rota de `aplica_arte_render.py` + `render_claro.py`, em cópias separadas)

![C perspectiva](design/img/render_acabamento_C_perspectiva.png)
![D com LEDs acesos](design/img/render_acabamento_D_cima_leds.png)

- `render_acabamento_<X>_cima.png`, `_cima_leds.png` (vista de cima com LEDs acesos) e `_perspectiva.png` para X = A, B, C, D.
- **LEDs coloridos:** o `kicad-cli` renderiza o corpo do LED sem cor própria. Na **vista de cima** acendi os LEDs por **sobreposição de brilho** (Pillow, 11 do medidor, mais um LED de ganho): mapeamento mm para pixel pela caixa da placa, com um deslocamento ajustado à mão (~0,7 mm de erro vertical que não consegui eliminar). Na **perspectiva** os LEDs ficam sem cor. Para um render com **LEDs coloridos e brilho de verdade**, o caminho é o pipeline do Blender do repositório (`etutti/hardware/manual3d/`, Blender 5.2 em `C:/Program Files (x86)/Steam/steamapps/common/Blender/blender.exe`, nada a instalar): exportar a placa em GLB (`kicad-cli pcb export glb`) e, no Blender, trocar o material do corpo de cada LED por emissivo na cor do LED e renderizar em Cycles; não fiz.
- O ouro do KiCad renderiza amarelo vivo: o ENIG real é champanhe mais fosco.

## D6.4 Recomendação

**Opção C**: troca "BATSCHAUER.AUDIO" por sans bold condensada, acrescenta as duas linhas separadoras, o emblema LB geométrico com ondas, anéis largos decorativos sob a luva, contorno de 0,4 mm e quatro chanfros de 3,5 mm. É fabricável em ENIG sem nenhum traço abaixo de 0,15 mm, só mexe em textos e marca (números do ganho 1,0 mm para cima, bloco de marca para a direita) e **não toca em nenhuma peça**. **B** é a alternativa de risco mínimo (sem emblema nem anéis). **D** só se o J quiser a janela na luva (expõe o microfone) e as almofadas decorativas; os floreios de 0,15 mm são frágeis.

## D6.5 O que cada opção exige da eletrônica (E5/roteamento)

- **B, C, D:** nenhum pad nem peça muda. A E5 importa `arte_d6_<X>.json` (polígonos de cobre exposto e abertura de máscara, linhas, serigrafia, contorno e `outline`) no lugar do `arte_d5.json`; o `outline` novo (chanfros nos 4 cantos) substitui o `Edge.Cuts` (as luvas ganham cantos chanfrados; sem peça ali).
- **C, D:** o cobre exposto (emblema, anéis, ondas) é **isolado (sem rede)** ou GND; **0,5 a 0,6 mm** de folga aos pads vizinhos.
- **D:** 5 almofadas de ENIG sem rede em y 4,05 a 4,95, e luva com janela (peça de espuma diferente).

## D6.6 Perguntas para o design/gestão

1. **Qual opção:** B, C (recomendada) ou D?
2. Os **anéis largos sob a luva** só aparecem sem ela: aceitável como decoração, ou o J quer a **janela na luva** (D), expondo o microfone?
3. As **5 almofadas sob o plugue** são só decoração (aceito o risco de parecerem contatos)?
4. A fonte DejaVu Sans Bold comprimida serve ou o J prefere outra (por exemplo uma DIN-like OFL a baixar, com a sua autorização)?
5. Quer o render de LEDs coloridos pelo Blender (o pipeline já existe no repositório)?
