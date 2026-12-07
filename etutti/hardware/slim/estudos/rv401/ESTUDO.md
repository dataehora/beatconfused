# C2 etapa 2: troca do RV401 (estudo, nada aplicado), 7 dez 2026

Pedido: potenciômetro 10 kΩ com chave de empurrar momentânea, eixo para o knob atual, que caiba sob o tampo, em distribuidor comum, com folha e STEP baixáveis.
Alturas em z do instrumento (face de cima da placa = 8,0; knob de 24,15 a 32,15).

| | PRS11R-415F-S103B1 (**recomendado**) | RK1191124001 | RK1191114001 | RK117111400C (atual) |
|---|---|---|---|---|
| Fabricante | Bourns | Alps | Alps | Alps |
| Estoque / preço (7 dez 2026) | Farnell UK 5002672: **977, £2,69**; DigiKey UK (trecho de busca, sem data): 1488, £2,42 | LCSC C470537: 339, US$ 2,80 | LCSC C402817: 0 | só corretores: ComSIT (DE) 800 pç num agregador (Findchips), preço sob consulta |
| Ciclo de vida | à venda; a Farnell marca "new product" | "normal" (LCSC) | **"stop_product"** (LCSC) | descontinuado (SPEC R43SL) |
| Chave: curso / força | 0,5 ± 0,4 mm / 600 ± 300 gf | 1,5 ± 0,5 mm / 4 ± 2 N | 0,5 / 5 ± 2 N | 0,5 mm / 6,3 N |
| Vida útil (folha) | 15 000 ciclos de giro, 20 000 da chave | não conferida | não conferida | não conferida |
| Chave: carga | 10 mA a 5 V CC | 0,1 A 5 V CC (mín. 0,1 mA) | idem | 3 A 16 V (mín. 10 mA) |
| Resistência / curva | 10 kΩ / B1 linear | 10 kΩ / 1B linear | idem | 10 kΩ / 1B linear |
| Corpo / ponta do eixo | 6,8 mm / 21,8 (z 29,8) | 5 mm / 20 (z 28,0) | idem | 6,5 mm / 26,5 (cortado a z 31,25) |
| Placa | **nada muda** (5 furos D1,0 e 2 rasgos 1,8 × 2,6 nas mesmas posições) | pegada SMD nova; ver abaixo | idem | nada |
| Case | furo do tampo igual (bucha M7, topo z 21,8, 0,35 abaixo do tampo) | rebaixo/knob mudam | | |
| Knob | rebaixo redondo 0,35 → 0,65 mm; eixo **não se corta**; chato no knob 5,0 mm (hoje 6,75) | chato 3,85 mm; com 1,5 de curso o knob bate 0,4 mm no rebaixo do tampo | | |
| STEP / folha | EasyEDA C17371045 (local); folha bourns.com/docs/Product-Datasheets/prs11r.pdf | EasyEDA C470537 (local); folha LCSC | folha LCSC | sem STEP |

**RK1191124001 na placa atual** (mesma posição e giro): 20 conflitos de pads/furos com trilhas e vias (I2S_BCLK, I2S_TX, AUD_MCLK, VOL_ADC, PROG, I2C_SDA, I2S_LRCLK, SETG, ARMB, VOL_W);
o furo de posição D2,1 cai em cima de um pad do **Q205** (face de baixo): **uma peça teria de se mover**; o corpo invade 0,2 mm o pátio do J301.

**Outros descartados:** Alps RK09D117000B/C e RK11K (sem chave); Bourns PTD90 (sem chave); PRS11S (SMD, a versão 10 k aparece como obsoleta); PRS11R-420F-S103B1 (não achado em estoque);
PRS11R-425F-S103B1 e -225F (eixo 25 mm: sobraria 1,45 mm de chato depois do corte; o 225F é de eixo deitado).

**Manter o RK117111400C (corretor):** quem: ComSIT e semelhantes; quantidade: 2 usados + 1 reserva (o mínimo do corretor não é conhecido); riscos: origem e idade sem garantia,
preço e prazo desconhecidos, sem reposição para um produto, sem STEP (o modelo continuaria aproximado). Nada foi cotado.

**Corrente da chave (vale para qualquer escolha):** o esquema diz que R286 (220 Ω) dá 13,6–19 mA de "contato molhado", mas não há esse caminho: depois da chave só há R287 (1 MΩ), C260 e portas.
Em regime passam ~4 µA; os 19 mA são só o pico de carga das portas (~2 µs; o C260 está em série com 1 MΩ). Para o PRS11R (10 mA máx.) trocar R286 para 470 Ω (pico 9 mA; só o valor na BOM, mesmo 0402) é opcional.
Para o RK117 (mínimo 10 mA) a nota do esquema está errada: o contato trabalha seco.

**A conferir com a peça:** sentido dos pinos 1/3 (o firmware inverte se preciso) e a orientação do chato do eixo em relação ao traço do knob.

Imagens: `planta_pe.png`, `comparacao_cortes.png`.
