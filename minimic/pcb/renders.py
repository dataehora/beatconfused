"""Liebling (E4b): 3D renders (top, bottom, perspective) and STEP/GLB of a placed board, with kicad-cli.

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" minimic/pcb/renders.py v1|v2|v2_tssop

The board has the black matte mask, white silk and ENIG finish in its stackup (build_board.py writes it); kicad-cli renders with
--use-board-stackup-colors on a transparent background and Pillow lays the picture on matte black. Models: the KiCad library's, plus the
EasyEDA STEP of the TS-1187A, the GCT plug, the microphone, the RP2350A and the inductor (modelos_kicad.py). Writes
build/<v>_cima.png, <v>_baixo.png, <v>_perspectiva.png, <v>_perspectiva_baixo.png, liebling_<v>.step and .glb (when kicad-cli exports).
"""
import os
import subprocess
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
K = "C:/Program Files/KiCad/10.0/bin/kicad-cli.exe"


def render(board, out, args):
    tmp = out + ".tmp.png"
    cmd = [K, "pcb", "render", "--quality", "high", "--background", "transparent", "--use-board-stackup-colors",
           "-o", tmp] + args + [board]
    subprocess.run(cmd, check=True, capture_output=True)
    im = Image.open(tmp).convert("RGBA")
    bg = Image.new("RGBA", im.size, (14, 14, 15, 255))
    bg.alpha_composite(im)
    bg.convert("RGB").save(out)
    os.remove(tmp)


def main(tag):
    board = os.path.join(HERE, "kicad", "liebling_%s.kicad_pcb" % tag)
    b = os.path.join(HERE, "build")
    deep = tag != "v1"
    render(board, os.path.join(b, "%s_cima.png" % tag), ["--side", "top", "--width", "2400", "--height", "1100" if deep else "900"])
    render(board, os.path.join(b, "%s_baixo.png" % tag), ["--side", "bottom", "--width", "2400", "--height", "1100" if deep else "900"])
    render(board, os.path.join(b, "%s_perspectiva.png" % tag),
           ["--perspective", "--rotate", "-50,0,25", "--width", "2400", "--height", "1500"])
    render(board, os.path.join(b, "%s_perspectiva_baixo.png" % tag),
           ["--perspective", "--side", "bottom", "--rotate", "-50,0,-25", "--width", "2400", "--height", "1500"])
    for fmt in ("step", "glb"):
        out = os.path.join(b, "liebling_%s.%s" % (tag, fmt))
        r = subprocess.run([K, "pcb", "export", fmt, "--force", "--subst-models", "--include-pads", "--include-silkscreen",
                            "--include-soldermask", "-o", out, board], capture_output=True, text=True)
        print(fmt, "ok" if r.returncode == 0 else "falhou: " + (r.stdout + r.stderr)[-200:],
              os.path.getsize(out) if os.path.exists(out) else 0)


if __name__ == "__main__":
    main(sys.argv[1])
