"""Liebling V1: renders 3D básicos com fundo claro e acabamentos ENIG (máscara preta fosca, cobre dourado), com sombra suave.

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" minimic/pcb/render_claro.py [v1]

kicad-cli renderiza com --use-board-stackup-colors em fundo transparente; o Pillow assenta o resultado num fundo claro com
degradê e uma sombra desfocada (a partir do canal alfa). Escreve build/<v>_claro_cima.png, _baixo, _perspectiva, _perspectiva_baixo.
"""
import os
import subprocess
import sys

from PIL import Image, ImageChops, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
K = "C:/Program Files/KiCad/10.0/bin/kicad-cli.exe"


def claro(im):
    w, h = im.size
    bg = Image.new("RGB", (w, h), (244, 244, 241))
    # degradê vertical suave
    top, bot = (250, 250, 248), (228, 229, 226)
    px = bg.load()
    for y in range(h):
        t = y / max(1, h - 1)
        c = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
        for x in range(w):
            px[x, y] = c
    bg = bg.convert("RGBA")
    a = im.split()[3]
    sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    shadow = Image.new("RGBA", (w, h), (30, 30, 34, 255))
    sh.paste(shadow, (int(w * 0.012), int(h * 0.03)), a)
    sh = sh.filter(ImageFilter.GaussianBlur(max(6, w // 150)))
    sh.putalpha(sh.split()[3].point(lambda v: int(v * 0.35)))
    bg.alpha_composite(sh)
    bg.alpha_composite(im)
    return bg.convert("RGB")


def render(board, out, args):
    tmp = out + ".tmp.png"
    cmd = [K, "pcb", "render", "--quality", "high", "--background", "transparent", "--use-board-stackup-colors",
           "-o", tmp] + args + [board]
    subprocess.run(cmd, check=True, capture_output=True)
    claro(Image.open(tmp).convert("RGBA")).save(out)
    os.remove(tmp)
    print(out)


def main(tag="v1"):
    b = os.path.join(HERE, "build")
    # "v1_arte" = cópia só para render, com a arte do D5 (marca em ENIG, serigrafia), gerada por aplica_arte_render.py
    board = os.path.join(b if tag.endswith("_arte") else os.path.join(HERE, "kicad"), "liebling_%s.kicad_pcb" % tag)
    render(board, os.path.join(b, "%s_claro_cima.png" % tag), ["--side", "top", "--width", "2400", "--height", "900"])
    render(board, os.path.join(b, "%s_claro_baixo.png" % tag), ["--side", "bottom", "--width", "2400", "--height", "900"])
    render(board, os.path.join(b, "%s_claro_perspectiva.png" % tag), ["--perspective", "--rotate", "-50,0,25", "--width", "2400", "--height", "1500"])
    render(board, os.path.join(b, "%s_claro_perspectiva_baixo.png" % tag),
           ["--perspective", "--side", "bottom", "--rotate", "-50,0,-25", "--width", "2400", "--height", "1500"])


if __name__ == "__main__":
    main(*sys.argv[1:2])
