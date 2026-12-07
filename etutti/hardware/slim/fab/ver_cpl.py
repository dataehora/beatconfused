"""C1: the CPL laid over the board. Reads the CPL csv (position + rotation, nothing else) and puts each part's EasyEDA pads there; pin 1 of the placed part
must fall on pad 1 of the board. KiCad python dumps, CadQuery venv draws:

    "C:/Program Files/KiCad/10.0/bin/python.exe" fab/ver_cpl.py dump
    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" fab/ver_cpl.py draw     # fab/img/cpl_<board>.png (seen from the back)
"""
import csv
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SLIM = os.path.dirname(HERE)
sys.path.insert(0, SLIM)
import verificacao as V  # noqa: E402

DUMP = os.path.join(HERE, "img", "_cpl_dump.json")
NAMES = ("principal", "regua")


def turn(x, y, deg):
    c, s = round(math.cos(math.radians(deg))), round(math.sin(math.radians(deg)))
    return x * c - y * s, x * s + y * c


def dump():
    import pcbnew
    sys.path.insert(0, os.path.join(SLIM, "fornecimento"))
    import cpl_jlc_slim as S
    mm = pcbnew.ToMM
    out = {}
    for n in NAMES:
        b = pcbnew.LoadBoard(S.BOARDS[n])
        rows = {r["Designator"]: r for r in csv.DictReader(open(os.path.join(HERE, n, "slim_%s_cpl.csv" % n), encoding="utf-8"))}
        parts, bad = [], []
        for fp, ref, code, bottom in S.parts(b):
            if ref not in rows:
                continue
            r = rows[ref]
            tx, ty, rot = float(r["Mid X"][:-2]), float(r["Mid Y"][:-2]), float(r["Rotation"])
            ee = S.C.easyeda(code) or S.C.easyeda(S.PROXY[code])
            placed = []
            for num, x, y in ee:
                u, v = turn(-x, y, -rot)
                placed.append((num, u + tx, v + ty))
            pads = [(p.GetNumber(), mm(p.GetPosition().x), -mm(p.GetPosition().y)) for p in fp.Pads() if p.GetNumber() != "" or p.IsOnCopperLayer()]
            one = [p for p in pads if p[0] in ("1", "A1")]
            e1 = [p for p in placed if p[0] in ("1", "A1")]
            d1 = math.dist(one[0][1:], e1[0][1:]) if one and e1 else None
            worst = max(min(math.dist(p[1:], q[1:]) for q in placed) for p in pads)
            parts.append({"ref": ref, "pads": pads, "placed": placed, "d1": d1, "worst": worst})
            if worst > 0.4 or (d1 or 0) > 0.4:
                bad.append((ref, None if d1 is None else round(d1, 2), round(worst, 2)))
        out[n] = parts
        print("%s: %d pecas no CPL; pino 1 comparado em %d; pino 1 ou pad fora (> 0,4 mm): %s" % (n, len(parts), sum(p["d1"] is not None for p in parts), bad))
    json.dump(out, open(DUMP, "w"))


def draw():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    T0 = V.inicio()
    out = []
    d = json.load(open(DUMP))
    for n in NAMES:
        parts = d[n]
        xs = [p[1] for q in parts for p in q["pads"]]
        ys = [p[2] for q in parts for p in q["pads"]]
        w, h = max(xs) - min(xs) + 6, max(ys) - min(ys) + 6
        fig, ax = plt.subplots(figsize=(22, max(22 * h / w, 5)))
        for q in parts:
            ax.plot([p[1] for p in q["pads"]], [p[2] for p in q["pads"]], "s", ms=3.5, color="#999999")
            ax.plot([p[1] for p in q["placed"]], [p[2] for p in q["placed"]], "x", ms=3, color="#1f77b4")
            for num, x, y in q["pads"]:
                if num in ("1", "A1"):
                    ax.plot(x, y, "o", ms=9, mfc="none", color="#000000")
            for num, x, y in q["placed"]:
                if num in ("1", "A1"):
                    ax.plot(x, y, ".", ms=7, color="#d62728")
            cx = sum(p[1] for p in q["pads"]) / len(q["pads"])
            cy = sum(p[2] for p in q["pads"]) / len(q["pads"])
            ax.text(cx, cy, q["ref"], fontsize=7, ha="center", va="center")
        ax.set_xlim(max(xs) + 3, min(xs) - 3)          # seen from the back
        ax.set_ylim(min(ys) - 3, max(ys) + 3)
        ax.set_aspect("equal")
        ax.set_title("CPL %s visto por baixo: cinza = pads da placa, x azul = pads da peça colocada pelo CPL, círculo preto = pad 1 da placa, ponto vermelho = pino 1 da peça" % n)
        fig.tight_layout()
        p = os.path.join(HERE, "img", "cpl_%s.png" % n)
        fig.savefig(p, dpi=130)
        out.append(p)
    os.remove(DUMP)
    V.exige(out, T0, "ver_cpl")


if __name__ == "__main__":
    dump() if sys.argv[1] == "dump" else draw()
