"""Session B3d: bar chart of the routing alternatives (open links and DRC errors). CadQuery venv python (matplotlib)."""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# (label, errors, open) as measured by drc_b3b.py (DRU_C=1) in this session
DADOS = [("s0 antes (keepout)", 10, 92), ("s1 sem areas", 38, 52), ("s2 sem BGA keepout", 122, 28), ("a1 40 passes", 148, 19), ("a2 BGA keepout", 33, 51),
         ("a3 In1 sinal", 184, 15), ("a4 sem escape", 186, 15), ("b1 solto", 16, 25), ("b3 solto In1", 32, 20), ("c1 prefan", 139, 18), ("c3 prefan In1", 132, 24),
         ("c4 prefan In1 c130", 165, 24), ("a1 + limpeza", 10, 28), ("b1 + limpeza", 6, 31), ("c4 + limpeza", 8, 32), ("b1 + proprio (r_b1)", 8, 16),
         ("d1 + proprio (ESCOLHIDA)", 6, 16)]

fig, ax = plt.subplots(figsize=(11, 8))
y = range(len(DADOS))
ax.barh([i - 0.2 for i in y], [d[2] for d in DADOS], 0.4, label="ligacoes abertas", color="#2a6fb0")
ax.barh([i + 0.2 for i in y], [d[1] for d in DADOS], 0.4, label="erros de DRC", color="#d9822b")
for i, d in enumerate(DADOS):
    ax.text(d[2] + 1, i - 0.2, str(d[2]), va="center", fontsize=8)
    ax.text(d[1] + 1, i + 0.2, str(d[1]), va="center", fontsize=8)
ax.set_yticks(list(y), [d[0] for d in DADOS])
ax.invert_yaxis()
ax.set_title("B3d: alternativas de roteamento (meta: 0 e 0)")
ax.legend()
fig.tight_layout()
fig.savefig(os.path.join(os.path.dirname(os.path.abspath(__file__)), "img_b3d", "comparacao.png"), dpi=130)
print("img_b3d/comparacao.png")
