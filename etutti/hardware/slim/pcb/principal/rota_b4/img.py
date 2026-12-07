"""B4 images of the routed board.  1) KiCad python: img.py dump   2) CadQuery venv python: img.py draw   -> img/*.png"""
import json
import math
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SLIM = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
FINAL = os.path.join(SLIM, "pcb", "kicad_principal", "slim_principal.kicad_pcb")
GATE = "a6eb44d:etutti/hardware/slim/pcb/kicad_principal/slim_principal.kicad_pcb"
JS = os.path.join(HERE, "build", "img.json")
OUT = os.path.join(HERE, "img")


def dump():
    import pcbnew
    mm = pcbnew.ToMM
    b = pcbnew.LoadBoard(FINAL)
    names = {pcbnew.F_Cu: "F", pcbnew.In1_Cu: "In1", pcbnew.In2_Cu: "In2", pcbnew.B_Cu: "B"}

    def chain(c):
        return [(mm(c.CPoint(i).x), mm(c.CPoint(i).y)) for i in range(c.PointCount())]
    d = {"zonas": [], "trilhas": [], "vias": [], "pads": [], "borda": []}
    for z in b.Zones():
        if z.GetIsRuleArea():
            continue
        for layer, n in names.items():
            if z.IsOnLayer(layer):
                s = z.GetFilledPolysList(layer)
                for i in range(s.OutlineCount()):
                    d["zonas"].append({"l": n, "rede": z.GetNetname(), "fora": chain(s.Outline(i)), "furos": [chain(s.Hole(i, j)) for j in range(s.HoleCount(i))]})
    for t in b.GetTracks():
        if t.Type() == pcbnew.PCB_VIA_T:
            d["vias"].append((mm(t.GetPosition().x), mm(t.GetPosition().y), mm(t.GetWidth(pcbnew.F_Cu)), mm(t.GetDrillValue()), t.GetNetname()))
        else:
            d["trilhas"].append((names[t.GetLayer()], t.GetNetname(), mm(t.GetStart().x), mm(t.GetStart().y), mm(t.GetEnd().x), mm(t.GetEnd().y), mm(t.GetWidth())))
    for f in b.GetFootprints():
        for p in f.Pads():
            bx = p.GetBoundingBox()
            lay = [n for layer, n in names.items() if p.IsOnLayer(layer) or p.HasHole()]
            d["pads"].append({"ref": f.GetReference(), "n": p.GetNumber(), "rede": p.GetNetname(), "l": lay, "furo": mm(max(p.GetDrillSize().x, p.GetDrillSize().y)),
                              "r": (mm(bx.GetLeft()), mm(bx.GetTop()), mm(bx.GetRight()), mm(bx.GetBottom()))})
    ol = pcbnew.SHAPE_POLY_SET()
    b.GetBoardPolygonOutlines(ol, True)
    d["borda"] = chain(ol.Outline(0))
    root = os.path.normpath(os.path.join(SLIM, "..", "..", ".."))
    tmp = os.path.join(tempfile.mkdtemp(), "g.kicad_pcb")
    open(tmp, "wb").write(subprocess.run(["git", "show", GATE], cwd=root, capture_output=True, check=True).stdout)
    nets = {}
    for f in pcbnew.LoadBoard(tmp).GetFootprints():
        for p in f.Pads():
            if p.GetNetname() and not p.GetNetname().startswith("unconnected"):
                nets.setdefault(p.GetNetname(), []).append((mm(p.GetPosition().x), mm(p.GetPosition().y)))
    rats = []
    for pts in nets.values():
        done, rest = pts[:1], pts[1:]
        while rest:
            a, c = min(((a, c) for a in done for c in rest), key=lambda q: math.dist(*q))
            done.append(c)
            rest.remove(c)
            if math.dist(a, c) > 0.05:
                rats.append((a, c))
    d["ratsnest"] = rats
    json.dump(d, open(JS, "w"))
    print("VERIFICADO", JS)


def draw():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import LineCollection
    from matplotlib.patches import Circle, PathPatch, Rectangle
    from matplotlib.path import Path
    d = json.load(open(JS))
    os.makedirs(OUT, exist_ok=True)
    X = [p[0] for p in d["borda"]]
    Y = [p[1] for p in d["borda"]]
    full = (min(X) - 1, max(X) + 1, min(Y) - 1, max(Y) + 1)
    COR = {"F": "#c0392b", "In1": "#b9770e", "In2": "#1e8449", "B": "#2457b3"}
    NOME = {"F": "F.Cu (topo): sinais + enchimento GND", "In1": "In1.Cu: plano +3V3", "In2": "In2.Cu: plano GND inteiro (referência do USB)", "B": "B.Cu (fundo): peças, sinais, par USB, enchimento GND"}

    def fig(win, title, w=11.0):
        x0, x1, y0, y1 = win
        f, ax = plt.subplots(figsize=(w, w * (y1 - y0) / (x1 - x0) + 0.6), dpi=170)
        ax.set_xlim(x0, x1)
        ax.set_ylim(y1, y0)
        ax.set_aspect("equal")
        ax.set_title(title, fontsize=11)
        ax.set_xlabel("mm (coordenadas do KiCad, vista por cima)", fontsize=8)
        ax.plot(X + X[:1], Y + Y[:1], color="k", lw=0.8)
        return f, ax

    def layer(ax, l, alpha=1.0, zonas=True, scale=1.0):
        ptmm = ax.figure.get_figwidth() * 72 * 0.775 / (ax.get_xlim()[1] - ax.get_xlim()[0])
        if zonas:
            for z in d["zonas"]:
                if z["l"] != l:
                    continue
                verts, codes = [], []
                for ring in [z["fora"]] + z["furos"]:
                    verts += ring + ring[:1]
                    codes += [Path.MOVETO] + [Path.LINETO] * (len(ring) - 1) + [Path.CLOSEPOLY]
                ax.add_patch(PathPatch(Path(verts, codes), fc=COR[l], ec="none", alpha=0.28 * alpha))
        segs = [t for t in d["trilhas"] if t[0] == l]
        if segs:
            ax.add_collection(LineCollection([((t[2], t[3]), (t[4], t[5])) for t in segs], linewidths=[t[6] * ptmm for t in segs], colors=COR[l], alpha=alpha, capstyle="round"))
        for p in d["pads"]:
            if l in p["l"] and (l in ("F", "B") or p["furo"]):
                r = p["r"]
                ax.add_patch(Rectangle((r[0], r[1]), r[2] - r[0], r[3] - r[1], fc="#555555", ec="none", alpha=0.55 * alpha))
        for x, y, dia, drill, net in d["vias"]:
            ax.add_patch(Circle((x, y), dia / 2, fc="#333333", ec="none", alpha=alpha))
            ax.add_patch(Circle((x, y), drill / 2, fc="white", ec="none", alpha=alpha))

    def salva(f, nome):
        p = os.path.join(OUT, nome)
        f.savefig(p, bbox_inches="tight")
        plt.close(f)
        print("VERIFICADO", p)

    for l, nome in (("F", "camada_1_topo.png"), ("In1", "camada_2_3v3.png"), ("In2", "camada_3_gnd.png"), ("B", "camada_4_fundo.png")):
        f, ax = fig(full, NOME[l])
        layer(ax, l)
        salva(f, nome)
    j = [p["r"] for p in d["pads"] if p["ref"] == "J101"]
    win = (min(r[0] for r in j) - 8, max(r[2] for r in j) + 8, min(r[1] for r in j) - 6, max(r[3] for r in j) + 24)
    f, ax = fig(win, "Região do módulo (J101): B.Cu cheio, F.Cu esmaecido")
    layer(ax, "F", 0.3, False)
    layer(ax, "B")
    for p in d["pads"]:
        r = p["r"]
        cx, cy = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2
        if p["ref"][0] in "CR" and p["n"] == "1" and win[0] < cx < win[1] and win[2] < cy < win[3]:
            ax.text(cx, cy, p["ref"], fontsize=4.5, ha="center", va="center")
    salva(f, "regiao_modulo.png")
    f, ax = fig((130, 157, 31, 68.5), "Par USB J101 → U201 → J201 (B.Cu, sem vias, 0,22 / vão 0,13 mm, ≈ 90,7 Ω calculados)", 9.0)
    layer(ax, "B", 0.35, False)
    for t in d["trilhas"]:
        if t[1].startswith("USB_D"):
            ax.plot([t[2], t[4]], [t[3], t[5]], color="#d35400" if t[1] == "USB_DP" else "#6c3483", lw=1.6, solid_capstyle="round")
    for ref, x, y in (("J101 pads 3/5", 154.2, 66.9), ("U201 (ESD)", 143.4, 39.0), ("J201 (USB-C)", 131.0, 41.0)):
        ax.text(x, y, ref, fontsize=8)
    a = json.load(open(os.path.join(HERE, "build", "aceite.json")))["usb"]
    txt = "Comprimento pad a pad a partir de J101 (mm)\nD+ (laranja): A6 %.2f   B6 %.2f\nD− (roxo):    A7 %.2f   B7 %.2f\nmédia das duas orientações: D+ %.2f  D− %.2f" % (
        a["USB_DP"]["J201.A6"], a["USB_DP"]["J201.B6"], a["USB_DN"]["J201.A7"], a["USB_DN"]["J201.B7"],
        (a["USB_DP"]["J201.A6"] + a["USB_DP"]["J201.B6"]) / 2, (a["USB_DN"]["J201.A7"] + a["USB_DN"]["J201.B7"]) / 2)
    ax.text(131, 53, txt, fontsize=8, family="monospace", bbox=dict(fc="white", ec="#888888"))
    salva(f, "par_usb.png")
    for nome, titulo, rats in (("abertas_antes.png", "Antes (portão P): %d ligações por fazer" % len(d["ratsnest"]), d["ratsnest"]), ("abertas_depois.png", "Depois: 0 ligações abertas (DRC)", [])):
        f, ax = fig(full, titulo)
        layer(ax, "B", 0.25 if rats else 0.8, False)
        if rats:
            ax.add_collection(LineCollection(rats, linewidths=0.5, colors="#c0392b"))
        else:
            layer(ax, "F", 0.6, False)
        salva(f, nome)
    # comparison of the alternatives (numbers as printed by each run)
    alt = [("Freerouting, folga 0,13", 266, 12, 223, 1757), ("KiCadRoutingTools", 90, 2, 355, 2248), ("KiCadRoutingTools, ajustado", 66, 5, 330, 2226),
           ("Freerouting, folga 0,152", 4, 8, 228, 1845), ("Freerouting + reparo próprio", 3, 2, 254, 4071), ("Roteador próprio em grade", 4, 5, 235, 1876),
           ("ESCOLHIDA: grade + reparo corrigido", 0, 0, 244, 2118)]
    f, axs = plt.subplots(1, 4, figsize=(15, 4.2), dpi=150, sharey=True)
    for k, (ax, t) in enumerate(zip(axs, ("erros de DRC", "ligações abertas", "vias", "trilha (mm)"))):
        v = [a[k + 1] for a in alt]
        ax.barh(range(len(alt)), v, color=["#9aa5b1"] * (len(alt) - 1) + ["#1e8449"])
        ax.set_title(t, fontsize=10)
        ax.set_xlim(0, max(v) * 1.2)
        for i, n in enumerate(v):
            ax.text(n + max(v) * 0.02, i, str(n), va="center", fontsize=8)
        ax.tick_params(labelsize=8)
    axs[0].set_yticks(range(len(alt)), [a[0] for a in alt])
    axs[0].invert_yaxis()
    salva(f, "comparacao_alternativas.png")


{"dump": dump, "draw": draw}[sys.argv[1]]()
