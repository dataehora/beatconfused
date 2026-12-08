# eTutti Slim · Lista de compras do protótipo (1 instrumento)

Gerado por `fornecimento/compras.py` (8 dez 2026). **Nada encomendado, nada cotado em portal.** `n` = número na vista explodida. `catálogo` = preço visto na página (ou na API de catálogo LCSC); `estimado` = não publicado ou não cotado; `cotação pendente` = só com pedido.

## JLCPCB

| n | Peça | PN / arquivo | Usa | Compra | Un. | Total | Status | Nota |
|---|---|---|---|---|---|---|---|---|
| 1 | Placa principal, 4 camadas 1,2 mm, JLC04121H-7628 (placas) | [fab/principal_micromod/*gerbers.zip](https://jlcpcb.com) | 1 | 1 | 40,00 | USD 40,00 | estimado | lote de 5 placas; 1 usada |
| 1 | Montagem Economic de 2 placas principais, face de baixo: setup 8,24 + estêncil 1,55 + 9 tipos Extended x 3,09 + ~3 de soldagem | [BOM + CPL](https://jlcpcb.com) | 1 | 1 | 40,60 | USD 40,60 | estimado | tarifas vistas em 18 nov 2026 |
| 1 | Peças SMD da placa principal (88 por placa) | [slim_principal_micromod_bom.csv](https://jlcpcb.com) | 1 | 2 | 15,38 | USD 30,76 | catálogo | preço LCSC de 1 un.; J101 = 91302-42-067RCE (chave E: conferir na prévia e no recebimento); sem a sobra que a JLC cobra |
| 2 | Régua R8, 2 camadas, 1,2 mm (placas) | [fab/regua/slim_regua_gerbers.zip](https://jlcpcb.com) | 4 | 1 | 8,00 | USD 8,00 | estimado | lote de 5; 4 usadas; escolher 1,2 mm |
| 2 | Montagem das 5 réguas (setup + estêncil + 3 tipos Extended) | [BOM + CPL da régua](https://jlcpcb.com) | 4 | 1 | 22,06 | USD 22,06 | estimado |  |
| 2 | Peças da régua (8 x TMAG5253, 74HC595, FFC, capacitores) | [slim_regua_bom.csv](https://jlcpcb.com) | 4 | 5 | 5,56 | USD 27,80 | catálogo |  |
| 3 | Grade FR-4 1,2 mm, HASL sem chumbo (sem montagem) | [fab/grade/slim_grade_gerbers.zip](https://jlcpcb.com) | 4 | 1 | 8,00 | USD 8,00 | estimado | lote de 5; 4 usadas; escolher 1,2 mm |
| 1 | Acabamento ENIG da placa principal (acréscimo sobre o preço da placa) | [Surface Finish = ENIG 1U"](https://jlcpcb.com/news/jlcpcb-pcb-osp-finish) | 1 | 1 | 15,50 | USD 15,50 | estimado | R49SL. Estimativa: US$ 15,50 a mais que o HASL por pedido, visto por terceiro no motor de cotação da JLCPCB em 1 out 2026 (github.com/fabPlane/gb-devcart, 2 camadas); a JLCPCB só publica 'cerca de US$ 20/m2' (nota de 30 jul 2026), o que daria menos de US$ 1. Conferir na tela do pedido |
| 2 | Acabamento ENIG das réguas (acréscimo sobre o preço da placa) | [Surface Finish = ENIG 1U"](https://jlcpcb.com/news/jlcpcb-pcb-osp-finish) | 4 | 1 | 15,50 | USD 15,50 | estimado | R49SL. Estimativa: US$ 15,50 a mais que o HASL por pedido, visto por terceiro no motor de cotação da JLCPCB em 1 out 2026 (github.com/fabPlane/gb-devcart, 2 camadas); a JLCPCB só publica 'cerca de US$ 20/m2' (nota de 30 jul 2026), o que daria menos de US$ 1. Conferir na tela do pedido |
|  | Frete das placas | [-](https://jlcpcb.com) |  | 1 | 30,00 | USD 30,00 | estimado | sem impostos |

**Total JLCPCB:** USD 238,22

## LCSC

| n | Peça | PN / arquivo | Usa | Compra | Un. | Total | Status | Nota |
|---|---|---|---|---|---|---|---|---|
| 4 | Espaçador SMD M2,5 do módulo (H101) | [Würth 9774025151R (C7496631)](https://www.lcsc.com/product-detail/C7496631.html) | 1 | 2 | 0,63 | USD 1,26 | catálogo | preço visto na biblioteca JLCPCB; 2º = 2º jogo |
| 5 | Chave de registros, 7 posições (SW401) | [Alps SRBV170501 (C470375)](https://www.lcsc.com/product-detail/C470375.html) | 1 | 2 | 3,51 | USD 7,01 | catálogo | estoque 310; 2º jogo para a 2ª placa |
| 6 | Conector de fone 3,5 mm (J301) | [XKB PJ-320A (C2884926)](https://www.lcsc.com/product-detail/C2884926.html) | 1 | 5 | 0,15 | USD 0,73 | catálogo | mínimo 5 (cobre o 2º jogo) |
| 7 | LED bicolor 0805 (D401) | [XINGLIGHT XL-2012SURUGC (C965845)](https://www.lcsc.com/product-detail/C965845.html) | 1 | 20 | 0,0367 | USD 0,73 | catálogo | mínimo estimado 20 (cobre o 2º jogo) |
| 26 | Conector da bateria na placa (J202), furo passante, face de cima | [JST B2B-PH-K-S (C131337)](https://www.lcsc.com/product-detail/C131337.html) | 1 | 5 | 0,0320 | USD 0,16 | catálogo | mínimo estimado 5; cobre o 2º jogo |
|  | Frete | [-](https://www.lcsc.com) |  | 1 | 10,00 | USD 10,00 | estimado | pode ir no mesmo envio da JLCPCB |

**Total LCSC:** USD 19,89

## The Pi Hut (ou DigiKey)

| n | Peça | PN / arquivo | Usa | Compra | Un. | Total | Status | Nota |
|---|---|---|---|---|---|---|---|---|
| 27 | Rabicho de bateria com plugue PH 2 vias, 100 mm, AWG26 | [Adafruit 261](https://thepihut.com/collections/adafruit-cables/products/jst-ph-2-pin-jumper-cable-100mm-long) | 1 | 2 | 0,90 | GBP 1,80 | catálogo | conector compatível (não é JST original); conferir a polaridade com multímetro; 2º = 2º jogo; frete não incluído |

**Total The Pi Hut (ou DigiKey):** GBP 1,80

## DigiKey UK

| n | Peça | PN / arquivo | Usa | Compra | Un. | Total | Status | Nota |
|---|---|---|---|---|---|---|---|---|
| 8 | Potenciômetro de volume com chave (RV401) | [Bourns PRS11R-415F-S103B1 (Farnell 5002672)](https://www.digikey.co.uk/en/products/detail/bourns-inc/PRS11R-415F-S103B1/13981053) | 1 | 2 | 2,83 | GBP 5,66 | catálogo | sem IVA; estoque 1653; a Farnell recusou a consulta (403); 2º = 2º jogo; frete não incluído |

**Total DigiKey UK:** GBP 5,66

## SparkFun (ou revendedor no Reino Unido)

| n | Peça | PN / arquivo | Usa | Compra | Un. | Total | Status | Nota |
|---|---|---|---|---|---|---|---|---|
| 9 | Módulo MicroMod Teensy | [DEV-16402](https://www.sparkfun.com/sparkfun-micromod-teensy-processor.html) | 1 | 1 | 24,95 | USD 24,95 | catálogo | em estoque; frete não incluído |

**Total SparkFun (ou revendedor no Reino Unido):** USD 24,95

## Ormix

| n | Peça | PN / arquivo | Usa | Compra | Un. | Total | Status | Nota |
|---|---|---|---|---|---|---|---|---|
| 10 | Bateria LiPo 1S 1000 mAh com PCM e fios | [Cellevia LP803040](https://ormix.lv/en/product/35361) | 1 | 1 | 9,00 | EUR 9,00 | catálogo | estoque 4; vem com plugue SYR-02T: cortar e emendar no rabicho PH (n 27); frete não incluído |

**Total Ormix:** EUR 9,00

## UKeebs

| n | Peça | PN / arquivo | Usa | Compra | Un. | Total | Status | Nota |
|---|---|---|---|---|---|---|---|---|
| 11 | Switch magnético baixo (com ímã), Full POM Low Profile Magnetic Jade Pro | [Gateron KS-33D (KS-33DD10B060NW-D276)](https://ukeebs.com/products/gateron-full-pom-low-profile-magnetic-jade-pro-switch-set) | 32 | 70 | 0,85 | USD 59,50 | estimado | pacote de 70 por US$ 59,50 (90 por 75,99), visto só no resumo da busca (a página recusou com 429): O J CONFERE antes de pedir: que é o KS-33D, o estoque e o frete (decisão 8.3 = a) |

**Total UKeebs:** USD 59,50

## JLC3DP

| n | Peça | PN / arquivo | Usa | Compra | Un. | Total | Status | Nota |
|---|---|---|---|---|---|---|---|---|
| 12 | Casca (MJF PA12 preto, 75,9 cm3) | [case/out/tampo.step](https://jlc3dp.com) | 1 | 1 | 22,00 | USD 22,00 | estimado |  |
| 13 | Bandeja (MJF PA12, 53,5 cm3) | [case/out/base.step](https://jlc3dp.com) | 1 | 1 | 16,00 | USD 16,00 | estimado |  |
| 14 | Espaçadores da régua D3,8/D2,2 x 1,3 (MJF) | [case/out/espacador_regua.step (case/espacador.py)](https://jlc3dp.com) | 8 | 10 | 0,20 | USD 2,00 | estimado | 2 de reserva |
| 15 | Cabeças de botão (SLA resina resistente): 16 pretas e 13 brancas de botao.step + 7 brancas de botao_textura.step (C e F) | [estudos/botao/botao{,_textura}.step](https://jlc3dp.com) | 32 | 36 | 0,60 | USD 21,60 | estimado | usa 14 pretas, 12 brancas, 6 texturizadas; 4 de reserva |
| 15 | Cabeças de ENSAIO (SLA, 4 larguras de fenda: 1,00 / 1,04 / 1,08 / 1,12): pedir e provar ANTES das 36 | [estudos/botao/botao_ensaio_{100,104,108,112}.step](https://jlc3dp.com) | 4 | 4 | 0,60 | USD 2,40 | estimado | 1 a 4 covinhas no topo identificam a largura |
| 16 | Knobs de volume e registros (SLA), 3 apertos de cada | [case/out/knob_a9_{volume,registros}_{m00,m08,m15}.step](https://jlc3dp.com) | 2 | 6 | 1,50 | USD 9,00 | estimado |  |
|  | Frete (2 envios: o primeiro com as cabeças de ensaio, o segundo com as 36) | [-](https://jlc3dp.com) |  | 2 | 20,00 | USD 40,00 | estimado |  |

**Total JLC3DP:** USD 113,00

## Accu

| n | Peça | PN / arquivo | Usa | Compra | Un. | Total | Status | Nota |
|---|---|---|---|---|---|---|---|---|
| 17 | M2,5 x 3 Torx T8 cabeça baixa (módulo) | [SHCL-M2.5-3-A2](https://www.accu.co.uk/torx-low-cap-head-screws/14444-SHCL-M2-5-3-A2) | 1 | 2 | 0,44 | GBP 0,88 | catálogo |  |
| 18 | M2 x 8 escareado de máquina (case): usar PRIMEIRO | [SIK-M2-8-A2](https://www.accu.co.uk/phillips-countersunk-screws/65899-SIK-M2-8-A2) | 5 | 6 | 0,19 | GBP 1,14 | catálogo |  |
| 19 | M2 x 14 escareado (case + placa) | [SIK-M2-14-A2](https://www.accu.co.uk/phillips-countersunk-screws/65891-SIK-M2-14-A2) | 1 | 2 | 0,44 | GBP 0,88 | catálogo |  |
| 28 | Autoatarraxante 2,2 x 8 escareado 90 graus para plástico (Plas-Tech 30, PZ1): reserva para as 5 torres do case | [SPK30-2.2-8-CS-BZP](https://accu-components.com/us/30-degree-pozi-countersunk-self-tapping-screws/987988-SPK30-2-2-8-CS-BZP) | 5 | 12 | 0,48 | USD 5,76 | catálogo | preço de 12 un. no site dos EUA; mesmo furo do M2 de máquina; não existe em 14 mm (o T+P fica com o SIK) |
| 20 | M2 x 5 pan (placa principal) | [SPP-M2-5-A2](https://www.accu.co.uk/pozi-pan-head-screws/9242-SPP-M2-6-A2) | 4 | 6 | 0,19 | GBP 1,14 | estimado | o link é o do M2 x 6: escolher 5 mm no seletor de comprimento; preço suposto igual |
| 21 | M2 x 6 pan (réguas) | [SPP-M2-6-A2](https://www.accu.co.uk/pozi-pan-head-screws/9242-SPP-M2-6-A2) | 8 | 12 | 0,13 | GBP 1,56 | catálogo |  |
| 22 | Porca M2 (réguas) | [HPN-M2-A2](https://www.accu.co.uk/hexagon-nuts/7884-HPN-M2-A2) | 8 | 12 | 0,13 | GBP 1,56 | catálogo |  |
|  | Frete | [-](https://www.accu.co.uk/) |  | 1 | 3,50 | GBP 3,50 | estimado |  |

**Total Accu:** GBP 10,66 + USD 5,76

## TME

| n | Peça | PN / arquivo | Usa | Compra | Un. | Total | Status | Nota |
|---|---|---|---|---|---|---|---|---|
| 23 | Pé autocolante de silicone D8 x 2,0 | [FIX&FASTEN FIX-RF8-2A](https://www.tme.eu/en/details/fix-rf8-2a/feet/fix-fasten/) | 17 | 100 | 0,0853 | USD 8,53 | catálogo | mínimo 100; estoque 13 100 |
|  | Frete | [-](https://www.tme.eu) |  | 1 | 12,00 | USD 12,00 | estimado |  |

**Total TME:** USD 20,53

## Fornecimento do J

| n | Peça | PN / arquivo | Usa | Compra | Un. | Total | Status | Nota |
|---|---|---|---|---|---|---|---|---|
| 24 | Cabo FFC 8 vias 0,5 mm x 20 mm sob medida | texto em fornecimento/PEDIDO_FFC.md | 4 | 6 | - | USD - | fornecimento do J, sem preço | especificação em PEDIDO_FFC.md; fora dos totais |
| 25 | Guia de luz 3 mm com encaixe de pressão pela frente, 12,7 mm (sem cortar) | VCC LFB050CTP | 1 | 2 | - | USD - | fornecimento do J, sem preço | o fabricante diz mínimo de 1000; o J consegue a peça; fora dos totais |

**Total Fornecimento do J:** sem preço

## Ferragista / Amazon UK

| n | Peça | PN / arquivo | Usa | Compra | Un. | Total | Status | Nota |
|---|---|---|---|---|---|---|---|---|
|  | Chave Torx T8 | [-](https://www.accu.co.uk) | 1 | 1 | 3,00 | GBP 3,00 | estimado | necessária para o parafuso do módulo |
|  | Chave Pozi PZ0 (se não tiver) | - | 1 | 1 | 4,00 | GBP 4,00 | estimado |  |
|  | Chave Phillips PH0 (parafusos escareados do case) | - | 1 | 1 | 4,00 | GBP 4,00 | estimado |  |
|  | Chave Pozi PZ1 (autoatarraxante do case) | - | 1 | 1 | 4,00 | GBP 4,00 | estimado |  |
|  | Broca 3,0 mm (repassar o furo do guia de luz) | - | 1 | 1 | 2,00 | GBP 2,00 | estimado |  |
|  | Broca 2,4 mm (repassar os furos da bandeja) | - | 1 | 1 | 2,00 | GBP 2,00 | estimado |  |
|  | Termoencolhível D2 e D3 (emendas do rabicho) | - | 1 | 1 | 3,00 | GBP 3,00 | estimado |  |
|  | Solda 0,5-0,8 mm, fluxo, adesivo para os fios, caneta de tinta branca (se faltar) | - | 1 | 1 | 18,00 | GBP 18,00 | estimado |  |

**Total Ferragista / Amazon UK:** GBP 40,00

## Total geral

**US$ 567,13 (≈ £ 436,25)**, sem os cabos FFC, sem o guia de luz (fornecimento do J) e sem impostos. Câmbio assumido: 1 GBP = 1,30 USD; 1 EUR = 1,08 USD.
Por status: catálogo US$ 134,93; estimado US$ 432,19; cotação pendente US$ 0,00 (os cabos FFC e o guia de luz não têm valor).

## O que falta para fechar o protótipo

1. Cabos FFC: fornecimento do J (especificação em `fornecimento/PEDIDO_FFC.md`).
2. KS-33D: abrir a página da UKeebs e confirmar modelo, preço, estoque e frete.
3. Guia de luz VCC LFB050CTP: conferir na DigiKey o preço e a venda avulsa.
4. Conferir na prévia da JLCPCB: chave E do J101, rotações, 1,2 mm na régua e na grade; ENIG na principal e na régua, HASL sem chumbo na grade.
Compram-se 2 jogos das peças de casa (a JLC monta 2 placas) e 1 só módulo.
5. Ferro de solda, multímetro e cabo USB-C de dados: supostos já disponíveis.

**Bateria de reserva** (a Ormix mostrava 4 unidades): célula genérica 803040 1000 mAh com PCM e 2 fios, 40 x 30 x 8 mm (cabe no vão da LP803040); drones-spare-parts.com, € 6,99 (visto no resumo da busca) ou ampul.eu, € 6,43 (não envia para o Reino Unido). Sem folha de dados: conferir medidas, PCM e polaridade antes de usar.
