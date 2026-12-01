"""eTutti Slim (R20SL / A11): plan of the board's FOOT with the jack moved down the left wall (option d), the knob line and the new posts.  Stdlib only (SVG), data from
pcb/principal/posicao_principal.json (the placement) and case/envelope_principal.json (the outline).

    python etutti/hardware/slim/case/planta_pe_a11.py    -> case/renders/a11_planta_pe.svg
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..")))
import verificacao as V  # noqa: E402

POS = json.load(open(os.path.join(HERE, "..", "pcb", "principal", "posicao_principal.json"), encoding="utf-8"))
ENV = json.load(open(os.path.join(HERE, "envelope_principal.json"), encoding="utf-8"))
K = 14.0
X0, X1, Y0, Y1 = -100.0, -30.0, 28.0, 71.0


def px(x):
    return 20 + (x - X0) * K


def py(y):
    return 40 + (Y1 - y) * K


def rect(r, fill, op=0.5, stroke="#333", dash=None):
    return '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" fill-opacity="%.2f" stroke="%s" stroke-width="1"%s/>' % (
        px(r[0]), py(r[3]), (r[2] - r[0]) * K, (r[3] - r[1]) * K, fill, op, stroke, ' stroke-dasharray="%s"' % dash if dash else "")


def text(x, y, t, size=11, anchor="middle", color="#222"):
    return '<text x="%.1f" y="%.1f" font-size="%d" text-anchor="%s" fill="%s">%s</text>' % (px(x), py(y), size, anchor, color, t)


def main():
    T0 = V.inicio()
    W, H = int((X1 - X0) * K + 40), int((Y1 - Y0) * K + 60)
    s = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-family="Arial,Helvetica,sans-serif">' % (W, H, W, H),
         '<rect width="%d" height="%d" fill="#fbf9f4"/>' % (W, H),
         '<text x="12" y="20" font-size="14" font-weight="bold">R20SL / A11: pe da placa com a tomada de fone na parede esquerda (y 42,0), linha dos knobs y 55,5 (mm, quadro do instrumento)</text>']
    c = ENV["placa"]["contorno"]
    s.append('<polygon points="%s" fill="#2e7d32" fill-opacity="0.18" stroke="#1b5e20" stroke-width="2"/>' % " ".join("%.1f,%.1f" % (px(x), py(y)) for x, y in c))
    # bay (below y 36.2) and the battery's top end
    bay = ENV["baia_bateria"]
    s.append(rect((bay["x"][0], 28.0, bay["x"][1], bay["y"][1]), "#c7b9a5", 0.35, dash="5,3"))
    s.append(text(-78, 33.0, "baia (acaba em y %.1f); bateria 31,0 x 42,5 x 8,5 sob a placa-pe: nao" % bay["y"][1], 10))
    w = ENV["paredes_internas"]["esquerda_x"]
    s.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#555" stroke-width="3"/>' % (px(w), py(Y0), px(w), py(Y1)))
    for ref, col, lab in (("J301", "#2b2b2b", "J301 tomada"), ("J201", "#888", "J201 USB-C"), ("J202", "#d98e04", "J202 pads da bateria")):
        p = POS["pecas"][ref]
        s.append(rect(p["patio"], col, 0.35))
        s.append(text((p["patio"][0] + p["patio"][2]) / 2, (p["patio"][1] + p["patio"][3]) / 2, lab, 10))
    for ref, col, lab in (("SW401", "#8d8d8d", "SRBV registros"), ("RV401", "#b0b7bd", "RK117 volume"), ("D401", "#f4c20d", "LED")):
        p = POS["pecas"][ref]
        s.append(rect(p["patio"], col, 0.45, dash="4,2"))
        s.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="none" stroke="#111" stroke-width="1.5"/>' % (px(p["x"]), py(p["y"]), (8.0 if ref != "D401" else 1.5) * K))
        s.append(text(p["x"], p["y"] - 0.4, "%s (%.1f; %.1f)" % (lab, p["x"], p["y"]), 10))
    for (x, y) in POS["pilares"]["usados"]:
        if X0 < x < X1 and Y0 < y < Y1:
            s.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#c0392b" fill-opacity="0.25" stroke="#c0392b"/>' % (px(x), py(y), 3.0 * K))
            s.append(text(x, y, "H", 10, color="#c0392b"))
    for k, (x, y) in (("H6 registros", POS["pilares"]["novos_reservados"]["registros"]), ("H7 volume", POS["pilares"]["novos_reservados"]["volume"])):
        s.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#1565c0" fill-opacity="0.25" stroke="#1565c0"/>' % (px(x), py(y), 3.0 * K))
        s.append(text(x, y + 0.3, k, 9, color="#1565c0"))
    s.append(text(-65, 70, "faixa mais alta do tampo y 54,45...67,75 (centro 61,10); linha em y 55,5", 10))
    s.append("</svg>")
    path = os.path.join(HERE, "renders", "a11_planta_pe.svg")
    V.forcar("planta_pe_a11")
    open(path, "w", encoding="utf-8").write("\n".join(s))
    print(path)
    V.exige([path], T0, "planta_pe_a11")


if __name__ == "__main__":
    main()
