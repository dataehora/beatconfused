"""C3: draws the footprints of pads.json (component-side view) with pad numbers and nets. Usage: desenha.py pads.json out.png ref [ref...]"""
import json, math, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
D = json.load(open(sys.argv[1]))
refs = sys.argv[3:]
n = len(refs); cols = min(3, n); rows = math.ceil(n / cols)
fig, axs = plt.subplots(rows, cols, figsize=(7 * cols, 7 * rows), squeeze=False)
for a in axs.flat: a.axis("off")
for a, ref in zip(axs.flat, refs):
    f = D[ref]; a.axis("on")
    for p in f["pads"]:
        w, h = (p["h"], p["w"]) if p["rot"] == 90 else (p["w"], p["h"])
        a.add_patch(Rectangle((p["x"] - w / 2, p["y"] - h / 2), w, h, fc="#ccc" if p["npth"] else "#d89a4a", ec="k", lw=0.5))
        if p["drill"][0]:
            a.add_patch(Circle((p["x"], p["y"]), min(p["drill"]) / 2, fc="white", ec="k", lw=0.5))
        if p["n"]:
            a.text(p["x"], p["y"], "%s\n%s" % (p["n"], p["net"].replace("unconnected-", "nc ")[:14]), fontsize=6.5, ha="center", va="center", clip_on=True)
    xs = [p["x"] for p in f["pads"]]; ys = [p["y"] for p in f["pads"]]
    m = 1.5
    a.set_xlim(min(xs) - m, max(xs) + m); a.set_ylim(max(ys) + m, min(ys) - m); a.set_aspect("equal")
    a.set_title("%s %s %s (%s)" % (ref, f["value"], f["fp"][:30], "baixo" if f["bottom"] else "cima"), fontsize=9)
fig.tight_layout(); fig.savefig(sys.argv[2], dpi=110)
