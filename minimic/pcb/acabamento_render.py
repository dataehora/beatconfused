"""Liebling V1, D6: renders claros das opcoes de acabamento (A, B, C, D) a partir de build/liebling_v1_arte<X>.kicad_pcb
(criadas por acabamento_aplica.py), reaproveitando o fundo e a sombra de render_claro.py (importado, nao alterado).

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" minimic/pcb/acabamento_render.py [A B C D]

Escreve build/arte<X>_claro_cima.png (+ _leds: LEDs acesos por sobreposicao no 2D da vista de cima), build/arte<X>_claro_perspectiva.png
e copia para ../design/img/render_acabamento_<X>_cima.png, _cima_leds.png, _perspectiva.png.
LEDs coloridos: o kicad-cli usa o modelo 3D do LED sem cor propria; a vista de cima recebe um brilho colorido por sobreposicao (Pillow)
nas posicoes dos LEDs, com o mapeamento mm -> pixel tirado da caixa alfa do render (placa 72 mm de largura). A perspectiva fica sem LEDs acesos.
"""
import json
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import render_claro as rc  # noqa: E402

K = rc.K
IMG = os.path.join(HERE, "..", "design", "img")
BUILD = os.path.join(HERE, "build")
COL = {"green": (60, 255, 110), "yellow": (255, 215, 60), "red": (255, 70, 55), "blue": (70, 150, 255), "white": (255, 255, 250)}


def kicad_render(board, tmp, args):
    subprocess.run([K, "pcb", "render", "--quality", "high", "--background", "transparent", "--use-board-stackup-colors", "-o", tmp] + args + [board], check=True, capture_output=True)
    return Image.open(tmp).convert("RGBA")


def leds_overlay(im, plug_out=12.5):
    """Acende os LEDs: mapeia mm -> pixel pela caixa alfa (x: 0 a 72 mm; y: ponta do plugue = -12,5 mm)."""
    a = im.split()[3].point(lambda v: 255 if v > 40 else 0)
    x0, y0, x1, y1 = a.getbbox()
    sx = (x1 - x0) / 72.0
    ytop_board = y1 - 22.0 * sx - 1.35 * sx   # ajuste: a caixa alfa inclui a espessura/borda da máscara (medido contra os pads dos LEDs)
    def px(x, y):
        return x0 + x * sx, ytop_board + y * sx
    meter = ["green"] * 6 + ["yellow"] * 3 + ["red"] * 2 + ["blue"]
    xs = [36.0 - 5.5 * 3.65 + 3.65 * i for i in range(12)]
    glow = Image.new("RGBA", im.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    core = Image.new("RGBA", im.size, (0, 0, 0, 0))
    cd = ImageDraw.Draw(core)
    items = [(x, 17.2, 2.0, 1.25, c) for x, c in zip(xs, meter)] + [(22.0 + 2.0 * i, 7.0, 0.8, 1.6, "white") for i in (8,)]
    for (x, y, w, h, c) in items:
        cx, cy = px(x, y)
        gd.ellipse([cx - 2.2 * sx, cy - 1.6 * sx, cx + 2.2 * sx, cy + 1.6 * sx], fill=COL[c] + (170,))
        cd.rectangle([cx - w / 2 * sx, cy - h / 2 * sx, cx + w / 2 * sx, cy + h / 2 * sx], fill=COL[c] + (255,))
    glow = glow.filter(ImageFilter.GaussianBlur(sx * 0.9))
    out = im.copy()
    out.alpha_composite(glow)
    out.alpha_composite(core.filter(ImageFilter.GaussianBlur(sx * 0.12)))
    return out


def main(opts):
    for x in opts:
        board = os.path.join(BUILD, "liebling_v1_arte%s.kicad_pcb" % x)
        tmp = os.path.join(BUILD, "tmp_arte%s.png" % x)
        top = kicad_render(board, tmp, ["--side", "top", "--width", "2400", "--height", "900"])
        out1 = os.path.join(BUILD, "arte%s_claro_cima.png" % x)
        rc.claro(top).save(out1)
        out2 = os.path.join(BUILD, "arte%s_claro_cima_leds.png" % x)
        rc.claro(leds_overlay(top)).save(out2)
        persp = kicad_render(board, tmp, ["--perspective", "--rotate", "-50,0,25", "--width", "2400", "--height", "1500"])
        out3 = os.path.join(BUILD, "arte%s_claro_perspectiva.png" % x)
        rc.claro(persp).save(out3)
        os.remove(tmp)
        for src, name in ((out1, "cima"), (out2, "cima_leds"), (out3, "perspectiva")):
            Image.open(src).save(os.path.join(IMG, "render_acabamento_%s_%s.png" % (x, name)))
        print(x, "ok")


if __name__ == "__main__":
    main(sys.argv[1:] or ["A", "B", "C", "D"])
