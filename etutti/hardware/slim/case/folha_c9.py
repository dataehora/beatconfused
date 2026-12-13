"""eTutti Slim C9: the assembly sheet (c9_montagem_folha.png) from montagem.py's images, with the step texts.
    python etutti/hardware/slim/case/folha_c9.py   (CadQuery venv, PIL)"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import verificacao as V  # noqa: E402

R = os.path.join(HERE, "renders")
STEPS = [("p1_iso", "1. Bandeja com as 8 porcas M2 nos bolsos."),
         ("p2b_casa", "2a. Bancada: soldar J301, D401, RV401, SW401 e J202 (laranja), por cima."),
         ("p2a_antes", "2b. Bancada, por baixo: módulo MicroMod no J101..."),
         ("p2a_depois", "...e 1 parafuso M2,5 no espaçador H101."),
         ("p2_iso", "2. Bateria no rebaixo, placa nos pilares (4 M2 x 5), plugue no J202."),
         ("p3_iso", "3. Régua 1: cabo FFC 30 mm nas duas pontas, régua, 2 M2 x 6."),
         ("p4_iso", "4. Régua 2."), ("p5_iso", "5. Régua 3."), ("p6_iso", "6. Régua 4."),
         ("p7_iso", "7. Os 32 switches KS-33D (nomes das notas)."),
         ("p8_iso", "8. A casca desce na vertical; 6 M2 por baixo e 17 pés."),
         ("p9_iso", "9. As 32 cabeças de botão e os 2 knobs.")]
T0 = V.inicio()
W, H, HEAD = 1100, 700, 46
out = Image.new("RGB", (W * 2, (H + HEAD) * 6), "white")
d = ImageDraw.Draw(out)
f = ImageFont.truetype("arialbd.ttf", 30)
for i, (n, t) in enumerate(STEPS):
    im = Image.open(os.path.join(R, "c9_montagem_%s.png" % n)).convert("RGB")
    im.thumbnail((W, H))
    x, y = (i % 2) * W, (i // 2) * (H + HEAD)
    out.paste(im, (x + (W - im.width) // 2, y + HEAD))
    d.text((x + 20, y + 10), t, fill="black", font=f)
    d.rectangle([x, y, x + W - 1, y + H + HEAD - 1], outline=(190, 190, 190))
png = os.path.join(R, "c9_montagem_folha.png")
V.forcar("folha_c9")
out.save(png)
V.exige([png], T0, "folha_c9")
