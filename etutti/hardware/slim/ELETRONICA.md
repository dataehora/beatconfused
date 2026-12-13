# Sessão C9 (R58SL) — etapa 3: posicionamento K2 da placa principal

Atende a SPEC R58SL §8.39 item 3. **Nada roteado, cotado, comprado ou pedido.** Só a placa principal mudou (régua e grade intactas). As medidas abaixo vêm do arquivo gravado em 13 dez 2026 02:13:50 (`pcb/kicad_principal/slim_principal.kicad_pcb` e `pcb/principal/posicao_principal.json`), com o envelope oficial.

## 0. Resultado em uma linha

94 peças posicionadas, sem trilhas, **0 conflitos, DRC 0 erros / 0 avisos, paridade 0** com o envelope oficial.

Histórico: a primeira gravação (13 dez 02:13) tinha 2 conflitos (borda da frente do pé, y 37,5, sobre o pad 1 do H101 e o pad 5 do J301). Resolvido no commit 4300e31 (`FOOT_Y0` 37,0 no envelope e placa regravada). As correções da revisão independente estão na seção 7.

## 1. Posições (mm, referencial do instrumento; x à direita, y para trás)

| Peça | x | y | Face | Giro |
|---|---:|---:|---|---:|
| J201 USB-C | -99,25 | 49,5 | baixo | 90 |
| J301 fone PJ-320A | -100,9 | 40,5 | cima (casa) | 90 |
| D401 LED (furo do pino 3) | -95,7 | 59,5 | cima (casa) | 0 |
| J101 M.2 (módulo) | -73,85 | 60,5 | baixo | 0 |
| H101 espaçador M2,5 | -69,85 | 40,5 | baixo | 0 |
| J202 bateria | -63,75 | 23,95 | cima (casa) | 90 |
| RV401 volume | -50,7 | 48,06 | cima (casa) | -90 |
| SW401 registros | -50,7 | 16,02 | cima (casa) | 0 |
| U201 ESD USB | -90,0 | 55,5 | baixo | 0 |
| U202 carregador | -61,0 | 40,0 | baixo | 90 |
| U204 conversor / L201 | -68,5 / -64,5 | 50,5 / 50,5 | baixo | 180 / 90 |
| U301 codec / U302 LDO | -83,5 / -77,5 | 42,5 / 43,0 | baixo | 90 / 90 |
| SW403 Program | -48,5 | 63,5 | baixo | 0 |
| J601, J603 (fileiras 1 e 3) | -45,55 | 0,0 / 32,04 | baixo | -90 |
| J602, J604 (fileiras 2 e 4) | -54,9 / -54,8 | 16,02 / 48,06 | baixo | -90 |

- Parede esquerda, de trás para a frente: LED (59,5), USB-C (49,5), fone (40,5), como o J decidiu.
- O grupo de energia ficou assim: U201 junto da USB-C; J202 na faixa junto da bateria; carregador na faixa (-61; 40), a 16 mm do J202 e **39 mm da USB-C** (o pé está tomado por módulo, codec, fone, pilar H4 e par USB). O VBUS é trilha de potência; o comprimento não atrapalha. O conversor U204 e o indutor L201 ficam sob o cartão do módulo, a 15 mm do codec.
- J202: serigrafia "+" no pino 1 (VBAT) e "-" no pino 2; `confere_j202.py` passa (0 erros). Com giro 90 os pinos ficam em x -63,75 (o `confere_k2` do Design supôs o centro do pátio, -63,2).
- Pilares: H1 a H5 com furo; (-40,5; 8,5), (-50,7; 39), (-50,7; 57) e (-96; 34,6) só apoio. Todos os 9 usados, nenhum movido.
- Corredores dos FFC de 30 mm: nenhuma peça SMD dentro. Três pads passantes das peças de cima ficam dentro (notas, não conflitos): RV401 S1 e S2 no corredor 4 e a alça MP da SW401 no corredor 2. O corte dos terminais da chave do RV401 a até 0,7 mm sob a placa **depende do OK do J** e é margem de tolerância (sem cortar, o fit check 3D dá 0 interferência e 0,07 mm de penetração máxima); o SW401 não precisa de corte.

## 2. LED lateral D401 (troca do 0805 e do guia de luz)

- XINGLIGHT XL-B324SURSYGW, [C2895561](https://www.lcsc.com/product-detail/C2895561.html), [folha](https://datasheet.lcsc.com/datasheet/pdf/945641806af1dc9c69e9009dfd3ba40b.pdf?productCode=C2895561) (só lida). 3 mm, ânodo comum no pino 3 (meio), pino 1 = catodo verde-amarelado, pino 2 = catodo vermelho, passo 2,54; Vf 1,8 a 2,4 V (vermelho) e 2,0 a 2,6 V (verde) a 20 mA; máximo 20 mA por cor.
- Footprint novo `slim:LED_3mm_RA_XL-B324` (dobrado 90 graus, 3 furos D0,9 em linha em x -95,7: y 56,96 / 59,5 / 62,04). Saíram `LED_0805_RG_4pad`, o C965845 (BOM e `compras.py`). O guia de luz ainda aparece como linha sem preço no `COMPRAS.md` e sai no pacote pós-portão.
- R409 = **820 ohm** (C25135): vermelho 1,0 a 1,7 mA. R410 = **270 ohm** (C25099): verde 2,2 a 4,4 mA. Os dois são Extended (cerca de US$ 3 cada por pedido); 1 k (C11702) e 330 (C25104) são Basic e já estão na BOM, com brilho um pouco menor.
- Pinos: **valem 9 (vermelho) e 5 (verde)** (esquema: pads M.2 69 e 18; `slim.ino`: `PIN_LED_R 9`, `PIN_LED_G 5`), ativo em BAIXO. O "13/5" da SPEC é o mapa de antes do MicroMod.
- **Sem modelo 3D real:** no posicionamento usei só o volume pelas cotas da folha (altura 4,4; declarado). `INVENTARIO.md` diz "faltando". STEP não baixado.

## 3. Conferências

| Conferência | Resultado |
|---|---|
| ERC (`schematic.py`) | 0 erros, 0 avisos; netlist = declarada; 94 peças, 67 redes |
| DRC, envelope oficial (FOOT_Y0 37,0, commit 4300e31) | 0 erros, 0 avisos, paridade 0, 267 não ligadas (esperado sem trilhas) |
| `confere_j202.py` | 0 erros |
| `check_placa.py` | 23 pinos, 0 errados; sketch x placa 0 erros (não precisou mudar) |

## 4. Desacoplamento (R40SL: borda do pad a borda do pad, limite 2,0 mm, via de GND própria reservada)

Todos os itens com limite passam. Pior caso: **C209 a U204.1, 2,00 mm** (no limite), depois C101 a J101.2 (1,89) e C307 a U301.5 (1,74).

| Capacitor / peça | CI.pino | mm |
|---|---|---:|
| L201 | U204.2 / U204.4 | 0,96 / 0,96 |
| C207 | U204.11 (retorno) / U204.5 | 0,97 / 1,55 |
| C208 | U204.11 (retorno) / U204.1 | 0,98 / 1,55 |
| C209 | U204.1 | 2,00 |
| C210, C211 | U204.8, U204.10 | 0,74, 0,74 |
| C201, C202, C203 | U202.13, .11, .3 | 0,84, 0,84, 0,84 |
| C212 | U201.5 | 0,78 |
| C101, C102, C103 | J101.2, .2, .74 | 1,89, 1,14, 0,66 |
| C301, C302 | U301.3 | 1,28, 0,81 |
| C303, C304 | U301.12 | 1,28, 0,81 |
| C306, C307 | U301.20, U301.5 | 0,86, 1,74 |
| C305, C308 | U302.3, U302.2 | 0,78, 0,78 |
| C601 | J603.7 | 0,75 |
| C204, C253, C254 | J101.20, .22, .49 | 0,66, 0,77, 0,54 |

Resistores em série junto do módulo (sem limite): R105 0,65; R605 e R606 0,72; **R607 3,94** (SCAN_LATCH; vai assim, a borda não dá lugar mais perto).

## 5. Par USB (estimativa, nada roteado)

- Caminho: J201 (x -95,2; y 49,5) a U201 (8 mm), passagem por U201 (2 mm), U201 a J101 pads 3 e 5 (x -65,35; y 65,8), cerca de 32 mm. **Total cerca de 42 mm** (Manhattan do `check_placa`: 46 mm). Sem problema para 480 Mbit/s.
- Corredor: face de baixo (B.Cu), largura livre de 1,2 mm basta para o par. Sai de J201 para a direita, sobe em x -93,6, entra em U201 (D+ embaixo, D- em cima, sem cruzar), de U201 vai à esquerda do J101, sobe em x -85 e corre entre as duas fileiras de pads do M.2 (y 63) até subir nos pads 3 e 5.
- Obstáculos: pilar H4 (-89; 50) D6 (livre até y 53,4), furos do D401 (y a partir de 56,1 em x -96,5 a -94,9), pino plástico do J101 em (-83,85; 60,5) D1,6 (o trecho em x -85 passa a cerca de 0,35 mm do furo: conferir no roteamento) e C103 (-83,56; 55,55).
- Um único cruzamento é obrigatório na própria J201 (A6/A7/B6/B7 intercalados): um salto curto com via num dos sinais. Os pads 3 (D+) e 5 (D-) saem na ordem certa.
- Impedância 90 ohm: largura e afastamento a calcular no roteamento para a pilha JLC04161H-7628, com plano de GND contínuo na camada interna vizinha.

## 6. Arquivos

- Plantas (antes = placa C8, commit d1a9ad2; depois = esta): `pcb/principal/img_c9/planta_regioes_antes.png` e `planta_regioes_depois.png`. A de depois vem de `pcb/principal/planta_regioes_c9.py` (lê o envelope; o script do Chat tem as posições da C8 escritas e não foi editado).
- `pcb/posiciona_principal.py` reescrito para o envelope K2; `schematic.py`, `footprints.py`, `PINOS.md` (nota do LED), `INVENTARIO.md`, `COMPRAS.md`.
- **Fica para o pacote depois do portão P:** BOM/CPL de fábrica (`fab/`), `cpl_jlc_slim.py`, `custo_*`, `planta_principal.py`, `case/cena_principal.py` e `fit_check.py` (são do Design e ainda desenham a C8).

## 7. Correções da revisão independente do portão P

- **D401:** o footprint ganhou serigrafia na face de cima (aba e corpo, seta apontando para a parede esquerda, ponto e "G" no pino 1), sem sobrepor pads. A placa posicionada já a mostra.
- **Solda à mão** (borda de pad a borda de pad, furo passante de cima a SMD de baixo):

| Par | Antes | Depois |
|---|---:|---:|
| SW401 MP x R602 | 0,80 | **1,56** (menor folga do R602 a qualquer furo) |
| RV401 S2 x R287 | 0,89 | **1,64** (menor folga do R287 a qualquer furo) |
| SW401 MP x J602 pinos | 0,65 a 0,68 | igual (FFC não muda; aviso no `EM_CASA.md`) |
| RV401 MP x J604 MP | 0,71 | igual (aviso) |
| RV401 1/2/3 x pads do J604 | 0,90 | igual (aviso) |
| RV401 S1 x Q212.1 | 0,92 | igual (aviso) |

  Só R602 e R287 mudaram de lugar (passo novo no fim do `posiciona_principal.py`, `HAND_GAP` = 1,5): R602 de (-58,00; 14,50) para (-58,75; 20,50), R287 de (-44,00; 43,50) para (-44,25; 42,75). O desacoplamento é o da tabela da seção 4.
- **`fornecimento/EM_CASA.md`:** entram o D401 (dobra, direção, pernas, z 10,5, frente rente à parede), o H101 na lista das peças de casa, o corte dos terminais da chave do RV401 como passo que depende do OK do J e os avisos de solda. Os textos do D401 e do RV401 no `fab/gera_c3.py` foram atualizados; o `fab/` (pacote da C8) não foi regerado.
- **Risco registrado:** C208 e C209 ficam a **0,25 mm** de peças do módulo MicroMod (apontado pela revisão; não remedido aqui) e o C209 está no limite de desacoplamento, **2,00 mm** de U204.1: afastá-lo para ganhar folga pode estourar o limite.
- **Fit check:** não rodado de novo depois de mover R602 e R287 (0402 de 0,45 mm, fora dos corredores dos FFC); é do Design.
- **Verificações desta correção (13 dez 2026):** placa gravada 03:56:08 (0 conflitos); DRC 03:56:16 (0 erros, 0 avisos, paridade 0, 267 não ligadas); `confere_j202.py` 03:56:17 (0 erros); ERC 0 erros / 0 avisos e netlist = declarada; `check_placa.py` 23 pinos, 0 errados.

## Perguntas para o design

1. (Respondida: `FOOT_Y0` = 37,0 aplicado no commit 4300e31.)
2. **J:** OK para cortar os terminais da chave do RV401 a até 0,7 mm sob a placa (margem de tolerância do cabo da fileira 4)?
3. **J:** LED lateral com 820 / 270 (Extended) ou 1 k / 330 (Basic, mais fraco)?
4. **J:** baixo o STEP do LED (C2895561, EasyEDA) e o da Molex 15266-0073, ou o J fornece?
5. **Chat:** corrigir na SPEC os pinos do LED de 13/5 para 9/5.

---

# Sessão C9 (R58SL) — etapa 1: bateria e J202

Atende a SPEC R58SL, "Mudanças desde a R55SL" item 3 e §8.39 etapa 1. Nada comprado, cotado ou contatado; nenhuma peça movida, nenhuma trilha tocada. Consultas de loja em 12 dez 2026.

## 1. Polaridade do J202: **está certa** (nada a corrigir)

**Fonte (Adafruit, arquivos Eagle, lidos do GitHub da própria Adafruit):** pacote `JSTPH2` (PH de ângulo reto SMD), pad 1 = GND e **pad 2 = bateria (+)**, em:
- [Feather 32u4 Basic rev B.brd](https://github.com/adafruit/Adafruit-Feather-32u4-Basic-Proto-PCB/blob/master/Adafruit%20Feather%2032u4%20Basic%20rev%20B.brd) (X1: pad 2 = VBAT);
- [Feather M0 Basic rev C.brd](https://github.com/adafruit/Adafruit-Feather-M0-Basic-Proto-PCB/blob/master/Adafruit%20Feather%20M0%20Basic%20rev%20C.brd) (X1: pad 2 = VBAT);
- [PowerBoost 500C.brd](https://github.com/adafruit/Adafruit-PowerBoost-500-Charger-PCB/blob/master/Adafruit%20PowerBoost%20500C.brd) (B1: pad 2 = VBAT);
- [USB LiIon-LiPoly Charger.brd](https://github.com/adafruit/Adafruit-USB-LiIon-LiPoly-Charger-PCB/blob/master/Adafruit%20USB%20LiIon-LiPoly%20Charger.brd) (CN2: pad 2 = BATT, com o "+" na serigrafia ao lado dele).

**A numeração da Adafruit não é a da JST.** Comparando a geometria (mesma orientação, boca para o mesmo lado) com o desenho SMD "side entry" do [catálogo JST PH](https://www.jst-mfg.com/product/pdf/eng/ePH.pdf) e com o footprint `JST_PH_S2B-PH-SM4-TB` do KiCad, o **pad 2 da Adafruit é o circuito nº 1 da JST**. A carcaça PHR-2 encaixa em qualquer base PH pelo número do circuito, então no B2B-PH-K-S vertical o **(+) tem de ser o pino 1**. O catálogo JST confirma que o pino 1 do footprint vertical do KiCad é o circuito nº 1.

| No Slim | Pino 1 | Pino 2 |
|---|---|---|
| Esquema / netlist (`schematic.py`) | VBAT (+) | GND (−) |
| Placa (`slim_principal.kicad_pcb`, face de cima, giro 0°) | VBAT, KiCad (129,0; 42,3) = case (−71; 57,7) | GND, KiCad (131,0; 42,3) = case (−69; 57,7) |
| Serigrafia F | "+" ao lado do pino 1 | "−" ao lado do pino 2 |

Conferência repetível: `pcb/confere_j202.py` → `pcb/principal/confere_j202.json` (0 erros).

**Para a etapa 3 (reposicionamento):**
- A serigrafia +/− de cima foi desenhada pelo `aplica_c5.py`; o `posiciona_principal.py` cria a placa do zero e **não a desenha**. Precisa passar a desenhar, e o `confere_j202.py` reprova a placa sem ela.
- Há um "+"/"−" velho no B.SilkS (dos pads antigos da A19); some na placa nova.

O multímetro continua obrigatório no rabicho e na bateria antes do primeiro encaixe: há fornecedor que troca os fios. A folha da PKCell chama o plugue dela de "Reverse Plug".

## 2. Baterias LiPo 1S com PCM e plugue JST PH

**Espaço de hoje.** Envelope da bateria: 31 × 42,5 × 8,5 mm. A baia modelada tem 33,0 × 50,7 (x −101…−68; y −14,5…36,2). Os limites sem mover peça são: face de dentro da parede esquerda (x −101; a borda da bandeja está em −99,65), borda da faixa da placa (x −66,3), parede da frente (y −16,5) e pé da placa (y 37,5).

Medidas em mm (largura × comprimento × espessura); corrente em mA.

| Bateria | Medidas | mAh | Descarga contínua | Carga (recom. / máx.) | Polaridade | Onde (UK), estoque, preço visto | Folha / STEP | Cabe? |
|---|---|---|---|---|---|---|---|---|
| [Pimoroni BAT0003](https://shop.pimoroni.com/products/lipo-battery-pack) (PKCell LP503035) | 30,5 × 37,5 × 5,3 máx. | 500 (mín. 450) | 500 ([folha 2019](https://cdn.shopify.com/s/files/1/0176/3274/files/LP503035_500mAh_3.7V_20190510.pdf)); 750 (folha 2016) | 0,5 C = 250 / 500 | PH; folha diz "Reverse Plug" (convenção Adafruit) | Pimoroni, em estoque, £5,75 | [folha](https://cdn.shopify.com/s/files/1/0174/1800/files/PKcell_LP503035_500mAh_Final.pdf) / sem STEP | **sim, sem mudar nada** |
| [The Pi Hut 500 mAh](https://thepihut.com/products/500mah-3-7v-lipo-battery) (mesma LP503035) | idem | 500 | 500 | idem | PH, 100 mm; a loja a indica para o Adafruit Feather | The Pi Hut, em estoque, £6,30 | folha / sem STEP | **sim** |
| [SparkFun PRT-13813](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/2152/PRT-13813_Web.pdf) (também [Proto-PIC](https://proto-pic.co.uk/product/lipo-battery-3-7v-1000mah-1ah)) | 33,5 × 50,8 × 5,9 (sem tolerância) | 1000 | ≤ 1000 (conselho da Proto-PIC, visto só no resumo da busca) | 1C / não informado (fórum, resumo da busca) | PH; ordem **não conferida** | Proto-PIC: o domínio não resolveu hoje; DigiKey UK: barrada por verificação de robô. **Estoque e preço não confirmados** (Arrow: US$ 10,95, resumo da busca) | folha só mecânica / sem STEP | **não** (abaixo) |
| [Kitronik 4652](https://kitronik.co.uk/products/4652-polymer-lithium-ion-battery-1ah) (603450) | 34,5 × 52,0 × 6,2 máx. | 1050 | 2100 | 0,5 C = 525 / 1050 | PH; fios vermelho/preto; ordem no plugue **não conferida** | Kitronik, £4,30 + IVA, "em estoque" na leitura de 1 dez (hoje barrada por verificação de robô) | `fornecimento/datasheets/Kitronik_4652_folha.pdf` / sem STEP | **não** |
| [Pimoroni BAT0004](https://shop.pimoroni.com/products/lipo-battery-pack) / [Pi Hut 1200](https://thepihut.com/products/1200mah-3-7v-lipo-battery) (LP503562) | 35,5 × 64 × 5,3 | 1200 | não lida | não lida | PH | Pimoroni £8,25 em estoque; Pi Hut £8,20 esgotada | folha no link / sem STEP | **não** |
| Pimoroni BAT0005 / [Pi Hut 2000](https://thepihut.com/products/2000mah-3-7v-lipo-battery) | 42,5 × 60 × 8,3 | 2000 | não lida | não lida | PH | £11,25 / £11,10, em estoque | folha no link / sem STEP | **não** |
| **Reserva: [Cellevia LP803040](https://ormix.lv/en/product/35361)** + rabicho [Adafruit 261](https://thepihut.com/collections/adafruit-cables/products/jst-ph-2-pin-jumper-cable-100mm-long) | 31,0 × 42,5 × 8,5 máx. | 1000 | 1C = 1000 | 0,2 C = 200; rápida 0,5 C = 500 (10 a 45 °C) / 1C | vem com SYR-02T; a polaridade é a da emenda (vermelho no pino 1, medir) | Ormix (Letônia, **não é UK**), 4 em estoque, €9,00 (leitura de 1 dez) | `fornecimento/datasheets/baixados/bat_LP803040_ormix.pdf` / STEP construído (exceção R42SL) | **sim** (é o envelope) |

Descartadas: 803040 com PH de marketplace (Amazon e afins, sem folha); SparkFun 850 mAh (PRT-13854: a página diz que não envia para fora dos EUA e está em backorder); Cool Components 1000 mAh (35 × 53 × 7, só no resumo de busca; a busca da própria loja não a lista mais).

**Por que a de 1000 mAh padrão (33,5 × 50,8) não entra:**
- **Largura:** precisa de 33,8 (folga de 0,15 por lado). Com a parede da baia há 31,65 (−99,65…−68). Só entra tirando a borda da bandeja nesse trecho **e** a parede direita da baia (34,65 até a borda da placa).
- **Comprimento:** de y −13,75 (limite do canto) ao pé da placa (37,5) há 51,25; sobram 0,45. Os fios saem por uma ponta e pedem cerca de 2 mm para dobrar: **faltam cerca de 1,5 a 2 mm**. Ou o case cresce para a frente (89,1 → ~91), ou o pé da placa recua (move peças).
- A Kitronik 4652 é maior: faltam cerca de 3 mm de comprimento e 0,4 mm de largura além do case.

## 3. Base do posicionamento

**Segue o envelope de hoje: 31 × 42,5 × 8,5 (Cellevia LP803040)**, com o rabicho PH curto emendado (método da C5). Critério do item 3: nenhuma padrão de ~1000 mAh entra sem aumentar o case ou mover peças. A de 500 mAh entra, mas não é "~1000 mAh". **A etapa 2 não precisa mudar a baia por causa da bateria.** Uma 503035 também caberia nesse envelope, se o J trocar depois.

## 4. Carga e descarga

**R203 = 2,2 kΩ** (conferido no `schematic.py`, na netlist e no campo Value da placa). ICHG = K/R203, com K do BQ24075 = 797 / 890 / 975 AΩ e R de 1 %: **0,405 A típico (0,36 a 0,45 A)**. A entrada em USB500 limita a soma de carga e consumo; tocando ligado no USB, a carga cai.

**Pico de descarga:** ~325 mA na bateria (3,3 V a 250 mA, TPS63001 a 85 %, 3,0 V). É a estimativa da R6SL, **nunca medida** e anterior ao módulo MicroMod. A média é ~105 mA.

| Bateria | Carga com R203 = 2,2 k | Pico / máximo | Autonomia (85 %) |
|---|---|---|---|
| Cellevia 1000 | 0,41 C (máx. 0,45 C): dentro do 0,5 C | 33 % de 1 C | ~8,1 h |
| PKCell 500 | **0,81 C**: abaixo do máximo de 500 mA, acima do 0,5 C. Trocar R203 por **3,9 kΩ** (0,23 A; máx. 0,25) | 65 % de 500 mA | ~4,0 h |
| SparkFun / Kitronik 1000 | 0,41 C | ≤ 33 % / 15 % | ~8,1 h |

Risco já registrado, com um número novo: o TS tem 10 k fixo (sem NTC), e a carga a 0,4 C está na faixa "rápida" da folha da Cellevia, que só vale de **10 a 45 °C**. A carga padrão (0,2 C) vale de 0 a 45 °C. Não carregar abaixo de 10 °C.

## 5. Arquivos conferidos

- `pcb/principal/confere_j202.json`: gravado 12 dez 22:41:48, 0 erros.
- `pcb/build/slim_erc.json` e `slim_netlist.net`: regerados 12 dez 22:42:13 / 22:42:14, **ERC 0 / 0, netlist = declarado**. Só a data mudou; restaurados à versão do Git.
- Nenhuma peça mudou: `bom_esquema.csv` e `modelos/INVENTARIO.md` ficam iguais. DRC não rodado (placa não tocada).

## Perguntas ao J

1. **Bateria base.** A padrão de ~1000 mAh com PH não cabe (faltam ~1,5 a 2 mm no comprimento). Opções: (a) **manter a LP803040 com o rabicho emendado** (8,1 h, case 252 × 89,1, uma emenda); (b) padrão de 500 mAh, plugar e usar (4,0 h; R203 → 3,9 k); (c) crescer o case para ~91 mm de fundo, tirar a borda e a parede da baia e usar a SparkFun de 1000 (sem estoque no Reino Unido confirmado). **Recomendação: (a).**
2. **Se a escolha for (b) ou (c):** nenhuma das baterias PH tem STEP. O J fornece o modelo ou aprova um construído pela folha.
3. **Só se (c):** abrir no seu navegador as páginas da Proto-PIC, DigiKey UK e Kitronik para confirmar estoque e preço. Não contornei a verificação de robô.

## Perguntas para o design

1. Na etapa 2, com a base (a), a baia pode continuar como está? O J202 do estudo K2 (x −66…−59,6; y 23…30) fica fora dela.
2. Rotear os fios da emenda da saída da baia ao J202 na face de cima, com o ponto de amarração, no modelo K2.

---

# Sessão A19 (R40SL §8.30): Slim com o módulo SparkFun MicroMod Teensy (7 dez 2026)

## C8 (SPEC R55SL §8.38, 12 dez 2026): placa principal de 1,6 mm

- **Empilhamento no KiCad:** JLC04161H-7628 (lido em jlcpcb.com/impedance em 12 dez 2026): 0,035 / prepreg 7628 0,2104 / 0,0152 / núcleo 1,065 / 0,0152 / 0,2104 / 0,035 = 1,586 mm + máscara; acabamento ENIG. Só o cabeçalho da placa mudou (`pcb/principal/espessura_c8.py`).
- **Par USB:** o prepreg externo é o mesmo da placa de 1,2 mm, então **90,7 Ω** (B.Cu 0,22 / vão 0,13 sobre In2; alvo 90) e o par **não foi refeito**. `pcb/principal/rota_b4/build/impedancia.json`, 12 dez 16:18.
- **Verificações:** DRC 0 erros / 0 avisos, 0 abertas, paridade 0 (16:18:23); aceite 0 pontas soltas, 0 ilhas, 0 vias em pad (16:18:24); ERC 0 (16:18:27).
- **Pinos de furo passante × 1,6 mm** (medida abaixo da face de montagem, pelo desenho do fabricante):

| Peça | Pino | Sobra além de 1,6 mm | Fonte |
|---|---|---|---|
| SW401 Alps SRBV170501 | terminais 4,0; travas 3,5 | 2,4 / 1,9 | folha Alps, p. 141 |
| RV401 Bourns PRS11R-415F-S | 3,58 (STEP do fabricante) | 2,0 | `prs11r_bourns.pdf` REV 08/25 + STEP |
| J202 JST B2B-PH-K-S | ~3,4 | ~1,8 a 1,9 | catálogo PH (placa de 0,8 a 1,6 mm) + STEP |
| **J301 XKB PJ-320A** | **2,8 (±0,3)** | **1,2 (0,9 a 1,5)** | desenho XKB PJ-320A |
| J201 HRO TYPE-C-31-M-12 (JLC) | pernas da blindagem 1,01 | não atravessam (nem atravessavam 1,2 mm com folga: 0,2 aquém) | desenho HRO |
| H101 Würth 9774025151R | ressalto-guia | termina 0,2 abaixo da face de cima; a solda pelo anel de cima continua | STEP |

- **J301** (soldado em casa): sobram cerca de 1,2 mm de pino abaixo da placa (cota 7,80 − 5,00 do desenho A1; o modelo 3D do repositório, de revisão antiga, mostra 1,8). Soldar por baixo; segurar o fone apoiado enquanto solda.

## C7 (SPEC R49SL §8.37, 8 dez 2026): arquivos da Bourns, RV401, acabamento

- **RV401:** folha REV 08/25 e STEP do fabricante no repositório (`modelos/bourns_PRS11R/`). Pegada igual ao desenho (5 furos D1,0; rasgos 1,8 × 2,6 com 11,1 de fora a fora); terminal 1 = fim anti-horário = GND no esquema (volume 0), sem inversão no firmware (`estudos/rv401/conferencia_c7.json`).
- **Acabamento:** ENIG (principal e régua), HASL sem chumbo (grade). Acréscimo estimado US$ 15,50 por pedido (`fornecimento/PORTAO_FABRICACAO.md` §1). Cobre e posições das três placas não mudaram.

## C5 (SPEC R47SL §8.35, 7 dez 2026): bateria com conector, 1,2 mm, 2º jogo, rigidez, fornecimento, revisão

- **J202** = JST B2B-PH-K-S (C131337), furo passante, **face de cima**, soldado em casa; rabicho Adafruit 261 emendado nos fios da LP803040 (cortar o SYR-02T um fio de cada vez; ~18 mm de fio na bateria, ~48 mm (+) / ~45 mm (−) no rabicho). Polaridade só pelo multímetro. Só VBAT/GND mudaram (`pcb/principal/aplica_c5.py`). ERC 0/0, DRC 0/0/0, paridade 0.
- **Régua e grade em 1,2 mm** nos arquivos KiCad; pacotes refeitos, só o job mudou (`fab/confere_regua_grade_c5.json`).
- **Pegada FFC** Kinghelm (C3250113) confirmada na régua e na placa (`fab/confere_ffc_c5.json`). Cabos: fornecimento do J.
- **Aperto do knob de volume** (PRS11R 600 ± 300 gf), 15 pés: placa 0,042 mm (passa); bandeja sozinha 0,41 mm na mesa, 0,56 mm no colo (**não passa** 0,1). Limite superior: a casca parafusada não entra no modelo. Opção não aplicada: 2 pés a mais sob os pilares (0,049 / 0,063 mm). `case/out/rigidez_knob_c5.json`.
- **KS-33D** magnético: 75 ± 10 Gs em repouso, 680 ± 70 Gs no fundo; TMAG5253BA3 ±80 mT cobre.
- **Revisão independente:** sem bloqueio. Corrigido: comprimentos de corte e instrução de polaridade (`em_casa.csv`), ressalva da rigidez. Ficam: M2 do case são parafusos de máquina em piloto D1,75 (anterior à C5; testar na primeira impressão); a placa da grade de 1,2 mm tem tolerância ±0,12 contra +0,01/−0,05 do desenho do switch; 1,2 mm precisa ser escolhido no formulário.
- **Guia de luz (item 6a):** VCC LFB050CTP, encaixe de pressão pela frente com nervuras, STEP do fabricante. Assento: rebaixo Ø3,7 (cabeça 1,0 abaixo do topo), furo Ø3,0 (repassar com broca), painel 1,5 num ressalto Ø6. Fim do guia 0,43 mm acima do D401 (0,17 a 0,68 com a tolerância de ±0,254; máximo do fabricante 0,51); ~82 % da luz captada (estimativa lambertiana). `case/guia_luz_c5.py`.
- **Ressalvas do revisor (guia):** somando MJF em z (±0,3) e assentamento da placa (±0,2), a distância vai de −0,07 a 0,93 mm; a ponta do guia é côncava (R2,69), ~0,76 no eixo. Montar a seco, conferir se encosta no D401 e ajustar `LP_SINK` depois da primeira impressão. A retenção (nervuras Ø3,10 em furo 3,0) pode ficar frouxa com a dispersão do MJF: cola como reserva (ou o anel VCC RTN112, não estudado).
- **D401:** continua soldado em casa (face de cima; a JLC monta só a de baixo): ponta fina, fluxo, pinça.
- **Aberto:** preço e venda avulsa do LFB050CTP; páginas do KS-33D (UKeebs) e da bateria de reserva só vistas no resumo da busca.

## C4 (SPEC R45SL §8.34 + R46SL, 7 dez 2026): J301, pacote, compras, revisão

- J301: pino 5 ligado ao HP_VGND na placa (9,02 mm, 0,25 mm, 0 vias); nenhuma ponte em casa.
- Pacote `fab/principal_micromod/` refeito (29 linhas, 88 peças, 20 Basic / 9 Extended, estoque para 2 placas); régua e grade conferidas como atuais (**pedir em 1,2 mm**).
- `COMPRAS.md` / `compras.csv`, `fornecimento/PEDIDO_FFC.md`, vista explodida (`case/explodida.py`).
- Revisão independente: sem bloqueio; corrigidos o reforço máximo da FFC, a ordem de soldar a bateria, listas "em casa" antigas (apagadas), itens que faltavam na lista de compras, STEP do espaçador, restos do pé retirado.

## C3 (SPEC R44SL §8.33, 7 dez 2026): auditoria, correções, rota local, pacote

O erro do SW401 (seção C2 abaixo) está **corrigido** (`pcb/footprints.py::srbv()`, `pcb/principal/aplica_c3.py`, `rota_c3.py`).

- **Auditoria de footprints** (99 peças na principal, 30 na régua): `estudos/c3_auditoria/auditoria_c3.md`. Só o SW401 estava errado; H101 com pasta em anel (corrigido); KS-33D: montar com o logo GATERON do lado do sensor. M.2 × SparkFun: 67 pads, 0 diferenças.
- **Correções:** SW401 terminais 6..10; RV401 = Bourns PRS11R-415F-S103B1 (mesmos furos); R286 470 Ω (C25117); H101 pasta em 4 setores (furo continua metalizado).
- **Rota local:** REG_ADC 44,47 mm/1 via -> 40,41/2; REG_L5 35,42/1 -> 40,29/2; REG_L6 28,24/2 -> 33,37/2. Cobre das outras redes idêntico (1291 itens). DRC 0/0, paridade 0, 0 abertas, 0 pontas, 0 ilhas, 0 vias em pad (`build/aceite_c3.json`); `check_placa.py` 0 erros. Nenhum pino mudou (firmware não recompilado). As três redes não têm teardrops.
- **Pacote:** `fab/principal_micromod/` (`fab/gera_c3.py`); custo em `custo_c3.json`. Parado no portão de fabricação: nada cotado, nada encomendado.
- **Revisão independente:** grave: J202 sem marca de polaridade (corrigido: `pcb/principal/silk_j202_c3.py`, + e − na face de baixo; + à direita olhando por baixo). Médio, a conferir no pedido: o desenho JLC do J101 é de chave M (peça pedida RCE). Baixo: a luva do fone depende do contato do pino 2 (medir com plugue). Observações: pasta em H101/J202 (aceita), NTC fixo de 10 k (sem proteção térmica na carga), TPS63001 em power-save (ouvir ruído).
- **Imagens:** `estudos/c3_imagens/`.

## C2 (SPEC R43SL §8.32, 7 dez 2026): modelos, RV401, pasta, vias, revisão

**NÃO FABRICAR a placa principal: o footprint do SW401 está errado** (terminais 6..10 espelhados contra o catálogo Alps p.141 e a biblioteca da Alps; confirmado pela revisão independente). A placa liga o comum (1 e 10) direto em REG_L5: a chave de registros não funciona e o firmware não corrige.

| Furo (x relativo) | Terminal físico | Rede hoje | Rede certa |
|---|---|---|---|
| -5 | 6 | REG_ADC | REG_L5 |
| -2,5 | 7 | NC | REG_L6 |
| 0 | 8 | REG_L7 | ok |
| +2,5 | 9 (virtual) | REG_L6 | NC |
| +5 | 10 (comum) | REG_L5 | REG_ADC |

Trilhas envolvidas: REG_ADC 44,5 mm (23 trechos, 1 via), REG_L5 35,4 mm (15, 1), REG_L6 28,2 mm (11, 2). Opções: (a, **recomendada**) corrigir `footprints.py::srbv()` (pad `10 - i` -> `6 + i`) e rotear de novo só essas três redes numa sessão curta; (b) cortar e fazer jumpers na placa pronta (5 placas, frágil).

- **Pasta dos pads térmicos** (`pcb/pasta_c2.py`, `pcb/principal/aplica_pasta_c2.py`): U204 70,9 % (TI: 72), U202 67,9 % (TI: 68), U301 64,5 % (NXP não dá; ~65). Só a pasta mudou. Ponte de estêncil 0,13 mm e 0,075 mm da pasta ao furo: fabricável, sem folga. Imagem `estudos/c2_pasta/pasta_antes_depois.png`.
- **Máscara nas vias** (`pcb/principal/mascara_c2.py`, `build/mascara_c2.json`, 17:48:34): 253 vias, cobertas nas duas faces; exceção: as 14 térmicas no lado das peças (U204 6, U202 4, U301 4). 75 vias a menos de 0,05 mm de pad SMD (a revisão antiga contou 69 com outro método), todas cobertas.
- **RV401:** estudo em `estudos/rv401/ESTUDO.md`; recomendado Bourns PRS11R-415F-S103B1 (mesmos furos). Nada aplicado.
- **Modelos e footprints:** `modelos/INVENTARIO.md`, `modelos/FOOTPRINTS_C2.md`. H101: furo metalizado (a Würth pede não metalizado) e pasta em anel inteiro (a Würth desenha 4 setores); não mudados.
- **Revisão independente:** 1 grave (SW401), 0 médias, 5 baixas (textos corrigidos; vida do PRS11R acrescentada; ponte da pasta fica como risco). Não conferidas por ela: USB-C, KS-33D, J202, TS-1187A, contorno do FFC, pinagem completa do MicroMod.
- **DRC** depois de tudo: 0 erros, 0 avisos, 0 abertas, paridade 0 (placa gravada 17:57:21, `drc_principal_raw.json` 17:57:24). ERC 0/0.

**Perguntas para o design:** (1) autorizar a correção do SW401 com reroteamento das 3 redes; (2) RV401: PRS11R-415F-S103B1?; (3) baixar na conta Accu os STEP dos parafusos, ou aprovar os modelos de norma.

## A19 (SPEC R40SL §8.30, 7 dez 2026): MicroMod Teensy

A placa principal mudou: **os arquivos de `fab/principal` e as rotas em `pcb/principal/rota` são da placa antiga (RT1062 na placa). Não encomendar.** Régua e grade continuam válidas. Etapa 1 (componentes) abaixo; pinos em `pcb/PINOS.md`; posicionamento e revisão independente em `POSICIONAMENTO.md`.

**Perguntas para o design:** (1) folga de 0,52 mm sob o módulo ou rebaixo de 0,5 mm no piso; (2) H101 soldado em casa ou montagem Standard.

## Etapa 1: revisão de componentes

**ERC 0 erros / 0 avisos; netlist = esquema declarado** (`bom_esquema.csv`, `build/slim_netlist.net` gravados 2026-12-07 11:42). A placa chip-down (B3e/C1) fica arquivada no git (commit f383f48: esquema; `pcb/principal/rota/`, `fab/`: não encomendar).

### Saem (35)
| Referências | Motivo |
|---|---|
| U101 (RT1062), U102 (MKL02), U103 (flash) | estão no módulo |
| L101, L102, C104–C119 | DCDC do núcleo e desacoplamento do RT1062 |
| C124, C125 | desacoplamento do MKL02 e da flash |
| Y101, Y102, C120–C123, R102, R103 | cristais (o módulo tem os seus) |
| D101, D102, R101, R104 | SNVS, PMIC_ON_REQ, PSWITCH |

C101–C103 mudam de função (eram do DCDC; agora são o 3,3 V do J101: 10 µF 0805 + 2 × 100 nF).

### Entram
| Peça | LCSC | Função |
|---|---|---|
| J101 UMAX 91302-42-067RCE (M.2 Key E, 4,2 mm) | C48985906 | conector do módulo (Extended; 540 em estoque) |
| H101 Würth 9774025151R (M2.5, 2,5 mm) | C7496631 | espaçador SMD do módulo (Extended; 400) |
| C212 100 nF | C1525 | VBUS do USBLC6 (faltava; regra R40SL) |
| C308 1 µF | C52923 | saída do XC6206 (faltava o CL junto do U302) |
| C305: 100 nF → 1 µF | C52923 | entrada do XC6206 (a folha pede 1 µF) |

### Alimentação do módulo (conferido no esquema da SparkFun, `MicroMod-Teensy.sch` v13, github.com/sparkfun/MicroMod_Teensy_Processor)
- O módulo **não tem regulador**: a carrier entrega **3,3 V nos pads 2 e 74** (no módulo passam por uma chave comandada pelo PMIC_ON_REQ). **Não há capacitor nesse trilho do lado do conector**: por isso C101–C103.
- Pad 9 USB_VIN = VBUS de 5 V (vai ao USB1_VBUS por jumper e ferrite). Pads 3/5 = D+/D−.
- Pad 11 BOOT# = botão Program (SW403, como antes). Pad 6 RESET# = ONOFF: sem ligação. Pad 4 3.3V_EN: sem ligação (o 3,3 V não é comandado pelo módulo; o desligamento continua pela bateria, SYSOFF). Pad 72 RTC_3V: sem ligação.
- Regulador: o **TPS63001 não muda** (≥ 800 mA a 3,3 V na faixa da bateria). Carga: módulo ~100 mA (estimativa; a SparkFun não publica e o site de tutoriais recusou a leitura), o resto como antes. **A medir no protótipo.**
- Site `learn.sparkfun.com`: HTTP 403; usei o esquema do GitHub e a auditoria da Student V3 (`student_v03/AUDITORIA.md`).

### BOM (placa principal), antes → depois
| | chip-down | MicroMod |
|---|---|---|
| Linhas / peças | 78 / 125 | 63 / 94 |
| Basic / Extended (tipos montados pela JLCPCB) | 29 / 11 | 20 / 10 |
| Taxa Extended (US$ 3,09 por tipo) | 33,99 | 30,90 |
| Peças montadas + consignadas, por placa (catálogo) | US$ 38,96 | US$ 15,99 |
| Soldadas em casa | US$ 6,19 | US$ 6,19 |
| Sem estoque para 2 placas | U101 (1 un.) | nenhuma |
| Módulo (comprado pelo J) | — | US$ 24,95 (sparkfun.com, DEV-16402, "in stock"; leitura de 7 dez, conferir) |

Números em `fornecimento/custo_a19.json` e `bom_conferido.json` (2026-12-07 11:44). H101 usa o preço estimado do esquema (US$ 0,60; o catálogo não deu preço). Na montagem Economic a JLCPCB recusa o H101 (visto na Student Lite): com montagem Standard não há problema; a conferir no pedido.

# Sessão C1 (R39SL §8.29) — arquivos de fabricação e revisão independente (7 dez 2026)

**Resultado: os arquivos estão gerados e verificados, mas a placa principal NÃO deve ser encomendada.** A revisão independente achou dois bloqueios que exigem decisão.

## Bloqueios
1. **Desacoplamento e DCDC do RT1062 longe do chip.** Conferido na placa (linha reta, pad à bola): DCDC_IN 8,5–11,6 mm; L102 14 mm; VDD_SOC 12–14,5 mm; 3V3 9,5–15 mm; VDD_HIGH_CAP 20–21 mm; NVCC_PLL 17–20 mm; VDD_SNVS 19 mm. Pelo caminho roteado o revisor mediu até 79 mm. Risco de núcleo instável e de a placa não iniciar; não se corrige com retrabalho. A exigência da NXP de pôr essas peças junto das bolas vem do conhecimento do revisor (o guia não pôde ser aberto).
2. **MIMXRT1062DVJ6B (C3216699):** estoque JLCPCB 1, LCSC 0. O pedido mínimo monta 2 placas. As variantes com estoque (ex.: CVL5B) são 10 × 10 mm, outra pegada.

## Fabricação
- `fab/principal`, `fab/regua`, `fab/grade`: Gerbers + furos em zip; BOM e CPL (face de baixo) da principal e da régua; `fab/em_casa.csv`.
- Teardrops: 629 de 632 (principal), 94 de 94 (régua). Serigrafia: 56 referências visíveis e 69 escondidas na principal; 20/0 na régua; nome e versão. Vias tampadas: 459, nenhuma abertura de máscara na frente (U301 incluído), conferido no Gerber.
- Stack-up JLC04121H-7628 1,2 mm; USB 0,24/0,15 mm em B.Cu = 91,2 ohm (cálculo); pescoço sob o BGA 151 ohm.
- DRC: 0 erros, 0 avisos, 0 abertas, paridade 0 nas duas placas.
- CPL pelo método da Student V01: 119 + 20 peças, pino 1 sobre o pad 1 (J201 só difere no nome dos pads da blindagem). 18 peças mudaram em relação ao CPL ingênuo (D101, D102, J201, L201, Q201, Q203–Q208, Q212, U101, U103, U201, U301, U302, Y102). Y101: o EasyEDA não tem o C2901675, usado o land do C524739 — conferir na pré-visualização.
- BOM: principal 41 linhas / 119 peças, 29 Basic + 12 Extended, peças US$ 32,74; régua 5 linhas / 20 peças, 2 Basic + 3 Extended, US$ 5,51 (preço de catálogo; taxa de ~US$ 3,09 por tipo Extended é a das sessões anteriores).

## Revisão independente
Corrigido e reverificado: vias dentro de pads de solda na régua (11 movidas), textos de 0,8 mm (10), serigrafia fora da placa (J201, J301), 2 vias térmicas no U202 (as outras 2 posições esbarram em cobre).
Fica em aberto (junto com o bloqueio 1, pois pede reposicionar): L201 a ~12 mm do U204 e VSYS/VBAT/BB_L com 0,15–0,2 mm; EP do U204 sem vias; U102 sem código (a placa não inicia sem ele).
Riscos: USB longo (88–90 mm; Full Speed); NTC fixo (sem proteção térmica da bateria); saídas do 595 indefinidas ao ligar; trava de energia sem estado definido ao conectar a bateria; vias do U301 não preenchidas; vias no EP do U9 da régua; alma de ~0,6 mm na grade (estimativa).

---

# Sessão C0 (R39SL §8.29) — cristais conferidos e correção local (7 dez 2026)

**Fontes lidas.** Folha do RT1062, IMXRT1060CEC Rev. 4 04/2024 (https://www.nxp.com/docs/en/nxp/data-sheets/IMXRT1060CEC.pdf); esquema do Teensy 4.1 (https://www.pjrc.com/teensy/schematic41.png); Y101 antigo (SJK 7U24000E08UCG, LCSC C524739), Y101 novo (SCTF 3X, C2901675), Y102 (Epson FC-135, C32346). **O guia de hardware da NXP (MIMXRT105060HDUG / AN12253) não pôde ser aberto:** 404 no nxp.com, a cópia da Mouser não respondeu (e a repetição foi recusada pelo controle de permissões), o fórum da NXP devolve 403. O que se sabe dele aqui vem só de trechos de busca (cópia em https://www.mouser.com/pdfdocs/NXP_iMX_RT1060_HDG.pdf): 2,2 MΩ do XTALI ao GND, montado junto da bola XTALI. **Não conferido contra a Tabela 4.**

**Comparação.** NXP/Teensy × nosso: capacitores 12 pF (24 MHz) e 20 pF (32 kHz) iguais ao Teensy 4.1; polarização 2,2 MΩ × 2,0 MΩ (2 × 1 MΩ Basic, −9 %); sem resistor em série nos dois (igual); R102 a 8,0 mm da bola (corrigido: 3,6 mm); folha do RT1062 pede cristal de 24 MHz com potência máxima de 250 µW e ESR típica 80 Ω (o C524739 só declarava 10 µW típico, sem máximo); para o 32 kHz pede 100 kΩ / 10 pF (o FC-135 é 70 kΩ / 12,5 pF, como o par de 20 pF do Teensy). XTALO tem o C120 num ramo separado do cristal (19,0 mm de cobre no total): contado na parasita, não mudado.

**Correção (local).** R102 de (158,00; 58,00) para (156,10; 61,94); XTAL_B refeita (8,9 mm, 2 vias); Y101 → **C2901675** (SX3B24.000F0810F30, mesmo pad, 8 pF, ESR 30 Ω máx., 100 µW máx.). Scripts `rota/c0_cristais.py`, `ref_c0.py`, `margem_c0.py`. Nova referência travada `rota/kicad/ref_c0.kicad_pcb`; contra a `ref_b3e` só o XTALI difere. DRC 0 erros / 0 avisos, 0 abertas, paridade 0 (`aceite_b3e.py`, ACEITE OK); `check_placa.py` 0 erros.

| | Y101 antes | Y101 depois | Y102 |
|---|---|---|---|
| parasita por lado (calculada, pino 2 pF suposto) | 4,0 / 4,4 pF | 4,0 / 4,4 pF | 4,0 / 3,8 pF |
| carga resultante (pino 1–3 pF) | 7,6–8,6 pF (alvo 8) | 7,6–8,6 pF | 11,4–12,4 pF (alvo 12,5) |
| gm necessária para margem 5× | 2,25 mA/V | 1,69 mA/V | 9,9 µA/V |
| folga sobre o pior cristal que a NXP admite | 1,96× | 2,61× | 1,03× |
| potência de excitação (1,1–2,2 Vpp supostos; 32 kHz 0,5–1,1) | 17–68 µW (sem máximo em folha) | 13–51 µW (máx. 100) | 0,02–0,08 µW (máx. 0,5) |

**A margem de 5× não pode ser provada:** a NXP não publica a transcondutância dos osciladores. Riscos que ficam: medir a partida no protótipo (24 MHz e 32 kHz); o Y102 fica no limite do que a NXP admite, mas se não partir o RT1062 usa sozinho o oscilador interno (folha, §4.1.4), e o Slim não usa o relógio de tempo real.

# eTutti Slim · Eletrônica (SPEC R26SL, sessão A15)

## B3d (SPEC R37SL §8.27, 6 dez 2026): contorno, pilar do fone, pinos; roteamento nao fechou (nada comprado nem cotado)

- Contorno: recorte x -100,8..-100,2 / y 37,4..46,6 e orelha removida. DRC 0/0, paridade 0.
- PJ-320A (desenho XKB, simbolo EasyEDA e footprint keebio concordam): TRRS de 4 polos SEM chave de ponta. Pad 2 = HP_VGND, 3 = HP_R, 4 = HP_L, 5 = luva (sem ligacao). Cobre correto; so os rotulos do simbolo ('S' no 2, 'TN' no 5) estao errados e ficaram para manter a paridade.
- Roteamento: ver `pcb/principal/rota/ROTEAMENTO.md` (16 abertas, 6 erros).

## A18 (SPEC R36SL §8.26, 6 dez 2026): fone THT por cima, USB-C fica embaixo, novo posicionamento (nada comprado nem cotado)

**Fone:** XKB PJ-320A, LCSC C2884926 (THT, sem chave; no desenho XKB o pino 5 é a luva e o 2 o anel 2 (C3); 5955 em estoque, US$ 0,146 a 5 un.; fora da JLCPCB, soldado em casa; corpo 6,1 × 14,2, eixo 2,5 acima do assento, STEP do fabricante). Footprint próprio `slim:Jack_3.5mm_PJ-320A_THT` (pads 2/3/4/5 + 2 pinos de Ø1,4); **a ordem anel/ponta dos pinos 3/4 está lida do desenho e deve ser conferida com a peça**. J301 foi da face de baixo para a de cima **sem mudar de lugar** (−98,455; 42,0).

**USB-C:** a atual (HRO TYPE-C-31-M-12, C165948) é Extended. Não há alternativa com pinos passantes ou passo ≥ 1,0 mm com STEP e pinagem confirmados (a TYPE-C-613-WDR, C25011962, não tem footprint nem STEP no EasyEDA: erro 404). **Fica embaixo**; taxa Extended poupada: US$ 0 (o fone, que era Extended, sai da montagem: US$ 3,09 por tipo, se nenhuma outra peça usar o mesmo código).

**Posicionamento** (`pcb/posiciona_principal.py`, `pcb/kicad_principal/slim_principal.kicad_pcb`, 2026-12-06 17:35:00; DRC `pcb/principal/build/drc_principal.json` 17:35:02: **0 erros, 0 avisos, paridade 0**; `etutti/firmware/slim/check_placa.py` 17:44:47: 23 pinos conferidos, 0 errados, sketch × placa 0 erros). Travados da B3b (RT1062, Y101/Y102, C120–C123, R102, R103, U201, J201): **0 peças diferentes** (`pcb/poses_a18.py diff`), então o escape, os cristais e o par USB não precisam ser refeitos. Folga livre em volta do RT1062 (zona do centro ±8,5 mm, `pcb/metrica_a18.py`): esquerda 0,25 → 6,25 mm, direita 0,24 → 4,29, frente 0,52 → 1,43 (limitada pelo J602, que é fixo), trás 0,19 → 2,23; anel de 6 mm livre 53,2 % → 67,5 %; comprimento estimado das redes 2509 → 2554,5 mm. 78 peças mudaram de lugar (quase todas passivas).

**Perguntas:** (1) o pé da placa tem um "ouvido" (y 36,2…37,5) que já não é necessário; (2) a face de baixo em z 6,8 vinha do P2: pode descer; (3) a ordem anel/ponta do PJ-320A.

## A15 — USB-C 1,5 mm para trás e apoios das FFC (nada comprado nem cotado)

**Placa regravada** (`pcb/posiciona_principal.py`, saída inteira lida, gravada 20:06:31): J201 de y 64,205 para **65,705** (+1,5 mm); boca (fim do corpo) em y 68,305, **0,295 mm atrás da face de dentro**. Contorno: um dente de 12,2 mm (x −72,1…−59,9) leva a borda de trás a y 68,25 (0,05 antes da boca; no resto 68,1). Dois pilares de apoio novos sob as abas de J601 e J603, em (−34,4; 0,0) e (−34,4; 32,04) (sem furo na placa). Mudaram de lugar, por causa dos pilares: C103…C125, R102…R107, R601…R607, Y101/Y102, R201/R202 (em volta da J201), R205…R277, C254/C601, R409/R410 (todos pequenos, na faixa x −66…−31). **DRC 0 erros, 0 avisos, 385 não ligados (a placa não foi roteada), paridade 0** (`drc_principal.py`, `build/drc_principal_raw.json` 20:07:43); `etutti/firmware/slim/check_placa.py`: 23 pinos, 0 errados, 0 erros de sketch; par USB 49,9 / 48,6 mm. FFC a 5 N: J601 0,044, J603 0,056 mm (`pcb/rigidez_a15.py`).

---

# eTutti Slim · Eletrônica (SPEC R21SL, sessão A12: fechamento da opção d)

**Mudança na placa: nenhuma** (o caminho dos fios cabe sem mexer nos pads J202 nem na fenda; DRC e paridade da A11 continuam valendo: `pcb/principal/build/drc_principal.json` de 1 dez 23:11:04, 0 erros / 0 avisos, paridade 0 contra o `slim_principal.kicad_sch` de 23:11:02; a placa não foi regravada).

## A12.1 Itens de compra registrados (R21SL item 2; nada cotado nem comprado)

| Item | O que fazer na fase de compra |
|---|---|
| **Bateria** Cellevia LP803040 (Ormix, Riga, UE: 4 em estoque, €9,00 / €8,25 a 3+, página de 1 dez) | pedir **ao fornecedor os limiares reais da PCM** (a folha só dá os limites do projeto: sobrecarga ≤ 4,30 V, descarga ≥ 2,5 V) e a data da folha; **cotar também a Akyga AKY0571** (mesma folha; Rapid UK £9,49 sem IVA em encomenda de 9 semanas; TME PL lista AKY‑LP803040, preço e estoque só com login) |
| **RK117111400C** (volume) | sem LCSC nem estoque achado: cotação com a **Alps** (força da chave 6 ± 3 N); reserva documentada **RK09L1140A2U** (C470448) |
| **SRBV170501** (C470375) | 310 em estoque na LCSC; peça de casa |
| Fios da bateria | cortar em ~75 mm (o caminho mais longo tem 51,8 mm mais a folga de soldagem), AWG26 UL1007, ferro a ≤ 350 °C por ≤ 3 s (folha da bateria), uma abraçadeira de 2,5 × 1,2 mm |
| Peças de casa | SW401, RV401, D401 e os fios da bateria nos pads J202 |

---

## (histórico) eTutti Slim · Eletrônica e Design (SPEC R20SL, sessão A11: simplificações, bateria curta e tomada na parede esquerda)

**Opção (d) aplicada.** Nada comprado nem cotado; B2 não iniciado.

**Arquivos verificados (regra R13SL, via `rodar_verificado.py`, saída inteira lida):**

| Arquivo | Gravado (1 dez 2026) | Resultado |
|---|---|---|
| `pcb/kicad/slim.kicad_sch` + `slim_E/I/P` (`pcb/schematic.py`), `pcb/bom_esquema.csv` | 23:08:42 / 23:12 (R286, R410) | **ERC 0 / 0** (`pcb/build/slim_erc.json`), netlist OK, 125 peças |
| `pcb/kicad_principal/slim_principal.kicad_pcb` + `.kicad_sch` (`pcb/posiciona_principal.py`) | **23:11:02** | placa posicionada |
| `pcb/principal/build/drc_principal.json` | 23:11:04 | **DRC 0 erros / 0 avisos, paridade 0** contra o `slim_principal.kicad_sch` de 23:11:02 (385 ligações abertas = ratsnest, nada roteado) |
| `pcb/principal/posicao_principal.json` | 23:11:02 | posições, pilares, flecha |
| `case/out/{base,tampo,luz_led}.step/stl`, `numeros.json` (`case/case.py`) | 23:12:10 | sólidos válidos, tampo em 1 sólido |
| `case/out/fit_check.json` (`case/fit_check.py`) | **23:16:38** | **0 interferências em 363 pares** (a 1ª rodada achou o eixo do RK117 sem o chato dentro do knob; corrigido no modelo) |
| `fornecimento/bom_conferido.{csv,json}` (`conferir_bom_slim.py`, LCSC + JLCPCB) | 23:14 | 46 códigos, **todos com estoque** |
| `pcb/spice/latch_push.{json,md}` | 23:10:29 | 10 casos, 21 verificações OK (com o R286 de 220 Ω) |
| `firmware/slim/test/run_host_tests.py` | 23:12:44 | **23 318 verificações, 0 falhas** |

## A11.1 Simplificações (R20SL itens 1 e 2)

| | Resultado |
|---|---|
| **S1** PTC F201 | **aplicada:** saiu o F201 (C69679, Extended); VBUS_F virou VBUS. O BQ24075 limita a entrada |
| **S2** TVS D201 | **aplicada:** saiu o D201 (C151296, Extended); o USBLC6 fica |
| **S3** ferrite FB301 | **aplicada:** C19330 (Extended) → **GZ1608D601TF, C1002, Basic**, 600 Ω a 100 MHz, 200 mA, 450 mΩ (o VDDA do SGTL5000 puxa poucos mA); estoque JLCPCB 1 180 171 |
| **S4** R102 2,2 MΩ | **aplicada de outro jeito:** **não existe 2,2 MΩ Basic** (as 12 variantes 0402 e as 12 0603 da busca são Extended). R102 = 1 MΩ **C26083 (Basic)** + R103 1 MΩ em série = 2,0 MΩ (−9 %) na polarização do XTALI (R5 do Teensy). Perde: 9 % de valor; não a função |
| **S5** cristal Y101 24 MHz | **não aplicada:** **nenhum cristal de 24 MHz é Basic** (todos os 24 candidatos de 3225 são Extended); fica o C524739 (8 pF, 24 MHz) |
| **S6** bateria soldada em pads | **aplicada:** saiu o J202 (SM03B, C160403, Extended); entra a pegada `Bat_Solder_Pads_2` (2 pads de 3 × 4 mm a 4 mm; pad 1 = +, pad 2 = −; **sem furo**: um furo de alívio ia para baixo do pátio do SRBV, o DRC acusou); `mount = casa`. Trocar a bateria pede solda |
| **U302** (1,8 V do VDDD) | **fica:** o **erratum ER1 do SGTL5000** diz que o regulador interno do VDDD pode não partir e recomenda VDDD externo (1,1 a 2,0 V, ≥ 11 mA, 0,1 µF); a folha confirma o contrário do que a R20SL pedia. A folha da NXP deu 404; li o texto do erratum pelas citações da comunidade NXP e do `SGTL5000ER.pdf` (não baixei o PDF) |
| **TS** | **R259 10 kΩ ao GND montado** (TI SLUS810N p. 9, 29 e 35); BAT_NTC só tem esse resistor |

**Achados da conferência da BOM (erro meu da A9 e anterior):** o **R286 de 270 Ω (C25190) é um 0603 Extended** e o **R410 de 47 Ω (C25118) é Extended** (a tabela dizia Basic). Trocados por **R286 = 220 Ω C25091 (Basic, contato molhado 13,6 mA a 3,0 V, 19 mA a 4,2 V)** e **R410 = 33 Ω C25105 (Basic; o LED verde passa de ~6 para ~9 mA)**. SPICE e consumo refeitos com o 220 Ω.

**Tipos Extended da placa principal: 20 → 15** (a régua mantém TMAG5253 e 74HC595: 2 tipos próprios): saíram F201, D201, FB301→Basic, R102→Basic, J202; os 15 que ficam: U101, U103, L102, Y101, J201, U201, U202, L201, U204, U301, U302, J301, J601–J604 (1 código), SW401/D401 (de casa). **Economia: 5 tipos × ~US$ 3,09 = ~US$ 15,5 por pedido** (estimativa; o U102 e as peças de casa não pagam a taxa).

## A11.2 Bateria curta (item 2)

**Recomendada: Cellevia Batteries LP803040** (a mesma folha vale para a **Akyga AKY0571**): folha lida (`ormix.lv/files/item_uploads/…pdf`, 9 páginas; o desenho da p. 5 é cotado): **42,5 × 31,0 × 8,5 mm máx.** (comprimento com a PCM, sem os fios), 1000 mAh a 0,2 C (corte 2,75 V), PCM, 2 fios AWG26 UL1007 de 150 mm, conector JST SYP‑02T‑1 (2,54 mm; será cortado: os fios vão aos pads). **Distribuidor: Ormix (Riga, Letônia, UE), em estoque: 4 peças, €9,00 (1+), €8,25 (3+)** (página lida em 1 dez). Cabe: comprimento 42,5 ≤ 50,7; largura 31,0 ≤ 34,5; espessura 8,5 ≤ 8,5 (topo em z 10,1; o tampo por baixo sobre a baia fica a ≥ 10,7: **0,6 mm de folga**, conta feita sobre `case.S(y)`).

| Candidata | Medidas | mAh | Folha | Onde / estoque / preço | Veredito |
|---|---|---|---|---|---|
| **Cellevia LP803040** | 42,5 × 31,0 × 8,5 | 1000 | **lida, desenho p. 5** | **Ormix (LV): 4 em estoque, €9,00** | **recomendada** |
| Akyga AKY0571 (LP803040) | 42,5 × 31,0 × 8,5 | 1000 | **lida** (mesma folha, p. 3/5) | fabricante na Polônia; **Rapid (UK): £9,49 sem IVA, encomenda de 9 semanas, "discontinued"**; TME (PL): listada (AKY‑LP803040), preço e estoque só com login; Digitec (CH, fora da UE): CHF 7,90, mínimo 4 | alternativa (sem estoque confirmado) |
| TinyCircuits ASR00012 (803040) | — | 1000 | datasheet no Mouser (acesso negado ao robô: não li) | EUA | não avaliada |
| Kitronik 4652 (603450) | 6,2 × 34,5 × 52,0 | 1050 | lida (A10) | UK £4,30 | **não cabe** na baia curta (52 mm) |

**PCM:** a folha da Cellevia/Akyga não dá os limiares reais, só o que o projeto da PCM deve respeitar (sobrecarga ≤ 4,30 V, descarga ≥ 2,5 V); o BQ24075 carrega a 4,2 V (±0,5 %), dentro. Risco: capacidade a 2,75 V; o instrumento desliga a 3,3 V (5 s) antes da PCM.

## A11.3 Opção (d): o que mudou por fora (aprovado na R20SL item 3)

- **Furo da tomada (Ø6,2, z 4,0) na parede esquerda: y 59,5 → 42,0** (o mais perto de 42 que funcionou; −17,5 mm). **Baia: y −14,5…36,2** (era …45,5; 60 → 50,7 mm). **Pé da placa cresce para baixo até y 36,2 em x −95,8…−80,2** (orelha que leva a J301, pátio x −95,8…−80,8, y 36,8…47,2).
- **Linha dos knobs y 55,5** (aceita na R19SL): volume RK117 em **(−80,0; 55,5)** giro 270°, registros SRBV em **(−51,5; 55,5)**, LED D401 em **(−38,5; 55,5)**; centro do conjunto (−80,0 + (−38,5)) / 2 = **−59,25** contra o centro da área **−56,875** (2,4 mm à esquerda; o SRBV só cabe com x ≥ −52 e o LED à direita dele). Faixa mais alta do tampo y 54,45…67,75 (centro 61,10): a linha fica 5,6 mm abaixo do centro e 1,05 mm dentro da faixa.
- **Pilares:** H3 (−93,0; 52,0) e H5 (−75,0; 64,0) ficam (o H5 **não** atrapalha os pinos do RK117 na pose achada: 6,5 mm); **H6 (−62,5; 52,5)** (registros) e **H7 (−69,0; 50,5)** (volume) novos; furos na placa: sim (a placa os reserva; DRC 0/0). **Flecha a 10 N: registros 0,063 mm, volume 0,037 mm** (modelo de grelha do `pilares_a8.py`).
- **Pads da bateria J202 em (−54,0; 52,0)** (face de baixo, sob o SRBV): os fios (100–150 mm, cortados em ~45 mm) saem da fenda da parede de trás da baia (x −82…−74, y 36,2), atravessam o vão sem placa entre a baia e o pé e sobem aos pads **por baixo da placa**; caminho de ~35 mm (risco de montagem a conferir com a bateria).
- **Tampo:** sem o anel de LED; LED simples com janela **Ø3,0** e tubo de luz Ø2,9 (`case/out/luz_led.*`); furo do volume **Ø8,6**, registros Ø10,4; **marcações em rebaixo de 0,3 × 0,5 mm no modelo** (11 marcas do volume, 7 dos registros; as letras ficam só no desenho `a9_marcacoes.svg`); knobs do `knob_a9.py` (Ø16 × 8,0, topo z 31,0).
- **Lado de fora mudado:** só o furo da tomada (y 59,5 → 42,0), mais nada no exterior; as paredes não mudam, a baia e a orelha são internas.

## A11.4 Pendências desta sessão

Montagem (`case/montagem.py`) **não regenerada** e `RESTRICOES_CASE.md` **não atualizado** (ver FIT_CHECK.md A11). O firmware **não mudou** (PINOS e lógica da A9 valem): compilou nas duas placas.

---

## (histórico) eTutti Slim · Eletrônica e Design (SPEC R19SL, sessão A10: bateria de 2 fios e tomada de fone) — PARADA depois dos itens 1 e 2

Refeita aqui (a sessão A10 anterior não conseguiu enviar a branch). Nada comprado, cotado ou aplicado; esquema, placa, firmware e modelo do case **não foram mudados** (a recomendação muda o lado de fora, §8.11 item 3). B2 não iniciado.

## A10.1 Bateria LiPo 1S de 2 fios com PCM (releitura da folha, `fornecimento/datasheets/Kitronik_4652_folha.pdf`, PDF só de imagem, lido página a página)

**Recomendada: Kitronik 4652** (célula 603450): máx. **6,2 × 34,5 × 52,0 mm**; **1050 mAh mínimos**; PCM: sobrecarga 4,18 / 4,23 / 4,31 V, descarga 2,30 / 2,40 / 2,50 V, sobrecorrente 1,2 / 1,3 / 1,6 A; sem NTC; 2 fios UL1007 24 AWG de 100 ± 2 mm; conector **JST‑PH de 2 vias**; 23 g; carga 0…45 °C. Preço de lista na página da Kitronik: **£4,30 sem IVA (£3,90 a partir de 10)**, "em estoque" na própria página; o código CPC BT07694 e o estoque de 8 do relatório anterior **não foram reverificados** aqui. A VARTA de hoje (£12,50) é 5,35 mm de espessura; a 4652 tem **+0,85 mm** (topo da bateria em z 7,8, com o tampo por baixo a ≥ 10,7: interno). Outras (do relatório anterior, não relidas): Jauch LP523450JU+PCM, SparkFun PRT‑13813: sem estoque no Reino Unido; PKCell LP503562: 62 mm, não cabe.

**Sem NTC (releitura da TI SLUS810N, p. 9, 29 e 35):** "for applications that do not use the TS function, connect a 10‑kΩ fixed resistor from TS to VSS" = o **R259** que já está no esquema como DNP passa a ser montado. Sai: nada; J202 passa de SM03B (3 vias) a SM02B‑SRSS‑TB. Perde: o carregador não para com a bateria fria (< 0 °C) ou quente (> 45 °C); a PCM da bateria continua. Firmware: nada lê o NTC.

## A10.2 Chave do volume (correção da A9)

Folha Alps RK117 p. 30 (`fornecimento/datasheets/alps/Alps_RK117_p30_forca_chave.png`): chave 5R4411 (0,5 mm) **6 ± 3 N** (3 a 9 N; a A9 escreveu 6,3 N por erro de leitura), 5R4511 (1,5 mm) 5 ± 2 N; 3 A 16 V DC, 100 mΩ. PN de linha: RK117111400C. Estoque: não achado (LCSC/JLCPCB sem listagem).

## A10.3 Tomada de fone com a bateria nova (Design; `posiciona_principal.py` com ganchos de estudo, nada gravado)

- **(b) tomada menor:** não estudada com peça: o RK117 exige furos num retângulo de 14,5 × 12,1 mm e a tomada de 3,5 mm tem o plugue maior que a folga (conclusão do relatório anterior, não refeita).
- **(a) parede de trás** (pátio da tomada 10,6 × 15,2 mm com a borda direita em x −83,7 / −83,4 / −83,0; pilar H5 (−75; 64) retirado; grade de poses de 0,25 mm; pata oval das orelhas com a extensão real): **0 pares de poses para o par de knobs numa linha** nos três casos. O relatório anterior achou um par com volume em (−77,25; 55,5): na minha conta a orelha esquerda do RK117 fica a 0,05 mm do pátio da tomada e o corpo a 0,1 mm da aba da USB‑C, folga que **não é robusta**; furo a 0,1 mm do arco R6 da quina.
- **(d) bateria girada / mais curta, tomada na parede esquerda mais para a frente:** o furo desce de y 59,5 para ≤ 42,0 (−17,5 mm); a baia (y −14,5…45,5) passa a acabar em y 36,2 (bateria com fios ≤ 50,7 mm: a 4652 de 52 mm não cabe; precisa de uma de ~40 mm, p.ex. 803040, sem fonte com folha no Reino Unido); o pé da placa cresce até y 36,2. Sem a J301 no pé a linha existe (y 55,5; volume (−80,0; 55,5) giro 270°, registros (−51,5; 55,5), LED (−38,5; 55,5); pilares (−62,5; 52,5) e (−69,0; 50,5), flecha 0,063 / 0,038 mm).
- **Todas mudam o lado de fora** (furo da tomada noutra parede ou noutra altura): parei e pergunto.

## A10.4 Simplificações possíveis (estimativas; ~US$ 3,1 por tipo Extended por pedido; nada aplicado)

BOM atual: **20 códigos Extended** (18 montados pela JLCPCB; SW401 e D401 são soldados em casa). S1 tirar o PTC F201: −1 tipo, perde o fusível do VBUS (o BQ24075 limita a entrada) · S2 tirar o TVS D201: −1, perde proteção a surto (o USBLC6 fica) · S3 ferrite FB301 por um Basic: −1 · S4 R102 2,2 M em 0603 Basic: −1 · S5 cristal Y101 por um Basic 3225: −1 (conferir carga/ESR) · S6 bateria soldada em pads, sem J202: −1 e sem crimpar (trocar a bateria pede solda) · S7 Kitronik 4652 no lugar da VARTA: −£8,20 por unidade, perde a proteção de temperatura na carga · S8 LED bicolor por verde simples: ~US$ 0,05, perde as cores de estado · S9 tirar o U302 (1,8 V do SGTL5000): −1, **conferir a folha antes**. S1–S6 juntas: 18 → 12 tipos, ~US$ 18 por pedido.

## A10.5 Verificação desta sessão

Folha da bateria e da TI relidas; RK117 p. 30 relida; `posiciona_principal.py` ganhou os ganchos `SLIM_J301_RECT`, `SLIM_GRID` e a extensão real das patas ovais (só para estudo: sem posição válida o script falha com código 2 sem gravar). Arquivos gravados nesta sessão: ver o PR.

---

# eTutti Slim · Eletrônica (SPEC R18SL, sessão A9: volume com clique de empurrar)

Atende a **SPEC R18SL, "Mudanças" itens 5, 8 e 9 (lado da placa), §8.10 itens 1, 3 e 4**. Nada comprado, cotado ou roteado; o B2 não foi começado. As seções A8 e anteriores abaixo são histórico (a A8 está superada em: RK09L sem chave, OFF por amostrador TPL5111 + MCP6542, anel de LED).

**O que ficou pronto e o que NÃO ficou (leia primeiro):** esquema, SPICE do latch, testes do firmware no PC, tolerâncias, consumo, PINOS, BOM e firmware estão feitos. **A placa NÃO foi reposicionada:** com a peça de volume que tem chave de empurrar (Alps RK117, desenho cotado lido) **não existe nenhuma posição válida para o par de knobs no pé da placa** com a tomada de fone e a USB‑C onde estão (A9.5). O arquivo da placa continua o da A8 (16:52:03) e **não casa mais com o esquema**: DRC e paridade ficam **não feitos** até o J decidir a Pergunta 2.

**Arquivos verificados (regra R13SL, saída inteira lida, sem pipe):**

| Arquivo | Gravado (1 dez 2026) | Resultado |
|---|---|---|
| `pcb/kicad/slim.kicad_sch` + `slim_E/I/P.kicad_sch` (`pcb/schematic.py`) | 19:26:09 | gerado; **ERC 0 erros / 0 avisos** (`pcb/build/slim_erc.json`, 19:26:28) |
| `pcb/build/slim_netlist.net` | 19:26:28 | netlist conferida contra a declarada: OK (126 peças, 97 redes) |
| `pcb/bom_esquema.csv` | 19:26:09 | 81 linhas |
| `pcb/PINOS.md` (`pcb/pinos.py`) | 19:48:46 | regenerado; `firmware/slim/check_pins.py`: 17 pinos conferidos, 0 errados |
| `pcb/spice/latch_push.{json,md}` (`pcb/spice/latch_push.py`) | 19:53:07 | **10 casos, todos OK** (A9.4) |
| `pcb/consumo_a9.json` (`pcb/consumo_a9.py`) | 19:52:38 | A9.3 |
| `pcb/kicad_principal/slim_principal.kicad_pcb` | **16:52:03 (A8)** | **desatualizado**: ainda tem o RK09L e o U501/U502; não foi regenerado |

## A9.1 Pesquisa: potenciômetro de eixo para cima com chave de empurrar (§8.10 item 1)

Fonte: **catálogo Alps "RK117 Series", p. 28–31** (PDF baixado do Meditronik, em `fornecimento/datasheets/alps/Alps_RK117_catalogo_p28-31.pdf`; o desenho cotado da p. 31 foi lido a 330 dpi, imagem em `Alps_RK117_p31_desenhos.png`).

**Recomendada: Alps RK117111400C** (11 mm de largura, "low profile", eixo metálico, **eixo para cima conferido no desenho nº 3**: o eixo sai perpendicular à face de montagem).

| Item | Valor lido |
|---|---|
| Corpo sobre a placa | **6,5 mm** (desenho 3: 6,5 do plano de montagem até a bucha); largura 11,7, profundidade 13 |
| Bucha | D7 × 7 (z 6,5…13,5 sobre a placa) |
| Eixo | D6 com chato de **4,5 e 10 mm de comprimento**; L1 = 20 (ponta a **26,5** da placa); opções L1 15 / 20 / 25 |
| Furos (5 × D1,0) | pot 1‑2‑3 a 2,5 mm de passo, a 7,5 mm do eixo; chave S1/S2 a ±2,5, a 7,0 mm do outro lado; 2 orelhas em ranhuras 1,8 × 2,6 a ±4,65 mm |
| Chave | **momentânea, SPST, "push‑on", curso 0,5 mm**; 3 A 16 V DC; **corrente mínima de operação 10 mA**; resistência de contato 100 mΩ máx.; vida 10 000 ciclos; **força de acionamento lida como 6,3 N** (o texto extraído do PDF perdeu a vírgula: "63N"; a de 1,5 mm de curso, 5,2 N) |
| Giro | **300° ± 5° entre batentes** (da peça); torque 2 a 25 mN·m |
| Pot | 10 kΩ, curva 1B (linear), sem detente ("C0") |
| LCSC / JLCPCB | **nenhuma listagem** (busca na biblioteca da JLCPCB de 1 dez 2026, por PN e por "RK117"): peça comprada em distribuidor e **soldada em casa** (como o SRBV). Estoque em distribuidor **não verificado** |

| Candidato | Eixo para cima | Chave | Veredito |
|---|---|---|---|
| **Alps RK117111400C** (10 k, L1 20, 0,5 mm) | sim (desenho lido) | empurrar 0,5 mm | **recomendada** |
| Alps RK1171114D01 (mesma, com detente central) | sim | empurrar 0,5 mm | descartada: o detente atrapalha o volume |
| Alps RK1171114V02 (50 k, L1 15, 41 detentes, curso 1,5 mm) | sim (desenho 4) | empurrar 1,5 mm | descartada: 50 k, 41 detentes, corpo 7,55 |
| Variante `RK1171114‑F15‑C0‑B103` (L1 = 15) | sim | empurrar 0,5 mm | **encomenda especial** (código de montagem da p. 30): dá chato de 6,0 mm no knob (A9.5), mas sem estoque de linha |
| Alps RK119 (5 mm de altura, curso 1,5 mm) | sim (página da série) | empurrar | desenho cotado não público (A7): fora |
| Alps RK09K / RK09L / RK11K | sim | **sem chave** | fora (não têm chave de empurrar) |
| Alps RK097 (inclui as ___U/___2 com chave) | não (horizontais) | — | fora (A6) |

**Riscos da peça:** (1) a chave pede **≥ 10 mA**: o R286 de 270 Ω faz o contato molhado (11 mA a 3,0 V); (2) a força de **6,3 N** é alta para um knob, o Design deve dar um knob que se aperte bem; (3) a direção 1/3 e as orelhas só se confirmam com a peça; (4) sem LCSC.

## A9.2 Esquema (§8.10 item 3)

- **RV401 = Alps RK117** (símbolo `RK117_POT`, pegada `slim:Pot_Alps_RK117_Push_Vertical` lida do desenho cotado, `pcb/footprints.py`): 1 → GND, 2 → VOL_W, 3 → **+3V3** (o pot só é alimentado com o instrumento ligado), S1 = PUSH_V, S2 = PUSH_G, orelhas no GND.
- **Chave de empurrar → SET do latch, como a tecla de liga de um Casio:** VBAT → **R286 270 Ω** → chave → **PUSH_G**; R287 1 MΩ segura PUSH_G em 0; a **borda de subida** passa pelo **C260 10 nF** até a porta do **Q205** (SETG, com R253 1 MΩ), que puxa ARMB a GND: o latch arma. Só a borda: segurar o knob 3 s não mantém o SET, então o KILL do firmware não religa o instrumento (SPICE, caso 7).
- **Leitura pelo firmware:** **Q212 (AO3400A)**: porta em PUSH_G, dreno em **PUSH_N = pino 25** (pull‑up interno 3,3 V), fonte no GND. Apertada, o pino cai a 0; o pino nunca passa de 3,3 V.
- **Saíram (19):** U501 TPL5111, U502 MCP6542, D210–D213, Q210, Q211, R280–R285, C255–C259. **Entraram (3):** R286, R287, Q212. Mudaram: RV401, C260 (agora PUSH_G → SETG), R253 (agora em SETG).
- Nenhum pino do RT1062 saiu; **entrou o pino 25 (PUSH_N)**.

## A9.3 Consumo (`pcb/consumo_a9.py`; nada medido)

| Estado | Valor |
|---|---|
| **Desligado** (3,8 V) | **3,8 µA** (só o pull‑up de 1 MΩ do latch; SPICE 3,80 µA); 3,0 µA a 3,0 V, 4,2 µA a 4,2 V; pior caso com fugas de porta ≈ 4,5 µA. A8: 5,1 µA |
| Chave **aberta** | 0 A |
| **Ligado**, lado do knob | pot 10 k de 3,3 V a GND = **0,33 mA** (0,275 a 0,41 mA com ±20 %) + 3,7 µA do latch; A8: 0,31 mA |
| Chave **apertada** | 11 mA (3,0 V) a 15 mA (4,2 V), só enquanto apertada |

## A9.4 Verificação sem bancada (§8.10 item 4 e R18SL item 8)

**SPICE** (`pcb/spice/latch_push.py`, ngspice 46 pela `ngspice.dll` do KiCad; AO3400A como MOSFET nível 1 com Vth 0,7 e 1,4 V da folha, Ciss 0,6 nF; chave com 100 mΩ e 3 repiques de 5 ms em cada borda; latch e SYSOFF com o pull‑up de 5 MΩ do BQ24075). Resultado em `pcb/spice/latch_push.md`: **10 casos, todos OK:** clique com repique (Vth 0,7 e 1,4 V); toque de 1 ms; bateria 3,0 / 2,8 / 4,2 V; **ligado, segurar 3 s, KILL com a chave ainda apertada: desliga e NÃO religa nem apertada nem solta**; USB presente (o clique arma o latch; depois do KILL a USB mantém o SYSOFF baixo); desligado: **3,8 µA**; segundo clique com o instrumento ligado não desliga. Correção de método achada no caminho: o `.tran` precisa de `uic` (sem ele o ponto de operação do latch simétrico saía ligado) e o `roda_ngspice.py` agora **falha** se o ngspice acusar erro de sintaxe (antes um deck rejeitado devolvia o resultado do deck anterior).

**Testes do firmware no PC** (`etutti/firmware/slim/test/host_test_power.cpp`, rodados por `test/run_host_tests.py`, g++ do MinGW da toolchain do Pico; 1 dez 19:48:15): **23 318 verificações, 0 falhas.** Cobrem: clique com repique nas duas bordas; toque de 10 ms ignorado; 2,99 s ainda é clique; HOLD em 3 000 ms exatos, uma vez só, e solto depois do HOLD não gera clique; glitch de 10 ms durante o HOLD não reinicia; soltar de verdade (30 ms) reinicia; **toque ainda apertado ao ligar (5 s) é ignorado e a soltura também**; passagem do `millis()` pelo zero; volume monotônico, batentes exatos com 30 contagens de erro; escada dos registros em **256 cantos** (8 resistores a ±1 %), erro do ADC ±12 contagens, ruído ±6, contato de 2 Ω, todas as 42 transições i → j passando pelo contato aberto (3,3 V), sem tremer parado.

**Tolerâncias (números):** escada dos registros: **margem mínima ao limite de decisão 0,154 V (191 contagens)** no pior canto; folga mínima dentro da zona depois da histerese de 0,10 V: **0,054 V (67 contagens)**. Volume: erro do ADC de ±12 contagens = **±0,30 % do curso**; o fundo de escala agora é ~4 095 (o topo do pot é o próprio +3V3; a A8 tinha 86 % por causa do D212).

## A9.5 Placa: por que NÃO foi reposicionada (Pergunta 2)

`pcb/posiciona_principal.py` foi adaptado à regra nova (os dois knobs e o LED **num mesmo y**, o conjunto centrado nos números do Design em `case/knobs_a9.json`; pegada RK117; o LED procurado ao longo da linha; falha com código ≠ 0 **sem gravar** se não houver posição). Resultado com a placa como está:

- **SRBV170501: 6 poses válidas** (x −50,5…−52, y 55,5…57,0), como na A8.
- **RK117: 618 poses, todas em x −60…−44** (a faixa à direita da USB‑C). **À esquerda não há nenhuma:** os 5 furos + 2 orelhas do RK117 ocupam 14,5 × 12,1 mm de furos, contra os 2,5 × 7,5 do RK09L; os furos não podem ficar sob o pátio da tomada de fone **J301** (x −95,9…−80,7; y 54,2…64,8) nem da USB‑C **J201** (x −71,5…−60,5; y 58,8…68,5), nem a menos de 3,4 mm de um pilar, e o corpo (11,7 × 13) não pode cobrir as abas de blindagem da USB‑C que saem na face de cima. Dá **0 pares com os eixos a ≥ 20 mm**.
- **Estudo (nada gravado; ganchos `SLIM_DROP_FIXED` / `SLIM_DROP_POSTS`):** sem a J301 no pé da placa a linha comum **existe** (46 pares): **y = 55,5; volume em (−80,0; 55,5) giro 270°, registros em (−51,5; 55,5), LED D401 em (−38,5; 55,5)**; pilares novos (−62,5; 52,5) e (−69,0; 50,5) dão flecha a 10 N de **0,063 mm (registros) e 0,038 mm (volume)**. Sem a J201 há 12 pares; sem as duas, 1 287. Tirar só os pilares H3/H5 não resolve (0 pares).

**Mudar a tomada de fone (ou a USB‑C) de lugar muda o lado de fora: parei e pergunto (Pergunta 2).**

## A9.6 Lista de imagens

`pcb/spice/latch_push.md` (tabela do SPICE). Imagens do Design em `case/renders/`: ver `FIT_CHECK.md` A9.

---

## (histórico) eTutti Slim · Eletrônica (SPEC R17SL, sessão A8: par de knobs no pé da placa, OFF por amostrador)

Atende a **SPEC R17SL, "Mudanças" itens 2, 3, 5 (lado da placa), 6, e §8.9 item 1**. Nada comprado, cotado ou roteado (o roteamento da principal é o B, parado; o B2 não foi começado). Independente da V4. As seções A7 e anteriores abaixo são histórico (a A7 errou em: pot RK09L de 100 kΩ, que é de **10 kΩ**).

**Arquivos verificados (regra R13SL, saída inteira lida, código de saída 0 salvo o que está dito):**

| Arquivo | Gravado (1 dez 2026) | Resultado |
|---|---|---|
| `pcb/kicad/slim.kicad_sch` + `slim_E/I/P.kicad_sch` (esquema, `pcb/schematic.py`) | 16:51:11 | gerado nesta execução |
| `pcb/build/slim_erc.json` | 16:51:13 | **ERC 0 erros / 0 avisos** |
| `pcb/build/slim_netlist.net` | 16:51:14 | netlist conferida contra a declarada: OK (142 peças, 104 redes) |
| `pcb/kicad_principal/slim_principal.kicad_pcb` (`pcb/posiciona_principal.py`) | 16:52:03 | placa posicionada, sem trilhas |
| `pcb/kicad_principal/slim_principal.kicad_sch` (cópia byte a byte do esquema acima, usada na paridade) | 16:52:03 | — |
| `pcb/principal/build/drc_principal_raw.json` / `drc_principal.json` | 16:52:12 | **DRC 0 erros / 0 avisos, paridade 0**; 423 ligações abertas = ratsnest (nada roteado) |
| `pcb/principal/posicao_principal.json`, `pcb/principal/img/planta_principal.png` | 16:52:03 / 16:52:10 | posições, pads, pilares |
| `pcb/PINOS.md`, `pcb/bom_esquema.csv`, `fornecimento/bom_conferido.{csv,json}` | 16:54:28 / 16:51:11 / 16:53:46 | PINOS regenerado do esquema final; BOM conferido no LCSC e na JLCPCB (56 códigos) |

## A8.0 Resumo

1. **Esquema refeito, ERC 0/0, netlist OK.** Volume = **Alps RK09L1140A2U** (C470448, eixo para cima, 10 kΩ linear, sem chave); registros = **Alps SRBV170501** (C470375, escada de resistores no pino 22 como antes); **OFF no volume pela opção T da A7.4** (TPL5111 + MCP6542, folhas lidas). Saem a chave do RK097, R260, R261, C251, C252, Q202, Q209, R258 e o pino 25 (KNOB_N); entram 20 peças e saem 7 (A8.1).
2. **OFF:** extra de **0,43 µA típico, ≤ 0,55 µA no pior caso** (4,2 V, intervalo 300 ms) com o knob em OFF e sem USB; **0,31 mA ligado** (o próprio pot de 10 kΩ); **latência de 0 a ~0,4 s** (média 0,15 s) mais o boot. Perda real: o **hardware já não corta com o knob em OFF e o instrumento ligado** (o firmware desliga; A8.2 item 6).
3. **Placa:** o par cabe no pé da placa, **sem invadir o escape do BGA**, DRC 0/0, paridade 0. **Eixos:** registros **(−51,00; 55,50)**, volume **(−77,00; 53,50)**, **26,08 mm** entre eixos; LED do anel **(−66,00; 53,50)**. Dois pilares novos candidatos: **(−62,0; 52,5)** e **(−87,0; 50,5)**, com 3,4 mm de raio reservado. **Custo:** o pé fica cheio: o comprimento de fio estimado (HPWL, redes sem alimentação) subiu de 2 095 para 2 948 mm (+41 %) e o BQ24075 ficou a 42 mm da USB-C (A8.3).
4. Tipos **Extended** montados pela JLCPCB: **17 → 19** (+TPL5111, +MCP6542). Soldadas em casa (furo passante ou face de cima): **RV401, SW401, D401**.

## A8.1 Peças que saíram e entraram

| Saiu (A6/A7) | Entrou (A8) | LCSC | Estoque LCSC / JLCPCB (1 dez) | Classe |
|---|---|---|---|---|
| Alps RK09711110EL (RK097 com chave, horizontal) | **Alps RK09L1140A2U** (volume, RV401) | C470448 | 7 131 / 8 345 | Extended, **casa** |
| Alps SRBV170701 (L = 15; 2 em estoque) | **Alps SRBV170501** (registros, SW401, L = 20 a cortar) | C470375 | 310 / 310 | Extended, **casa** |
| R260 (1 kΩ), R261, C251, C252, Q202, Q209, R258 e as redes HALL_X, SW_N, ONX, KNOB_N | — | — | — | — |
| — | **TPL5111DDCR** (TI, timer de 35 nA, U501) | C2870554 | 526 / 1 160 | Extended |
| — | **MCP6542-I/SN** (Microchip, comparador duplo, U502) | C69031 | 1 695 / 1 695 | Extended |
| — | B5819W SL ×3 (D210–D212), 1N4148W (D213) | C8598 / C81598 | 1,39 M / 2,4 M | Basic |
| — | Q210, Q211 (AO3400A, já no BOM); R280 1,5 k, R281 100 k, R282 47 k, R283 1 M, R284 10 k, R285 100 k; C255 10 nF, C256 100 nF, C258 100 nF, C260 10 nF; **C257 e C259 4,7 nF** (C1538, Basic, novo valor) | — | — | Basic |
| R262 1 kΩ | R262 **10 kΩ** (filtro do cursor, fc 160 Hz; protege o pino 17 do RT1062 desligado) | C25744 | — | Basic |

SW401 mudou só de valor e de código LCSC (a pegada `Rotary_Alps_SRBV_Vertical` é a mesma: 10 pinos, fileiras a 18,3 mm, orelhas D2 a ±8; conferida contra o desenho da p. 141 do catálogo Alps em `fornecimento/datasheets/alps/`). RV401 tem pegada nova **`Pot_Alps_RK09L_Vertical`** (`pcb/footprints.py`, `rk09l()`), lida no desenho cotado da p. 306–307 do catálogo Alps (`fornecimento/datasheets/alps/Alps_RK09L_catalogo_p306-309_LCSC_C470448.pdf`) e conferida contra a pegada do EasyEDA do C470448: 3 furos Ø1,0 a 2,5 mm de passo, a **7,5 mm do eixo**; 2 orelhas em furos oblongos 1,8 × 1,2 a ±4,75 mm do eixo (o desenho dá 11,3 mm sobre as bordas externas); corpo 12,1 × 11,35 mm (4,85 atrás do eixo e 6,5 à frente); corpo 7,45 mm sobre a placa, bucha até 10, eixo L1 = 20 (ponta a 30,0). Orelhas ligadas ao GND (chassi metálico: blinda o cursor da mão); **direção 1/3 e as orelhas: conferir com a peça.**

## A8.2 O OFF no volume: amostrador de nano-ampere (opção T da A7.4)

**Folhas lidas: TPL5111 (TI SNAS659B): sim. MCP6542 (Microchip DS21696F, PDF do LCSC C69031): sim.** Ambos baixados para fora do Git. Números das folhas usados abaixo:
- **TPL5111:** IDD 35 nA típico / 50 nA máx (modo de operação); 1,8–5,5 V; intervalo de 100 ms a 7 200 s por resistor (tabela 2: **1,5 kΩ = 300 ms**; precisão de ±100 ms abaixo de 1 s); o pulso do DRVn dura o intervalo menos 50 ms, mas **cai quando DONE sobe** (DONE reconhece a subida; atraso mínimo 100 ns); VOH do DRVn = VDD − 0,3 V a 100 µA; com EN/ONE_SHOT em VDD ele é um timer periódico.
- **MCP6542:** IQ 0,3 / 0,6 / 1,0 µA (mín/típ/máx) por comparador; 1,6–5,5 V; entradas de VSS − 0,3 a VDD + 0,3 V; offset ±7 mV máx (1,5 mV típico); histerese interna 3,3 mV típica (6,5 máx); saída push-pull (VOH = VDD − 0,2 V a 2 mA); tPHL 4 µs.

**Circuito** (esquema `pcb/kicad/slim_I.kicad_sch`, folha I, código I5, e `slim_E.kicad_sch`; figura `pcb/principal/img/esquema_a8/slim_I.svg`, gerada com `kicad-cli sch export svg`, gravada 16:51):

1. O TPL5111 (U501) é alimentado direto pela bateria (VBAT, sempre presente) com R_EXT R280 = 1,5 kΩ (**300 ms**). O DRVn sobe a cada 300 ms e **volta a cair quando o DONE sobe**, o que o RC R281 (100 kΩ) × C255 (10 nF) faz **1,2 ms depois** (0,7 VDD em 1,204 τ): o pulso do amostrador dura **~1,2 ms** em vez de 250 ms.
2. No pulso, VSNS = DRVn − 0,3 V (VOH) − 0,2 V (D210) ≈ VBAT − 0,5 V alimenta: (a) o topo do pot **através de R282 = 47 kΩ** (o pot de 10 kΩ puxaria 360 µA; assim 56 µA; o cursor vai até 0,175 · VSNS), (b) o divisor do limiar R283/R284 (1 MΩ / 10 kΩ, THR = 0,99 % de VSNS) e (c) o comparador duplo U502 (C257 4,7 nF).
3. Comparador A (OFF_A): THR > cursor = **knob em OFF**. Comparador B (OFF_B): cursor > THR = **knob fora de OFF**. Limiar nominal = **5,6 % do curso (17° de 300°); 3,2 % a 9,1 % no pior caso** (pot ±20 %, resistores ±1 %, offset ±7 mV, histerese de até 6,5 mV; `pcb/consumo_a8.py`). Tudo é **ratiométrico** (cursor e limiar saem do mesmo VSNS): a tensão da bateria não muda o limiar.
4. **Memória MEM** (D213 + C258 100 nF, Q210, Q211): OFF_A carrega MEM por D213 (silício, fuga de pA); Q210 (porta em MEM) fica em série com o Q205 no caminho do SET. Quando um pulso vê **OFF_B** alto (knob fora de OFF) **e** MEM carregada (a amostra anterior viu o knob em OFF), Q205 + Q210 puxam ARMB a GND e o **latch ARM arma**: Q201 desce o SYSOFF e a bateria alimenta o instrumento. C260 (10 nF) estica o pulso de SET para ~10 ms (o latch precisa de ~0,4 ms: R251 1 MΩ × gates ~1,3 nF). Logo depois (R285/C259 atrasam ~0,4 ms) o Q211 apaga a MEM: ela guarda "a amostra anterior viu OFF", não é um temporizador. **Sem a MEM, o desligamento automático (15 min, bateria vazia) com o knob fora de OFF religava o instrumento no pulso seguinte, a cada ~0,3 s.** Com ela o instrumento só religa se o knob passar por OFF e sair.
5. **Instrumento ligado:** D211/D212 seguram VSNS e o topo do pot em +3V3 − 0,25 V (~3,05 V): o ADC (pino 17) lê o volume com ~86 % da escala e os comparadores ficam alimentados o tempo todo; os pulsos do TPL5111 (por R282, 47 kΩ) injetam < 10 µA num nó mantido por um diodo, nada que o ADC veja. R262 subiu de 1 kΩ para 10 kΩ (fc = 160 Hz com o C253).
6. **Perda de função, dita claramente:** o circuito Hall/chave da A6 abria o SYSOFF **por hardware** com o knob em OFF mesmo com o firmware travado. Agora o OFF com o instrumento ligado é do **firmware** (volume < ~3 % do curso: fade + `KILL`); um firmware travado só desliga por watchdog, pelo PROG ou tirando a bateria. O hardware só decide a **partida** (sair de OFF).

**Conta de corrente** (`pcb/consumo_a8.py`; tudo conta, nada medido; modelo no cabeçalho do script):

| Extra do amostrador | 3,0 V | 3,7 V | 4,2 V |
|---|---:|---:|---:|
| **OFF, knob em OFF, intervalo 300 ms, típico** | 0,35 µA | **0,43 µA** | 0,49 µA |
| idem, pior caso (IDD 50 nA, IQ 1 µA, pot −20 %, pulso +10 %) | 0,40 | 0,48 | **0,55 µA** |
| OFF, knob **fora** de OFF (desligou sozinho; os C do cursor e do SET carregam a cada pulso) | 0,63 | 0,79 | 0,90 µA |
| intervalo de 200 ms (a precisão de ±100 ms pode dar 200 ms), knob em OFF | 0,50 | 0,62 | 0,71 µA |
| intervalo de 200 ms, knob fora de OFF | 0,92 | 1,16 | **1,33 µA** |
| **LIGADO** (pot em 3,05 V: 305 µA; divisor 3 µA; comparadores 1,2 µA; timer 0,1 µA) | — | **0,31 mA** | — |

- **OFF total:** o orçamento da A6.6 (latch 4,2 µA + divisor da bateria 2,1 µA + BQ24075 + fugas) **não muda** (a chave mecânica não conduzia em OFF), e com o amostrador fica **≈ 14,4 µA típico, ≤ 15 µA no pior caso**. **O IBAT(PDWN) do BQ24075 = 6,5 µA máx a TJ = 85 °C, sem carga no OUT, foi conferido agora na folha** (`fornecimento/datasheets/BQ24075_C15464.pdf`; a A6 tinha deixado "não reconferido"). Extra do amostrador **dentro da meta de ≤ 1 µA** no caso normal (0,55 µA no pior caso); a meta passa de 1 µA só no caso raro de intervalo de 200 ms **e** knob fora de OFF com o instrumento desligado (1,16–1,33 µA).
- **Ligado: 0,31 mA** (0,3 % dos ~105 mA); é a corrente do próprio pot de 10 kΩ (a A6 tinha 0,33 mA). Nenhum miliampère desperdiçado (a R260 de 4 mA saiu).
- **Latência para ligar:** média **150 ms**, pior caso **~400 ms** (300 ms ± 100 ms), mais o boot do RT1062 (não medido). Com R_EXT = 1 kΩ (200 ms) a média cai a 100 ms e o consumo sobe +0,2 µA.

**Bateria baixa:**
- TPL5111 e MCP6542 funcionam a partir de 1,8 V e 1,6 V; com VBAT = 3,0 V o VSNS é 2,5 V (folga ≥ 0,9 V). O limiar é ratiométrico: continua em 3,2–9,1 %.
- MEM chega a ≈ VSNS − 0,5 V (D213 em µA): 2,0 V com VBAT = 3,0 V, 3,2 V com 4,2 V. O Q210 (AO3400A, Vth ≤ 1,45 V) conduz até VBAT ≈ 2,4 V; abaixo de ~2,6 V a proteção PCM da bateria já cortou.
- Bateria vazia, firmware faz `KILL` com o knob fora de OFF: MEM não está carregada, **não religa** até o knob passar por OFF. Com USB o BQ24075 carrega e o instrumento fica ligado pela USB.
- Bateria recém-ligada (plugue J202) com o knob fora de OFF: MEM começa em 0, **não liga sozinho**: passa-se o knob por OFF e sai (o que o Hall fazia pela borda).

**Sensação de fim de curso do OFF (o RK09L não tem clique no começo):** a peça tem só o **batente mecânico do pot** (300° ± 5°, torque 2–25 mN·m, resistência do batente 0,5 N·m) no começo do curso. Sugestões em ordem de custo: **(1)** o batente é o OFF: o knob do Design marca OFF no batente e o instrumento liga ao passar ~5,6 % (17°, 3,2–9,1 % no pior caso), a "folga morta" de ~17° é a sensação de sair de OFF; **(2)** firmware: "tique" curto no fone/alto-falante e LED laranja ao ligar; **(3)** Design: lingueta/mola impressa sob o knob ou no tampo que dê um degrau de torque a ~12° (sem peça de eletrônica); **(4)** se o J quiser clique de verdade, a opção R.

**Opção R (alternativa documentada, não implementada):** a 8ª posição da **SRBV181004** (8 posições) como OFF dos registros. 0 µA extra (contato aberto), contato dentro da folha (as outras posições conduzem 130–650 µA ≥ 50 µA), clique e batentes da própria peça. Custo: **o OFF passa para o knob dos registros, não o volume**; a SRBV181004 não foi consultada (estoque, STEP) nesta sessão. Se o J preferir, troca-se o SW401 (mesma pegada de 10 pinos), a escada ganha a posição OFF e saem U501, U502, D210–D213, Q210/Q211 e o resto do I5 (**−2 Extended**).

## A8.3 Placa principal: o par no pé da placa

`pcb/posiciona_principal.py` (KiCad python), saída inteira lida, código de saída 0; placa gravada **1 dez 16:52:03**. Quadro do instrumento: x para a direita, y para trás. Contorno inalterado (faixa de 22,2 mm; pé de 59,5 × 21,1 mm).

| Peça | Posição (eixo / origem) e giro | Face | Observações |
|---|---|---|---|
| **SW401** registros (SRBV170501) | **(−51,00; 55,50)**, giro 0° | cima, furo passante | corpo x −59,10…−42,90, y 47,50…66,00 (16,2 × 18,5); 2 fileiras de pinos em y 46,35 e 64,65; orelhas em (−59,0; 56,6) e (−43,0; 56,6) |
| **RV401** volume (RK09L1140A2U) | **(−77,00; 53,50)**, giro 90° | cima, furo passante | 3 pinos em x −69,5 (y 51,0 / 53,5 / 56,0: os pinos para o lado +x); orelhas em (−77,0; 48,75) e (−77,0; 58,25); corpo x −81,85…−68,65, y 47,45…59,55 |
| **D401** LED do anel (0805 bicolor) | **(−66,00; 53,50)**, 0° | cima, soldado em casa | a **11,0 mm do eixo do volume** (o raio do anel da A6; o Design reconfere com o knob Ø15), no lado +x, entre os dois knobs |

- **Distância entre eixos: 26,08 mm** (mínimo pedido ao algoritmo: 24 mm = dois knobs Ø15 + 9 mm para os dedos). Corpos a 1,5 mm um do outro no mínimo; ambos dentro da placa; nenhum sobre cabeça de parafuso (D3,8 + 0,3: ≥ 2,2 mm do centro do pilar).
- **Como achei o lugar:** busca em grade de 0,5 mm contra as peças de baixo **reais** (USB-C, jack P2, 4 FFC, RT1062 com a zona de escape), os 5 pilares do Design (pinos a ≥ 3,4 mm dos pilares: as pontas saem ~2,3 mm abaixo da placa e batem no topo do pilar D6), o contorno e os furos passantes. Poses válidas: **6 para o SRBV, 1 313 para o RK09L**, **51 pares** com ≥ 24 mm entre eixos. **O A7 achou 2 714 posições só com os corpos; com os furos passantes e as peças de baixo sobram 6 para o SRBV**: ele precisa ficar em x ≈ −51…−52 (à direita da USB-C), e o volume só cabe à esquerda da USB-C.
- **Achado novo (que a A7 não via):** as **abas de blindagem da USB-C (J201) são furos passantes que saem na face de CIMA** (pads SH em x −70,3 e −61,7; y 61,1 e 65,3). Nenhum corpo ou pátio de knob pode cobri-las (o DRC acusou `pth_inside_courtyard` na primeira tentativa). O pátio do RK09L ficou a **0,13 mm** da aba, o corpo a 0,48 mm: **folga pequena, confirmar com a peça e o Design**.
- **Escape do BGA invadido: não.** Nenhum pátio de peça de baixo nem pad passante cai no retângulo x −55,75…−38,75, y 24,5…41,5 (verificado no JSON).
- **Pilares do Design (5): iguais ao contrato, nenhum se mexeu.** O H2 volta de (−44,0; 14,25) (A6) para **(−40,5; 8,5)**, porque a SRBV saiu da frente. **Atenção:** o pilar H4 (−93; 52) já tinha o pátio do jack J301 a 2,3 mm (era assim na A6).
- **Dois pilares novos** (A7.4 do FIT_CHECK: 9,5–16,5 mm do eixo), escolhidos entre os pontos livres de peça de baixo (disco de 3,4 mm), de pino de knob (≥ 3,4 mm), de corpo (≥ 2,2 mm), de LED, do escape do BGA e de outro pilar (≥ 6 mm), pela flecha a 10 N no modelo da A7 (grelha de vigas, malha de 2 mm, 1,2 mm de FR-4 E = 18 000 N/mm², sem torção; reproduz os 0,665 / 0,362 mm da A7, `pcb/pilares_a8.py`):

| Knob | Flecha a 10 N sem pilar novo | **Pilar reservado** | Com ele | Alternativas livres (flecha) |
|---|---:|---|---:|---|
| registros (−51,0; 55,5) | 0,296 mm | **(−62,0; 52,5)**, a 11,4 mm do eixo | **0,078 mm** | (−62,0; 50,5) 0,092; (−62,0; 51,5) 0,092; (−63,0; 50,5) 0,108 (esta passa de 0,1) |
| volume (−77,0; 53,5) | 0,386 mm | **(−87,0; 50,5)**, a 10,4 mm do eixo | **0,044 mm** | **nenhuma**: é o único ponto livre |

  A região de 3,4 mm de raio em volta de cada um fica **livre de peça de baixo e de cobre** (reservada no posicionador e conferida no JSON: nenhuma peça de baixo dentro dos discos). A flecha é **do modelo da A7** e **sensível à malha** (a mesma peça muda ±30 % com a origem da malha); **o Design recalcula** com o dele. Os pilares novos não são furos na placa ainda: `posicao_principal.json` > `pilares.novos_reservados`; a placa só ganha os furos (H6, H7) quando o Design confirmar.
- **Peças de baixo (JLCPCB):** o pé não comporta mais o que a A6 tinha ali. O BQ24075 (U202) foi para (−36,0; 34,5), o TPS63001 (U204) para (−43,5; 22,0), o JST da bateria (J202) para (−52,5; 21,0), a L201 para (−56,0; 6,0), a flash/PROG e outras para a faixa da frente, onde estava a SRBV. O SGTL5000 (U301) ficou **sob o RK09L** (−77,0; 53,0), a 17,7 mm do jack. O comparador (U502) ficou em (−54,5; 51,5), a 22,6 mm do pot; o timer (U501) em (−58,5; 61,0), a 20,0 mm.
- **Qualidade do posicionamento (sem roteamento):** comprimento de fio estimado (HPWL, redes que não são de alimentação): **A6 2 095 mm, A8 2 948 mm (+41 %)**; 98 redes contra 92. Piores redes: MEMG, VBUS_G (70), ARMB (75), SYSOFF (55), VSNS (50). O **BQ24075 a 42 mm da USB-C** (era 16 mm) é o ponto fraco: o B2 terá de rotear VBUS por 42 mm (≥ 0,5 mm de largura). O posicionador mudou nesta sessão (varredura da placa inteira em vez de anéis de 49 mm; halo de 1,6 mm nos ICs/conectores enquanto são colocados; amostrador e U301 antes dos demais): ele ainda é guloso, **não é otimização**.

## A8.4 PINOS.md e o que a programação precisa ajustar

`pcb/PINOS.md` regenerado por `pcb/pinos.py` (22 pinos). **Mudou:**
- **Pino 25 (KNOB_N) sai.** O RT1062 não vê mais nenhum contato de chave do volume; o pino fica livre. **`etutti/firmware/slim/check_pins.py` já acusa `PIN_KNOB_N ... PINOS None ERRO` (17 conferidos, 1 errado)** e o `check_placa.py` vai acusar o mesmo: a Programação remove `PIN_KNOB_N` do sketch e dos dois checadores.
- **Pino 17 (VOL_ADC)** continua: cursor do RK09L; topo do pot em ~3,05 V (3,3 V menos a queda do D212): leitura máxima ≈ 86 % de 4 095. A seção "OFF do volume (A8)" do PINOS.md diz o que o firmware faz: volume < ~3 % do curso = OFF (histerese: sair só acima de ~6 %), com `KILL` depois do fade; partida por USB com o knob fora de OFF = pulsar `SET`; **não religar com o knob fora de OFF depois de desligamento automático** é do hardware (MEM).
- **Pino 22 (REG_ADC)**: igual (escada R270–R277, pull-up 4,7 kΩ no 3V3); só a peça mudou para a SRBV170501 (mesma tabela de 7 faixas e histerese de 0,10 V).
- **SET (6) e KILL (10):** iguais; KILL agora também é o "knob em OFF".

## A8.5 BOM, Extended e peças soldadas em casa

- `pcb/bom_esquema.csv` (gravado 16:51:11): **142 peças** (A6: 129; entram 20, saem 7). **Tipos Extended montados pela JLCPCB: 19** (eram 17; +TPL5111 C2870554 e +MCP6542-I/SN C69031; a US$ 3,09 por tipo, +US$ 6,18). Os demais novos são Basic.
- **Soldadas em casa:** **RV401** (RK09L1140A2U, 3 pinos + 2 orelhas, furo passante), **SW401** (SRBV170501, 10 pinos + 2 orelhas, furo passante), **D401** (LED 0805, face de cima). Custo das duas peças de knob (1 un.): US$ 1,80 + 3,51 = **US$ 5,31** (A6: 7,43). O TPL5111 custa US$ 0,79 e o MCP6542 US$ 1,29 (1 un.).
- Estoque conferido em 1 dez pela API do LCSC e pela biblioteca da JLCPCB (`fornecimento/busca_jlc.py -c`, 2 s entre consultas). `fornecimento/bom_conferido.{csv,json}` refeito por `conferir_bom_slim.py` (gravado 16:53:46, 56 códigos): os sete códigos novos estão com estoque; só aparecem com estoque 0 **dois códigos antigos, não desta sessão**: C16772 (220 nF: 0 no LCSC, 405 551 na JLCPCB, Basic) e o RT1062 C3216699 (0 no LCSC, 1 na JLCPCB, a peça já era problema de fornecimento).

## A8.6 Modelos 3D

- **RK09L (C470448):** baixei o STEP do EasyEDA em `modelos/baixados/rk09l_vertical_RV401_C470448.step` (fora do Git). **É o modelo "RES-ADJ-TH_RK09L1140A65" (a versão de 5 kΩ com eixo L1 = 25)**: mesmo corpo (x ±6,05, pinos em y −7,5 como o desenho; z de −11,0 a 27,5), eixo 5 mm mais longo que o L1 = 20 pedido. Serve para a cena depois de cortar o eixo.
- **SRBV170501 (C470375):** o STEP do EasyEDA é o da **SRBV141404 (4 posições)**, o mesmo que já está em `modelos/baixados/rotativa_SRBV170501_C470375.step`: corpo igual (18,2 × 19,85, z −4,6…21,9), não há modelo exato de 7 posições / L = 20.
- **Não achei / faltam:** o **knob** (desenho próprio do Design, Ø15 × ~7,5); os modelos do TPL5111 (TSOT-23-6) e do MCP6542 (SOIC-8) não foram baixados: a biblioteca 3D do KiCad tem SOT-23-6 e SOIC-8 que servem de caixa.

## A8.7 O que falta, riscos e o que não foi verificado

- **Nada medido:** a conta de corrente, o limiar de 3,2–9,1 %, a latência e o comportamento da MEM são **conta e folha**. Pontos que só a bancada confirma: a fuga de porta do Q210 / C258 (a MEM tem de aguentar ≥ 1 intervalo = 0,4 s), o DONE por RC (1,2 ms) e se o pulso de SET basta, o offset real do MCP6542 (3 a 6 mV na faixa de 20–40 mV do limiar), a direção do giro do pot (pino 1 = anti-horário = GND) e a posição do batente.
- **A folga de 0,13 mm entre o pátio do RK09L e a aba da USB-C** e o pilar H4 a 2,3 mm do pátio do J301 (já na A6) são do Design/peça.
- **Pilar novo do volume: só 1 ponto livre.** Se o Design não puder usá-lo, o volume fica em 0,386 mm a 10 N.
- A placa ficou **mais apertada** (HPWL +41 %); o B2 deve começar sabendo disso. Posso refazer o posicionamento do resto da placa com mais cuidado (otimização, não gulosa) numa sessão própria.
- Pegadas: RK09L e SRBV conferidas pelos desenhos (p. 306–307 e 140–141 do catálogo Alps); **a ordem física das posições da SRBV e a direção 1/3 do RK09L só se confirmam com a peça.**

### Imagens geradas nesta sessão

| Arquivo | Legenda |
|---|---|
| `etutti/hardware/slim/pcb/principal/img/planta_principal.png` (e `.svg`) | planta da principal (vista de cima): par de knobs no pé da placa, LED do anel, pilares do Design (marrom) e os 2 novos reservados (laranja), zona de escape do BGA |
| `etutti/hardware/slim/pcb/principal/img/esquema_a8/slim_I.svg` | folha I do esquema: volume (RK09L), registros (SRBV170501 + escada), amostrador de OFF (TPL5111 + MCP6542) |

### Perguntas para o design

1. **Pilares novos e o disco de 3,4 mm:** a Eletrônica reservou **(−62,0; 52,5)** (registros, 0,078 mm no meu modelo) e **(−87,0; 50,5)** (volume, 0,044 mm, o único ponto livre). Você recalcula a flecha a 10 N com o seu modelo? Se algum não servir, diga qual ponto livre da lista da A8.3 usar; para o volume não há alternativa sem mexer em peça de baixo.
2. **Furos do tampo:** eixo dos registros **(−51,00; 55,50)** e do volume **(−77,00; 53,50)**, 26,08 mm entre eles; o volume com os pinos para o lado +x (giro 90°): o batente de OFF fica então no lado do jack. O `envelope_principal.json` ainda tem os pontos antigos dos knobs, do H2 movido e da plataforma de Ø26: atualize.
3. **LED do anel:** está em **(−66,00; 53,50)**, a 11,0 mm do eixo do volume (no lado dos registros). O raio do anel para o knob Ø15 é o mesmo 11,0? Se o anel precisar de outro raio ou outro ângulo, diga: o LED só cabe no lado +x (o outro lado fica sob as abas da USB-C).
4. **Aba da USB-C a 0,13 mm do pátio do RK09L (0,48 mm do corpo):** é suficiente, ou o corpo do pot deve subir/afastar? Se precisar de mais folga o volume só pode deslocar-se para a esquerda ou para baixo (a borda inferior do pé está a 47,0 mm).
5. **Fim de curso do OFF:** o RK09L só tem o batente do pot. O knob do Design pode levar a lingueta/degrau a ~12° do batente (A8.2)? Se o J quiser clique de verdade, a opção R (SRBV181004, OFF nos registros) troca de lugar o OFF.
6. **Knob:** o furo D do knob de Ø15 × ~7,5 deve usar o chato de **7 mm** da SRBV170501 cortada em 5 mm de eixo; para o RK09L (L1 = 20) o chato é de 12 mm e o corte (que fica a cargo do Design) tem de deixar ≥ 5–7 mm de chato.

---

# eTutti Slim · Eletrônica (SPEC R16SL, sessão A7: pesquisa do par volume + registros)

Atende a **SPEC R16SL, itens 1, 2 e 5, e §8.8 item 1**. **Só pesquisa**: esquema, placa, PINOS, BOM e firmware da A6 ficam como estão até o J decidir (o par recomendado muda o lado de fora, ver [FIT_CHECK.md](FIT_CHECK.md) A7). Nada comprado, cotado ou roteado. As seções A6 e anteriores abaixo são histórico (a A6 está superada em: RK097 horizontal, R260).

## A7.1 Método e regra de leitura

Peça só entra com **desenho cotado lido** (imagem do PDF a 300 dpi) e **eixo para cima conferido no desenho**. Fontes: página de série da Alps (campo "Control part orientation"), catálogo Alps RK09L (p. 283), catálogo Alps SRBV (p. 140–141, já em `fornecimento/datasheets/alps/`), API do LCSC para estoque (1 dez 2026, consulta única por peça, sem recusa). Os PDFs baixados desta sessão ficaram fora do Git. **Nada do Nord, Casio, Yamaha, Roland, Korg ou Boss pôde ser confirmado:** as buscas não acharam lista de peças com PN do potenciômetro (só o "Nord 20640 10KA Pot for Electro" e o "25252 Master Level Pot", sem fabricante ou desenho).

## A7.2 Candidatos a volume (eixo para cima)

| Fabricante / PN | Eixo para cima? (desenho) | Corpo | Chave | LCSC / estoque | Veredito |
|---|---|---|---|---|---|
| **Alps RK09L1140A5L** (L1 15, sem detente) | **sim** (desenho p. 283, nº 2) | **7,45** (bucha até 10) | **nenhuma** | C7419101, **0** | candidato de corpo |
| Alps **RK09L1140A2U** (L1 20) | sim | 7,45 | nenhuma | C470448, **7 131** | o que há em estoque; eixo longo |
| Alps RK09L1140A5E | sim (mesma série; sufixo não está na página de série) | 7,45 | nenhuma | C470446, 282 | não li o sufixo |
| Alps RK09K1130A5R (série eixo isolado) | vertical (listagem de distribuidor; **não li o desenho**) | ? | nenhuma | C209779, 375 | sem desenho lido: fora |
| Alps **RK097** (todas as versões) | **não**: "Horizontal" em todas (página de série) | 11,35 | rotativa | C470572 etc. | sai (A6) |
| Alps RK097___2 / ___U | não, horizontais | — | push-on/push-lock | — | sai |
| Alps RK119 (11 mm, vertical, chave **de empurrar**) | sim (página de série) | **desenho não público** | só de empurrar | — | sem desenho lido: fora |
| TT P091S / AB P09xS (clones do RK097) | lateral | 11,35 (Farnell) | rotativa | C5457205, 0 | lateral: fora |
| Bourns PTV09A | vertical; **folha não lida** | ? | nenhuma | — | sem desenho lido: fora |
| Yuwah R0913N ("RK097 vertical pcb mount", Alibaba) | anúncio diz vertical; **sem desenho** | ? | rotativa | — | **não é candidato** sem desenho; vale pedir a folha |

**Conclusão:** nenhum potenciômetro de eixo para cima **com chave rotativa** com desenho lido. A família RK09L dá o corpo baixo e o eixo certo, sem chave. Recomendação de volume: **RK09L1140** (L1 12,5 ou 15; hoje o que há em estoque é o L1 = 20, cortável). O RK09L tem a **mesma bucha M9 × 0,75 e o mesmo eixo D de 6 mm** da SRBV: mesmo knob e furos parecidos.

## A7.3 Candidatos a registros

| PN | Eixo para cima | Corpo | Posições / detentes / batentes | LCSC / estoque | Veredito |
|---|---|---|---|---|---|
| Alps **SRBV170701** (L 15) | sim (p. 141) | **7,5** | 7 posições, 30°, clique por posição, batentes nas pontas (Alps), 0,3 A 16 V / **mín. 50 µA 3 V** | C470376, **2** | recomendada (já era a escolhida) |
| Alps SRBV170501 (L 20) | sim | 7,5 | idem | C470375, **310** | reserva de estoque (eixo cortado em 5 mm, chato de 12 → 7) |
| Alps SRBV181004 (8 posições, L 15) | sim | 7,5 | 8 posições | não consultei | permite **a 8ª posição = OFF** (A7.4, opção R) |
| Alps SRBM / SRBQ / SRBD | vertical | **não li** | 6 / 9 posições nas listagens | — | a página de série da Alps negou acesso; a listagem do catálogo Alps (Mouser) não deu 7 posições |
| NKK MR, Dailywell 1P8T | — | **sem corpo publicado** | 2–8 posições | — | fora (sem desenho lido) |
| Potenciômetro com detentes lidos em 7 faixas | — | — | só **detente central** na RK09L | — | **não existe** com clique em cada posição |

Nenhuma chave de 7 posições com batentes ficou **mais baixa que 7,5 mm** (a própria Alps vende a SRBV como a "versão de 7,5 mm").

## A7.4 Chave sem desperdício (R16SL item 5)

Sem chave no potenciômetro (A7.2), a pergunta é **como ligar o instrumento com zero ou quase zero de corrente**, sem a R260 de 1 kΩ (4 mA permanentes da A6, que o J **não aceita**). Orçamento herdado: OFF ≈ **14 µA** (A6.6; valor do BQ24075 de 6,5 µA **não reconferido** na folha da TI), ligado ≈ 105 mA. Números abaixo são **contas**; nada medido.

| Solução | Corrente em OFF | Corrente ligado | Como funciona / problemas |
|---|---|---|---|
| **R: OFF = 8ª posição da SRBV181004** (comum no VBAT por pull-up de 1 MΩ; posições 1–7 levam ao GND pela escada) | **0 µA extra** (contato aberto na 8ª posição) | +3,7 µA (o pull-up) | a posição de OFF fica **no knob dos registros, não no volume**: o instrumento liga ao sair da posição OFF para L…H; a escada já passa 130–650 µA (acima dos 50 µA mínimos). É a única opção que usa só o contato **que a folha dá**. Muda a lógica (volume e liga/desliga em knobs diferentes) |
| **H: Hall DRV5032 + ímã preso ao knob de volume** | ~0,5–3 µA (A6.6 contou 3 µA) | ~0 | com a placa a z 8 e o ímã no knob a z ≥ 23,5, a distância é ~13–16 mm: um ímã Ø6 × 2,5 N52 dá ~5 mT no eixo (conta de dipolo; o limiar do DRV5032 **não reli**). Sem folga e com o knob comercial modificado: **fraca** |
| **T: pulso por timer nano (TPL5111, ~35 nA, valor de memória, conferir)**: o timer liga o potenciômetro por ~5 ms a cada ~250 ms e um comparador lê o cursor | ~0,05 µA + 37 µA × 2 % ≈ **0,8 µA** (pot 100 kΩ, RK09L tem 100 kΩ) | 0 | OFF = "primeiros graus do giro"; exige peças novas e uma latência de ~0,25 s ao ligar; o fim de curso do pot **não tem batente próprio de OFF** (sensação de OFF depende do knob) |
| **P: botão de empurrar separado** (SET do latch, já existe) | 0 µA (contato aberto) | 0 | muda o lado de fora (botão novo); a lógica SET/KILL já existe |
| Chave com ouro (mín. µA) | — | — | **não se aplica**: não há chave na peça escolhida (ouro só valeria se uma chave rotativa de eixo para cima com mínimo em µA existisse) |
| Corrente de limpeza só no fechamento / pulsos do firmware | — | — | **não se aplicam**: sem chave mecânica no volume; em OFF não há firmware rodando |

**Recomendação:** **R** (8ª posição da SRBV como OFF) se o J aceitar o liga/desliga no knob dos registros: é a de menor risco (0 µA em OFF, contato dentro da folha) e **aproveita o que já temos**. Se o OFF tem de ficar no volume, a opção é **T** (≈ 0,8 µA, com timer nano e comparador, a validar na bancada); H fica como reserva. **Decisão do J.**

## A7.5 O que mudaria na placa se o J escolher

- RV401 vira o RK09L (eixo para cima; footprint pelo desenho p. 283: 3 furos Ø1, passo 2,5, a 3,5 do plano de montagem, linhas na vista); sai a chave (R260, R261, C252) e o nó HALL_X depende da solução do OFF; R262/C253 ficam.
- Pilares novos: um perto de cada knob (FIT_CHECK A7.4).
- **Nada disso foi feito nesta sessão.**

## A7.6 Faltas e riscos

- **Modelos 3D:** não baixei STEP do RK09L (o EasyEDA tem o C7419101 mas não consultei: ~8 consultas da A6 já tinham sido feitas); **falta o knob** (A7.3 do FIT_CHECK); o STEP da SRBV é o de 4 posições (A6).
- Direção do giro e posição dos batentes da SRBV só se confirmam com a peça.
- Estoque da SRBV170701: **2** (reserva C470375, 310).
- O que **não consegui ler**: folhas do Bourns PTV09A, do RK09K, das séries SRBM/Q/D e do Nord.

## Perguntas ao J (as mesmas do FIT_CHECK A7, lado eletrônico)

1. **OFF:** R (8ª posição dos registros), T (timer nano no volume), P (botão separado) ou H?
2. **Volume sem chave integrada:** aceita o RK09L?
3. Posso mandar o par para o Design/placa depois que o J escolher platô (A) ou pé da placa (P)?

---

# eTutti Slim · Eletrônica (SPEC R15SL, sessão A6: knobs comerciais; as seções antigas abaixo são histórico)

Atende a **SPEC R15SL, item "Mudanças" 2, 3, 6, 8 e §8.7 item 1**. Nada é roteado, cotado ou comprado. Independente da V4. Tudo o que os knobs magnéticos (TMAG5273, DRV5032ZE, ímãs) diziam nas seções R2SL/R4SL abaixo está **superado**.

## A6 · Knobs comerciais (R15SL, 1 dez 2026)

### A6.1 Resumo e dois fatos que o J precisa saber

1. **Esquema refeito, ERC 0/0, netlist conferida** (`pcb/schematic.py` → `pcb/kicad/slim_*.kicad_sch`, gravados 1 dez 00:02). Saem U401, U402, U403, C401, C402, C250, R250. Entram RV401 (volume + chave), SW401 (registros), a rede da chave (R260, R261, C252), o filtro do volume (R262, C253) e a escada (R270–R277, C254). 129 peças.
2. **O RK097 é uma peça HORIZONTAL (eixo paralelo à placa), não vertical.** A folha da Alps (desenho "Dimensions", Alps RK097, página do RK09711110EL) e o STEP do EasyEDA (C336003) mostram o eixo a **6,5 mm acima da placa**, saindo pelo lado do corpo, pinos para baixo, corpo de **9,5 × 13,3 mm e 11,35 mm de altura** (4,85 acima do eixo). A SPEC (R15SL, item 5) tratou os "6,5 mm" como altura do corpo e o eixo como vertical. **Não existe RK097 com eixo para cima** (todas as versões da série têm "Control part orientation: Horizontal"; as séries RK097***2 e ***U têm chave push, não rotativa). Consequências: (a) o knob de volume **não sai pelo tampo** com essa peça; (b) o corpo (11,35 mm) **não cabe** nos ~10,4 mm entre o topo da placa e o tampo, falta ~1 mm. A SRBV, ao contrário, é **vertical** (eixo para cima, corpo de 7,5 mm), como a SPEC supôs. Peço ao Design/J: **(i)** aceitar o potenciômetro deitado e o knob de volume na lateral/borda (muda o lado de fora), ou **(ii)** outra peça: potenciômetro **vertical com chave** (não achei na série RK097; procurar noutra série da Alps, a pedido).
3. **Faixa de 22,2 mm: a SRBV cabe, mas os pilares não.** Corpo 16,2 × 18,5 mm; o pilar H2 teve de sair do lugar (A6.5).

### A6.2 Volume: RK097 com chave (RV401) e o circuito de liga/desliga

**Peça:** **Alps RK09711110EL = LCSC C470572** (1 unidade, com chave rotativa, 10 kΩ ±20 %, curva "1B", eixo chato D de 6 mm, **L = 20 mm**, bucha M7×0,75, 9,5 mm de largura, 15 000 ciclos; chave SPST **aberta no fim anti-horário**, 3 A 16 V DC, **mínimo 10 mA 16 V DC**, 100 mΩ inicial, 50 mN·m, 50° de comutação). Estoque conferido em 1 dez: **LCSC 956, JLCPCB 1926 (Extended)**, US$ 2,72 (1 un.). Fonte: página do produto na Alps (`tech.alpsalpine.com/e/products/detail/RK09711110EL/`, que lista "Specifications switches"); a lista de peças da série (`.../series/rk097/`) mostra esta como a **única de 1 unidade com chave rotativa** (a outra com chave rotativa, RK0971221Z0X, é dupla). Reserva: **RK0971221Z05 (C336003, dupla, 39 em estoque, folha baixada do LCSC)**: a unidade extra fica sem uso e o corpo é o mesmo (STEP do EasyEDA).

**Pot:** extremo 3 no +3V3, extremo 1 no GND, **cursor 2 → R262 1 kΩ → pino 17 (A3, `VOL_ADC`)**, **C253 100 nF** no pino (fc = 1,6 kHz). O pot fica sempre entre 3V3 e GND: **0,33 mA** com o 3,3 V ligado (zero em OFF). O sentido do giro (qual extremo é o mínimo) é do firmware: a vista da folha do pino 1/3 está marcada "conferir".

**Chave no nó HALL_X** (o resto do circuito, Q201–Q209, latch, SET/KILL, USB, fica como está; só o texto das notas mudou):

```
VBAT ── RV401 S1 ┐ (chave: fechada = knob fora de OFF)
                 └ S2 ── SW_N ──┬── R260 1 kΩ ── GND   (corrente de molhamento)
                                └── R261 10 kΩ ── HALL_X ──┬── C252 1 µF ── GND
                                                           ├── gate de Q202 (liga o OUT)
                                                           ├── gate de Q209 (KNOB_N, pino 25)
                                                           └── C251 → SET (armar o latch pela borda)
```

Antes: o DRV5032ZE puxava HALL_X a GND (ímã = OFF) e R250 (1 MΩ) o subia. Agora: **chave aberta = HALL_X = 0 = OFF; chave fechada = HALL_X ≈ VBAT = ligado**. A polaridade é a mesma de antes (HALL_X alto = fora de OFF), por isso **nada mais muda** no latch.

Conferência com contato mecânico:
- **Repique:** ao fechar, HALL_X sobe com τ ≈ R261·(C252 + C251) ≈ 11 ms: chega a 1 V (limiar do Q202/Q209) em ~3,5 ms; repiques mais curtos que isso são absorvidos. Ao abrir, cai com τ ≈ 12 ms (para 1 V em ~17 ms): trepidação de abertura menor que ~5 ms não derruba o OUT (o 3,3 V cairia em ~0,2 ms se o OUT abrisse de verdade). O pulso de SET (C251 → R253) tem 0,1 s e um repique só o repete; SET é idempotente.
- **Corrente mínima do contato:** a folha dá **10 mA / 16 V** como mínimo. Com R260 = 1 kΩ passam **3,7 mA (VBAT 3,7 V) a 4,2 mA** com a chave fechada: **abaixo do mínimo**, acima do que um pull-up de 1 MΩ (3,7 µA) daria. É um compromisso: 10 mA custariam R260 ≈ 330 Ω e **~11 mA permanentes** (~10 % dos ~105 mA de média). Os 4 mA custam ~4 %. O contato é de varredura (rotativo) e a chave faz parte de um pot comum; mas **só o ensaio no protótipo diz** se 4 mA bastam (item de bancada, sem número da Alps abaixo de 10 mA). Troca possível sem mexer em nada mais: R260 de 1 kΩ para 330 Ω.
- **Chave aberta:** nada conduz (SW_N cai a GND por R260, HALL_X por R261): **zero corrente na chave em OFF**.
- Os dois pinos da chave são equivalentes (SPST); a posição aberta é a do fim anti-horário (desenho: "Switch shown in full CCW position").

### A6.3 Registros: SRBV170701 (SW401) + escada em um ADC

**Peça:** **Alps SRBV170701 = LCSC C470376** (7 posições, 30° ±3°, 1 polo, **sem curto entre posições**, eixo chato D de 6 mm, L = 15 mm, bucha M9×0,75, corpo **16,2 × 18,5 × 7,5 mm** acima da placa, 0,3 A 16 V DC / **mínimo 50 µA 3 V DC**, 50 mΩ). **Estoque: 2 peças (LCSC e JLCPCB, Extended).** A irmã de eixo longo (L = 20 mm), **SRBV170501 = C470375**, tem **315** em estoque e a mesma pegada: serve se faltar a de L = 15 (a SPEC não pediu L). Fonte: catálogo Alps, p. 140–141 (PDF do LCSC, baixado, em `fornecimento/datasheets/alps/`; o texto da folha vem em japonês/chinês, li os desenhos).

**Pinos (vista de cima):** 10 pinos em duas fileiras de 5, passo 2,5 mm, fileiras a 18,3 mm; **comuns 1 e 10**; contatos **2…8 = posições 1…7**; **9 = terminal virtual** (sem ligação); 2 orelhas metálicas (furo D2) a ±8,0 mm do eixo. **Ordem física das posições (qual batente é a posição 1): vem da peça, conferir.**

**Escada (pino 22 = A8, `REG_ADC`):** pull-up **R277 4,7 kΩ** no +3V3; contatos nos degraus de uma cadeia a GND: **330 Ω, 1 kΩ, 1 kΩ, 1,5 kΩ, 2,2 kΩ, 4,7 kΩ, 10 kΩ** (R270…R276, todas **Basic** 0402, nenhuma peça nova no BOM); comuns no pino 22 com **C254 100 nF**. Tensões (3,3 V, ratiométrico com o ADC):

| Posição | Contato | R ao GND | V ideal | Faixa (pontos médios) | Margem |
|---:|---:|---:|---:|---|---:|
| 1 (L) | 2 | 330 Ω | 0,217 V | 0,00–0,47 V | 0,22 V |
| 2 | 3 | 1,33 kΩ | 0,728 V | 0,47–0,91 V | 0,18 V |
| 3 | 4 | 2,33 kΩ | 1,094 V | 0,91–1,29 V | 0,18 V |
| 4 | 5 | 3,83 kΩ | 1,482 V | 1,29–1,67 V | 0,19 V |
| 5 | 6 | 6,03 kΩ | 1,855 V | 1,67–2,07 V | 0,19 V |
| 6 | 7 | 10,73 kΩ | 2,295 V | 2,07–2,49 V | 0,20 V |
| 7 (H) | 8 | 20,73 kΩ | 2,690 V | 2,49–3,00 V | 0,20 V |
| entre posições (sem curto) | — | aberto | **3,30 V** | > 3,00 V = inválido | 0,31 V |

Margem mínima **0,18 V ≈ 223 contagens** (12 bits); resistores 1 % mexem < 0,03 V. **Histerese sugerida: 0,10 V** além do ponto médio para trocar de posição (metade da margem mínima), e guardar a última posição válida entre posições. A busca de valores (7 degraus, só valores Basic) deu esta cadeia como a de maior margem mínima. **Corrente na chave:** 3,3/(4,7 k + R) = **130 µA (pos. 7) a 650 µA (pos. 1)**, sempre acima dos 50 µA de mínimo da folha; consumo permanente da escada com o 3,3 V ligado: ≤ 0,65 mA.

### A6.4 Footprints (folhas e desenhos; J301 contra o EasyEDA)

Como obtive: **catálogo Alps SRBV (PDF do LCSC C470376)** baixado, desenho da p. 141 lido imagem a imagem; **desenho do RK09711110EL** (GIF do site da Alps) e **folha do RK0971221Z05** baixados; **STEPs e pegadas do EasyEDA** (C470376, C336003, C49284723; o do C470572 só a pegada) por curl simples, ~8 consultas, sem recusa. Folhas em `fornecimento/datasheets/alps/`; STEPs em `modelos/baixados/` (fora do Git).

- **`Rotary_Alps_SRBV_Vertical`** (a antiga era uma estimativa errada: fileiras a 16,2 e furos de posição a 8,1; a folha diz **fileiras a 18,3, 2 furos D2 a ±8,0, 1,1 mm em direção à fileira 6–10**): origem = centro do eixo; 10 × furo 0,9 / pad 1,6 a 2,5 mm de passo, fileiras a **±9,15** (EasyEDA e STEP concordam: y −9,35…+10,5); **MP** = 2 pads D3,0 / furo 2,0 chapeados (como o EasyEDA), ligados ao GND (conferir: a folha só diz "2-ø2 holes"). Diferenças com o EasyEDA: passo 2,54 (EasyEDA) × **2,5** (Alps) e furo 1,2 × **0,9**; segui a Alps. O **modelo 3D do EasyEDA para C470376 é de 4 posições (SRBV141404)**: o corpo é o mesmo, serve para a cena.
- **`Pot_Alps_RK097_Switch_TH`:** 5 furos D1,05 (desenho: D1 +0,1/0): coluna do pot (1-2-3) a **5,0 mm** da face da bucha, passo 2,5; coluna da chave a **6,25 mm** depois, ±2,5 mm; pad 1,6. O EasyEDA (C470572) concorda (colunas a 6,24, ±2,5) mas numera 2-3-4 / 1-5; segui a numeração Alps (1-2-3 + S1/S2). Origem = pino 2 (cursor); eixo para −x no arquivo. Direção 1/3 e a coluna da chave "à frente ou atrás da bucha": **conferir com a peça**.
- **J301 (PJ-327A, XUNPU C49284723), nossa pegada × EasyEDA:** numeração **igual** (2 e 5 manga, 6 anel, 4 ponta, 3 chave da ponta) e a mesma função dos pads. Posições (ajuste por rotação de 90° + translação, mínimos quadrados): **desvio máximo de centro de pad 0,22 mm** (pads 2: −0,08/−0,22; 3: −0,08/+0,18; 4 e 5: +0,12/+0,08; 6: −0,08/−0,12). **Tamanho:** EasyEDA 3,0 × **1,6** mm, nosso 3 × **2,0** (2,0 ao longo do eixo; o pad 2 e o 5 ficam a 1,0 mm de centro a centro, em lados opostos, sem conflito). **Furos de posição:** EasyEDA 2 × D1,2 a 6,0 mm de distância no eixo (nosso: D1,2 a 6,0 mm, mesmo lugar, deslocados 0,22 mm no eixo, igual ao deslocamento dos pads). Ou seja, **a pegada é a do EasyEDA deslocada ~0,1–0,2 mm e com pads 0,4 mm mais largos**; DRC e o encaixe (as lâminas do jack caem dentro dos pads) não pioram. **STEP (C49284723):** corpo **14,2 × 6,0 × 5,4 mm** (x −2,15…12,05, y ±3,0, z −2,9…+2,5), 4 terminais pequenos (2,55 × 3,1) + 1 longo (6,7 × 8,6); a correspondência terminal ↔ pad **não** pôde ser fechada por script (o quadro do STEP tem rotação de 90° e deslocamento de 1,4 mm que a cena já trata com `PRE_ROT`/`Z_OFF`). **Não mudei a pegada do J301** (o centro dos pads dentro de 0,22 mm); se o J quiser os pads do EasyEDA exatos (o que a JLCPCB posiciona), é trocar `JACK_PADS` (tabela com os números acima) e refazer a placa.

### A6.5 Placa principal reposicionada (sem trilhas)

`pcb/posiciona_principal.py` (KiCad python), saída lida inteira, exit 0; arquivos gravados **1 dez 00:43:36** (`pcb/kicad_principal/slim_principal.kicad_pcb`, `.kicad_sch`, `pcb/principal/posicao_principal.json`).

- **Face de baixo (JLCPCB):** todas as peças como antes; **cima, soldadas em casa:** D401 (LED do anel), **SW401**, **RV401**. Os pinos dos dois knobs atravessam a placa: cada pad/furo ganha uma zona proibida de **0,5 mm de raio de cobre/peça** para as peças de baixo, e nenhum pad cai na zona de escape do BGA, sobre peça já colocada, ou a menos de **3,4 mm** de um pilar (as pontas dos pinos saem ~2,3 mm abaixo da placa: pegariam o topo do pilar D6).
- **SW401 (registros):** eixo em **(−45,25; +1,50)**, giro 0°: **0,75 mm à direita e 1,50 mm à frente do ponto do Design (−46; 0)** (1,68 mm). Corpo x −53,35…−37,15, y −6,50…+12,00; fileiras de pinos em y −7,65 e +10,65 (a fileira da frente fica a 1,35 do corte −9,0). **Cabe na faixa de 22,2 mm (x −58,5…−36,3):** sobram 5,15 mm à esquerda e 0,85 mm à direita do corpo; o pad da orelha direita (MP, em y +2,6) cai na aba do FFC da fileira 1, onde a placa vai até x −26,75. A escada (R270–R277, C254) ficou **sob o corpo**, entre as fileiras de pinos, na face de baixo.
- **RV401 (volume):** pot deitado, giro 90°, **eixo do pot para −y** (o eixo e a bucha apontam para a frente, a 6,5 mm de altura), origem (pino 2) em **(−46,00; 48,06)**; pinos do pot em y 48,06 (x −48,5/−46/−43,5) e da chave em y 54,31 (x −48,5 e −43,5); corpo x −50,75…−41,25, y 43,06…56,36; fica a 1,6 mm do LED D401 (que continua em (−46; 59,06), a 11 mm do ponto-eixo). R260, R261, R262 ficaram a ~2 mm dos pads; C252 e C253 a 11–12 mm (a roteadora pode precisar de ajuda). **A zona de escape do BGA (x −55,75…−38,75, y 24,5…41,5) não foi invadida.**
- **Pilar H2 do Design movido:** de **(−40,5; 8,5) para (−44,0; 14,25)** (6,73 mm), porque o corpo da SRBV (16,2 × 18,5) o cobriria (cabeça do parafuso D3,8 sobre a peça). O H1 (−55,5; −7) fica, a 2,2 mm do corpo. **Pedido ao Design:** aceitar o H2 em (−44,0; 14,25) (e reconferir a rigidez da placa, que não recalculei) **ou** dar outro lugar. Sem essa mudança a SRBV não cabe: gira 90° (corpo 18,5 ao longo de x) e então é o H1 que não tem lugar a menos de 10 mm.
- **Também pedir ao Design:** (1) o ponto do eixo da SRBV do tampo passa de (−46; 0) para **(−45,25; +1,5)**; (2) o RK097 horizontal (A6.1 item 2); (3) as pontas dos pinos (~2,3 mm abaixo da placa; a SRBV tem 3,5 mm de pino abaixo do corpo) contra o fundo/piso sob a faixa; (4) o contorno **não mudou**.
- **DRC (`pcb/principal/drc_principal.py`, kicad-cli, placa lida 1 dez 00:43:36): 0 erros / 0 avisos; paridade 0 contra `pcb/kicad_principal/slim_principal.kicad_sch` (o mesmo texto de `pcb/kicad/slim.kicad_sch`, gravado 1 dez 00:43:36 por este `posiciona_principal.py`; esquema gerado por `schematic.py` 1 dez 00:02); 394 ligações abertas = a ratsnest (nada roteado).** Antes de ajustar o posicionador o DRC acusava 8 erros (pads do RV401 sobre o FFC da fileira 4, furos H1/H2 dentro do pátio da SRBV): corrigidos pelo posicionador, não por exceção.
- A falha antiga `no free spot` continua sendo erro: ela apareceu 3 vezes nesta sessão (âncora errada da escada; corrigida).

### A6.6 PINOS.md, BOM, consumo

- **`pcb/PINOS.md`** (gerado por `pinos.py`): **novos pinos:** **17 = `VOL_ADC`** (A3, GPIO_AD_B1_06, bola J12; cursor do volume) e **22 = `REG_ADC`** (A8, GPIO_AD_B1_08, bola H13; escada dos registros); **25 `KNOB_N`** (0 = chave do volume fechada) **continua**, agora vindo da chave mecânica; **SET (6) e KILL (10)** continuam; **o I2C (18/19) fica só com o SGTL5000 (0x0A)**: os TMAG5273 (0x35, 0x22) saíram. **O que a Programação precisa ajustar:** tirar a leitura I²C dos TMAG5273; ler os pinos 17 e 22 com `analogRead` (12 bits; filtros RC no hardware); o volume é linear e a direção do giro se acerta no firmware; registros = 7 faixas da tabela de A6.3 com histerese e guardar a última; `KNOB_N`/SET/KILL como estavam. `check_placa.py` (da Programação) compara o PINOS com a placa: precisa dos pinos novos.
- **`pcb/bom_esquema.csv`:** 129 peças; saíram TMAG5273 ×2 (C3020565, C41935525), DRV5032ZE (C266118), 3 passivos; entraram **C470572, C470376** (soldados em casa, Extended) e passivos Basic de valores já existentes (330 Ω, 1 kΩ, 1,5 kΩ, 2,2 kΩ, 4,7 kΩ, 10 kΩ, 1 µF, 100 nF): **tipos Extended montados pela JLCPCB: 17** (−2 TMAG5273, −1 DRV5032), nenhum Basic novo. `fornecimento/bom_conferido.{csv,json}` refeitos (LCSC + JLCPCB, estoque de 1 dez, `conferir_bom_slim.py`). Custo dos dois knobs: **US$ 2,72 + 4,71 = 7,43** (1 un.) contra ~3,4 dos três sensores, mas **sem montagem pela JLCPCB** (soldagem em casa).
- **Consumo em OFF (chave do volume aberta, sem USB), pior caso 4,2 V, 85 °C:** latch (R251/R252, uma conduz) **4,2 µA** + divisor da bateria R208/R209 **2,1 µA** + BQ24075 em sleep **≤ 6,5 µA** (valor herdado da conta antiga, **não reconferi a folha da TI**) + fugas dos AO3400A/AO3401A **~1 µA (estimativa)** ≈ **14 µA** (típico ~9 µA a 3,7 V). Antes: 18 µA contados (DRV5032ZE ~3 µA + R250 4,2 µA + latch 4,2 + BQ 6,5), **sem** o divisor (que pesa 2,1 µA); com ele a conta antiga daria ~21 µA. **Sai** a chave Hall (3 µA) e o pull-up R250 (4,2 µA): a chave mecânica aberta não conduz nada. **Vida em prateleira só pela eletrônica: 1000 mAh × 0,9 / 14 µA ≈ 64 000 h ≈ 88 meses** (era ~70 meses); a autodescarga da célula (2–3 %/mês) manda, como antes.
- **Consumo ligado:** saem os dois TMAG5273 (**−4,6 mA**, 2,3 mA cada em modo contínuo) e o DRV5032ZE (−2 µA); entram a chave **+3,7 a 4,2 mA** (R260 1 kΩ, direto da bateria), o pot **+0,33 mA** e a escada **+0,13 a 0,65 mA**: saldo **≈ 0 mA** (−0,1 a +0,7 mA). A média de ~105 mA e a autonomia de **~8,1 h** não mudam de forma mensurável.

### A6.7 O que falta ou não foi verificado

- Nada medido: tudo é conta e leitura de folha/STEP. Direção 1/3 do pot, ordem física das posições da SRBV, plating das orelhas (MP), terminais de 0,6 mm em furo 0,9 mm e a corrente mínima de contato (R260) **só se confirmam com a peça**.
- **Modelos 3D:** RK097 (STEP do EasyEDA é o da versão dupla, C336003), SRBV (STEP é o da SRBV141404, 4 posições, mesmo corpo) e **o knob estilo Nord 50404 não consegui** (não baixei nada de lá): **J precisa fornecer** o modelo/medidas do knob; também não conferi se o 50404 encaixa em eixo D de 6 mm.
- A rigidez da placa com o pilar H2 movido não foi recalculada; as pontas dos pinos (~2,3 mm abaixo da placa) e o piso/base sob a faixa não foram conferidos (são do Design).
- Estoque da SRBV170701: **2 peças** (risco de fornecimento; reserva C470375).
- Arquivos de verificação lidos nesta sessão: `pcb/build/slim_erc.json` (ERC), `pcb/build/slim_netlist.net` (netlist), `pcb/principal/build/drc_principal.json` (DRC), todos gravados nesta execução.

### Perguntas para o design

1. **O RK097 é horizontal** (eixo paralelo à placa, 6,5 mm acima, corpo de 11,35 mm). Para o knob de volume sair pelo tampo precisa de um pot vertical com chave (não achei na série RK097). Aceita o pot deitado com o knob na lateral/borda (muda o lado de fora) ou pedimos outra série da Alps? Nesse caso, o volume e o anel de LED (que a SPEC pôs em volta do knob) precisam ser repensados.
2. **O pilar H2 de (−40,5; 8,5) para (−44,0; 14,25)** é aceitável (e a rigidez)? Sem isso a SRBV não cabe na faixa de 22,2 mm.
3. **O eixo dos registros** vai de (−46; 0) para **(−45,25; +1,5)** (corpo 16,2 × 18,5, mesma faixa). O ponto do tampo acompanha?
4. As **pontas dos pinos** saem ~2,3 mm abaixo da placa (SRBV: pino de 3,5 mm). Há espaço sob a faixa (piso z, régua da fileira 1) ou aparamos a ponta depois de soldar?
5. **Knob:** preciso do STEP/medidas do **Nord 50404** (ou do genérico equivalente) para o furo do tampo e para o 3D; não os tenho.
6. **R260 (corrente de molhamento da chave do volume):** 1 kΩ (3,7–4,2 mA, ~4 % da média) ou 330 Ω (~11 mA, atende os 10 mA da folha, ~10 %)? A decisão é do J; recomendo começar com 1 kΩ e ensaiar.
7. **SRBV170701 tem 2 peças em estoque.** Para o protótipo basta; para mais de uma placa, uso a SRBV170501 (L = 20 mm, 315 em estoque): serve o eixo mais longo?

## 0. R4SL — bateria escolhida (item 9) e Etapa 2b

### 0.1 A bateria: **VARTA 1/LPP 523450 S PCM W, VKB 56457 201 016** (consulta de 25 nov 2026; nada comprado)

| | **523450** (56457 201 016) | 503562 (56456 201 012) | 503759 8HH (56427 201 018) | 423566 BE (56437 201 012) |
|---|---|---|---|---|
| Medidas do pack (C × L × E) | **34,5 × 52,0 × 5,35** (folha; STEP 34,5 × 5,36) | 35,5 × 63,5 × 5,1 | 37,5 × 60,5 × 5,4 (sem contorno na folha) | 35,5 × 67 × 4,6 |
| Capacidade | **1000 mAh** (cabeçalho) × 1320 mín./1400 típ. (tabela): **contradição, usei 1000** | 1200 mAh típ. | 1400 mAh | 1160 mAh |
| PCM / NTC / saída | PCM; **NTC 10 kΩ ±1 %, B 3380**; **3 fios AWG24 soltos** (+ vermelho, NTC branco, − preto) | PCM; NTC 10 kΩ B 3380; folha diz “wires **with connector**” | PCM; NTC 10 kΩ B 3380; fios | PCM; NTC não confirmado |
| Descarga / carga | 2,0 A (PCM) / 1,98 A célula, 0 a 45 °C | 2,0 A / 1,15 A | 2,0 A | 2,0 A |
| Distribuidor UK, código, preço, estoque | **CPC (Farnell) BT07248, £ 12,50 sem IVA (1+), £ 12,15 (3+), 2 em estoque** em 25 nov; **Farnell UK 4062501**, £ 23,08 (1+), “Available to Order”, prazo 28 semanas | **não achei** em distribuidor UK | Farnell UK 2531265: página **404** em 25 nov (não listada); só um anúncio fora do UK | CPC BT07204, £ 15,20, 1 em estoque |
| Variante irmã | 56457 201 012 (Farnell UK 2531264): **“No Longer Manufactured”** | EasyPack 56456 701 099: snap, descontinuada | — | — |
| STEP | **fabricante** (`fornecimento/bateria/VARTA_56457201012_LPP523450S_PCM_W.stp`, a mesma célula/PCM do 016; o CPC lista “CAD” do 016) | fabricante (J) | falta | falta |
| Folha de dados | fabricante (`VARTA_1_LPP_523450_S_PCM_W_56457201016.pdf`, Rev 1 0819) | fabricante | Farnell 2026384 | Farnell |
| Crescimento do case à esquerda | **+ 8,0 mm** (baia 36,0 × 60,0) | + 8,5 e baia de 71 mm: **come o pé da placa** (não cabe) | + 10,5 (R3SL) | + 8,5, baia de 74: não cabe |

**Escolha: 523450 (56457 201 016).** É a **única** com folha e STEP do fabricante **e** à venda em quantidade unitária num distribuidor do Reino Unido (CPC/Farnell), com NTC de 3 fios e PCM; é a **mais curta** (52 mm): a baia de 60 mm deixa o pé da placa (y 47–68) livre para o USB-C, o P2 e o conector da bateria, e o case cresce **8,0 mm** (era 10,5 com a B3). Custo: **1000 mAh** (em vez de 1400): **~8,1 h** de autonomia; e o estoque é de **2 peças no CPC** (a Farnell tem prazo de 28 semanas): **risco de fornecimento** (a 016 e a 012 são do mesmo pack; a 012 saiu de linha). Se a folha estiver certa nos 1400 mAh da tabela, a autonomia sobe a ~11,3 h sem mudar nada. **Contradição registrada:** o cabeçalho diz 1000 mAh nominal / 3,7 Wh e a tabela 1320 mín. / 1400 típ. / 5,2 Wh; usei o valor conservador. A 503562 (1200 mAh) só serviria se o fabricante confirmar a versão sem conector e se a baia pudesse ser mais longa; **não há** oferta UK conhecida.

### 0.2 Carga, NTC e autonomia da 523450
- **Carga:** R203 = 2,2 kΩ → ICHG = 890/2200 = **0,405 A = 0,41 C** da capacidade de 1000 mAh (≤ 0,5 C: **ok**; 0,31 C da mínima de 1320). Máxima da folha 1,98 A.
- **NTC:** 10 kΩ ±1 %, B 3380 → 28,2 kΩ a 0 °C, 10 kΩ a 25 °C, 4,9 kΩ a 45 °C, 3,6 kΩ a 50 °C (cálculo): a janela de carga da folha (0–45 °C) cai no intervalo que o BQ24075 aceita no TS; os limiares exatos do BQ24075 com β 3380 (a TI especifica o NTC 103AT) ficam para a bancada. **R259 não monta** (ela só valia para a bateria sem NTC).
- **Autonomia (≈ 105 mA, 85 % útil):** 1000 × 0,85 / 105 ≈ **8,1 h**; 1320 mín. → ~10,7 h. **OFF ≤ 18 µA** (inalterado).

### 0.3 Etapa 2b: placa principal posicionada (sem rotas)
Planta e números em `POSICIONAMENTO.md` (seção “Placa principal”). Resumo: `pcb/posiciona_principal.py` (KiCad python) coloca as 120 peças **todas na face de baixo**; DRC sem trilhas **0 erros / 0 avisos**, paridade com o esquema **0**; 4 FFC alinhados com as caudas das réguas, **pinagem dos 4 FFC invertida no esquema (pino n = pino 9−n da régua)**, porque as bocas dos dois conectores se olham e o cabo reto mantém a posição de cada condutor.

---

## 1. O que mudou e o que ficou

| Entrega | Onde | Estado (25 nov 2026) |
|---|---|---|
| Esquema da **principal** (P processador, E energia, F fone, I interface, R conectores das réguas) | `pcb/schematic.py` → `pcb/kicad/` | **ERC 0 erros / 0 avisos**, netlist = declarada; 120 peças, 87 redes |
| Esquema da **régua R8** | `pcb/regua/schematic_regua.py` | **ERC 0 / 0**; 20 peças (FFC trocado para o de 1,0 mm) |
| RT1062 **DVJ6B**: footprint e mapa de bolas × SamacSys | `pcb/confere_rt1062.py` | **196/196 pads, desvio de posição 0,0000 mm, 0 diferenças de nome**; diâmetro do pad 0,394 (SamacSys) × 0,35 mm (esquema): a eletrônica mantém 0,35 no posicionamento/roteamento (máscara 0,45), decisão do passo 2 |
| BOM conferida (LCSC + JLCPCB, classe, estoque), sem cotação | `pcb/bom_esquema.csv`, `pcb/bom_regua.csv`, `fornecimento/bom_conferido.{csv,json}` | 48 códigos, 140 peças, **24 tipos Extended** (eram 21) |
| Mapa de pinos | `pcb/PINOS.md` (gerado por `pcb/pinos.py`) | 21 pinos; conferido contra o sketch (15/15) |
| Saíram | pot com chave (SW401), SRBV (SW402), escada R401–R408, chave de empurrar/clique do pot, latch por borda do pot | — |
| Entraram | 2 × TMAG5273, chave Hall DRV5032, latch de energia, KILL/SET, USB-C e P2 da V4 por baixo, FFC 1,0 mm, indutor 1,5 mm, JST SH 3 vias da bateria | — |
| STEP | `modelos/` (`fetch_models.py`; 18 baixados + RT1062 da SamacSys) | medidas em `FIT_CHECK.md` |

Rodar (raiz do repositório): `python etutti/hardware/slim/pcb/schematic.py`, `.../pcb/regua/schematic_regua.py`, `.../pcb/pinos.py`, `"C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 .../pcb/confere_rt1062.py`, `.../fornecimento/conferir_bom_slim.py` (~3 min).

## 2. Knobs magnéticos: escolha dos sensores

**Sensor de ângulo: TMAG5273 (TI), versões A2 e B2** (SOT-23-6, 2,9 × 2,8 × 1,65 mm).

| Critério | TMAG5273A2/B2 | AS5600 | MT6701 |
|---|---|---|---|
| Endereço I²C com o SGTL5000 (0x0A) no mesmo barramento | **4 endereços de fábrica**: A = **0x35**, B = **0x22**, C = 0x78, D = 0x44 → **dois sensores sem conflito** | **fixo 0x36**: dois no mesmo barramento colidem (só o AS5600L tem endereço configurável) | fixo 0x06 (I²C) |
| Campo no sensor | faixa ±133/±266 mT (A2/B2) ou ±40/±80 mT (A1): cobre o ímã de Ø6 × 2 a ~3,5 mm (~80–150 mT, estimativa de dipolo; ver §3) | 30–70 mT recomendado: o ímã “satura” de perto | 10–100 mT |
| Resolução | ângulo CORDIC de 13 bits (1/16°), 4 × em XY | 12 bits | 14 bits |
| Consumo | 2,3 mA contínuo (1,2 µA em wake-and-sleep de 5 s; ~160 µA com intervalo de 1 ms) | 6,4 mA | 10 mA |
| Alimentação | 1,7–3,6 V (a 3,3 V da placa) | 3,3/5 V | 3,3–5 V |
| LCSC | A2 C3020565 (**60** em estoque), B2 C41935525 (**416**); A1 C3716049 (3241) existe como reserva do 0x35 | SOIC-8 | SOP-8 |

Escolha: **U401 = TMAG5273A2 (0x35) → registros; U402 = TMAG5273B2 (0x22) → volume**, ambos na face de baixo, sob o eixo do knob, no mesmo barramento I²C (pinos 18/19, 2,2 kΩ já existentes). Faixa ±266 mT (registro `SENSOR_CONFIG_2` = 0x07) e ângulo XY (`ANGLE_EN` = 01, registros 0x19/0x1A). Risco: estoque do A2 (60 peças); reserva = A1 (0x35, ±40/±80 mT) com ímã menor (Ø4 × 2). O consumo de 2 × 2,3 mA entra na conta da bateria.

**Chave Hall do OFF do volume: DRV5032ZE (TI, C266118, SOT-23, 5509 em estoque).** Omnipolar (qualquer polo), saída em **dreno aberto**, **BOP 33–63 mT** e BRP 30–58 mT (a versão menos sensível), **2,3 µA** a 20 Hz, 1,65–5,5 V: alimentada **direto pela bateria**. Por que a ZE e não a FA (BOP 1,5–4,8 mT, 1,6 µA, push-pull, 58 mil em estoque): o ímã **central** do knob (Ø6) dá ~5–13 mT a 8–9 mm do eixo, o que **dispararia a FA** em qualquer ângulo; com a ZE o ímã de OFF (Ø4 × 2, ~100–120 mT a 2,2 mm) tem margem ≥ 1,5 × sobre o BOP máximo, e o ímã central, margem ≥ 2,5 × sob o BOP mínimo (33 mT). A conta usa fórmulas analíticas, **não** foi medida (item de bancada).

## 3. Lógica de energia (BQ24075 + SYSOFF + chave Hall + USB)

Fato do datasheet: **SYSOFF tem pull-up interno de ~5 MΩ no VBAT**; alto = bateria desconectada do OUT (e, com adaptador, carga desligada). Logo, sem acionamento a placa está desligada, e basta **puxar o SYSOFF a GND** para ligar.

```
 VBAT ─ R250 1M ─┬─ HALL_X ── Q202 (g)        U403 DRV5032ZE: OUT baixo = ímã de OFF presente
 (U403 OUT) ─────┘      │
                        ├─ Q209 (g) → KNOB_N (pino 25, 0 = ligado) , R258 100k no 3V3
                        └─ C251 100n → SETG (R253 1M) → Q205 : BORDA de subida arma o latch

 latch ARM/ARMB: Q203/Q204 cruzados, R251/R252 1M (uma conduz sempre: ~3,7 µA)
   SET  (pino 6)  → Q206 → puxa ARMB   | KILL (pino 10) → Q207 → puxa ARM
 SYSOFF ── Q201 (g = ARM) ── ONX ── Q202 (g = HALL_X) ── GND     (série: latch armado E knob fora de OFF)
 SYSOFF ── Q208 (g = ½ VBUS)  ── GND                                (USB presente)
```

| Situação | SYSOFF | Resultado |
|---|---|---|
| Knob em OFF (ímã sobre a chave), sem USB | alto | **bateria desconectada em hardware** (Q202 aberto), qualquer que seja o latch |
| Knob sai de OFF (sentido horário) | baixo | HALL_X sobe → C251 arma o latch (pulso ~0,1 s) → Q201+Q202 conduzem → OUT, 3,3 V e RT1062 sobem; o latch segura sem o firmware. O “clique” é o detente mecânico no OFF (Design), não um interruptor |
| Knob ligado | baixo | liga/desliga só pela chave Hall |
| Desligamento automático (15 min sem uso, ou bateria < 3,3 V por 5 s) | alto | o firmware dá um pulso em **KILL** (50 ms): o latch desarma, SYSOFF é solto, a placa morre **e não reinicia** (HALL_X continua alto, sem nova borda); para religar é preciso levar o knob a OFF e voltar |
| USB presente | baixo (Q208) | carrega e alimenta com o knob em OFF (“soft off”: mudo, LED de carga, MIDI vivo); com o knob ligado, o firmware dá **SET** (pino 6) na partida: ao tirar o cabo a bateria assume |
| USB sai, knob em OFF | alto | desliga |

**Consumo em OFF (pior caso, 4,2 V, 85 °C):** DRV5032ZE ~3 µA + pull-up R250 (chave conduzindo) 4,2 µA + latch 4,2 µA + BQ24075 sleep (IBAT(PDWN) ≤ 6,5 µA) + fugas ≈ **≤ 18 µA**; típico ~10 µA. **Vida em prateleira só pela eletrônica:** 1000 mAh × 0,9 / 18 µA ≈ 50 000 h ≈ **70 meses** (B1); 1260 mAh úteis (B3) ≈ 97 meses. A **autodescarga da célula** (LiPo ≈ 2–3 %/mês) é muito maior e manda: a eletrônica não é o fator limitante. Todos os transistores são AO3400A/AO3401A **Basic**.

Pontos que só a bancada fecha: a temporização do pulso de SET (C251 × R253 = 0,1 s × a perda de capacitância do X5R sob tensão), o disparo real da chave Hall com o ímã do knob (campos de §2 são analíticos) e o corte limpo do SYSOFF (BQ24075) com Q201/Q202 em série.

## 4. Peças pedidas pela R2SL

| Função | Escolha | LCSC / classe / estoque | Observação |
|---|---|---|---|
| Processador | **MIMXRT1062DVJ6B** (12 × 12, 0,8) | C3216699 · Ext · **1** (consignado) | footprint/símbolo conferidos (§1); STEP 12,0 × 12,0 × 1,52 |
| USB‑C | HRO TYPE-C-31-M-12 | C165948 · Ext · 426 mil | face de baixo, JLCPCB; STEP 8,94 × 7,9 × 4,1 (z −0,85…3,25) |
| P2 | XUNPU PJ-327A | C49284723 · Ext · 3250 | face de baixo, JLCPCB; STEP 14,2 × 8,6 × 5,4 (z −2,9…2,5); corpo 4,4 mm (LCSC); pads: 2/5 manga, 6 anel, 4 ponta, 3 chave da ponta |
| FFC | KH-FPC0.5-H1.0SMT-8P-QCHF | C3250113 · Ext · 2374 | **contatos dos dois lados, entrada por cima ou por baixo** (resposta à dúvida da SPEC); 1,0 mm de altura; STEP 6,01 × 3,5 × 1,02; os 4 cabos FFC têm de ser de 0,3 mm de espessura (0,5 mm de passo) |
| Indutor do TPS63001 | **FNR3015S2R2MT** (2,2 µH, 2 A) | C167747 · Ext · 81 mil | **1,5 mm** (era o FNR4020 de 2,6 mm): regra de alturas (a); STEP 3,0 × 3,0 × 1,52. A corrente média é ~0,15 A, o pico do TPS63001 em carga leve é pequeno |
| Conector da bateria | **JST SH 3 vias** SM03B-SRSS-TB | C160403 · Ext · 20 715 | **2,9 mm**, face de baixo (regra a: o PH de 5,5 mm não cabe). Nenhuma das 3 baterias traz SH: o J solda/crimpa o plugue |
| TS do BQ24075 | R259 10 kΩ (**não montar** com B2/B3) | C25744 Basic | só para a B1 (2 fios, sem NTC) |

## 5. Baterias B1 / B2 / B3 (nada comprado)

Corrente da placa ≈ 105 mA na bateria (FIRMWARE.md); 85 % da capacidade útil.

| | **B1** LP402764-1000 | **B2** VARTA LPP 503562 S | **B3** VARTA LPP 503759 8HH |
|---|---|---|---|
| Fabricante / folha | genérico (Shenzhen); folha de dados num fórum da TI, capacidade ambígua | **VARTA** (folha de dados na Farnell, 2026390/2026391) | **VARTA** (folha na Farnell, 2026384; e no fórum da TI) |
| Capacidade | 1000 mAh (conferir) | 1150 mín. / **1200 típ.** | 1320 mín. / **1400 típ.** |
| Medidas | **máx. 4,5 × 28 × 68** | célula máx. 5,0 × 35 × 62 (Adafruit: pack 34 × 62 × 5); **pack com PCM a conferir** | distribuidores: 5,2–5,4 × 37–37,5 × 60–60,5 (a folha não dá o contorno): **conferir** |
| PCM / NTC | PCM 1,5 A; **sem NTC** → R259 10 k no TS | PCM; **NTC 10 kΩ B 3435** + resistor de ID | PCM; **NTC 10 kΩ B 3380**, sem ID; fios AWG24: vermelho (+), branco (NTC), preto (−) |
| Conector | ZHL1.25 (ou fios) | **a variante 56456 701 099 da Farnell tem contatos de pressão (snap)**, não fios: a versão com fios não foi confirmada | **fios soltos** (3 fios) |
| Distribuidor / pequena quantidade | nenhum achado: **não** | **Farnell 56456 701 099** (1 un.), mas é a variante snap: **sim, com ressalva** | **Farnell 56427 201 018, ~€ 16, estoque “10+”**; Texim: MOQ 600: **sim (Farnell)** |
| Baia / case | 29 × 69,5: **+1 mm** à esquerda (ou à frente) | pack ≥ 35 + folga 0,75 × 2 = **36,5**: **+8,5 mm** à esquerda | pack ≥ 37,5 + 1 = **38,5**: **+10,5 mm** à esquerda |
| Espessura (> 4,5) | n/a | 5,0: folga ao tampo ≥ 2,5 mm (piso 1,6 + 5,0 = 6,6; tampo ≥ 9,5 por cima da baia) | 5,2–5,4: idem, folga ≥ 2,3 mm; **não toca na placa** (a baia fica fora da faixa x −57…−33) |
| Autonomia (≈ 105 mA) | **~8,1 h** | **~9,7 h** | **~11,3 h** |

Resumo: **B3 dá mais autonomia, NTC de verdade e é a única com pacote vendável em pequena quantidade com fios de 3 vias, ao custo de +10,5 mm no lado esquerdo**; B1 é a que não muda o lado de fora, mas depende do R259 e de fornecedor ainda não identificado; B2 só vale se o fabricante confirmar a versão com fios. O J escolhe e manda o STEP.

## 6. Alturas sob a placa e altura mínima da placa principal

Folga sob a placa = face de baixo da placa − piso (z 1,6). Peças da **face de baixo** (STEP / LCSC):

| Peça | Altura sob a face de baixo | Observação |
|---|---|---|
| **P2 XUNPU PJ-327A** | **≈ 5,0** (eixo a 2,8 da face na geometria da V3, meia altura 2,2 do corpo de 4,4; o STEP dá 5,4 de ponta a ponta) | **a mais alta: define a placa**; ver `RESTRICOES_CASE.md` R01 |
| USB‑C M-12 | 3,25 (pernas −0,85 atravessam a placa) | |
| JST SH 3 vias | 2,9 | |
| TMAG5273 (2 ×) | 1,65 | |
| DVJ6B BGA | 1,52 (STEP) | |
| FNR3015 | 1,52 | |
| DRV5032ZE | 1,05 | |
| 74HC595, FFC H1.0, BQ24075, SGTL5000, TPS63001, TMAG5253, LED, cristal | 0,4–1,05 | |

**Altura mínima da placa principal: face de baixo em z = 1,6 + 5,0 + 0,2 (folga) = 6,8 mm** (topo da placa 8,0 com 1,2 mm de espessura), **definida pelo P2**; com um bolso de 0,6 mm sob o jack (o piso mínimo sob o bolso é 1,0 mm) cairia para 6,2 mm. Isso é **3,0 mm acima** da face de baixo da régua da fileira 1 (3,8) e **entre** as das fileiras 2 e 3 (5,8 e 7,8). Tudo o mais cabe nessa folga (4,6 mm) com ≥ 1,7 mm de sobra.

## 7. Par USB e Full Speed

Aceito pela SPEC. Foi **comprovado no sketch** que `USB1_PORTSC1 |= USB_PORTSC1_PFSC` compila; que forçar Full Speed funciona com a Teensy 4.1 num host real **não foi verificado** (precisa de placa): fica como item de bancada.

## Perguntas para o design

As perguntas completas (inclusive as de posicionamento) estão em `FIT_CHECK.md`, no fim.

## R3SL (Etapa 2a)

A régua R8 e a grade foram posicionadas (sem rotas) e a placa principal **não** foi tocada: ver `POSICIONAMENTO.md`. O esquema da régua passou a usar footprints próprios (`TMAG5253_X2SON4_EE`, `HC595_DHVQFN16_EE`, `FFC_8P_0.5_KH-H1.0`, `KS33D_holes`, com os pads do EasyEDA, que é o que a JLCPCB posiciona); ERC 0/0 nas duas placas continua valendo.

## R5SL — bateria: substitutas diretas, e o LED do anel

Dados lidos em 25 nov 2026 (páginas do Farnell UK e do CPC no navegador do app; o PDF da BAK não pôde ser baixado nesta máquina: **a folha da BAK não foi lida**).

| | **Escolhida** VARTA 1/LPP 523450 S PCM W | **Substituta 1** BAK LP-523450-IS-3 | **Substituta 2** a mesma VARTA, outro código (56457 201 012) | Não cabem: VARTA 503562 / 503759 |
|---|---|---|---|---|
| Medidas C × L × E | 52,0 × 34,5 × 5,35 | **51 × 33,5 × 5** | igual à escolhida | 63,5 × 35,5 × 5,1 / 60,5 × 37,5 × 5,4 |
| Capacidade | 1000 mAh (folha se contradiz: 1400) | 950 mAh | 1000 mAh | 1200 / 1400 mAh |
| NTC | 10 k, B 3380, 3 fios (folha VARTA) | **não confirmado** (o "IS-3" sugere PCM + NTC; o produto é vendido com conector) | igual | 10 k, 3 fios |
| Distribuidor UK / código / preço (sem IVA) | CPC BT07248, £ 12,50 (2 em estoque); Farnell UK 4062501, £ 23,08, prazo 28 semanas | **Farnell UK 2077888**, £ 18,31 (1+), **218 em estoque + 640 a caminho** (prazo padrão 20 semanas) | saiu de linha segundo a consulta da R4SL | — |
| STEP | do fabricante (`fornecimento/bateria/`) | **falta** (pedir ao J ou à BAK) | o da 012 está no repositório | do J |
| Cabe na baia 36 × 60 sem mudar o case | sim (folga 0,75 por lado) | **sim** (folga 1,25 na largura; 8 mm de sobra no comprimento para a PCM e os fios) | sim | **não**: 503562 precisa de ~+4 mm na profundidade da baia (63,5 + fios); 503759 precisa de +1,5 mm na largura e +0,5 no comprimento |

Conclusão: a **BAK LP-523450-IS-3** é a substituta direta (mesma classe 52 × 34 × 5, estoque de centenas no Farnell UK). Antes de depender dela: **confirmar o NTC e o conector** na folha da BAK (se vier com conector em vez de fios, o rabicho SH muda; se não houver NTC, resistor de 10 k no TS e R259 montado) e **trazer o STEP**. A carga (R203 = 2,2 k, 0,405 A) fica em 0,43 C dos 950 mAh, ainda ≤ 0,5 C.

**LED do anel (item 6).** A folha do TJ-S1615SW6TGLCRG-A5 (TOGIALED, `fornecimento/datasheets/LED_1615_C273605.pdf`) é de um LED de topo (lente 1,6 × 1,5 × 0,6; pads com 0,6 mm entre as fileiras): **não traz montagem reversa nem janela**, e uma janela de ~0,6 mm não deixa a luz passar. **D401 vai para a face de cima, soldado em casa** (sai da lista da JLCPCB: um tipo estendido a menos). Esquema refeito: ERC 0/0, netlist conferida. Pinagem invertida dos 4 FFC: confirmada no esquema (J601–J604).

## R6SL — LED bicolor 0805, BAK como reserva e pico de consumo

**LED do anel (item 5):** **EKINGLUX E6C0805RYGC2UDA-A21 (LCSC C375546)**, 0805 (2,0 × 1,25 × 0,8), bicolor **vermelho / verde‑amarelo** (os dois acesos = laranja), 4 pads independentes (**1 = R ânodo, 2 = R cátodo, 3 = YG ânodo, 4 = YG cátodo**, lido na folha: `fornecimento/datasheets/LED_0805_RG_C375546.pdf`), Vf 2,0 V a 20 mA, pads 0,8 × 0,7 (0,9 entre colunas, 0,27 entre linhas: dá para soldar à mão). Mesma ligação do 1615 (R409 330 Ω no vermelho, R410 100 Ω no verde‑amarelo; **mesmos pinos 13 e 5**); footprint novo `slim:LED_0805_RG_4pad`; face de cima, soldado em casa, fora da lista da JLCPCB. Ressalva: o "verde" é verde‑amarelo (568 nm), não verde puro; a alternativa de verde puro (XINGLIGHT XL-2012SURUGC, C965845, 0805) é **ânodo comum**, o que inverteria a polaridade do firmware. Esquema ERC 0/0. Sem STEP (caixa na cena 3D).

**BAK LP‑523450‑1S‑3 (folha em `fornecimento/bateria/`):** 950 mAh, máx. 5,2 × 34,5 × 52, NTC 10 k em 3 fios, **descarga contínua máx. 0,5 C = 475 mA**, carga ≤ 0,5 C (20–45 °C: com R203 = 2,2 k a carga é 0,405 A = **0,43 C**, ok), corte 2,5 V pelo PCM. **Pico de consumo estimado:** 3,3 V a **250 mA** no pior caso (núcleo a 600 MHz ~100 mA, 8 TMAG5253 ligados ~16, 2 TMAG5273 4,6, SGTL5000 com fone no pico ~45, LED R+YG 2 × 12, resto ~10 → ~200, com folga 250) → na bateria a 3,0 V com o TPS63001 a 85 %: 3,3 × 0,25 / (0,85 × 3,0) = **~325 mA < 475 mA** (68 %): **a BAK fica como reserva**. Média ~105 mA → autonomia **~7,7 h**.

**FFC (item 2):** não há folha do cabo (é sob medida) e a busca não achou raio mínimo estático para 1,0 mm de passo × 0,3 mm; mantive a regra conservadora 10 × T = 3,0 mm. A fileira 4 (dz +4,0) ficava com R 2,89 num vão de 5,5; **a faixa da principal agora termina 0,3 mm antes (x −36,3): vão 5,8 nas fileiras 2 e 4 e R = 3,10 na fileira 4** (fileiras 1 e 3 seguem em 5,5: R 3,27 e 7,81). Cabo de 20 mm, os 4 iguais (`case/ffc_s.py`).

## R8SL — LED do anel em ânodo comum (decisão 1 da R7SL)

**XINGLIGHT XL-2012SURUGC (LCSC C965845)**, 0805 (2,0 × 1,25 × 0,8) vermelho + **verde puro** (520 nm), face de cima, soldado em casa (`fornecimento/datasheets/LED_0805_RG_CA_C965845.pdf`). A folha mostra dois diodos independentes (1 = cátodo vermelho, 2 = ânodo vermelho, 3 = cátodo verde, 4 = ânodo verde; pads 0,55 × 0,55, 1,0 entre colunas, 0,25 entre linhas); o **ânodo comum é feito na ligação**: pinos 2 e 4 no **+3V3**, 1 → R409 (330 Ω) → pino 13 (LED_R), 3 → R410 (100 Ω) → pino 5 (LED_G). **Os pinos ligam em nível BAIXO** (o firmware inverte). Footprint `slim:LED_0805_RG_4pad` refeito para os pads da XINGLIGHT. **Esquema ERC 0/0, netlist conferida; placa principal reposicionada: DRC sem trilhas 0/0, paridade 0.** Ressalva: o verde de 520 nm tem Vf 2,4–3,4 V (típico ~3,1): com 100 Ω e +3,3 V a corrente é de ~2 mA (pode ficar fraco); se precisar, baixar R410 (47 Ω) é só trocar o resistor. Sem STEP (caixa na cena).

## R9SL — M2 nas pontas e R410

**M2 da régua e da grade só na ponta direita.** A cauda não aceita furo: J1 (FFC), U9, C9, C10 e a rota da cabeça ocupam todo o v ±7,5 entre u 0 e 14, e um M2 com porca D4,6 não cabe nem nas bordas (faixa livre de ~2 mm, sem trilhas). **Régua e grade passam de 160 a 167,5 mm**; **2 × M2 em u = 163,0, v = ±3,6** (7,2 entre eles; a porca fica a 0,7 mm dos trilhos de apoio da base, v 6,0). Folgas: furo à carcaça da tecla 8 3,85 mm; cabeça (Ø3,8) 3,05 mm; **sem escareado** (cabeça cilíndrica sob o tampo: topo z 9,1 / 11,1 / 13,1 / 16,1, tampo a ≥ 12). A ponta direita das fileiras 1 e 3 vai a x 146,25, **0,75 mm da parede interna**. Os furos do meio (u 49 e 123) saíram. A reserva (escareado DIN 965 nos furos do meio) **não foi aplicada**. **Risco:** a cauda fica sem parafuso (ver `FIT_CHECK.md`).

**R410 = 47 Ω** (UNI-ROYAL 0402WGF470JTCE, C25118, básica) no verde. **ERC 0/0 nas duas placas** (principal e régua), netlists conferidas; principal reposicionada.

## R10SL — parafusos nas duas pontas da régua

> **[CORRIGIDO NA R13SL]** A faixa da principal é **22,2 mm** (x −58,5…−36,3) e a principal **não foi reposicionada** nesta sessão; os números de faixa, abas, pilares e "principal reposicionada" deste trecho **não valem** (ver "R12SL — CORREÇÃO" no fim). As medidas da régua não dependem da principal.

**Resposta ao objetivo (régua fixa em toda a extensão, nos três eixos e na rotação): 2 × M2 em cada ponta.** A direita não mudou (u = 166,8 do novo zero, v = ±3,6, 4,5 mm da ponta). **A cauda ganhou 2 × M2 em u = 6,7, v = ±4,2**, na ordem pedida: J1 (FFC, boca para −x, na ponta) → M2 → U9/C9/C10 → tecla 1. Medidas: o pátio de J1 vai de u 0,05 a 4,05 e cobre v ±3,34; a porca (4,6 entre cantos) fica a 0,35 do pátio, então o furo não pode ficar a 4,5 da ponta (espelho exato): fica a **6,7** da ponta. C9 (pátio u 5,5…6,5) tem de ficar depois da porca: a régua cresce **3,8 mm à esquerda** (régua **171,3 mm**, grade **168,6 mm**; a grade alcança a cauda por cima de J1/U9, cujas peças estão na face de baixo). U9, C9, C10 e as teclas mantêm o lugar; só J1 e a ponta andam. O par da cauda fica a **8,4 mm** (±4,2), não 7,2: com ±3,6 o corredor de J1 até U9 (5 sinais: CLK, LATCH, DATA, OUT, +3V3) ficava com 2,6 mm entre as porcas e o roteador não fechava (OUT a 0,25 de DATA fora da zona do conector); com ±4,2 o corredor tem 3,8 mm e fecha.

**Cabe um M2 único em v = 0 na cauda?** Cabe, com ressalvas (estimativa, não roteado): a porca (|v| < 2,3) cai entre J1 e U9, que ficam a 2,9 mm um do outro; precisa de 5,2: a régua cresce só **2,4 mm** (em vez de 3,8) e C9 (v −2,45…−4,36) fica a 0,15 mm da porca. Com 3 pontos no total (o par da direita mais este) a régua fica isostática: sem tolerância de comprimento a absorver.

**Folgas e vão do FFC** (a faixa da principal NÃO recuou: x −58,5…−36,3, abas até −26,75, pilares (−40,5; 8,5) e (−40,0; 63,5); R12SL/R13SL): vão do FFC 5,5 (fileiras 1 e 3) / 5,8 (2 e 4): **o FFC de 20 mm alcança nas 4 fileiras** (raios 3,27 / 8,66 / 7,81 / 3,10). Ponta esquerda → principal: 5,5 / 5,8 mm (o mesmo de antes); → parede esquerda interna (x −96,0): 70,9 mm (fileiras 1/3) e 61,7 (2/4); → baia da bateria (parede em x −58,8): 33,8 / 24,5 mm. A principal ficou como está (R13SL: não foi reposicionada nesta sessão); ERC 0/0 nas duas placas.

## R11SL — 1 × M2 no eixo em cada ponta (substitui a R10SL)

> **[CORRIGIDO NA R13SL]** A faixa da principal é **22,2 mm** (x −58,5…−36,3) e a principal **não foi reposicionada** nesta sessão; os números de faixa, abas, pilares e "principal reposicionada" deste trecho **não valem** (ver "R12SL — CORREÇÃO" no fim). As medidas da régua não dependem da principal.

**Disposição.** Esquerda: J1 (FFC, boca para −x, u = 2,2) → U9/C9/C10 (U9 em u = 7,7, pátio 5,45…9,95) → **M2 redondo em u = 13,1** → tecla 1 (u = 22,75). Direita: tecla 8 (u = 151,25) → **M2 oblongo 3,2 × 2,2 em u = 161,9** → ponta em u = 164,9. Os dois no eixo (v = 0). O par de M2 da direita e o par da cauda da R10SL saíram.

**Por que o M2 fica a 9,65 mm do centro da primeira/última tecla:** a cabeça (Ø3,8) termina 0,45 mm antes do flange da carcaça da KS‑33D (que começa a 7,3 do centro), a porca (4,6 entre cantos) fica fora dos pinos (5,08) e do poste (Ø5,2) da switch, e a grade tem 1,1 mm de ponte entre o furo do M2 e o furo da tecla.

**Régua o mais curta possível: 164,9 mm** (R9SL 167,5; R10SL 171,3; R3SL 160,0). A ponta direita acaba 3,0 mm depois do eixo do M2 (porca 2,3 + 0,7 de borda). A esquerda cresceu **1,5 mm** (de 21,25 a 22,75 até a tecla 1): é o menor valor para o qual a rota da régua fecha. Em 0,5 mm (J1 e U9 separados por 0,4 mm) e em 1,0 mm (0,9 mm) o roteador não fecha os 5 sinais entre J1 e U9; em 1,5 mm (1,4 mm) fecha com folga. Resultado: a ponta esquerda da régua ficaria 1,5 mm mais à esquerda; **a faixa da principal NÃO pode encolher (22,2 mm, o posicionador falha em menos)**, por isso o teclado foi 1,5 mm para a direita (R12SL).

**Furos: confirmo a sugestão** (redondo na esquerda, oblongo na direita). Razão: é o lado esquerdo que recebe o empurrão de 5 N do encaixe do FFC e que carrega J1/U9 em balanço, então ali o furo fixa a origem; o oblongo (3,2 × 2,2 ao longo da régua) fica na direita, longe do cabo, e absorve a tolerância do comprimento (furos ±0,1 em cada ponta e FR‑4/MJF) sem forçar nada. O oblongo é 0,5 mm mais comprido de cada lado que o redondo; a porca fica no bolso da guia e o parafuso passa pelo oblongo da régua e da grade.

**Ponta em balanço.** Do eixo do M2 esquerdo à ponta: **13,1 mm** (J1 a 10,9 mm). Flecha estimada ao empurrar 5 N em J1 (viga em balanço, FR‑4 E = 20 GPa, 15 × 1,2 mm, I = 2,16 mm⁴): **0,05 mm** em J1 e 0,09 mm na ponta, só pela flexão; o aperto do M2 (a guia Ø6,0 tem raio de apoio 3,0) resiste a ~18 N de levantamento. Estimativa a medir no protótipo.

**FFC de 20 mm nas 4 fileiras: alcança.** Vão 5,5 (fileiras 1 e 3) / 5,8 (2 e 4) e dz −3,0 / −1,0 / +1,0 / +4,0: raios do S 3,27 / 8,66 / 7,81 / 3,10 mm (a regra de 3,0 mm da R6SL segue valendo); no modelo 3D o excedente de ~6 mm de cabo forma uma barriga de 5,5…5,8 mm para cima, no vão entre a faixa e a régua.

**Grade presa pelos dois M2: sim** (u 10,1…164,9, 154,8 mm; furo redondo à esquerda, oblongo à direita), e também pelas switches. A grade **não** cobre a cauda (J1/U9).

**ERC 0/0** nas duas placas (principal e régua); netlists conferidas.

## R12SL — CORREÇÃO sobre a placa principal das seções R10SL e R11SL acima

As seções R10SL e R11SL dizem que a principal foi **reposicionada** com a faixa em 18,4 e depois 20,7 mm, com DRC 0/0. **Isso estava errado.** O posicionador (`pcb/posiciona_principal.py`) termina com `no free spot` (C125, C120, R410, conforme o ensaio) quando a faixa é menor que a original e **não grava nada**; eu li apenas a última linha da saída (o DRC) e o DRC rodou sobre o arquivo antigo. O que vale no `main` é a placa posicionada na R9SL (faixa x −58,5…−36,3 = **22,2 mm**, abas até −26,75, pilares (−40,5; 8,5) e (−40,0; 63,5)); conferi que o posicionador, rodado de novo com essas medidas, reproduz o mesmo arquivo (peças e contorno idênticos), DRC sem trilhas 0/0, paridade 0, `check_placa` 21/21. Ensaios feitos agora: faixa 20,7 mm (pilares nas duas posições) e 19,5 mm: o posicionador não fecha. Com a régua 1,5 mm mais longa à esquerda, o vão do FFC cairia de 5,5/5,8 para 4,0/4,3 mm e o S do cabo da fileira 4 passaria a raio ≈ 2,2 (< 3,0). **Solução aplicada (sem tocar na principal): o teclado inteiro ficou 1,5 mm à direita** (`layout_slim.KEY_DX`): as pontas esquerdas das réguas voltam aos x de antes (−21,25 / −30,5), o vão do FFC fica 5,5 / 5,8 e a faixa continua 22,2 mm. O custo é na direita: a régua mais longa termina em x 143,65.

Os números das seções R10SL/R11SL sobre a faixa (18,4 e 20,7 mm), as folgas à esquerda e a "recuperação de 2,3 mm" **não valem**; valem os desta seção e do `FIT_CHECK.md`. As demais medidas das réguas (comprimento 164,9, M2 em u = 13,1 e 161,9, balanço, flecha, rota 0/0) não dependem da principal e continuam corretas.

## R13SL, sessão B (passo B1) — correção do J301 e do R259 (paridade real)

A sessão B achou, ao comparar a placa principal com o esquema de verdade, dois itens que o `drc_principal.py` nunca viu (a pasta `kicad_principal/` não tinha esquema, então "paridade 0" comparava com nada):

1. **J301 (jack XUNPU PJ-327A, C49284723):** a pegada `Jack_3.5mm_PJ-327A_SMD` ainda era a numeração do SHOU HAN (pads 1–5), então o pino 6 (`HP_R`, anel) não existia na placa e o canal direito do fone ficava sem ligação. Agora os pads são os do XUNPU (2 e 5 manga = `HP_VGND`, 6 anel = `HP_R`, 4 ponta = `HP_L`, 3 contato da ponta, não usado), nos **mesmos lugares** de antes (renumerados por função, como na V3); os dois furos de posição passaram de 1,0 a 1,2 mm (desenho do XUNPU). `posiciona_principal.py` usava os pads 1 e 5 para achar a boca do jack: agora usa 2 e 3 (os mesmos pontos físicos). **(conferir)** a posição dos pads contra o desenho do XUNPU continua a da V3 (as lâminas de 3,0 × 1,6 mm caem dentro dos pads de 3 × 2 mm).
2. **R259 (10 k, não montar):** `posiciona_principal.py` passa a pôr o atributo "Do not populate" quando o campo `Montagem` do esquema é "nao montar".

`posiciona_principal.py` agora copia o esquema para `kicad_principal/` (`slim_principal.kicad_sch` + folhas + biblioteca), e o `drc_principal.py` sai com erro se o esquema faltar ou for diferente de `pcb/kicad/slim.kicad_sch`. Nenhuma outra peça mudou de lugar (125 peças, `posicao_principal.json` idêntico fora a numeração dos pads do J301). Resultado: DRC 0 erros / 0 avisos, paridade 0 **real**; 380 não ligados (ratsnest, sem trilhas).
