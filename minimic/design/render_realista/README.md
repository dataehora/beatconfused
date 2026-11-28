# Render realista do acabamento C (Chat, 28 nov 2026)

Blender 5.3 (`pip install bpy`, Cycles em CPU), sem KiCad. Saída: `../img/render_acabamento_C_cima_leds_realista.png` (2400 × 1200).

1. `python3 dump_layer.py ../../pcb/build/liebling_v1.glb layers.json`: triângulos das camadas F.SilkS/F.Mask/F.Cu do GLB da V1.
2. `python3 mapas.py ../arte_d6_C.json layers.json .`: mapas de 60 px/mm (`gold.png` = ENIG exposto, `silk.png`, `height.png`).
3. `KEY=1.2e6 EM=2.2 python3 cena.py ../../pcb/build/liebling_v1.glb . saida.png 2400 64`: placa extrudada com máscara preta fosca, ENIG
   (metálico, rugosidade 0,22 a 0,34) e serigrafia com relevo; componentes do GLB; LEDs do medidor e o branco de +24 dB acesos; softbox acima.
4. O brilho (bloom) dos LEDs é feito no Pillow só nas posições dos LEDs (ver o fim da sessão do Chat).

Rodar fora da pasta do script (o Blender importa `inspect`; nenhum arquivo aqui pode ter esse nome). Modelos 3D simplificados: o
microfone IM72D128 é uma caixa (o GLB não traz modelo detalhado).
