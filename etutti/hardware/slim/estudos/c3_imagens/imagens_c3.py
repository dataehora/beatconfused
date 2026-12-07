"""C3 step 7: the pictures of the session -> estudos/c3_imagens/*.png.

    "C:/Program Files/KiCad/10.0/bin/python.exe" estudos/c3_imagens/imagens_c3.py dump <board_before.kicad_pcb>
    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" -X utf8 estudos/c3_imagens/imagens_c3.py draw

(board before = `git show main:etutti/hardware/slim/pcb/kicad_principal/slim_principal.kicad_pcb`.)  `draw` also runs the Gerber reader on fab/principal_micromod and
copies the renders of the scene, assembly and schematic drawings (run case/cena_principal.py, montagem.py, desenhos_a18.py, montado_botoes_b4.py first).
"""
import csv
import json
import math
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SLIM = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, SLIM)
import verificacao as V  # noqa: E402

FAB = os.path.join(SLIM, "fab")
PKG = os.path.join(FAB, "principal_micromod")
JS = os.path.join(HERE, "_dump.json")
NETS = {"REG_ADC": "#d62728", "REG_L5": "#1f77b4", "REG_L6": "#ff7f0e"}


def dump(before):
    import pcbnew
    sys.path.insert(0, os.path.join(SLIM, "fornecimento"))
    import cpl_jlc_slim as S
    mm = pcbnew.ToMM
    out = {}
    for key, path in (("antes", before), ("depois", os.path.join(SLIM, "pcb", "kicad_principal", "slim_principal.kicad_pcb"))):
        b = pcbnew.LoadBoard(path)
        d = {"pads": [], "tracks": [], "vias": [], "fp": {}}
        for f in b.GetFootprints():
            for p in f.Pads():
                bb = p.GetBoundingBox()
                rec = [f.GetReference(), p.GetNumber(), p.GetNetname(), mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom()), mm(p.GetDrillSize().x)]
                d["pads"].append(rec)
        for t in b.GetTracks():
            if t.Type() == pcbnew.PCB_VIA_T:
                d["vias"].append([t.GetNetname(), mm(t.GetPosition().x), mm(t.GetPosition().y)])
            else:
                d["tracks"].append([t.GetNetname(), "F" if t.GetLayer() == pcbnew.F_Cu else "B", mm(t.GetStart().x), mm(t.GetStart().y), mm(t.GetEnd().x), mm(t.GetEnd().y)])
        h = b.FindFootprintByReference("H101")
        paste = []
        for p in h.Pads():
            if p.IsOnLayer(pcbnew.B_Paste):
                paste.append("ring")
        for g in h.GraphicalItems():
            if g.GetLayer() == pcbnew.B_Paste and g.GetClass() == "PCB_SHAPE":
                o = g.GetPolyShape().Outline(0)
                paste.append([(mm(o.CPoint(i).x - h.GetPosition().x), mm(o.CPoint(i).y - h.GetPosition().y)) for i in range(o.PointCount())])
        d["paste"] = paste
        out[key] = d
    # CPL over the board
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
        parts.append({"ref": ref, "pads": pads, "placed": placed, "d1": d1})
        if worst > 0.4 or (d1 or 0) > 0.4:
            bad.append((ref, None if d1 is None else round(d1, 2), round(worst, 2)))
    out["cpl"] = parts
    print("CPL: %d pecas; pino 1 comparado em %d; pino 1 ou pad fora (> 0,4 mm): %s" % (len(parts), sum(p["d1"] is not None for p in parts), bad))
    json.dump(out, open(JS, "w"))


def draw():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, Polygon, Rectangle
    T0 = V.inicio()
    d = json.load(open(JS))
    made = []

    def save(fig, name):
        p = os.path.join(HERE, name + ".png")
        fig.tight_layout()
        fig.savefig(p, dpi=140)
        plt.close(fig)
        made.append(p)

    def pads_of(key, ref):
        return [q for q in d[key]["pads"] if q[0] == ref]

    # 1 footprints before / after
    fig, axs = plt.subplots(3, 2, figsize=(14, 17))
    for row, ref in enumerate(("SW401", "RV401", "H101")):
        for col, key in enumerate(("antes", "depois")):
            ax = axs[row][col]
            ps = pads_of(key, ref)
            for _, n, net, x0, y0, x1, y1, drill in ps:
                ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc="#e8b84a", ec="k", lw=0.6, alpha=0.8))
                short = "(sem rede)" if net.startswith("unconnected") else net
                if ref != "H101":
                    ax.text((x0 + x1) / 2, (y0 + y1) / 2, "%s\n%s" % (n, short), ha="center", va="center", fontsize=6.5)
            if ref == "H101":
                cx, cy = (ps[0][3] + ps[0][5]) / 2, (ps[0][4] + ps[0][6]) / 2
                for q in d[key]["paste"]:
                    if q == "ring":
                        ax.add_patch(Circle((cx, cy), 3.0, fc="#888888", alpha=0.75))
                        ax.add_patch(Circle((cx, cy), 1.85, fc="white"))
                    else:
                        ax.add_patch(Polygon([(cx + x, cy + y) for x, y in q], fc="#555555"))
            xs = [q[3] for q in ps] + [q[5] for q in ps]
            ys = [q[4] for q in ps] + [q[6] for q in ps]
            ax.set_xlim(min(xs) - 1, max(xs) + 1)
            ax.set_ylim(max(ys) + 1, min(ys) - 1)
            ax.set_aspect("equal")
            ax.set_title("%s %s%s" % (ref, key, " (cinza = pasta)" if ref == "H101" else " (vista do KiCad, mm)"))
    save(fig, "c3_footprints_antes_depois")
    # 2 local route before / after
    ends = [q for q in d["depois"]["pads"] if q[2] in NETS]
    xs = [q[3] for q in ends] + [q[5] for q in ends]
    ys = [q[4] for q in ends] + [q[6] for q in ends]
    x0, x1, y0, y1 = min(xs) - 4, max(xs) + 4, min(ys) - 4, max(ys) + 4
    fig, axs = plt.subplots(2, 1, figsize=(15, 2 * max(5, 15 * (y1 - y0) / (x1 - x0))))
    for ax, key in zip(axs, ("antes", "depois")):
        for ref, n, net, a, b_, c, e, drill in d[key]["pads"]:
            ax.add_patch(Rectangle((a, b_), c - a, e - b_, fc=NETS.get(net, "#cccccc"), lw=0))
        for net, layer, a, b_, c, e in d[key]["tracks"]:
            ax.plot([a, c], [b_, e], color=NETS.get(net, "#bbbbbb"), lw=2.2 if net in NETS else 0.5, ls="-" if layer == "B" else (0, (3, 1)))
        for net, a, b_ in d[key]["vias"]:
            if net in NETS:
                ax.add_patch(Circle((a, b_), 0.25, fc="white", ec=NETS[net], lw=1.5, zorder=5))
        ax.set_xlim(x0, x1)
        ax.set_ylim(y1, y0)
        ax.set_aspect("equal")
        ax.set_title("%s: vermelho REG_ADC, azul REG_L5, laranja REG_L6 (cheio = face de baixo, tracejado = face de cima, círculo = via)" % key)
    save(fig, "c3_rota_antes_depois")
    # 5 CPL over the board
    parts = d["cpl"]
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
    ax.set_title("CPL visto por baixo: cinza = pads da placa, x azul = peça colocada pelo CPL, círculo preto = pad 1 da placa, ponto vermelho = pino 1 da peça")
    save(fig, "c3_cpl_pino1")
    # 6 section through the volume (drawn from the model's numbers)
    sys.path.insert(0, os.path.join(SLIM, "case"))
    import case as C
    import knob_a9 as K
    k = K.PARTS["volume"]
    fig, ax = plt.subplots(figsize=(11, 10))
    vx = 0.0
    lid = C.S(C.VOL[1])
    rd, rdep = C.VOL_RECESS

    def box(x0, z0, x1, z1, fc, label=None):
        ax.add_patch(Rectangle((x0, z0), x1 - x0, z1 - z0, fc=fc, ec="k", lw=0.8))
    box(-12, C.BOARD_BOT, 12, C.BOARD_BOT + C.BOARD_T, "#2f6b4a")
    box(-5.85, 8.0, 5.85, 14.8, "#9aa0a6")
    box(-3.5, 14.8, 3.5, C.VOL_BUSH_TOP, "#c9ccd0")
    box(-3.0, C.VOL_BUSH_TOP, 1.5, k["tip_cut"], "#d8dade")
    box(1.5, C.VOL_BUSH_TOP, 3.0, k["flat_from_z"], "#d8dade")
    for sgn in (-1, 1):
        box(*sorted((sgn * C.VOL_HOLE_D / 2, sgn * rd / 2))[:1], lid - rdep - 0.9, max(sgn * C.VOL_HOLE_D / 2, sgn * rd / 2), lid - rdep, "#efe6d2")
        box(min(sgn * rd / 2, sgn * 12), lid - 1.5, max(sgn * rd / 2, sgn * 12), lid, "#efe6d2")
        inner = 3.15 if sgn < 0 else 1.55
        box(min(sgn * inner, sgn * 8), K.Z_BOT + k["cb"], max(sgn * inner, sgn * 8), K.Z_TOP - K.ROOF, "#333333")
        box(min(sgn * 3.15, sgn * 8), K.Z_BOT, max(sgn * 3.15, sgn * 8), K.Z_BOT + k["cb"], "#333333")
    box(-8, K.Z_TOP - K.ROOF, 8, K.Z_TOP, "#333333")
    for z, t in ((C.BOARD_BOT + C.BOARD_T, "face de cima da placa 8,0"), (14.8, "corpo PRS11R 14,8"), (C.VOL_BUSH_TOP, "bucha M7 21,8"), (lid, "tampo %.2f (rebaixo %.2f)" % (lid, lid - rdep)),
                 (K.Z_BOT, "base do knob %.2f" % K.Z_BOT), (k["flat_from_z"], "começo do chato %.1f (rebaixo no knob %.2f)" % (k["flat_from_z"], k["cb"])), (k["tip_cut"], "ponta do eixo %.1f (chato 5,0)" % k["tip_cut"]),
                 (K.Z_TOP, "topo do knob %.2f" % K.Z_TOP)):
        ax.plot([12.2, 13.5], [z, z], "k", lw=0.6)
        ax.text(13.8, z, t, va="center", fontsize=9)
    ax.set_xlim(-13, 34)
    ax.set_ylim(5, 34)
    ax.set_aspect("equal")
    ax.set_title("Corte pelo eixo do volume (z do instrumento, mm); folga knob-tampo 1,1 solto, 0,6 apertado")
    save(fig, "c3_corte_volume_cotado")
    # 4 Gerbers front / back (own reader)
    sys.path.insert(0, FAB)
    import ver_gerber as G
    gd = os.path.join(PKG, "gerbers")
    f = lambda s: os.path.join(gd, [x for x in os.listdir(gd) if x.endswith(s)][0])
    import re
    xy = [(int(a) / 1e6, int(b) / 1e6) for a, b in re.findall(r"X(-?\d+)Y(-?\d+)", open(f("Edge_Cuts.gm1")).read())]
    gx0, gx1 = min(p[0] for p in xy) - 1, max(p[0] for p in xy) + 1
    gy0, gy1 = min(p[1] for p in xy) - 1, max(p[1] for p in xy) + 1
    s = min(40.0, 3600 / (gx1 - gx0))
    size = (int((gx1 - gx0) * s), int((gy1 - gy0) * s))
    tr = lambda p: ((p[0] - gx0) * s, (gy1 - p[1]) * s)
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
        if side == "verso":
            im = im.transpose(G.Image.FLIP_LEFT_RIGHT)
        p = os.path.join(HERE, "c3_gerber_%s.png" % side)
        im.save(p)
        made.append(p)
    # copies of the other pictures
    R = os.path.join(SLIM, "case", "renders")
    I = os.path.join(SLIM, "pcb", "principal", "rota_b4", "img")
    copies = {"c3_cena_iso": os.path.join(R, "cena_principal_iso.png"), "c3_cena_por_baixo": os.path.join(R, "cena_principal_baixo.png"),
              "c3_cena_corte_volume": os.path.join(R, "corte_principal_volume.png"), "c3_cena_corte_modulo": os.path.join(R, "a19_corte_modulo_x.png"),
              "c3_montado_com_botoes": os.path.join(SLIM, "conceito", "img", "montado_com_botoes_iso.png")}
    for n in range(1, 10):
        copies["c3_montagem_p%d" % n] = os.path.join(R, "montagem_p%d_iso.png" % n)
    for t in ("antes", "depois"):
        copies["c3_montagem_p2a_%s" % t] = os.path.join(R, "montagem_p2a_%s.png" % t)
    for n in ("planta_cima", "planta_baixo", "frontal", "traseira", "corte_TP", "corte_T", "corte_fone", "corte_usb", "corte_bandeja"):
        copies["c3_desenho_%s" % n] = os.path.join(R, "a18_desenho_%s.png" % n)
    for n, src in copies.items():
        p = os.path.join(HERE, n + ".png")
        shutil.copy(src, p)
        made.append(p)
    os.remove(JS)
    V.exige(made, T0, "imagens_c3")
    print(len(made), "imagens")


if __name__ == "__main__":
    dump(sys.argv[2]) if sys.argv[1] == "dump" else draw()
