"""C4 step 7: exploded view with every part as it arrives home (the boards with the SMD parts JLC fits are ONE piece each), numbered as in COMPRAS.md / compras.csv.
    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 etutti/hardware/slim/case/explodida.py -> case/renders/c8_explodida.png, case/out/explodida.json"""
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
import montagem as M  # noqa: E402
import verificacao as V  # noqa: E402
import fios_a12 as F  # noqa: E402

# number: (legend, quantity in the instrument, vertical offset in mm)
ITEMS = {1: ("Placa principal com os SMD (JLC)", 1, 0), 2: ("Régua R8 com os SMD (JLC)", 4, 46), 3: ("Grade FR-4", 4, 66), 4: ("Espaçador SMD do módulo (H101)", 1, -14),
         5: ("Chave de registros (SW401)", 1, 24), 6: ("Fone 3,5 mm (J301)", 1, 20), 7: ("LED bicolor (D401)", 1, 14), 8: ("Potenciômetro de volume (RV401)", 1, 24),
         9: ("Módulo MicroMod Teensy", 1, -28), 10: ("Bateria", 1, -22), 11: ("Switch KS-33D", 32, 96), 12: ("Casca", 1, 132), 13: ("Bandeja", 1, -62),
         14: ("Espaçador impresso da régua", 8, 56), 15: ("Cabeça de botão", 32, 178), 16: ("Knob", 2, 182), 17: ("Parafuso M2,5 Torx T8 (módulo)", 1, -44),
         18: ("Parafuso M2 x 8 escareado", 5, -84), 19: ("Parafuso M2 x 14 escareado", 1, -84), 20: ("Parafuso M2 x 5 (placa)", 4, 36), 21: ("Parafuso M2 x 6 (réguas)", 8, 82),
         22: ("Porca M2", 8, -40), 23: ("Pé de silicone D8 x 2", 17, -104), 24: ("Cabo FFC 8 vias x 20 mm", 4, 28), 25: ("Guia de luz VCC LFB050CTP", 1, 96),
         26: ("Conector da bateria J202 (JST PH)", 1, 30), 27: ("Rabicho com plugue PHR-2 e emendas", 1, 52)}
HOME = {"J301": 6, "SW401": 5, "eixo": 5, "RV401": 8, "D401": 7, "J202": 26}
XY = {9: (45, -45), 17: (45, -45), 4: (45, -45), 10: (-45, 0), 27: (-62, 0), 26: (-10, 20)}          # sideways offsets so that the module is not hidden behind the battery
# where the balloon's leader should point when a group is spread out: pick the member nearest to this x
PICK_X = {2: 120, 3: 100, 11: 140, 14: 20, 15: 60, 20: -40, 21: 150, 22: 20, 23: 60, 24: -30, 18: 60}


def parts(names=False):
    """(item number, mesh, colour) of every mesh; names=True adds the mesh's name (used by the Blender model, C8)."""
    G, _ = M.build_groups()
    out = []
    wires = {p[0] for p in F.PATHS}
    for m, col, op, nm in G[1]:
        out.append((13 if nm == "base" else 22, m, col, nm))
    for m, col, op, nm in G[2]:
        if nm in HOME:
            n = HOME[nm]
        elif nm == "bateria":
            n = 10
        elif nm in wires or nm == "plugue_bateria" or nm.startswith("termo"):
            n = 27
        elif nm == "modulo":
            n = 9
        elif nm == "modulo_espacador":
            n = 4
        elif nm == "modulo_parafuso":
            n = 17
        elif nm == "parafuso_placa":
            n = 20
        else:
            n = 1
        out.append((n, m, col, nm))
    for r in range(4):
        for m, col, op, nm in G[3 + r]:
            if nm.startswith("grade"):
                n = 3
            elif nm.startswith("cabo"):
                n = 24
            elif nm == "ferragem":
                n = 14 if (m.bounds[5] - m.bounds[4]) < 2.0 else 21
            else:
                n = 2
            out.append((n, m, col, nm))
    out += [(11, m, col, nm) for m, col, op, nm in G[7]]
    screws = [t for t in G[8] if t[3] == "parafuso_T"]
    out += [(18, m, col, nm) for m, col, op, nm in screws[:-1]] + [(19, screws[-1][0], screws[-1][1], screws[-1][3])]
    out += [(12, m, col, nm) for m, col, op, nm in G[8] if nm == "tampo"]
    out += [(23, m, col, nm) for m, col, op, nm in G[8] if nm == "pes"]
    for m, col, op, nm in G[9]:
        out.append((15 if nm.startswith("botao") else (25 if nm == "luz_led" else 16), m, col, nm))
    return out if names else [t[:3] for t in out]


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
    pl.close()
    LEG = 760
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
    d.text((W + 20, 40), "eTutti Slim · vista explodida (C8)", fill="black", font=ft)
    d.text((W + 20, 100), "número = linha de COMPRAS.md", fill=(80, 80, 80), font=f)
    for i, n in enumerate(sorted(ITEMS)):
        d.text((W + 20, 170 + i * 66), "%2d  %s  (×%d)" % (n, ITEMS[n][0], ITEMS[n][1]), fill="black", font=f)
    d.text((W + 20, 170 + 28 * 66), "Fora do desenho: chaves, termoencolhível, solda,", fill=(80, 80, 80), font=f)
    d.text((W + 20, 250 + 28 * 66), "28 = autoatarraxante de reserva (no lugar do 18).", fill=(80, 80, 80), font=f)
    d.text((W + 20, 210 + 28 * 66), "fluxo, adesivo, tinta.", fill=(80, 80, 80), font=f)
    png = os.path.join(M.REN, "c8_explodida.png")
    V.forcar("explodida")
    out.save(png)
    js = os.path.join(M.OUT, "explodida.json")
    json.dump({"itens": len(ITEMS), "pecas_no_instrumento": sum(q for _, q, _ in ITEMS.values()), "legenda": {n: ITEMS[n][:2] for n in ITEMS}}, open(js, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("itens:", len(ITEMS), "pecas:", sum(q for _, q, _ in ITEMS.values()))
    V.exige([png, js], T0, "explodida")


if __name__ == "__main__":
    main()
