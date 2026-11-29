# Render realista do acabamento C (Chat, 28 nov 2026)

Blender 5.3 (`pip install bpy`, Cycles em CPU), sem KiCad. Saída: `../img/render_acabamento_C_cima_leds_realista.png` (2400 × 1200).

1. `python3 dump_layer.py ../../pcb/build/liebling_v1.glb layers.json`: triângulos das camadas F.SilkS/F.Mask/F.Cu do GLB da V1.
2. `python3 mapas.py ../arte_d6_C.json layers.json .`: mapas de 60 px/mm (`gold.png` = ENIG exposto, `silk.png`, `height.png`).
3. `KEY=1.2e6 EM=2.2 python3 cena.py ../../pcb/build/liebling_v1.glb . saida.png 2400 64`: placa extrudada com máscara preta fosca, ENIG
   (metálico, rugosidade 0,22 a 0,34) e serigrafia com relevo; componentes do GLB; LEDs do medidor e o branco de +24 dB acesos; softbox acima.
4. O brilho (bloom) dos LEDs é feito no Pillow só nas posições dos LEDs (ver o fim da sessão do Chat).

Rodar fora da pasta do script (o Blender importa `inspect`; nenhum arquivo aqui pode ter esse nome). Modelos 3D simplificados: o
microfone IM72D128 é uma caixa (o GLB não traz modelo detalhado).

## Modelo real do IM72D128 (29 nov 2026)

O J forneceu o STEP da Infineon (`PG-LLGA-5-3_3D_Model.stp`, com desenhos do encapsulamento, footprint e fita). Ele **não** fica no
repositório (arquivo do fabricante; mesmo critério dos modelos da EasyEDA). `python3 step_im72.py <stp> <pasta>` (pip `cadquery-ocp-novtk`)
gera um STL por camada do próprio STEP: `soldermask` (substrato 4 × 3 × 0,25), `pins` (5 pads, porta no pad 5), `lid` (tampa até z 1,30),
`logo` e `pin1` (marcas na tampa). Porta acústica **por baixo** (furo na placa), confirmada no desenho do encapsulamento.

## R4MIC, rascunho do conceito (29 nov 2026): cápsulas cardioides e espuma

`ZONA=1 python3 mapas.py ...` tira o anel ENIG do MEMS e a serigrafia do footprint antigo e desenha o contorno ENIG chanfrado da zona do
microfone (borda interna em x = 13 e 59, chanfros de 3,5 mm ligando ao contorno da placa). `CAPS=1 FOAM=E1|E2|E3 python3 cena.py ...` troca os
IM72D128 por cápsulas Ø10 × 4,5 (Primo EM297M1Z1, modeladas pelas medidas: sem modelo 3D do fabricante) e põe espuma só na ponta esquerda:
E1 luva reta, E2 cúpula, E3 luva chanfrada que segue o contorno ENIG. `bloom.py` faz o brilho dos LEDs. Saídas: `../img/r4mic_frente_espuma_E*.png`.
