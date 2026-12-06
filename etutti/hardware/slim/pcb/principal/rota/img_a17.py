"""A17: plan of the RT1062's top-edge region before / after the crystals move. Run with the CadQuery venv python (matplotlib).
    python etutti/hardware/slim/pcb/principal/rota/img_a17.py [json_antes]   -> pcb/principal/img/a17_cristais_antes_depois.png
'antes' = posicao_principal.json of origin/main (git show), 'depois' = the file on disk."""
import json, os, subprocess, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.normpath(os.path.join(HERE, "..", "img"))
REL = "etutti/hardware/slim/pcb/principal/posicao_principal.json"
depois = json.load(open(os.path.join(HERE, "..", "posicao_principal.json"), encoding="utf-8"))
antes = json.loads(subprocess.check_output(["git", "show", "origin/main:" + REL]).decode("utf-8"))
XTAL = ("XTALI", "XTALO", "RTC_XTALI", "RTC_XTALO")
FOC = ("Y101", "Y102", "C120", "C121", "C122", "C123", "R102", "R103")
COL = {"XTALI": "#b3261e", "XTALO": "#e07b00", "RTC_XTALI": "#1f5fa8", "RTC_XTALO": "#2a9d8f"}
fig, axs = plt.subplots(1, 2, figsize=(16, 9))
for ax, d, t in zip(axs, (antes, depois), ("ANTES (main)", "DEPOIS (A17)")):
    ax.set_title(t)
    ex = d["escape_bga"]["retangulo"]
    ax.add_patch(Rectangle((ex[0], ex[1]), ex[2] - ex[0], ex[3] - ex[1], fill=False, ls="--", ec="#888"))
    for r, p in d["pecas"].items():
        c = p["patio"]
        if c[2] < -66 or c[0] > -30 or c[3] < 2 or c[1] > 50:
            continue
        foc = r in FOC or r == "U101"
        ax.add_patch(Rectangle((c[0], c[1]), c[2] - c[0], c[3] - c[1], fill=foc, fc="#ffe9b0" if foc else "none", ec="#222" if foc else "#aaa", lw=1.2 if foc else 0.6, ls="-" if p["lado"] == "baixo" else ":"))
        if foc or c[3] - c[1] > 3:
            ax.text((c[0] + c[2]) / 2, (c[1] + c[3]) / 2, r, ha="center", va="center", fontsize=7)
    P = {}
    for p in d["pads"]:
        if p["net"] in XTAL and p["ref"] in FOC + ("U101",):
            P.setdefault(p["net"], []).append(p)
            ax.plot(p["x"], p["y"], "s", ms=4, color=COL[p["net"]])
    tot = []
    for n, ps in P.items():
        u = [q for q in ps if q["ref"] == "U101"][0]
        for q in ps:
            if q["ref"] in ("Y101", "Y102"):
                ax.plot([u["x"], q["x"]], [u["y"], q["y"]], "-", color=COL[n], lw=1.5)
                tot.append("%s %.1f mm (reta)" % (n, ((u["x"] - q["x"]) ** 2 + (u["y"] - q["y"]) ** 2) ** 0.5))
    ax.text(0.01, 0.01, "\n".join(tot), transform=ax.transAxes, fontsize=8, va="bottom")
    ax.set_xlim(-66, -30); ax.set_ylim(2, 50); ax.set_aspect("equal"); ax.grid(alpha=.2)
fig.suptitle("A17 - cristais Y101/Y102 e capacitores junto da borda de cima do RT1062 (vista de cima: x direita, y para tras)")
fig.savefig(os.path.join(IMG, "a17_cristais_antes_depois.png"), dpi=110, bbox_inches="tight")
print("ok")
