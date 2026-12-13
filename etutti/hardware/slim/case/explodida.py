"""C9 step 6 (K2): exploded view with every part as it arrives home (the boards with the SMD parts JLC fits are ONE piece each), numbered as in COMPRAS.md / compras.csv.
The scene is cena_k2.py's.  Line 25 (the light pipe) left the project with K2.
    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/case/explodida.py -> case/renders/c9_explodida.png, case/out/explodida.json"""
import json
import os
import sys

import numpy as np
import pyvista as pv
import vtk
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SL = os.path.dirname(HERE)
sys.path[:0] = [HERE, SL]
import cena_k2 as S  # noqa: E402
import verificacao as V  # noqa: E402

# number: (legend, quantity in the instrument, vertical offset in mm)
ITEMS = {1: ("Placa principal com os SMD (JLC)", 1, 0), 2: ("Régua R8 com os SMD (JLC)", 4, 46), 3: ("Grade FR-4", 4, 66), 4: ("Espaçador SMD do módulo (H101)", 1, -14),
         5: ("Chave de registros (SW401)", 1, 24), 6: ("Fone 3,5 mm (J301)", 1, 20), 7: ("LED lateral 3 mm (D401, calculado)", 1, 14), 8: ("Potenciômetro de volume (RV401)", 1, 24),
         9: ("Módulo MicroMod Teensy", 1, -28), 10: ("Bateria", 1, -22), 11: ("Switch KS-33D", 32, 96), 12: ("Casca", 1, 132), 13: ("Bandeja", 1, -62),
         14: ("Espaçador impresso da régua", 8, 56), 15: ("Cabeça de botão", 32, 178), 16: ("Knob", 2, 182), 17: ("Parafuso M2,5 Torx T8 (módulo)", 1, -44),
         18: ("Parafuso M2 x 8 escareado", 5, -84), 19: ("Parafuso M2 x 14 escareado", 1, -84), 20: ("Parafuso M2 x 5 (placa)", 4, 36), 21: ("Parafuso M2 x 6 (réguas)", 8, 82),
         22: ("Porca M2", 8, -40), 23: ("Pé de silicone D8 x 2", 17, -104), 24: ("Cabo FFC 8 vias x 30 mm (Molex, calculado)", 4, 28),
         26: ("Conector da bateria J202 (JST PH)", 1, 30), 27: ("Rabicho com plugue PHR-2 (fios desenhados)", 1, 52)}
XY = {9: (45, -45), 17: (-5, -85), 4: (45, -45), 10: (-45, 0), 27: (-62, 0), 26: (-10, 20), 7: (-25, 10), 6: (-25, -5)}   # sideways offsets so that nothing small hides behind the battery
# where the balloon's leader should point when a group is spread out: pick the member nearest to this x
PICK_X = {2: 120, 3: 100, 11: 140, 14: 20, 15: 60, 20: -50, 21: 150, 22: 20, 23: 60, 24: -35, 18: 60}


def parts():
    """(item number, mesh, colour) of every mesh"""
    return [(it["item"], m, col) for it in S.build() for m, col in it["partes"]]


def main():
    T0 = V.inicio()
    P = parts()
    missing = sorted(set(ITEMS) - {p[0] for p in P})
    if missing:
        V.falha("itens sem peca na vista: %s" % missing)
    moved = [(n, m.translate((*XY.get(n, (0, 0)), ITEMS[n][2] * 1.25), inplace=False), c) for n, m, c in P]
    W, H = 2300, 2300
    pl = pv.Plotter(off_screen=True, window_size=(W, H))
    pl.set_background("white")
    for n, m, c in moved:
        pl.add_mesh(m, color=c)
    pl.camera_position = [(-420, -620, 330), (20, 28, 40), (0, 0, 1)]
    pl.camera.parallel_projection = True
    pl.reset_camera()
    pl.camera.zoom(1.15)
    img = pl.screenshot(return_img=True)
    co = vtk.vtkCoordinate()
    co.SetCoordinateSystemToWorld()

    def disp(p):
        co.SetValue(*[float(v) for v in p])
        x, y = co.GetComputedDisplayValue(pl.renderer)
        return x, H - y

    anchors = {}
    for n in ITEMS:
        ms = [m for k, m, c in moved if k == n]
        cand = [np.array(m.center) for m in ms]
        if n == 23:                                      # the feet are one mesh: point at one real foot
            pts = np.array(ms[0].points)
            cand = [pts[np.argmin(np.hypot(pts[:, 0] - PICK_X[23], pts[:, 1] + 13))]]
        if n == 1:
            board = max(ms, key=lambda m: m.bounds[1] - m.bounds[0])
            c = np.array(board.center)
        elif n in PICK_X:
            c = min(cand, key=lambda q: abs(q[0] - PICK_X[n]) + 0.01 * abs(q[1]))
        else:
            c = max(ms, key=lambda m: m.n_points).center if len(ms) > 1 else cand[0]
        anchors[n] = disp(c)
    notes_px = [(disp(p), n) for p, n in S.labels(offset=(0, 0, ITEMS[15][2] * 1.25))]
    pl.close()
    LEG = 840
    out = Image.new("RGB", (W + LEG, H), "white")
    out.paste(Image.fromarray(img), (0, 0))
    d = ImageDraw.Draw(out)
    f = ImageFont.truetype("arial.ttf", 30)
    fb = ImageFont.truetype("arialbd.ttf", 28)
    ft = ImageFont.truetype("arialbd.ttf", 40)
    cx = float(np.mean([a[0] for a in anchors.values()]))
    for side in (-1, 1):
        ns = sorted((n for n in anchors if (anchors[n][0] >= cx) == (side > 0)), key=lambda n: anchors[n][1])
        y_prev = 40
        ys = []
        for n in ns:
            y = max(anchors[n][1], y_prev + 62)
            ys.append(y)
            y_prev = y
        over = max(0, (ys[-1] if ys else 0) - (H - 50))
        for n, y in zip(ns, ys):
            bx = 70 if side < 0 else W - 70
            by = y - over
            ax, ay = anchors[n]
            d.line([(bx, by), (ax, ay)], fill=(110, 110, 110), width=2)
            d.ellipse([ax - 6, ay - 6, ax + 6, ay + 6], fill=(200, 60, 0))
            d.ellipse([bx - 28, by - 28, bx + 28, by + 28], fill="white", outline=(0, 0, 0), width=3)
            d.text((bx, by), str(n), fill="black", font=fb, anchor="mm")
    d.text((W + 20, 40), "eTutti Slim · vista explodida (C9, K2)", fill="black", font=ft)
    d.text((W + 20, 100), "número = linha de COMPRAS.md", fill=(80, 80, 80), font=f)
    for i, n in enumerate(sorted(ITEMS)):
        d.text((W + 20, 170 + i * 66), "%2d  %s  (×%d)" % (n, ITEMS[n][0], ITEMS[n][1]), fill="black", font=f)
    d.text((W + 20, 170 + 27 * 66), "Fora do desenho: chaves, termoencolhível, solda,", fill=(80, 80, 80), font=f)
    d.text((W + 20, 210 + 27 * 66), "fluxo, adesivo, tinta.", fill=(80, 80, 80), font=f)
    d.text((W + 20, 250 + 27 * 66), "25 (guia de luz) saiu no K2; 28 = autoatarraxante", fill=(80, 80, 80), font=f)
    d.text((W + 20, 290 + 27 * 66), "de reserva (no lugar do 18).", fill=(80, 80, 80), font=f)
    fn = ImageFont.truetype("arialbd.ttf", 17)
    for (px, py), note in notes_px:                                            # note names on the lifted button heads
        black = "#" in note
        d.text((px, py), note, fill="white" if black else "black", font=fn, anchor="mm")
    png = os.path.join(os.path.join(HERE, "renders"), "c9_explodida.png")
    V.forcar("explodida")
    out.save(png)
    js = os.path.join(os.path.join(HERE, "out"), "explodida.json")
    json.dump({"itens": len(ITEMS), "pecas_no_instrumento": sum(q for _, q, _ in ITEMS.values()), "legenda": {n: ITEMS[n][:2] for n in ITEMS}}, open(js, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("itens:", len(ITEMS), "pecas:", sum(q for _, q, _ in ITEMS.values()))
    V.exige([png, js], T0, "explodida")


if __name__ == "__main__":
    main()
