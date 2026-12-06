"""Session B3c (R33SL 8.24 item 7): pictures of a board of the B3c chain. KiCad python dumps, the CadQuery venv python (matplotlib) draws.

    python mapa_b3c.py <board.kicad_pcb> <drc.json> <outdir> <prefix> [--titulo=TEXT]

Writes <outdir>/<prefix>_{F,In1,In2,B}.png (whole board, one copper layer each, open connections as yellow lines), <prefix>_bga.png (RT1062 window, 4 panels, open
connections and the occupancy of each layer in the strip), <prefix>_aberto.png (map of the open connections by net, the RT1062 strip outlined).
"""
import json
import os
import subprocess
import sys

KICAD_PY = "C:/Program Files/KiCad/10.0/bin/python.exe"
CQ_PY = "C:/Users/julia/.venvs/cadquery/Scripts/python.exe"
CX, CY = 152.75, 70.7
LAY = ["F", "In1", "In2", "B"]


def dump(board, drc, out):
    import pcbnew
    mm = pcbnew.ToMM
    b = pcbnew.LoadBoard(board)
    names = {pcbnew.F_Cu: "F", pcbnew.In1_Cu: "In1", pcbnew.In2_Cu: "In2", pcbnew.B_Cu: "B"}
    tr, vi, pads, zones, ol = [], [], [], [], []
    for t in b.GetTracks():
        if t.Type() == pcbnew.PCB_VIA_T:
            vi.append([mm(t.GetX()), mm(t.GetY()), mm(t.GetWidth(pcbnew.F_Cu)), mm(t.GetDrillValue()), t.GetNetname()])
        else:
            tr.append([mm(t.GetStart().x), mm(t.GetStart().y), mm(t.GetEnd().x), mm(t.GetEnd().y), mm(t.GetWidth()), names.get(t.GetLayer(), "?"), t.GetNetname()])
    for f in b.GetFootprints():
        for p in f.Pads():
            bb = p.GetBoundingBox()
            pads.append([mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom()), p.IsOnLayer(pcbnew.F_Cu), p.IsOnLayer(pcbnew.B_Cu), p.GetNetname(), p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH])
    for z in b.Zones():
        for L in z.GetLayerSet().Seq():
            if L not in names or z.GetNetname() == "":
                continue
            ps = z.GetFilledPolysList(L)
            for i in range(ps.OutlineCount()):
                ch = ps.Outline(i)
                zones.append([names[L], z.GetNetname(), [[mm(ch.CPoint(k).x), mm(ch.CPoint(k).y)] for k in range(ch.PointCount())]])
    for d in b.GetDrawings():
        if d.GetLayer() == pcbnew.Edge_Cuts and d.GetShape() == pcbnew.SHAPE_T_SEGMENT:
            ol.append([mm(d.GetStart().x), mm(d.GetStart().y), mm(d.GetEnd().x), mm(d.GetEnd().y)])
    j = json.load(open(drc))
    op = []
    for u in j.get("unconnected_items", []):
        it = u["items"]
        if len(it) == 2:
            net = it[0]["description"].split("[")[1].split("]")[0] if "[" in it[0]["description"] else "?"
            op.append([it[0]["pos"]["x"], it[0]["pos"]["y"], it[1]["pos"]["x"], it[1]["pos"]["y"], net])
    json.dump({"tr": tr, "vi": vi, "pads": pads, "zones": zones, "ol": ol, "open": op}, open(out, "w"))


def draw(dat, outdir, prefix, titulo):
    import collections
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, Polygon, Rectangle
    d = json.load(open(dat))
    col = {"F": "#4a8be8", "In1": "#4ac98b", "In2": "#c98b4a", "B": "#e8504a"}

    def panel(ax, L, win, w_scale=1.0, zones=True, opens=True):
        x0, y0, x1, y1 = win
        ax.set_xlim(x0, x1)
        ax.set_ylim(y1, y0)
        ax.set_aspect("equal")
        ax.set_facecolor("#10151c")
        for s in d["ol"]:
            ax.plot([s[0], s[2]], [s[1], s[3]], color="#aaaaaa", lw=1)
        if zones:
            for (zl, zn, pts) in d["zones"]:
                if zl == L:
                    ax.add_patch(Polygon(pts, fc=col[L], ec="none", alpha=0.18))
        for p in d["pads"]:
            if (L == "F" and p[4]) or (L == "B" and p[5]) or p[7]:
                ax.add_patch(Rectangle((p[0], p[1]), p[2] - p[0], p[3] - p[1], fc="#d8c15a" if not p[6].startswith("unconnected") else "#555555", ec="none", alpha=0.8))
        for t in d["tr"]:
            if t[5] == L:
                ax.plot([t[0], t[2]], [t[1], t[3]], color=col[L], lw=max(0.5, t[4] * w_scale), solid_capstyle="round")
        for v in d["vi"]:
            ax.add_patch(Circle((v[0], v[1]), v[2] / 2, fc="#bbbbbb", ec="#222222", lw=0.3))
        if opens:
            for o in d["open"]:
                ax.plot([o[0], o[2]], [o[1], o[3]], color="#ffe600", lw=0.8, alpha=0.9)
        ax.tick_params(colors="white", labelsize=6)

    xs = [s[0] for s in d["ol"]] + [s[2] for s in d["ol"]]
    ys = [s[1] for s in d["ol"]] + [s[3] for s in d["ol"]]
    full = (min(xs) - 2, min(ys) - 2, max(xs) + 2, max(ys) + 2)
    nop = len(d["open"])
    for L in LAY:
        fig, ax = plt.subplots(figsize=(14, 14 * (full[3] - full[1]) / (full[2] - full[0]) + 0.6), dpi=110)
        panel(ax, L, full, w_scale=3.0)
        ax.set_title("%s - %s.Cu (%d ligacoes abertas em amarelo)" % (titulo, L, nop), color="white")
        fig.patch.set_facecolor("#10151c")
        fig.savefig(os.path.join(outdir, "%s_%s.png" % (prefix, L)), facecolor=fig.get_facecolor())
        plt.close(fig)
    win = (CX - 20, CY - 20, CX + 20, CY + 20)
    fig, axs = plt.subplots(2, 2, figsize=(16, 16), dpi=100)
    for ax, L in zip(axs.flat, LAY):
        panel(ax, L, win, w_scale=9.0)
        ax.set_title("%s.Cu" % L, color="white")
    fig.suptitle("%s - regiao do RT1062 (40 x 40 mm)" % titulo, color="white")
    fig.patch.set_facecolor("#10151c")
    fig.savefig(os.path.join(outdir, "%s_bga.png" % prefix), facecolor=fig.get_facecolor())
    plt.close(fig)
    # open map by net + occupancy per layer in the strip
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(18, 8), dpi=100, gridspec_kw={"width_ratios": [2.2, 1]})
    ax.set_xlim(full[0], full[2])
    ax.set_ylim(full[3], full[1])
    ax.set_aspect("equal")
    ax.set_facecolor("#10151c")
    for s in d["ol"]:
        ax.plot([s[0], s[2]], [s[1], s[3]], color="#aaaaaa", lw=1)
    ax.add_patch(Rectangle((CX - 11, CY - 11), 22, 22, fc="none", ec="#ffffff", ls="--"))
    ax.add_patch(Rectangle((CX - 16, CY - 16), 32, 32, fc="none", ec="#888888", ls=":"))
    byn = collections.Counter(o[4] for o in d["open"])
    for o in d["open"]:
        ax.plot([o[0], o[2]], [o[1], o[3]], color="#ffe600", lw=1.1)
        ax.plot([o[0], o[2]], [o[1], o[3]], "o", color="#ffe600", ms=2)
    ax.set_title("%s - %d ligacoes abertas em %d redes (tracejado: sombra do RT1062 e faixa de 32 mm)" % (titulo, nop, len(byn)), color="white")
    ax.tick_params(colors="white", labelsize=6)
    # occupancy: fraction of the strip's area covered by copper per layer (tracks width x length + vias), strip = 40 x 40 window minus the BGA shadow
    occ = {}
    for L in LAY:
        a = 0.0
        for t in d["tr"]:
            if t[5] == L and abs(t[0] - CX) < 20 and abs(t[1] - CY) < 20:
                a += t[4] * ((t[2] - t[0]) ** 2 + (t[3] - t[1]) ** 2) ** 0.5
        occ[L] = a
    ax2.axis("off")
    ax2.set_facecolor("#10151c")
    txt = "Abertas por rede (maiores):\n" + "\n".join("%-16s %d" % (n, c) for n, c in byn.most_common(22))
    txt += "\n\nComprimento de trilha na janela 40 x 40 mm:\n" + "\n".join("%-4s %.0f mm" % (L, occ[L]) for L in LAY)
    ax2.text(0, 1, txt, color="white", family="monospace", fontsize=8, va="top")
    fig.patch.set_facecolor("#10151c")
    fig.savefig(os.path.join(outdir, "%s_aberto.png" % prefix), facecolor=fig.get_facecolor())
    plt.close(fig)
    json.dump({"abertas": nop, "redes": len(byn), "por_rede": dict(byn), "comprimento_mm_janela_40": occ}, open(os.path.join(outdir, "%s_ocupacao.json" % prefix), "w"), indent=1)


if __name__ == "__main__":
    if sys.argv[1] == "--dump":
        dump(sys.argv[2], sys.argv[3], sys.argv[4])
    elif sys.argv[1] == "--draw":
        draw(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5])
    else:
        board, drc, outdir, prefix = sys.argv[1:5]
        titulo = next((a.split("=", 1)[1] for a in sys.argv[5:] if a.startswith("--titulo=")), prefix)
        os.makedirs(outdir, exist_ok=True)
        tmp = os.path.join(outdir, prefix + ".dump.json")
        subprocess.run([KICAD_PY, os.path.abspath(__file__), "--dump", board, drc, tmp], check=True)
        subprocess.run([CQ_PY, os.path.abspath(__file__), "--draw", tmp, outdir, prefix, titulo], check=True)
        os.remove(tmp)
