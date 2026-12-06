"""Session B3: picture of a window of the routed main board. KiCad python dumps the copper to JSON, the CadQuery venv python (matplotlib) draws it.

    python etutti/hardware/slim/pcb/principal/rota/vista_b3.py <board.kicad_pcb> <out.png> x0 y0 x1 y1 [--titulo=TEXT] [--layer=B|F|both] [--nomes]

Colours: B.Cu red, F.Cu blue (vias grey rings), pads of the layer yellow/green, the net name on tracks with --nomes. x to the right, y down (the board file's own coordinates).
"""
import json
import os
import subprocess
import sys

KICAD_PY = "C:/Program Files/KiCad/10.0/bin/python.exe"
CQ_PY = "C:/Users/julia/.venvs/cadquery/Scripts/python.exe"


def dump(board, win):
    import pcbnew
    mm = pcbnew.ToMM
    b = pcbnew.LoadBoard(board)
    x0, y0, x1, y1 = win
    pads, tr, vi, zs = [], [], [], []
    for f in b.GetFootprints():
        for p in f.Pads():
            bb = p.GetBoundingBox()
            r = [mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())]
            if r[2] < x0 or r[0] > x1 or r[3] < y0 or r[1] > y1:
                continue
            pads.append({"r": r, "net": p.GetNetname(), "ref": f.GetReference(), "num": p.GetNumber(), "F": p.IsOnLayer(pcbnew.F_Cu), "B": p.IsOnLayer(pcbnew.B_Cu), "round": p.GetShape() == pcbnew.PAD_SHAPE_CIRCLE})
    for t in b.GetTracks():
        if t.GetClass() == "PCB_VIA":
            x, y = mm(t.GetX()), mm(t.GetY())
            if x0 - 1 < x < x1 + 1 and y0 - 1 < y < y1 + 1:
                vi.append({"x": x, "y": y, "d": mm(t.GetWidth(pcbnew.F_Cu)), "dr": mm(t.GetDrill()), "net": t.GetNetname()})
        else:
            a, c = (mm(t.GetStart().x), mm(t.GetStart().y)), (mm(t.GetEnd().x), mm(t.GetEnd().y))
            if max(a[0], c[0]) < x0 or min(a[0], c[0]) > x1 or max(a[1], c[1]) < y0 or min(a[1], c[1]) > y1:
                continue
            tr.append({"a": a, "c": c, "w": mm(t.GetWidth()), "L": "F" if t.GetLayer() == pcbnew.F_Cu else "B", "net": t.GetNetname()})
    ol = []
    for d in b.GetDrawings():
        if d.GetLayer() == pcbnew.Edge_Cuts and d.GetShape() == pcbnew.SHAPE_T_SEGMENT:
            ol.append([mm(d.GetStart().x), mm(d.GetStart().y), mm(d.GetEnd().x), mm(d.GetEnd().y)])
    return {"pads": pads, "tr": tr, "vi": vi, "ol": ol, "win": win}


def draw(data, out, titulo, layer, nomes):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, Rectangle
    x0, y0, x1, y1 = data["win"]
    w = x1 - x0
    h = y1 - y0
    fig, ax = plt.subplots(figsize=(14, 14 * h / w + 0.5), dpi=110)
    ax.set_xlim(x0, x1)
    ax.set_ylim(y1, y0)
    ax.set_aspect("equal")
    ax.set_facecolor("#10151c")
    for s in data["ol"]:
        ax.plot([s[0], s[2]], [s[1], s[3]], color="#aaaaaa", lw=1)
    for p in data["pads"]:
        if not ((layer in ("B", "both") and p["B"]) or (layer in ("F", "both") and p["F"])):
            continue
        r = p["r"]
        col = "#d8c15a" if p["B"] else "#6aa0d8"
        if p["net"].startswith("unconnected"):
            col = "#4a4a4a"
        if p["round"]:
            ax.add_patch(Circle(((r[0] + r[2]) / 2, (r[1] + r[3]) / 2), (r[2] - r[0]) / 2, fc=col, ec="none", alpha=0.85))
        else:
            ax.add_patch(Rectangle((r[0], r[1]), r[2] - r[0], r[3] - r[1], fc=col, ec="none", alpha=0.85))
    for t in data["tr"]:
        if layer != "both" and t["L"] != layer:
            continue
        col = "#e8504a" if t["L"] == "B" else "#4a8be8"
        ax.plot([t["a"][0], t["c"][0]], [t["a"][1], t["c"][1]], color=col, lw=max(0.6, t["w"] * 14 * 14 / w * 0.5), solid_capstyle="round", alpha=0.9)
        if nomes:
            ax.text((t["a"][0] + t["c"][0]) / 2, (t["a"][1] + t["c"][1]) / 2, t["net"], color="white", fontsize=5)
    for v in data["vi"]:
        ax.add_patch(Circle((v["x"], v["y"]), v["d"] / 2, fc="#bbbbbb", ec="#222222", lw=0.4))
        ax.add_patch(Circle((v["x"], v["y"]), v["dr"] / 2, fc="#10151c", ec="none"))
    ax.set_title(titulo, color="white")
    fig.patch.set_facecolor("#10151c")
    ax.tick_params(colors="white")
    fig.savefig(out, facecolor=fig.get_facecolor())


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--dump":
        b, o = sys.argv[2], sys.argv[3]
        win = [float(v) for v in sys.argv[4:8]]
        json.dump(dump(b, win), open(o, "w"))
    elif len(sys.argv) > 1 and sys.argv[1] == "--draw":
        data = json.load(open(sys.argv[2]))
        opts = {a.split("=")[0]: a.split("=", 1)[1] for a in sys.argv[5:] if "=" in a}
        draw(data, sys.argv[3], sys.argv[4], opts.get("--layer", "both"), "--nomes" in sys.argv)
    else:
        board, out = sys.argv[1], sys.argv[2]
        win = sys.argv[3:7]
        opts = [a for a in sys.argv[7:]]
        tmp = out + ".json"
        subprocess.run([KICAD_PY, os.path.abspath(__file__), "--dump", board, tmp] + win, check=True)
        titulo = next((a.split("=", 1)[1] for a in opts if a.startswith("--titulo=")), "")
        layer = next((a.split("=", 1)[1] for a in opts if a.startswith("--layer=")), "both")
        subprocess.run([CQ_PY, os.path.abspath(__file__), "--draw", tmp, out, titulo, "x=y", "--layer=" + layer] + (["--nomes"] if "--nomes" in opts else []), check=True)
        os.remove(tmp)
