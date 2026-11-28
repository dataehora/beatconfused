"""Liebling: despeja as peças da V1 (ref, valor, footprint, face, posição, rotação, caixa dos pads e do pátio) em
build/pecas_v1.json, para os desenhos esquemáticos do posicionamento. Roda com o python do KiCad:

    "C:/Program Files/KiCad/10.0/bin/python.exe" minimic/pcb/dump_pecas_v1.py
"""
import json
import os

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
BOARD = os.path.join(HERE, "kicad", "liebling_v1.kicad_pcb")
MM = 1e6


def box(b):
    return [round(b.GetLeft() / MM, 3), round(b.GetTop() / MM, 3), round(b.GetRight() / MM, 3), round(b.GetBottom() / MM, 3)]


def main():
    bd = pcbnew.LoadBoard(BOARD)
    out = []
    for fp in bd.GetFootprints():
        pads = [p.GetBoundingBox() for p in fp.Pads()]
        if pads:
            x0 = min(p.GetLeft() for p in pads); y0 = min(p.GetTop() for p in pads)
            x1 = max(p.GetRight() for p in pads); y1 = max(p.GetBottom() for p in pads)
            pb = [round(x0 / MM, 3), round(y0 / MM, 3), round(x1 / MM, 3), round(y1 / MM, 3)]
        else:
            pb = None
        try:
            cy = box(fp.GetCourtyard(fp.GetLayer()).BBox())
        except Exception:
            cy = None
        pos = fp.GetPosition()
        out.append({
            "ref": fp.GetReference(), "value": fp.GetValue(),
            "fp": str(fp.GetFPID().GetLibItemName()),
            "side": "B" if fp.GetLayer() == pcbnew.B_Cu else "F",
            "x": round(pos.x / MM, 3), "y": round(pos.y / MM, 3), "rot": round(fp.GetOrientationDegrees(), 1),
            "pads": pb, "courtyard": cy, "box": box(fp.GetBoundingBox(False)),
        })
    out.sort(key=lambda r: r["ref"])
    path = os.path.join(HERE, "build", "pecas_v1.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    print(path, len(out))


if __name__ == "__main__":
    main()
