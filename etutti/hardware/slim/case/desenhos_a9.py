"""eTutti Slim (R18SL / A9): the Design's drawings of the knob stack (cuts with dimensions) and of the volume / register markings.  Stdlib only (writes SVG).

    python etutti/hardware/slim/case/desenhos_a9.py    -> case/renders/a9_corte_volume.svg, a9_corte_registros.svg, a9_marcacoes.svg

All numbers are the ones in knob_a9.py (the knob), RESTRICOES_CASE / case.py (the lid) and the Alps drawings (RK117 catalogue p.31, SRBV catalogue p.141); the lid's height under the knob is the
case.S() value at the knob's y: here the HIGHEST point of the lid (22.0), the worst case for the gap.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..")))
import verificacao as V  # noqa: E402

OUT = os.path.join(HERE, "renders")
os.makedirs(OUT, exist_ok=True)
K = 14.0                                       # px per mm
Z0 = 6.0                                       # drawing starts at z 6 (the board's bottom face is 6.8)


def svg_open(w, h, title):
    return ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-family="Arial,Helvetica,sans-serif" font-size="11">' % (w, h, w, h),
            '<rect width="%d" height="%d" fill="#fbf9f4"/>' % (w, h), '<text x="12" y="20" font-size="14" font-weight="bold">%s</text>' % title]


def zx(z):
    return 560 - (z - Z0) * K


def rect(x0, z0, x1, z1, fill, stroke="#333", op=1.0, dash=None):
    return '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" stroke="%s" stroke-width="1" fill-opacity="%.2f"%s/>' % (
        x0, zx(z1), x1 - x0, (z1 - z0) * K, fill, stroke, op, ' stroke-dasharray="%s"' % dash if dash else "")


def dim_v(xm, z0, z1, label, side=1):
    x = xm
    y0, y1 = zx(z0), zx(z1)
    s = ['<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#c0392b" stroke-width="1"/>' % (x, y0, x, y1)]
    for y in (y0, y1):
        s.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#c0392b" stroke-width="1"/>' % (x - 4, y, x + 4, y))
    s.append('<text x="%.1f" y="%.1f" fill="#c0392b" text-anchor="%s">%s</text>' % (x + side * 7, (y0 + y1) / 2 + 4, "start" if side > 0 else "end", label))
    return s


def section(nome, title, d):
    """d: dict with the z levels of one pot + knob."""
    W, Hh = 900, 600
    s = svg_open(W, Hh, title)
    cx = 300.0
    # board
    s.append(rect(60, 6.8, 540, 8.0, "#2e7d32", op=0.8))
    s.append('<text x="64" y="%.1f" fill="#fff" font-size="10">placa 1,2 mm (face de baixo z 6,8; topo z 8,0)</text>' % (zx(7.4) + 4))
    # pot body + bushing + shaft
    s.append(rect(cx - d["corpo_w"] / 2 * K, 8.0, cx + d["corpo_w"] / 2 * K, d["corpo_topo"], "#b0b7bd"))
    s.append(rect(cx - 3.5 * K, d["corpo_topo"], cx + 3.5 * K, d["bucha_topo"], "#9aa3ab"))
    s.append(rect(cx - 3.0 * K, d["bucha_topo"], cx + 3.0 * K, d["ponta"], "#d8dde1"))
    if d["ponta_original"] > d["ponta"]:
        s.append(rect(cx - 3.0 * K, d["ponta"], cx + 3.0 * K, d["ponta_original"], "#ffffff", stroke="#c0392b", op=0.0, dash="4,3"))
    # lid (skin 1.5 mm), hole
    lt, lb = d["tampo_topo"], d["tampo_topo"] - 1.5
    hole = d["furo_tampo"] / 2 * K
    s.append(rect(60, lb, cx - hole, lt, "#e0c9a6"))
    s.append(rect(cx + hole, lb, 540, lt, "#e0c9a6"))
    s.append('<text x="64" y="%.1f" font-size="10">tampo (pele 1,5 mm), topo no ponto mais alto z %.1f</text>' % (zx(lt) - 5, lt))
    # knob
    kb, kt = 23.0, 31.0
    kw = 8.0 * K
    s.append(rect(cx - kw, kb, cx + kw, kt, "#2b2b2b", op=0.9))
    cbz = kb + d["cb"]
    s.append(rect(cx - 3.15 * K, kb, cx + 3.15 * K, cbz, "#fbf9f4", op=1.0))
    s.append(rect(cx - 3.05 * K, cbz, cx + 3.05 * K, 30.2, "#fbf9f4", op=1.0))
    # shaft over the knob's holes (redraw)
    s.append(rect(cx - 3.0 * K, max(d["bucha_topo"], kb - 0.0), cx + 3.0 * K, d["ponta"], "#d8dde1"))
    # dimensions
    xl = 90.0
    for (z0, z1, lab) in d["cotas_esq"]:
        s += dim_v(xl, z0, z1, lab, side=1)
        xl += 0
    xr = 590.0
    s += dim_v(xr, 23.0, 31.0, "knob 8,0 (z 23,0 a 31,0)")
    s += dim_v(xr + 70, d["tampo_topo"], 23.0, "folga %.1f (repouso)" % (23.0 - d["tampo_topo"]))
    s += dim_v(xr + 100, d["flat0"], d["ponta"], "chato engatado %.1f" % d["encaixe"])
    s.append('<text x="%.1f" y="%.1f" font-size="10" fill="#c0392b" text-anchor="middle">curso da chave de 0,5 mm: o knob desce 0,5 (folga 0,5 apertado)</text>' % (cx, zx(31) - 14) if d.get("curso") else "")
    s.append("</svg>")
    path = os.path.join(OUT, nome)
    open(path, "w", encoding="utf-8").write("\n".join(s))
    return path


def marks():
    W, Hh = 900, 470
    s = svg_open(W, Hh, "R18SL / A9: marcacoes no tampo (planta, em volta de cada knob D16; mm; rebaixo de 0,3 mm com tinta)")
    sc = 16.0
    for (cx, cy, nome, kind) in ((230, 250, "VOLUME", "vol"), (660, 250, "REGISTROS", "reg")):
        s.append('<circle cx="%d" cy="%d" r="%.1f" fill="#2b2b2b"/>' % (cx, cy, 8.0 * sc))
        s.append('<line x1="%d" y1="%d" x2="%d" y2="%.1f" stroke="#fff" stroke-width="3"/>' % (cx, cy - 2.8 * sc, cx, cy - 7.0 * sc))
        s.append('<text x="%d" y="30" text-anchor="middle" font-size="13" font-weight="bold">%s</text>' % (cx, nome))
        if kind == "vol":
            angs = [-150 + 30 * i for i in range(11)]
            for i, a in enumerate(angs):
                r0, r1 = 9.3 * sc, (11.3 if i in (0, 5, 10) else 10.5) * sc
                x0, y0 = cx + r0 * math.sin(math.radians(a)), cy - r0 * math.cos(math.radians(a))
                x1, y1 = cx + r1 * math.sin(math.radians(a)), cy - r1 * math.cos(math.radians(a))
                s.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#222" stroke-width="%.1f"/>' % (x0, y0, x1, y1, 0.5 * sc))
            s.append('<text x="%.1f" y="%.1f" text-anchor="middle" font-size="12">0</text>' % (cx - 11.8 * sc * math.sin(math.radians(30)) - 14, cy + 11.8 * sc * math.cos(math.radians(30)) + 12))
            s.append('<text x="%.1f" y="%.1f" text-anchor="middle" font-size="12">10</text>' % (cx + 11.8 * sc * math.sin(math.radians(30)) + 14, cy + 11.8 * sc * math.cos(math.radians(30)) + 12))
            s.append('<text x="%d" y="%d" text-anchor="middle" font-size="11" fill="#555">11 marcas, 30 graus, de -150 a +150; 0, 5 e 10 mais longas</text>' % (cx, 425))
        else:
            names = ["L", "LM", "M", "MM", "MH", "LH", "H"]
            for i, a in enumerate(range(-90, 91, 30)):
                r0, r1 = 9.3 * sc, 11.0 * sc
                x0, y0 = cx + r0 * math.sin(math.radians(a)), cy - r0 * math.cos(math.radians(a))
                x1, y1 = cx + r1 * math.sin(math.radians(a)), cy - r1 * math.cos(math.radians(a))
                s.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#222" stroke-width="%.1f"/>' % (x0, y0, x1, y1, 0.5 * sc))
                xt, yt = cx + 12.6 * sc * math.sin(math.radians(a)), cy - 12.6 * sc * math.cos(math.radians(a))
                s.append('<text x="%.1f" y="%.1f" text-anchor="middle" font-size="12" font-weight="bold">%s</text>' % (xt, yt + 4, names[i]))
            s.append('<text x="%d" y="%d" text-anchor="middle" font-size="11" fill="#555">7 posicoes, 30 graus (180 graus); letras de 2,0 mm; ordem fisica: conferir com a peca</text>' % (cx, 425))
    s.append('<text x="450" y="460" text-anchor="middle" font-size="11" fill="#555">processo proposto: rebaixo de 0,3 mm x 0,5 mm de largura (o MJF faz 0,5) com tinta; a linha branca do knob aponta para a marca</text>')
    s.append("</svg>")
    path = os.path.join(OUT, "a9_marcacoes.svg")
    open(path, "w", encoding="utf-8").write("\n".join(s))
    return path


def main():
    T0 = V.inicio()
    V.forcar("desenhos_a9")
    vol = dict(corpo_w=11.7, corpo_topo=14.5, bucha_topo=21.5, ponta=30.1, ponta_original=34.5, tampo_topo=22.0, furo_tampo=8.6, cb=1.5, flat0=24.5, encaixe=5.6, curso=True,
               cotas_esq=[(8.0, 14.5, "corpo 6,5"), (14.5, 21.5, "bucha D7 x 7"), (21.5, 30.1, "eixo D6 (corte: 34,5 -> 30,1)")])
    reg = dict(corpo_w=16.2, corpo_topo=15.5, bucha_topo=22.5, ponta=30.1, ponta_original=35.5, tampo_topo=22.0, furo_tampo=10.4, cb=0.5, flat0=23.5, encaixe=6.6, curso=False,
               cotas_esq=[(8.0, 15.5, "corpo 7,5"), (15.5, 22.5, "bucha M9 x 7"), (22.5, 30.1, "eixo D6 (corte: 35,5 -> 30,1)")])
    p = [section("a9_corte_volume.svg", "R18SL / A9: corte do VOLUME (Alps RK117 com chave, L1 = 20 de linha), cotas em mm, z do quadro do instrumento", vol),
         section("a9_corte_registros.svg", "R18SL / A9: corte dos REGISTROS (Alps SRBV170501), cotas em mm", reg), marks()]
    for x in p:
        print(x)
    V.exige(p, T0, "desenhos_a9")


if __name__ == "__main__":
    main()
