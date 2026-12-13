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
         ("p2a_solda", "2a. Soldar em casa: H101 (por baixo) e as laranjas."),
         ("p2b_modulo_antes", "2b. Por baixo: módulo MicroMod no J101..."),
         ("p2b_modulo_depois", "...e 1 parafuso M2,5 no espaçador H101."),
         ("p2c_cabos", "2c. Ligar e travar os 4 cabos FFC em J601..J604."),
         ("p2_iso", "2d. Bateria; placa + cabos, 4 M2 x 5; plugue no J202."),
         ("p3a_ligar", "3a. Régua 1 em pé: cabo no J1 (embaixo) e travar."),
         ("p3_iso", "3b. Régua nas guias, grade, espaçadores, 2 M2 x 6."),
         ("p4_iso", "4. Régua 2 (como 3a e 3b)."), ("p5_iso", "5. Régua 3."), ("p6_iso", "6. Régua 4."),
         ("p7_iso", "7. Os 32 switches KS-33D (nomes das notas)."),
         ("p8_iso", "8. A casca desce na vertical; 6 M2 por baixo e 17 pés."),
         ("p9_iso", "9. As 32 cabeças de botão e os 2 knobs.")]
NOTES = ["ANTES DE SOLDAR (2a), ver fornecimento/EM_CASA.md:",
         "D401: dobrar as 3 pernas 90 graus para baixo, 2,0 mm atrás da aba (pino 1 = verde, com ponto e G); frente rente à parede esquerda.",
         "RV401: depois de soldado, cortar os terminais da chave a no máximo 0,7 mm sob a placa - SOMENTE com o OK do J (margem do cabo da fileira 4).",
         "H101: espaçador SMD soldado em casa na face de baixo (não vem da JLC), antes do módulo.",
         "Os cabos entram nos J60x ANTES da placa ir para a bandeja: depois de parafusada, eles ficam sob a placa e fora de alcance."]
T0 = V.inicio()
W, H, HEAD = 1100, 700, 46
ROWS = (len(STEPS) + 1) // 2
FOOT = 60 + 44 * len(NOTES)
out = Image.new("RGB", (W * 2, (H + HEAD) * ROWS + FOOT), "white")
d = ImageDraw.Draw(out)
f = ImageFont.truetype("arialbd.ttf", 30)
for i, (n, t) in enumerate(STEPS):
    im = Image.open(os.path.join(R, "c9_montagem_%s.png" % n)).convert("RGB")
    im.thumbnail((W, H))
    x, y = (i % 2) * W, (i // 2) * (H + HEAD)
    out.paste(im, (x + (W - im.width) // 2, y + HEAD))
    d.text((x + 20, y + 10), t, fill="black", font=f)
    d.rectangle([x, y, x + W - 1, y + H + HEAD - 1], outline=(190, 190, 190))
fn = ImageFont.truetype("arial.ttf", 28)
for k, t in enumerate(NOTES):
    d.text((20, (H + HEAD) * ROWS + 30 + 44 * k), t, fill="black", font=f if k == 0 else fn)
png = os.path.join(R, "c9_montagem_folha.png")
V.forcar("folha_c9")
out.save(png)
V.exige([png], T0, "folha_c9")
