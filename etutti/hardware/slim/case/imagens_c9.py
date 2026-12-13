"""eTutti Slim C9 step 6 (R55SL item 6): the K2 instrument with a TRANSPARENT shell seen from above and a TRANSLUCENT tray seen from below. CadQuery venv.
    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/case/imagens_c9.py -> case/renders/c9_{casca_transparente,bandeja_translucida}.png
The assembled instrument with its buttons is conceito/scripts/montado_botoes.py.  Scene: cena_k2.py (fit-check positions)."""
import os
import sys

import numpy as np
import pyvista as pv

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import cena_k2 as S  # noqa: E402
import layout_slim as L  # noqa: E402
import verificacao as V  # noqa: E402

REN = os.path.join(HERE, "renders")


def add(pl, items, style):
    """style(item) -> (opacity, colour or None) or None to skip"""
    for it in items:
        st = style(it)
        if st is None:
            continue
        for m, col in it["partes"]:
            pl.add_mesh(m, color=st[1] or col, opacity=st[0], smooth_shading=False)
            if it["grupo"] in ("casca", "bandeja"):
                e = m.extract_feature_edges(feature_angle=30, boundary_edges=False, non_manifold_edges=False, manifold_edges=False)
                if e.n_cells:
                    pl.add_mesh(e, color="#6b6250", line_width=1.6)


def callouts(pl, labs, size=21):
    pl.add_point_labels(np.array([p for p, _ in labs]), [t for _, t in labs], font_size=size, shape=None, text_color="black", bold=True,
                        always_visible=True, show_points=False, justification_horizontal="center", justification_vertical="center")


def shot(name, cam, pts, size, title, items, style, notes, tags):
    pl = pv.Plotter(off_screen=True, window_size=size)
    pl.set_background("white")
    add(pl, items, style)
    S.add_labels(pl, notes, size=17)
    callouts(pl, tags)
    pl.camera.position, pl.camera.focal_point, pl.camera.up = cam
    pl.camera.parallel_projection = True
    pl.camera.parallel_scale = pts
    pl.reset_camera_clipping_range()
    pl.add_text(title, font_size=12, color="black")
    p = os.path.join(REN, name + ".png")
    pl.screenshot(p)
    pl.close()
    print(name)
    return p


def main():
    T0 = V.inicio()
    items = S.build()

    def top(it):
        g, n = it["grupo"], it["nome"]
        if g == "casca":
            return (0.10, None)
        if g in ("botao", "parafuso_case", "pe", "switch"):
            return None if g != "switch" else (0.35, None)
        if g == "knob":
            return (0.25, None)
        if g == "placa":
            return (0.45, None)
        if g == "bandeja":
            return (0.30, None)
        if g.startswith("cabo"):
            return (1.0, "#e8a020")
        if n.startswith(("J201", "J301", "D401", "RV401", "SW401", "J202")):
            return (0.85 if n.startswith(("RV401", "SW401")) else 1.0, "#c03030")
        return (1.0, None)

    def bottom(it):
        g = it["grupo"]
        if g == "bandeja":
            return (0.13, None)
        if g == "casca":
            return (0.10, None)
        if g == "botao":
            return None
        if g == "pe":
            return (0.55, None)
        if g.startswith("cabo"):
            return (1.0, "#e8a020")
        return (1.0, None)

    z = 40.0
    tags_top = [((-73.9, 49.5, z), "módulo MicroMod\n(sob a placa)"), ((-84.0, 4.0, z), "bateria LP803040"), ((-108.0, 59.5, z), "LED"), ((-107.5, 49.5, z), "USB-C"),
                ((-107.5, 40.5, z), "fone"), ((-63.0, 30.0, z), "J202"), ((L.K2_X, 61.0, z), "volume"), ((L.K2_X, 2.0, z), "registros"), ((-30.0, -25.0, z), "cabos FFC 30 mm (laranja)")]
    out = [shot("c9_casca_transparente", [(21, 26, 500), (21, 26, 0), (0, 1, 0)], 61.0, (2300, 1050), "K2 por cima: casca e knobs transparentes, sem os botões (em vermelho: conectores e knobs)", items, top, S.labels(), tags_top)]
    # from below: right of the picture = the instrument's LEFT; note names at the key places, on the rulers' underside
    notes = [((k["x"], k["y"], -5.0), k["note"]) for ri in S.ENV["fileiras"] for k in ri["keys"]]
    zb = -10.0
    tags_bot = [((-73.9, 51.5, zb), "módulo MicroMod"), ((-84.0, 8.0, zb), "bateria LP803040\n(dentro do case)"), ((-108.0, 59.5, zb), "LED"), ((-106.0, 49.5, zb), "USB-C"), ((-107.0, 40.5, zb), "fone"),
                ((60.0, -25.0, zb), "17 pés de silicone (discos escuros)  |  6 parafusos M2 escareados  |  8 porcas M2 das réguas")]
    out.append(shot("c9_bandeja_translucida", [(21, 26, -500), (21, 26, 0), (0, 1, 0)], 61.0, (2300, 1050), "K2 por baixo: bandeja translúcida (a esquerda do instrumento fica à DIREITA)", items, bottom, notes, tags_bot))
    V.exige(out, T0, "imagens_c9")


if __name__ == "__main__":
    main()
