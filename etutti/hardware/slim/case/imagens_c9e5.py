"""eTutti Slim (C9 step 5): the pictures of the fit check: the K2 assembly seen through the shell, a section through row 4 (FFC cable, pot pins) and one along the left wall
(USB-C, headphone).  Uses fit_check's own items.

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/case/imagens_c9e5.py    -> case/renders/c9e5_*.png
"""
import os
import sys

import pyvista as pv

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..")))
import case as C  # noqa: E402
import fit_check as F  # noqa: E402
import layout_slim as L  # noqa: E402
import verificacao as V  # noqa: E402

REN = os.path.join(HERE, "renders")
COL = {"casca": "#efe6d2", "bandeja": "#b9b4a8", "placa": "#1f6b4a", "bateria": "#c7a46a", "switch": "#cfd8cf", "knob": "#222222", "pe": "#333333"}


def color(it):
    if it.group.startswith("cabo"):
        return "#e8a020"
    if it.name.startswith("regua"):
        return "#3f8f4f"
    if it.name.startswith("grade"):
        return "#8a743f"
    if it.group == "botao":
        return "#e4ddc8"
    if it.group == "placa_pecas":
        return "#c03030" if it.name in ("J201", "J301", "D401", "RV401") else "#555a66"
    return COL.get(it.group, "#9aa0a6")


def shot(items, name, cam, scale, size, origin=None, normal=None, ghost=(), title=""):
    pl = pv.Plotter(off_screen=True, window_size=size)
    pl.set_background("white")
    for it in items:
        if it.group in ("botao_apertado", "knob_apertado"):
            continue
        m = it.mesh
        if origin is not None:
            m = m.clip(normal=normal, origin=origin)
        if not m.n_cells:
            continue
        pl.add_mesh(m, color=color(it), opacity=0.13 if it.name in ghost else 1.0, show_edges=False, smooth_shading=False)
    pl.camera.position, pl.camera.focal_point, pl.camera.up = cam
    pl.camera.parallel_projection = True
    pl.camera.parallel_scale = scale
    pl.add_text(title, font_size=10, color="black")
    p = os.path.join(REN, name + ".png")
    pl.screenshot(p)
    pl.close()
    return p


def main():
    T0 = V.inicio()
    items = F.build_items()
    out = [shot(items, "c9e5_casca_transparente", [(23, 26, 400), (23, 26, 0), (0, 1, 0)], 58, (2000, 800), ghost=("casca",) + tuple("botao%02d" % (i + 1) for i in range(32)),
                title="K2 visto de cima, casca e botoes transparentes"),
           shot(items, "c9e5_corte_fileira4", [(-45, -300, 14), (-45, L.ROW_Y[3], 14), (0, 0, 1)], 17, (2000, 700), origin=(0, L.ROW_Y[3], 0), normal=(0, -1, 0),
                title="corte y = fileira 4: knob e potenciometro, cabo FFC (laranja), regua"),
           shot(items, "c9e5_corte_fileira1", [(-45, -300, 12), (-45, L.ROW_Y[0], 12), (0, 0, 1)], 17, (2000, 700), origin=(0, L.ROW_Y[0], 0), normal=(0, -1, 0),
                title="corte y = fileira 1: cabo FFC no rebaixo do piso"),
           shot(items, "c9e5_parede_esquerda", [(-400, 49.5, 12), (-90, 49.5, 12), (0, 0, 1)], 24, (1600, 800), title="parede esquerda: fone, USB-C, LED (de tras para a frente: LED, USB-C, fone)")]
    V.exige(out, T0, "imagens_c9e5")


if __name__ == "__main__":
    main()
