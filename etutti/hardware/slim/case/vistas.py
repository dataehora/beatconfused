"""eTutti Slim: floor plan and isometric views of the assembled instrument (with the lid) and without the lid (all components). CadQuery + PyVista.

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/case/vistas.py planta|iso
    -> case/renders/vista_planta_montada.png, vista_planta_sem_tampa.png  (planta)
       case/renders/vista_iso_montada.png, vista_iso_sem_tampa.png        (iso)
Run first: case.py (case/out/base.stl, tampo.stl). Reuses montagem.build_groups() (the same models as the assembly sequence), so what is drawn is what the assembly manual builds.
"""
import os
import sys

import pyvista as pv

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..")))
import cena_principal as CP  # noqa: E402
import cena_regua as CR  # noqa: E402
import montagem as MO  # noqa: E402
import verificacao as V  # noqa: E402

T0 = V.inicio()
MODO = sys.argv[1] if len(sys.argv) > 1 else ""
if MODO not in ("planta", "iso"):
    V.falha("uso: vistas.py planta|iso")
V.forcar("vistas")

G, _ = MO.build_groups()
allm = CP.build()
knobs = [m for m in allm if m[3] in ("knob_registros", "knob_volume")]
lid = [m for m in allm if m[3] == "tampo"]
if not lid or not knobs:
    V.falha("tampo ou knobs nao encontrados na cena principal")
ring = [m for m in allm if m[3] == "luz_led"]
sem_tampa = MO.scene_upto(G, 7) + knobs
heads = [m for m in G[9] if m[3].startswith('botao')]
montada = [G[1][0]] + lid + ring + G[7] + heads + knobs   # tray (first of step 1), shell, key switches, the 32 button heads (R25SL item 8), knobs
b = G[1][0][0].bounds
cx, cy = (b[0] + b[1]) / 2, (b[2] + b[3]) / 2
larg, prof = b[1] - b[0], b[3] - b[2]
print("caixa %.1f x %.1f mm, centro %.1f %.1f" % (larg, prof, cx, cy))


def foto(meshes, nome, cam, size, scale=None):
    pl = pv.Plotter(off_screen=True, window_size=size)
    pl.set_background("white")
    for m, col, op, nm in meshes:
        pl.add_mesh(m, color=col, opacity=op, smooth_shading=False, show_edges=False)
    pl.camera_position = cam
    if not scale:
        pl.reset_camera()                          # C8: fit the whole case in the isometric views (it was cut off at the bottom)
        pl.camera.zoom(1.35)
    if scale:
        pl.camera.parallel_projection = True
        pl.camera.parallel_scale = scale
    path = os.path.join(CR.REN, nome + ".png")
    pl.show(screenshot=path)
    pl.close()
    print("gravado", path)
    return path


saidas = []
if MODO == "planta":
    top = [(cx, cy, 400), (cx, cy, 0), (0, 1, 0)]
    sz = (2600, 1000)
    saidas.append(foto(montada, "vista_planta_montada", top, sz, scale=prof / 2 + 6))
    saidas.append(foto(sem_tampa, "vista_planta_sem_tampa", top, sz, scale=prof / 2 + 6))
else:
    iso = [(cx - 175, cy - 150, 165), (cx, cy, 8), (0, 0, 1)]
    saidas.append(foto(montada, "vista_iso_montada", iso, (1900, 1000)))
    saidas.append(foto(sem_tampa, "vista_iso_sem_tampa", iso, (1900, 1000)))
V.exige(saidas, T0, "vistas")
