
## B3e (6 dez 2026, R38SL 8.28): FECHOU (0 erros, 0 avisos, 0 abertas, paridade 0)

Placa final: `kicad/slim_principal_roteada.kicad_pcb` (+ .kicad_pro/.kicad_dru). Aceite: `aceite_b3e.py` -> `build/drc_aceite_b3e.json` (06/12/2026 23:58:40). 2551 trilhas, 457 vias, 3487 mm; 130/130 pecas no lugar; travados IGUAIS; nenhuma via em pad SMD fora as 4 termicas do U301.

**USB** (`usb_b3e.py`, `medida_b3e.py`, referencia `kicad/ref_b3e.*`): bola -> U201 69,486 / 69,405; U201 interno 2,278 / 2,275; ate J201 A 18,620 / 18,622; B 15,600 / 15,602; 91,2 ohm calculados.

**Espaco** (`move_b3e.py`, uma peca por vez): R301, R302, C306, C207, C209.

**Alternativas** (abertas / erros / avisos / vias / tempo): entrada B3d 16/6/32/381; Freerouting 2.6.0 14/7/37/370/788 s; Freerouting anterior 25/5/32/367/719 s; Freerouting 2.6.0 + fan-out: interrompida aos 76 min sem resultado; KiCadRoutingTools sem rip 8/9/7/434/~250 s; com rip 9/8/8/501/314 s; laco rasga-refaz (`laco_b3e.py`) 4/0/10/448/~2 min; + pontes de plano (`ponte_b3e.py`), KRT no +3V3 e limpeza (`pontas_b3e.py`) 0/0/0/453.

**Vias em pad.** Essa placa 0/0/0 tinha 17 vias sobre pads SMD (6 em bolas do BGA), que o DRC nao acusa. Retiradas: 11 deslocadas ao lado (`move_vip_b3e.py`), 3 por reroteio de uma via por vez (`um_vip_b3e.py`), G12 e U102.7 pelo roteador local com rip-up (`local_vip_b3e.py`, `rr_vip_b3e.py`, `fim_b3e.py`), U204.2 a mao (`u204_b3e.py`: sai 1 via de GND redundante). Duas tentativas globais (`fecha_vip_b3e.py`) nao convergiram.

**Reprodutibilidade.** A cadeia passou por execucoes intermediarias manuais, nem todas pelo `rodar_verificado.py`, e usa roteadores nao deterministicos: o arquivo versionado e a fonte; aceite, medida, travados e check_placa foram pelo verificador.

**Pesquisa:** Freerouting 2.6.0 (https://github.com/freerouting/freerouting/releases/tag/v2.6.0, https://github.com/freerouting/freerouting/pull/1078); KiCadRoutingTools (https://github.com/atomic14/KiCadRoutingTools); NXP AN13592 (https://cn.nxp.com/docs/en/application-note/AN13592.pdf). Nao achei exemplo aberto do RT1062 BGA-196 em 4 camadas.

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
