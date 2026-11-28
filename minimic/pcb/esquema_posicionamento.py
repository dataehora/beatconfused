#!/usr/bin/env python3
"""Liebling V1: desenhos esquemáticos do posicionamento (face de cima e face de baixo), a partir de build/pecas_v1.json
(gerado por dump_pecas_v1.py) e das zonas do design/pcb_envelope.json. Só biblioteca padrão.
Escreve build/esquema_v1_cima.svg e build/esquema_v1_baixo.svg (a de baixo vista de trás, espelhada em x, como se a placa virasse)."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
W, D = 72.0, 22.0
S = 12.0  # px por mm
M = 6.0   # margem em mm

COLOR = {  # função -> (preenchimento, traço)
    "usb": ("#c3c7ce", "#6b7078"), "mic": ("#cfd2d8", "#6b7078"), "mcu": ("#5aa0ff", "#1d4f99"), "mem": ("#7ec3ff", "#1d4f99"),
    "pot": ("#ffb347", "#a8640a"), "drv": ("#ff7b6b", "#a8332a"), "led_g": ("#3ddc6a", "#1f8a3e"), "led_y": ("#ffd23f", "#b08a00"),
    "led_r": ("#ff4a3d", "#a3281f"), "led_b": ("#4aa8ff", "#1d4f99"), "led_w": ("#f1f1ea", "#9a9a90"), "btn": ("#8d929c", "#4a4e56"),
    "clk": ("#c59bff", "#6b3aa8"), "pas": ("#d8d8e0", "#8a8a96"), "tp": ("#c9a24a", "#7a5e1c"), "ind": ("#ffb347", "#a8640a"),
}


def func(r):
    ref, val = r["ref"], r["value"].lower()
    if ref.startswith("J"): return "usb"
    if ref.startswith("MK"): return "mic"
    if ref.startswith("SW"): return "btn"
    if ref.startswith("TP"): return "tp"
    if ref.startswith("Y"): return "clk"
    if ref.startswith("L"): return "ind"
    if ref == "U1": return "mcu"
    if ref == "U2": return "mem"
    if ref in ("U3", "U6"): return "pot"
    if ref in ("U4", "U5"): return "drv"
    if ref.startswith("D"):
        return {"green": "led_g", "yellow": "led_y", "red": "led_r", "blue": "led_b", "white": "led_w"}.get(val, "led_w")
    return "pas"


def outline_pts(inset=0.0):
    pts = [(1.5, 0), (W - 1.5, 0), (W, 1.5), (W, D - 3), (W - 3, D), (3, D), (0, D - 3), (0, 1.5)]
    return pts


def tx(x, mirror):
    return (W - x) if mirror else x


def svg(parts, side, env, titulo):
    mirror = side == "B"
    width, height = (W + 2 * M) * S, (D + 2 * M + 5) * S
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %.0f %.0f" font-family="system-ui,Segoe UI,sans-serif">' % (width, height),
         '<rect width="100%" height="100%" fill="#f4f4f1"/>',
         '<text x="%.0f" y="%.0f" font-size="17" fill="#222" font-weight="700">%s</text>' % (M * S, 2.6 * S, titulo)]
    ox, oy = M * S, M * S

    def P(x, y):
        return "%.1f,%.1f" % (ox + tx(x, mirror) * S, oy + y * S)

    def rect(x0, y0, x1, y1, **kw):
        a, b = tx(x0, mirror), tx(x1, mirror)
        xa, xb = min(a, b), max(a, b)
        attrs = " ".join('%s="%s"' % (k.replace("_", "-"), v) for k, v in kw.items())
        return '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" %s/>' % (ox + xa * S, oy + y0 * S, (xb - xa) * S, (y1 - y0) * S, attrs)

    # placa
    o.append('<polygon points="%s" fill="#1b1b20" stroke="#000" stroke-width="2"/>' % " ".join(P(*p) for p in outline_pts()))
    # zonas
    for k in env["keepouts"]:
        if k["id"] in ("KO_SLEEVE_L", "KO_SLEEVE_R"):
            o.append(rect(k["x0"], k["y0"], k["x1"], k["y1"], fill="#7a7a82", opacity=".45", stroke="#cfcfd6", stroke_width="1", stroke_dasharray="5 4"))
        elif k["id"] == "KO_PLUG":
            o.append(rect(k["x0"], k["y0"], k["x1"], k["y1"], fill="none", stroke="#ff7b6b", stroke_width="1.5", stroke_dasharray="4 3"))
        elif k["id"] == "FLEX_COPPER":
            o.append(rect(k["x0"], k["y0"], k["x1"], k["y1"], fill="#ffb347", opacity=".10", stroke="#ffb347", stroke_width="1.2", stroke_dasharray="8 4"))
    for cx in (6.5, 65.5):
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="none" stroke="#fff" stroke-width="1"/>' % (ox + tx(cx, mirror) * S, oy + 11 * S, .7 * S))
    # peças
    labels = []
    for r in parts:
        if r["side"] != side:
            continue
        f = func(r)
        fill, stroke = COLOR[f]
        b = r["pads"] or r["box"]
        x0, y0, x1, y1 = b
        if f == "tp":
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" stroke="%s"/>' % (ox + tx(cx, mirror) * S, oy + cy * S, 0.5 * S, fill, stroke))
            labels.append((r["ref"], tx(cx, mirror), cy + 1.5, 7, "#c9a24a"))
            continue
        o.append(rect(x0, y0, x1, y1, fill=fill, stroke=stroke, stroke_width="1", opacity=".95", rx="2"))
        big = (x1 - x0) * (y1 - y0) > 6
        if big or f in ("led_g", "led_y", "led_r", "led_b", "usb", "mic", "btn"):
            if f.startswith("led_") and r["ref"] not in ("D1", "D12", "D13", "D27"):
                continue
            labels.append((r["ref"], tx((x0 + x1) / 2, mirror), (y0 + y1) / 2 + 0.35, 8 if big else 6.5, "#111" if f != "pas" else "#333"))
    for text, x, y, fs, col in labels:
        o.append('<text x="%.1f" y="%.1f" font-size="%s" fill="%s" text-anchor="middle" font-weight="700">%s</text>' % (ox + x * S, oy + y * S, fs, col, text))
    # cotas
    o.append('<text x="%.1f" y="%.1f" font-size="11" fill="#555" text-anchor="middle">72 mm%s</text>' % (ox + W / 2 * S, oy + (D + 1.6) * S, " (vista de trás, espelhada)" if mirror else ""))
    o.append('<text x="%.1f" y="%.1f" font-size="11" fill="#555">22 mm</text>' % (ox + (W + 0.7) * S, oy + D / 2 * S))
    o.append('<text x="%.1f" y="%.1f" font-size="11" fill="#555">lado do plugue (y = 0)</text>' % (ox, oy - 0.6 * S))
    # legenda
    items = [("mcu", "RP2350A"), ("mem", "flash"), ("clk", "cristal"), ("ind", "indutor"), ("drv", "ULN2003A"), ("pot", "LDO / ESD"),
             ("usb", "plugue GCT"), ("mic", "microfone"), ("btn", "botão"), ("led_g", "LED verde"), ("led_y", "amarelo"),
             ("led_r", "vermelho"), ("led_b", "SAT azul"), ("led_w", "LED branco"), ("pas", "passivos"), ("tp", "pontos de teste")]
    lx, ly = ox, oy + (D + 3.4) * S
    for i, (k, t) in enumerate(items):
        x = lx + (i % 8) * 8.1 * S
        y = ly + (i // 8) * 1.5 * S
        fill, stroke = COLOR[k]
        o.append('<rect x="%.1f" y="%.1f" width="13" height="13" rx="2" fill="%s" stroke="%s"/>' % (x, y - 11, fill, stroke))
        o.append('<text x="%.1f" y="%.1f" font-size="11" fill="#333">%s</text>' % (x + 18, y, t))
    o.append('<text x="%.1f" y="%.1f" font-size="10" fill="#777">cinza tracejado = luva de espuma · laranja tracejado = zona de flexão · vermelho tracejado = zona do plugue · círculo branco = furo acústico</text>' % (ox, oy + (D + 6.6) * S))
    o.append("</svg>")
    return "\n".join(o)


def main():
    parts = json.load(open(os.path.join(HERE, "build", "pecas_v1.json"), encoding="utf-8"))
    env = json.load(open(os.path.join(HERE, "..", "design", "pcb_envelope.json"), encoding="utf-8"))
    for side, name, tit in (("F", "cima", "V1 · face de cima (interface)"), ("B", "baixo", "V1 · face de baixo (eletrônica)")):
        path = os.path.join(HERE, "build", "esquema_v1_%s.svg" % name)
        with open(path, "w", encoding="utf-8") as f:
            f.write(svg(parts, side, env, tit))
        print(path)


if __name__ == "__main__":
    main()
