"""eTutti Slim (C2, step 2): pictures of the RV401 candidates (nothing is applied). CadQuery venv python.
  -> estudos/rv401/planta_pe.png, corte_{atual,prs11r,rk119}.png, comparacao_cortes.png
Run first: dump.py (KiCad python) and the case scripts' outputs (case/out).  Models: PRS11R-415F-S103B1 and RK1191124001 = EasyEDA STEPs by LCSC code (local, modelos/baixados);
the current RK117 = the solid already in case/cena_principal.py (approximation).  RK119 pads = EasyEDA footprint C470537.
"""
import json, os, sys
import numpy as np
import pyvista as pv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle

HERE = os.path.dirname(os.path.abspath(__file__))
SL = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(SL, "case"))
sys.path.insert(0, SL)
import montagem as M  # noqa: E402
import verificacao as V  # noqa: E402
CP, CR, C = M.CP, M.CR, M.CP.C
BX = os.path.join(SL, "modelos", "baixados")
PE = json.load(open(os.path.join(HERE, "pe.json")))["pecas"]
RV = PE["RV401"]
RK119_PADS = [(5, 8.13, 2.5, 2.7), (-5, 8.13, 2.5, 2.7), (6.375, 0, 3.75, 4.0), (-6.375, 0, 3.75, 4.0), (5, -8.13, 2.5, 2.7), (-5, -8.13, 2.5, 2.7), (-2.5, -7.0, 1.3, 2.4), (2.5, -7.0, 1.3, 2.4), (2.0, 7.45, 1.2, 2.1), (0, 7.45, 1.2, 2.1), (-2.0, 7.45, 1.2, 2.1)]
RK119_HOLES = [(0, 0, 2.1), (0, 4.5, 1.6)]


def tr(x, y):                       # footprint local -> board (RV401 is at -90 deg)
    return (RV["x"] - y, RV["y"] + x)


def planta():
    fig, axs = plt.subplots(1, 2, figsize=(16, 7.5))
    for ax, nome in zip(axs, ("PRS11R-415F-S103B1 (mesma furação do RK117: placa não muda)", "RK1191124001 (SMD: pegada nova)")):
        for ref, q in PE.items():
            x0, y0, x1, y1 = q["patio"]
            cor = "#888888" if q["baixo"] else "#1f6b4a"
            ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, ec=cor, lw=0.8, ls=":" if q["baixo"] else "-"))
            if ref != "RV401":
                ax.text((x0 + x1) / 2, (y0 + y1) / 2, ref, fontsize=6, ha="center", va="center", color=cor)
        for p in RV["pads"]:
            ax.add_patch(Rectangle((p[0], p[1]), p[2] - p[0], p[3] - p[1], color="#c9a04a", alpha=0.8))
        cx, cy = RV["x"], RV["y"]
        if nome.startswith("PRS"):
            ax.add_patch(Rectangle((cx - 6.55, cy - 5.85), 13.1, 11.7, fill=False, ec="red", lw=2))
        else:
            ax.add_patch(Rectangle((cx - 9, cy - 7.5), 18, 15, fill=False, ec="red", lw=2))
            for x, y, w, h in RK119_PADS:
                a, b = tr(x - w / 2, y - h / 2), tr(x + w / 2, y + h / 2)
                ax.add_patch(Rectangle((min(a[0], b[0]), min(a[1], b[1])), abs(a[0] - b[0]), abs(a[1] - b[1]), color="red", alpha=0.45))
            for x, y, d in RK119_HOLES:
                ax.add_patch(Circle(tr(x, y), d / 2, color="black"))
        ax.add_patch(Circle((cx, cy), 8.0, fill=False, ec="black", ls="--", lw=0.6))
        ax.set_xlim(97, 148); ax.set_ylim(68, 36); ax.set_aspect("equal"); ax.set_title(nome, fontsize=10)
    fig.suptitle("Pé da placa, vista de cima (mm, coordenadas do KiCad). Amarelo: pads atuais; vermelho: candidato; pontilhado cinza: peças da face de baixo; tracejado preto: knob D16", fontsize=10)
    fig.savefig(os.path.join(HERE, "planta_pe.png"), dpi=130, bbox_inches="tight")


def tess(path):
    """own tessellation, solid by solid and face by face (the STL round trip left a stray facet across the RK119)"""
    import cadquery as cq
    parts = []
    for so in cq.importers.importStep(path).vals():
        for fc in so.Faces():
            v, f = fc.tessellate(0.02, 0.2)
            if f:
                parts.append(pv.PolyData(np.array([(q.x, q.y, q.z) for q in v]), np.hstack([[3, *t] for t in f])))
    return parts[0].merge(parts[1:], merge_points=False)


def candidate(kind):
    A = CP.affine_for("RV401")
    if kind == "prs11r":
        m = tess(os.path.join(BX, "prs11r_C17371045.step"))
        p = np.array(m.points)
        m.points = np.column_stack([p[:, 0], p[:, 1] - 0.25, p[:, 2] + 6.8])
    else:
        m = tess(os.path.join(BX, "rk119_RK1191124001_C470537.step"))
        p = np.array(m.points)
        m.points = np.column_stack([p[:, 0], p[:, 1], p[:, 2] + 5.0])
    out = CP.place(m, A, (0, 0), yflip=True, top=True)
    out.flip_faces(inplace=True)
    print(kind, "z %.2f..%.2f x %.2f..%.2f y %.2f..%.2f" % (out.bounds[4], out.bounds[5], out.bounds[0], out.bounds[1], out.bounds[2], out.bounds[3]))
    return out


def main():
    t0 = V.inicio()
    planta()
    meshes = CP.build()
    for kind in ("atual", "prs11r", "rk119"):
        ms = meshes
        if kind != "atual":
            ms = [t for t in meshes if t[3] != "RV401"] + [(candidate(kind), "#3b6ea5", 1.0, "RV401")]
        CR.shot(ms, "rv401_corte_" + kind, normal=(0, 1, 0), origin=(0, C.VOL[1], 0), cam=[(C.VOL[0], -100, 20), (C.VOL[0], C.VOL[1], 20), (0, 0, 1)], size=(1200, 900), scale=18)
    fig, axs = plt.subplots(1, 3, figsize=(18, 5.6))
    tit = {"atual": "RK117111400C (atual; sólido aproximado)\nponta 31,25 (cortada), chato no knob 6,75 mm, curso 0,5",
           "prs11r": "PRS11R-415F-S103B1 (recomendado)\nponta 29,8 sem cortar, chato no knob 5,0 mm, curso 0,5",
           "rk119": "RK1191124001\nponta 28,0, chato no knob 3,85 mm, curso 1,5 (knob bate 0,4 no rebaixo)"}
    for ax, k in zip(axs, tit):
        src = os.path.join(CR.REN, "rv401_corte_%s.png" % k)
        dst = os.path.join(HERE, "corte_%s.png" % k)
        os.replace(src, dst)
        ax.imshow(plt.imread(dst)); ax.set_title(tit[k], fontsize=10); ax.axis("off")
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "comparacao_cortes.png"), dpi=130)
    V.exige([os.path.join(HERE, n) for n in ("planta_pe.png", "corte_atual.png", "corte_prs11r.png", "corte_rk119.png", "comparacao_cortes.png")], t0, "imagens_rv401")


if __name__ == "__main__":
    main()
