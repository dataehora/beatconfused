#!/usr/bin/env python3
"""Liebling V1: página com os desenhos esquemáticos do posicionamento (face de cima e de baixo) e os renders 3D básicos de fundo claro
com acabamentos ENIG. Escreve liebling_v1_posicionamento.html (imagens por caminho relativo, em ../pcb/build)."""
import os

import proto_r3 as P

CSS = P.CSS + """
img{max-width:100%;height:auto;display:block;border-radius:8px}
.note{font-size:.85rem;color:var(--mut)}
table{border-collapse:collapse;width:100%;font-size:.88rem}td,th{padding:5px 8px;border-bottom:1px solid #2a2a34;text-align:left}
th{color:var(--mut);font-weight:600}
"""

B = "../pcb/build/"


def page():
    rows = [
        ["Face de cima (32 peças)", "plugue GCT (36; 0), 2 microfones (6,5; 11) e (65,5; 11), 15 LEDs brancos (y 7,0), 12 LEDs do medidor (y 17,2), 2 botões TS-1187A (17,1; 7,0) e (54,9; 7,0)"],
        ["Face de baixo (70 peças + 6 pontos de teste)", "RP2350A (18,0; 13,0), flash (28,0; 16,0), cristal (18,85; 19,2), indutor (16,4; 7,55), 2 × ULN2003A (35,75; 16,25) e (54,0; 16,0), LDO (52,3; 7,6), ESD (52,3; 3,0), 38 resistores e 24 capacitores"],
        ["Zonas", "luvas de espuma x < 13,3 e x > 58,7 (sem peça alta); zona do plugue x 30,5 a 41,5, y 0 a 3,5; faixa de flexão x 22 a 50, y 0 a 12 (cobre sólido, sem cerâmico nem cristal)"],
        ["Verificações", "DRC 0 erros e 0 avisos de posicionamento; paridade com o esquema 0; folga mínima entre pátios 0,26 mm; 231 ligações ainda sem trilha (esperado: nada roteado)"],
    ]
    t = "".join("<tr><td><b>%s</b></td><td>%s</td></tr>" % tuple(r) for r in rows)
    return """<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>Liebling · V1 posicionamento</title><style>%s</style></head><body><main>
<h1>Liebling<small>V1 · POSICIONAMENTO</small></h1>
<p class="sub">Posicionamento inicial aprovado em 28 nov 2026. Nada roteado. Placa 72 × 22 × 1,0 mm, máscara preta fosca, ENIG, duas faces.</p>
<h2>Layout esquemático</h2>
<div class="card"><img src="%sesquema_v1_cima.svg" alt="Esquema da face de cima"></div>
<div class="card"><img src="%sesquema_v1_baixo.svg" alt="Esquema da face de baixo"></div>
<div class="card"><table><tr><th></th><th>Posições (mm)</th></tr>%s</table></div>
<h2>Modelo renderizado, fundo claro, ENIG</h2>
<p class="sub">Máscara preta fosca, cobre dourado (ENIG) na marca, no contorno e nos anéis, serigrafia branca. A arte final entra na placa só na E5; estas imagens aplicam a arte do design numa cópia só para visualizar. Os LEDs usam o modelo genérico branco da biblioteca: as cores reais são as da lista de peças.</p>
<div class="card"><img src="%sv1_arte_claro_perspectiva.png" alt="Perspectiva da frente"></div>
<div class="card"><img src="%sv1_arte_claro_cima.png" alt="Face de cima"></div>
<div class="grid g2"><div class="card"><img src="%sv1_arte_claro_perspectiva_baixo.png" alt="Perspectiva de trás"></div>
<div class="card"><img src="%sv1_arte_claro_baixo.png" alt="Face de baixo"></div></div>
</main></body></html>""" % (CSS, B, B, t, B, B, B, B)


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, "liebling_v1_posicionamento.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(page())
    print(path)
