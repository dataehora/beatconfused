"""eTutti Slim C5: pictures of the battery connection (J202 + PHR-2 pigtail + splices), plug out, plug in, sections and the whole run.  CadQuery venv python.
    -> case/renders/c5_bateria_{encaixada,fora,corte_conector,corte_percurso,percurso,percurso_casca}.png"""
import os
import sys

import numpy as np
import pyvista as pv

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import case as C  # noqa: E402
import cena_principal as CP  # noqa: E402
import verificacao as V  # noqa: E402

NAMES = ("c5_bateria_encaixada", "c5_bateria_fora", "c5_bateria_corte_conector", "c5_bateria_corte_percurso", "c5_bateria_percurso", "c5_bateria_percurso_casca")


def shot(meshes, name, cam, size=(1600, 1100), scale=None, labels=(), clip=None, title=""):
    pl = pv.Plotter(off_screen=True, window_size=size)
    pl.set_background("white")
    for m, col, op, nm in meshes:
        if clip:
            m = m.triangulate().clip(normal=clip[0], origin=clip[1], invert=True)
            if not m.n_points:
                continue
        pl.add_mesh(m, color=col, opacity=op)
        if nm in ("J202", "plugue_bateria", "placa", "base", "tampo"):
            e = m.extract_feature_edges(40)
            if e.n_points:
                pl.add_mesh(e, color="#33302a", line_width=1)
    if labels:
        pl.add_point_labels(np.array([p for p, _ in labels], float), [t for _, t in labels], font_size=20, text_color="black", shape_color="white", shape_opacity=0.85,
                            always_visible=True, point_size=8, point_color="#c43c00")
    if title:
        pl.add_text(title, font_size=11, color="black")
    pl.camera_position = cam
    if scale:
        pl.camera.parallel_projection = True
        pl.camera.parallel_scale = scale
    pl.show(screenshot=os.path.join(CP.REN, name + ".png"))
    pl.close()


def main():
    T0 = V.inicio()
    allm = CP.build()
    hide = {"tampo", "knob_registros", "knob_volume", "luz_led", "anel_led", "eixo", "ks33d", "ferragem"} | {"regua%d" % r for r in range(4)} | {"grade%d" % r for r in range(4)}
    ruler_refs = set(CP.CR.POS["pecas"].keys())
    open_ = [m for m in allm if m[3] not in hide and m[3] not in ruler_refs and not m[3].startswith("ks_")]
    lid = [m for m in allm if m[3] == "tampo"]
    V.forcar("ligacao_bateria_c5")
    c = (-69.5, 55.0, 12.0)
    cam = [(-30.0, 100.0, 62.0), c, (0, 0, 1)]
    shot(open_, NAMES[0], cam, scale=13, title="Plugue PHR-2 encaixado no J202 (B2B-PH-K-S), placa parafusada, casca fora",
         labels=[((-70.0, 57.7, 16.2), "plugue PHR-2"), ((-73.0, 57.7, 9.5), "header J202"), ((-66.05, 47.0, 9.4), "- (preto)"), ((-67.5, 44.0, 9.4), "+ (vermelho)")])
    out_ = [m for m in open_ if m[3] != "plugue_bateria" and not m[3].startswith("fio_") and not m[3].startswith("termo")] + CP.wires(plug_lift=6.0)
    shot(out_, NAMES[1], [(-30.0, 100.0, 62.0), (-69.5, 55.0, 15.0), (0, 0, 1)], scale=15, title="Plugue fora (puxado 6 mm para cima): pinos, trava e polaridade",
         labels=[((-71.0, 57.7, 12.0), "pino 1 = +")])
    full = open_ + lid
    shot(full, NAMES[2], [(-70.0, -120.0, 13.0), (-70.0, 57.7, 13.0), (0, 0, 1)], clip=((0, -1, 0), (0, 57.7, 0)), scale=12,
         title="Corte em y = 57,7 (pelo conector): placa z 6,8-8,0; header ate 14,0; plugue ate 16,0; fio ate 18,65; casca por baixo 22,15",
         labels=[((-70.0, 57.7, 16.0), "plugue 16,0"), ((-70.0, 57.7, 22.4), "casca 22,15"), ((-71.0, 57.7, 4.6), "ponta do pino 4,5 (piso 1,6)")])
    shot(full, NAMES[3], [(-200.0, 40.0, 13.0), (-67.5, 40.0, 13.0), (0, 0, 1)], clip=((-1, 0, 0), (-67.5, 0, 0)), scale=18,
         title="Corte em x = -67,5 (ao longo do fio +): bateria, parede da baia, borda da placa, subida ate o plugue")
    shot(open_, NAMES[4], [(-55.0, -45.0, 150.0), (-76.0, 34.0, 6.0), (0, 1, 0)], scale=33, title="Percurso: bateria -> emendas com termoencolhivel -> sobre a parede da baia -> sobre a placa -> J202",
         labels=[((-84.0, 10.0, 10.0), "bateria LP803040"), ((-76.0, 31.2, 11.8), "emendas"), ((-70.0, 57.7, 16.5), "J202 + plugue")])
    shot([m for m in open_] + [(m, col, 0.25, nm) for m, col, op, nm in lid], NAMES[5], [(-190.0, -90.0, 120.0), (-70.0, 38.0, 9.0), (0, 0, 1)], scale=42,
         title="O mesmo com a casca (transparente) fechada por cima")
    V.exige([os.path.join(CP.REN, n + ".png") for n in NAMES], T0, "ligacao_bateria_c5")


if __name__ == "__main__":
    main()
