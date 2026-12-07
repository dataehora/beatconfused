"""B4: dump a board (KiCad python:  vista.py dump <board> <json>) and draw a window of it (CadQuery venv:  vista.py draw <json> <png> x0 y0 x1 y1 [layers]). Board coordinates, y down."""
import json
import sys


def dump(board, out):
    import pcbnew
    mm = pcbnew.ToMM
    b = pcbnew.LoadBoard(board)
    d = {"pads": [], "tracks": [], "vias": [], "edge": [], "rats": []}
    L = {pcbnew.F_Cu: "F", pcbnew.In1_Cu: "I1", pcbnew.In2_Cu: "I2", pcbnew.B_Cu: "B"}
    for f in b.GetFootprints():
        for p in f.Pads():
            bb = p.GetBoundingBox()
            d["pads"].append([f.GetReference(), p.GetNumber(), p.GetNetname(), mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom()),
                              p.IsOnLayer(pcbnew.F_Cu), p.IsOnLayer(pcbnew.B_Cu), p.HasHole()])
    for t in b.GetTracks():
        if t.Type() == pcbnew.PCB_VIA_T:
            d["vias"].append([t.GetNetname(), mm(t.GetPosition().x), mm(t.GetPosition().y), mm(t.GetWidth(pcbnew.F_Cu))])
        else:
            d["tracks"].append([t.GetNetname(), L.get(t.GetLayer()), mm(t.GetStart().x), mm(t.GetStart().y), mm(t.GetEnd().x), mm(t.GetEnd().y), mm(t.GetWidth())])
    for s in b.GetDrawings():
        if s.GetLayer() == pcbnew.Edge_Cuts and hasattr(s, "GetStart"):
            d["edge"].append([mm(s.GetStart().x), mm(s.GetStart().y), mm(s.GetEnd().x), mm(s.GetEnd().y)])
    json.dump(d, open(out, "w"))


def draw(js, png, x0, y0, x1, y1, layers="F,B", labels=True, title=""):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, Rectangle
    d = json.load(open(js))
    w, h = x1 - x0, y1 - y0
    s = min(22 / w, 18 / h)
    fig, ax = plt.subplots(figsize=(w * s, h * s), dpi=110)
    col = {"F": "#c0392b", "B": "#1f5fbf", "I1": "#c08a00", "I2": "#1a8a3a"}
    lay = layers.split(",")
    for e in d["edge"]:
        ax.plot([e[0], e[2]], [e[1], e[3]], color="k", lw=1)
    for p in d["pads"]:
        ref, n, net, a, b_, c, e, f, bk, hole = p
        if c < x0 or a > x1 or e < y0 or b_ > y1 or not (hole or (bk and "B" in lay) or (f and "F" in lay)):
            continue
        ax.add_patch(Rectangle((a, b_), c - a, e - b_, fc="#888" if hole else ("#9ec1ee" if bk else "#f0a9a0"), ec="none", alpha=0.8))
        if labels and net and not net.startswith("unconnected"):
            ax.text((a + c) / 2, (b_ + e) / 2, "%s.%s\n%s" % (ref, n, net), fontsize=min(6.5, s * 7), ha="center", va="center", clip_on=True)
    pt = s * 72
    for t in d["tracks"]:
        if t[1] in lay:
            ax.plot([t[2], t[4]], [t[3], t[5]], color=col[t[1]], lw=t[6] * pt, solid_capstyle="round", alpha=0.7)
    for v in d["vias"]:
        ax.add_patch(Circle((v[1], v[2]), v[3] / 2, fc="#555", ec="none"))
    ax.set_xlim(x0, x1)
    ax.set_ylim(y1, y0)
    ax.set_aspect("equal")
    if title:
        ax.set_title(title, fontsize=13)
    fig.tight_layout()
    fig.savefig(png)
    plt.close(fig)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "dump":
        dump(a[1], a[2])
    else:
        draw(a[1], a[2], *map(float, a[3:7]), *(a[7:8] or ["F,B"]))
