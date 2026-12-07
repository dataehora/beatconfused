"""C4 step 9: the pictures of the session -> estudos/c4_imagens/*.png.
    "C:/Program Files/KiCad/10.0/bin/python.exe" estudos/c4_imagens/imagens_c4.py dump
    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 estudos/c4_imagens/imagens_c4.py draw
Run first: case/cena_principal.py, montagem.py, explodida.py, folha_montagem.py, desenhos_a18.py, montado_botoes_b4.py.  "Before" pictures = the C3 session's."""
import csv
import json
import math
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SLIM = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, SLIM)
import verificacao as V  # noqa: E402

FAB = os.path.join(SLIM, "fab")
PKG = os.path.join(FAB, "principal_micromod")
JS = os.path.join(HERE, "_dump.json")


def dump():
    import pcbnew
    sys.path.insert(0, os.path.join(SLIM, "fornecimento"))
    import cpl_jlc_slim as S
    mm = pcbnew.ToMM
    b = pcbnew.LoadBoard(os.path.join(PKG, "kicad", "slim_principal.kicad_pcb"))
    rows = {r["Designator"]: r for r in csv.DictReader(open(os.path.join(PKG, "slim_principal_micromod_cpl.csv"), encoding="utf-8"))}
    parts, bad = [], []
    for fp, ref, code, bottom in S.parts(b):
        if ref not in rows:
            continue
        r = rows[ref]
        tx, ty, rot = float(r["Mid X"][:-2]), float(r["Mid Y"][:-2]), float(r["Rotation"])
        c, s = math.cos(math.radians(-rot)), math.sin(math.radians(-rot))
        placed = [(num, -x * c - y * s + tx, -x * s + y * c + ty) for num, x, y in S.C.easyeda(code)]
        pads = [(p.GetNumber(), mm(p.GetPosition().x), -mm(p.GetPosition().y)) for p in fp.Pads() if p.GetNumber() != "" or p.IsOnCopperLayer()]
        one = [p for p in pads if p[0] in ("1", "A1")]
        e1 = [p for p in placed if p[0] in ("1", "A1")]
        d1 = math.dist(one[0][1:], e1[0][1:]) if one and e1 else None
        worst = max(min(math.dist(p[1:], q[1:]) for q in placed) for p in pads)
        parts.append({"ref": ref, "pads": pads, "placed": placed})
        if worst > 0.4 or (d1 or 0) > 0.4:
            bad.append((ref, None if d1 is None else round(d1, 2), round(worst, 2)))
    print("CPL: %d linhas, %d desenhadas; pino 1 ou pad fora (> 0,4 mm): %s" % (len(rows), len(parts), bad))
    json.dump(parts, open(JS, "w"))


def draw():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    sys.path.insert(0, FAB)
    import ver_gerber as G
    T0 = V.inicio()
    made = []
    parts = json.load(open(JS))
    xs = [p[1] for q in parts for p in q["pads"]]
    ys = [p[2] for q in parts for p in q["pads"]]
    w, h = max(xs) - min(xs) + 6, max(ys) - min(ys) + 6
    fig, ax = plt.subplots(figsize=(22, max(22 * h / w, 6)))
    for q in parts:
        ax.plot([p[1] for p in q["pads"]], [p[2] for p in q["pads"]], "s", ms=3.5, color="#999999")
        ax.plot([p[1] for p in q["placed"]], [p[2] for p in q["placed"]], "x", ms=3, color="#1f77b4")
        for num, x, y in q["pads"]:
            if num in ("1", "A1"):
                ax.plot(x, y, "o", ms=9, mfc="none", color="k")
        for num, x, y in q["placed"]:
            if num in ("1", "A1"):
                ax.plot(x, y, ".", ms=7, color="#d62728")
        ax.text(sum(p[1] for p in q["pads"]) / len(q["pads"]), sum(p[2] for p in q["pads"]) / len(q["pads"]), q["ref"], fontsize=7, ha="center", va="center")
    ax.set_xlim(max(xs) + 3, min(xs) - 3)
    ax.set_ylim(min(ys) - 3, max(ys) + 3)
    ax.set_aspect("equal")
    ax.set_title("CPL (C4) visto por baixo: cinza = pads da placa, x azul = peça pelo CPL, círculo preto = pad 1 da placa, ponto vermelho = pino 1 da peça")
    fig.tight_layout()
    p = os.path.join(HERE, "c4_cpl_pino1.png")
    fig.savefig(p, dpi=130)
    plt.close(fig)
    made.append(p)
    gd = os.path.join(PKG, "gerbers")
    f = lambda s: os.path.join(gd, [x for x in os.listdir(gd) if x.endswith(s)][0])
    xy = [(int(a) / 1e6, int(b) / 1e6) for a, b in re.findall(r"X(-?\d+)Y(-?\d+)", open(f("Edge_Cuts.gm1")).read())]
    x0, x1 = min(q[0] for q in xy) - 1, max(q[0] for q in xy) + 1
    y0, y1 = min(q[1] for q in xy) - 1, max(q[1] for q in xy) + 1
    s = min(40.0, 3600 / (x1 - x0))
    size = (int((x1 - x0) * s), int((y1 - y0) * s))
    tr = lambda q: ((q[0] - x0) * s, (y1 - q[1]) * s)
    holes = G.Layer(size, tr, s)
    G.drills(f("-PTH.drl"), holes)
    G.drills(f("-NPTH.drl"), holes)
    edge = G.Layer(size, tr, s)
    G.read(f("Edge_Cuts.gm1"), edge)
    for side, face, ext in (("frente", "F", "t"), ("verso", "B", "b")):
        L = {}
        for key, suf in (("cu", "%s_Cu.g%sl" % (face, ext)), ("mask", "%s_Mask.g%ss" % (face, ext)), ("silk", "%s_Silkscreen.g%so" % (face, ext))):
            L[key] = G.Layer(size, tr, s)
            G.read(f(suf), L[key])
        im = G.Image.new("RGB", size, (20, 92, 52))
        im.paste((45, 130, 75), mask=L["cu"].img)
        im.paste((176, 150, 105), mask=L["mask"].img)
        im.paste((232, 190, 80), mask=G.ImageChops.multiply(L["mask"].img, L["cu"].img))
        im.paste((245, 245, 245), mask=L["silk"].img)
        im.paste((0, 0, 0), mask=holes.img)
        im.paste((255, 80, 80), mask=edge.img)
        im = im.crop(edge.img.getbbox())
        if side == "verso":
            im = im.transpose(G.Image.FLIP_LEFT_RIGHT)
        p = os.path.join(HERE, "c4_gerber_%s.png" % side)
        im.save(p)
        made.append(p)
    R = os.path.join(SLIM, "case", "renders")
    C3 = os.path.join(SLIM, "estudos", "c3_imagens")
    copies = {"c4_antes_knob_registros": os.path.join(C3, "c3_cena_iso.png"), "c4_depois_knob_registros": os.path.join(R, "cena_principal_iso.png"),
              "c4_antes_modulo": os.path.join(C3, "c3_cena_por_baixo.png"), "c4_depois_modulo": os.path.join(R, "cena_principal_baixo.png"),
              "c4_corte_modulo_parafuso": os.path.join(R, "a19_corte_modulo_x.png"), "c4_corte_registros": os.path.join(R, "corte_principal_registros.png"),
              "c4_explodida": os.path.join(R, "c4_explodida.png"), "c4_montagem_folha": os.path.join(R, "c4_montagem_folha.png"),
              "c4_montado_com_botoes": os.path.join(SLIM, "conceito", "img", "montado_com_botoes_iso.png")}
    for n in ("planta_cima", "planta_baixo", "frontal", "traseira", "corte_TP", "corte_T", "corte_fone", "corte_usb", "corte_bandeja"):
        copies["c4_desenho_%s" % n] = os.path.join(R, "a18_desenho_%s.png" % n)
    for n, src in copies.items():
        p = os.path.join(HERE, n + ".png")
        shutil.copy(src, p)
        made.append(p)
    os.remove(JS)
    V.exige(made, T0, "imagens_c4")
    print(len(made), "imagens")


if __name__ == "__main__":
    dump() if sys.argv[1] == "dump" else draw()
