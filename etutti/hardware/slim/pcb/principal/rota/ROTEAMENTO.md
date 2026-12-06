
## B3b (6 dez 2026): USB e cristais travados, resto da placa NAO fechou

USB (`usb_b3b.py`) e cristais roteados e travados; resto: Freerouting (fr_a) 184 abertos, roteador proprio (ro_a) 105 abertos, combinacao (fr_c) 94 abertos, 30 erros. Melhor placa: `kicad/slim_principal_b3b_parcial.kicad_pcb`. Nao aceita (criterio: 0 erros, 0 avisos, 0 abertos).

## B3c retomada (6 dez 2026): corredor maior, NAO fechou

Design: bateria a esquerda (x -99,5..-68,5; a borda da bandeja impede os 0,75 pedidos), parede da baia x -68,0..-66,8, faixa da placa ate x -66,3 (corredor a esquerda do RT1062 ~12,7 mm). Fit check 561 pares, 0 interferencias. Eletronica: so o contorno (`pcb/contorno_b3c.py`), DRC 0/0, paridade 0. Fan-out dos planos (`roteia_b3.py` com R_PLANE_R/R_OWN): 93 vias, abertas 256 -> 171. Freerouting com o DSN conferido (`fr_b3c.py --a`): (e) 96 abertas, (e)+(d) 91; USB e cristais IGUAIS depois de cada execucao. Melhor: `kicad/slim_principal_b3c_parcial.kicad_pcb`. Freerouting estaciona em ~90 abertas (1249 'violacoes fixas'); o corredor maior nao mudou o resultado. Nao aceita.

## B3d (6 dez 2026): causa do bloqueio achada, NAO fechou (16 abertas, 6 erros)

**Etapa 0.** Recorte do fone no contorno, orelha removida, pilar de so apoio em (-96; 38). Fone 20 N: para baixo 0,023 mm, para cima 1,487 mm (um apoio nao segura para cima). PJ-320A: e TRRS sem chave de ponta; cobre correto.

**Referencia travada.** `referencia_b3d.py` -> `kicad/ref_b3d.*` (versionada). `confere_travados.py` compara trilha a trilha: IGUAIS em todas as execucoes.

**Causa do bloqueio da B3c.** O DSN do KiCad grava as areas de regra usadas so pelo DRC ('Zona escape', 'Sombra BGA', 'Troca USB') como keepout total nas 4 camadas; o Freerouting via o escape do BGA como proibido (1254-1286 violacoes fixas). `fr_b3d.py` tira essas areas antes de exportar.

**Cadeia da melhor placa.** referencia -> fan-out dos planos (`fanout_b3d.py`) -> Freerouting (`fr_b3d.py`, solto, depois `d1`) -> limpeza (`pos_b3d.py`) -> roteador proprio com R_NECK=1. Arquivo: `kicad/slim_principal_b3d_parcial.kicad_pcb` (+ .kicad_pro, .kicad_dru). Os intermediarios (`kicad/b3b/`) nao sao versionados e o Freerouting nao e deterministico.

| execucao | erros | avisos | abertas |
|---|---|---|---|
| s0 (como antes) | 10 | 63 | 92 |
| s1 sem areas, keepout do BGA | 38 | 39 | 52 |
| s2 sem areas nem keepout | 122 | 40 | 28 |
| a1 / a2 / a3 / a4 (40 passes) | 148 / 33 / 184 / 186 | 34 / 37 / 12 / 12 | 19 / 51 / 15 / 15 |
| b1 / b3 (solto) | 16 / 32 | 45 / 27 | 25 / 20 |
| c1 / c3 / c4 (pre fan-out fino) | 139 / 132 / 165 | 39 / 27 / 30 | 18 / 24 / 24 |
| b1 + proprio | 8 | 32 | 16 |
| **d1 + proprio (escolhida)** | **6** | **32** | **16** |

**Placa escolhida** (DRC com `DRU_C=1`, paridade 0): 381 vias, 2226 trilhas. Erros: 1 clearance (PSWITCH x via GND), 2 hole_clearance (OUT_R2), 3 track_width (VDD_SOC, PSWITCH x2). Avisos: 19 trilhas e 13 vias soltas. Abertas: I2C_SCL (2), GND (U301.21), VDD_SNVS_IN, PGOOD_N, VOL_ADC, OUT_R2, LED_R, BB_L2, AUD_MCLK, NVCC_PLL, I2S_BCLK, I2S_TX, VBAT_S, BL_TDI, POR_B. Nao aceita.

**USB, medida no cobre** (`medida_b3b.py`): bola->U201 D+ 70,43 / D- 71,52 mm; bola->J201 A 84,52 / 86,12; B 81,10 / 87,12. O "88,157 = 88,157" do gerador nao e o caminho ate cada pad. Falta igualar (1,1 a 1,6 mm no caminho principal).

Imagens: `img_b3d/`. 6 camadas: suspenso, nada feito.
