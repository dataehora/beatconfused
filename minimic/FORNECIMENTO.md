# Liebling (Batschauer) — Lista de fornecimento (versão A, SPEC R3MIC §10-16)

**Data das consultas:** 28 nov 2026. **Nada foi comprado, cotado em portal ou feito com login.** Autor: agente `mic-eletronica`. Complementa `ELETRONICA.md` (E1b e E1c) e `POWER.md`.
**Convenção:** **ficha** = datasheet/desenho do fabricante; **loja** = biblioteca de peças da JLCPCB/LCSC, DigiKey e ajuda da JLCPCB no dia; **conta** = cálculo meu; **estimativa** = sem ficha nem cotação.
**Base:** BOM da E1c (`ELETRONICA.md`, seção 1.5): RP2350A a 153,6 MHz, placa de 1,0 mm, plugue GCT USB4155-03-C, 12 LEDs de medidor a 5 V com 2 × ULN2003A, 15 LEDs brancos em charlieplex, 2 microfones IM72D128VV01. Montagem **Standard**, uma face (a dos componentes).

---

## A) Itens que NÃO vêm montados pela JLCPCB

| # | Item | Qtd por placa | Quem fornece | Como se instala (sem cola, sem epóxi) | Preço (estimativa) | Observação |
|---|---|---|---|---|---|---|
| A1 | **Luva de espuma acústica** (PU de célula aberta, bloco de ≈ 14 × 22 mm × ≈ 6 mm com **fenda de 1,0 a 1,6 mm**; rebaixo de 1,2 mm na face dos componentes) | **2** (uma por ponta, L e R; **3 pares por embalagem** na SPEC R2MIC) | **a definir pelo J**: recorte sob medida num conversor de espuma (não consultei fornecedor) | desliza sobre a ponta da placa; **atrito e compressão** da própria espuma; a espuma cobre a face oposta à do microfone sobre a porta de Ø 0,8 mm | **US$ 0,05 a 0,15 por peça** (estimativa, sem cotação) | **exceção ao "pronta da JLCPCB"**. A ajuda de peças consignadas cita "acessórios extras montados em conjunto" a US$ 0,078 por peça (loja): **perguntar ao suporte** se montam luva/colar enviados por consignação (custo adicional: US$ 85 por pedido de consignação do exterior) |
| A2 | **Colar de silicone do plugue** (anel em forma de pista, ≈ 8,25 × 2,40 por dentro, interferência de 0,1 mm, 0,5 mm de espessura × 1,5 mm de largura) | **1** | **a definir pelo J** (silicone moldado ou cortado a jato d'água/laser; não consultei fornecedor) | desliza pela frente da casca até **≈ 6,3 mm da ponta** (boca da porta do celular); **elasticidade**, sem cola; amortece a folga de 0,16 mm do receptáculo | **US$ 0,05 a 0,20** (estimativa) | **exceção**. Posição a reavaliar pelo design: o plugue GCT fica a ≈ 6 mm do celular |
| A3 | **Tampa de pick-and-place do GCT** (a fita traz "cap" de 9,85 × 16,35 mm) | 1 (descartável) | já vem na fita (GCT: "Tape & Reel with Cap") | **perguntar à JLCPCB se retiram** depois do reflow | — | pode acabar na embalagem da placa |
| A4 | Qualquer outra peça mecânica | **nenhuma**: sem case, sem parafuso, sem cola (SPEC R3MIC §8 e §10-2) | — | — | — | — |

Nada além de A1 e A2 foi identificado. **A JLCPCB não monta peça macia**: a busca na biblioteca por "rubber bumper", "foam gasket", "sponge", "acoustic foam", "silicone pad", "rubber foot" não devolveu nenhuma peça montável (só chapas de silicone a US$ 9,6 a 16,4 por folha, sem montagem) (loja, 28 nov).

---

## B) Itens para GLOBAL SOURCING ou consignação

**Critério:** peças cujo estoque na JLCPCB hoje cobre **menos de 100 placas** da necessidade (o VV01 está a zero), mais a peça de risco do plugue (estoque 165, menor que 500 placas).

| Peça | Fabricante / LCSC | Código JLCPCB | Estoque na JLCPCB hoje | Necessidade por placa | **10 placas** | **100 placas** | **500 placas** | Preço de tabela (loja) | Observação |
|---|---|---|---|---|---|---|---|---|---|
| **IM72D128VV01XTMA1** (microfone MEMS) | Infineon / LCSC | **C36405960** | **0** (loja, 28 nov) | **2** | **20** (+ reposição, a pedir ≥ 5) | **200** (+ ≥ 5) | **1 000** (+ ≥ 10) | JLCPCB (tabela, sem estoque): **US$ 1,7224 a 10 / 1,6650 a 100**; **DigiKey (cut tape, loja, estoque 0, prazo de fábrica 30 semanas): US$ 2,80 (1) / 2,132 (10) / 1,921 (25) / 1,649 (100) / 1,495 (250) / 1,441 (500); carretel de 5 000: 1,177**; Future Electronics: estoque 0, MOQ 5 000 a US$ 1,44; **element14 NZ/MY** mostrou 2 300 e 3 645 em estoque (busca, **não reabri a página**) | **Global Sourcing** (Parts Manager → Order Parts → Global Sourcing, buscar `IM72D128VV01XTMA1`; revisão 1-3 dias úteis; **compra 9 a 20 dias úteis**; **taxa de US$ 0,017 por pino (≤ 5 pinos) ≈ US$ 0,085 por microfone** e a JLCPCB **cancela se a peça não for montável**) ou **consignação** (US$ 85 por pedido; peça solta US$ 0,142 + 0,017/pino ≈ 0,227 por microfone; frete e alfândega por conta do J). **Não verifiquei** se a Economic aceita as duas (a ajuda não diz): **orçar Standard** |
| **GCT USB4155-03-C** (plugue USB-C) | GCT / LCSC | **C5183853** | **165** (loja) | **1** | 10 (cabe) | 100 (cabe) | **500: faltam 335** | JLCPCB: **US$ 1,7077 (10) / 1,268 (100)**; DigiKey (CAD): 2,47 (1) / 1,7755 (100) / 1,5847 (500), **26 131 em estoque** (loja) | **Global Sourcing e biblioteca não se misturam para o mesmo código** (ajuda da JLCPCB): para 500 placas, **ou** tudo por Global Sourcing **ou** pedidos de até 165 placas |
| (reposição de conectores/peças de baixa tiragem) | — | — | — | — | — | — | — | — | nenhuma outra peça da BOM tem estoque < 100 placas de necessidade (ver D) |

**Efeito no custo (conta, `ELETRONICA.md` E1b seção 2):** Global Sourcing do VV01 **≈ +0,6 por placa (10 un.) e −0,2 a +0,2 (100 un.)**, consignação **≈ +12 a +15 por placa (10 un.), ≈ +1,3 a +1,6 (100 un.), ≈ +0,5 (500 un.)**. **O J faz os orçamentos**: nenhum pedido ou login foi feito.

**Peça a pedir ao J, no portal da JLCPCB (a eletrônica não tem conta):** (1) buscar `IM72D128VV01XTMA1` em Global Sourcing e anotar se há fornecedor, preço e prazo; (2) buscar `USB4155-03-C` para acima de 165 placas; (3) confirmar se **Standard** aceita as duas peças; (4) a pergunta ao suporte sobre luva e colar (A1, A2).

---

## C) Tipos Extended (taxa por tipo)

A ajuda de preços da JLCPCB (loja, 28 nov) lista: **Economic: US$ 3,07 por tipo Extended; Standard: US$ 1,53 por tipo de peça, Basic e Extended** (alimentador na máquina de pick-and-place). O plugue GCT e o RP2350A (QFN) são **Standard**, logo vale a segunda taxa.

| # | Tipo Extended | LCSC | Qtd por placa | Observação |
|---|---|---|---|---|
| 1 | RP2350A | C42411118 | 1 | |
| 2 | W25Q16JVSNIQ | C2456211 | 1 | |
| 3 | ABM8-272-T3 (12 MHz) | C20625731 | 1 | |
| 4 | Indutor AOTA-B201610S3R3-101-T | C42411119 | 1 | só no RP2350A |
| 5 | IM72D128VV01XTMA1 | C36405960 (Global Sourcing) | 2 | |
| 6 | GCT USB4155-03-C | C5183853 | 1 | |
| 7 | LED azul KT-0805B | C2293 | 1 | |
| 8 | Resistor 27 Ω (USB) | C25100 | 2 | 22 Ω Basic (C25092) **não** é o valor da ficha |
| | **8 tipos Extended** | | **11 peças** | |

| Contagem | Tipos | Taxa Standard (US$ 1,53 por tipo) | Taxa Economic (US$ 3,07 por tipo Extended; só para comparação) |
|---|---|---|---|
| Extended | **8** | 12,24 | 24,56 |
| Basic | **21** | 32,13 | 0 |
| **Todos** | **29** | **44,37** | — |

Basic (21 tipos): XC6206P332MR (C5446); ULN2003ADR (C7512); TS-1187A (C318884); LEDs vermelho (C84256), amarelo (C2296), verde (C2297), branco 0603 (C2290); resistores 470 (C25117), 330 (C25104), 2,2 k (C25879), 4,7 k (C25900), 1 k (C11702), 10 k (C25744), 5,1 k (C25905), 22 (C25092), 33 (C25105); capacitores 100 nF (C1525), 1 µF (C52923), 15 pF (C1548), 4,7 µF 0402 (C23733), 10 µF 0603 (C19702). (Todos conferidos contra o encapsulamento na loja.)

---

## D) Peças com estoque baixo ou risco de substituição

| Peça | Código | Estoque hoje (loja) | Risco | Por quê / o que fazer |
|---|---|---|---|---|
| IM72D128VV01 | C36405960 | **0** | **alto** | só por Global Sourcing ou consignação; plano B: V01 (C5119248, estoque 4 837; 20 Hz em vez de 11 Hz) |
| GCT USB4155-03-C | C5183853 | **165** | **alto** | **Standard, gabarito, dificuldade alta**; a JLCPCB pode recusar na revisão; plano B: MBB008 (C53432944, estoque 245) em placa de 0,8 mm; DigiKey tem 26 131 |
| Indutor Abracon AOTA-B201610S3R3-101-T | C42411119 | 4 727 | baixo-médio | **polaridade importa** (guia); substituto "equivalente" da JLCPCB **não é aceitável**: pedir "sem substituição" |
| ABM8-272-T3 | C20625731 | 6 134 | baixo | cristal da ficha; o YXC C9002 (ESR 80 Ω) **não** é equivalente |
| RP2350A | C42411118 | 5 652 | **médio** | **stepping desconhecido** (A2, A3 ou A4; E9 afeta só o A2): pedir foto da marcação ao suporte; pedir "sem substituição de lote"; versões "A4" aparecem à parte (C9900206085, estoque 0) |
| LED azul KT-0805B | C2293 | 38 500 | baixo | o único azul 0805 do projeto (Extended) |
| Resistores 27 Ω | C25100 | 558 650 | baixo | |
| LDO XC6206P332MR | C5446 | 461 517 | baixo | |
| Demais (flash, botões, LEDs, passivos) | — | ≥ 20 000 | baixo | |
| **Todas** | — | — | **substituição** | na revisão de BOM a JLCPCB propõe equivalentes para peça sem estoque: **marcar "não substituir" no pedido** para RP2350A, L1, ABM8-272, VV01 e GCT |

---

## E) O que o J precisa informar nos orçamentos

| Item | Valor |
|---|---|
| **Arquivos (ainda não existem; saem na E4/E5)** | `minimic/pcb/fab/liebling_gerber.zip`, `liebling_bom.csv` (coluna LCSC, Designator, Qty), `liebling_cpl.csv` (posição e rotação; **conferida contra os pads EasyEDA** como na Student V01) |
| Camadas / espessura | **2 camadas, 1,0 mm** (faixa do plugue 0,8-1,0; **pedir tolerância de espessura ± 0,05 mm se possível**) |
| Acabamento | **ENIG** (marca e anéis dourados) |
| Máscara / serigrafia | **preta fosca**, serigrafia branca |
| Montagem | **PCBA Standard, uma face (a dos componentes)**; **"gabarito (fixture) necessário" para o plugue GCT**; **raio-X para QFN/LGA** (RP2350A e 2 microfones) |
| Peças | marcar "**não substituir**" (seção D); incluir o **Global Sourcing** do IM72D128VV01XTMA1 (2 por placa) e, acima de 165 placas, do GCT; atrito/perdas: pedir as de reposição |
| Fixture e dificuldade | o plugue sai 12,5 mm da borda: a JLCPCB cobra o gabarito (US$ 8,21 cada, 2 para 1-29 placas = US$ 16,42, loja) |
| Panelização | placa de **72 × 22 mm** com o plugue saindo 12,5 mm: pedir que a JLCPCB **panelize em trilhos** (o plugue pende fora do painel); **sem V-cut** na borda do plugue |
| Quantidades de referência | 10, 100 e 500 placas (as colunas de B) |
| Para a revisão do suporte | (1) marcação do RP2350A; (2) tampa do GCT; (3) luva e colar como "acessório consignado"; (4) mínimo de fresagem do furo oblongo de 0,5 mm do GCT |

**Custos de referência (conta; estimativa nas taxas e no PCB), por placa:** 10 un. **≈ US$ 24 a 29** (VV01 por Global Sourcing) ou **35 a 43** (consignação); 100 un. **≈ 12 a 13**; 500 un. **≈ 9 a 10** (`ELETRONICA.md` E1c seção 5). **O alvo da SPEC (≤ US$ 10 a 100 un.) não fecha.**

Fontes (28 nov 2026): biblioteca de peças da JLCPCB (`consulta_jlc.py`), LCSC (`wmsc.lcsc.com`), páginas `jlcpcb.com/partdetail/…`, ajudas da JLCPCB ("PCB assembly price", "How to use JLCPCB Global Sourcing Parts Service", "Consignment part terms conditions"), DigiKey (IM72D128VV01XTMA1, GCT USB4155-03-C), Future Electronics e element14 (via busca; element14 não reaberto), desenho GCT USB4155 rev. A1, datasheet RP2350.
