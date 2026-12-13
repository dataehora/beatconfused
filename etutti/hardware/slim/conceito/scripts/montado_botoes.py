"""eTutti Slim C9 / K2: instrument fully assembled WITH the 32 buttons and the note names (same camera as the assembly pictures).

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/conceito/scripts/montado_botoes.py

Scene: case/cena_k2.py (fit-check positions: shell, tray, board, knobs, button heads at rest).  Writes case/renders/c9_montado_botoes.png.  Exits non-zero if not written.
(Until C8 this read case/montagem/conjunto.glb with trimesh; the C8 picture is conceito/img/montado_com_botoes_iso.png.)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SLIM = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path[:0] = [os.path.join(SLIM, "case"), SLIM]
import cena_k2 as S  # noqa: E402
import montagem as M  # noqa: E402
import verificacao as V  # noqa: E402


def main():
    T0 = V.inicio()
    meshes = [(m, col, 1.0, it["nome"]) for it in S.build() for m, col in it["partes"]]
    M.shot(meshes, "c9_montado_botoes", [(-175, -150, 165), (30, 28, 8), (0, 0, 1)], size=(2200, 1300), scale="fit", labels=S.labels(), keys=True, font=19)
    V.exige([os.path.join(SLIM, "case", "renders", "c9_montado_botoes.png")], T0, "montado_botoes")


if __name__ == "__main__":
    main()
