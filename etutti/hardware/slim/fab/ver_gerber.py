"""C1: independent view of the fab Gerbers (own RS-274X reader, PIL; nothing from KiCad's plotter or board file). CadQuery venv python.

    ver_gerber.py      # reads fab/<name>/gerbers/, writes fab/img/gerber_<name>_<frente|verso>.png

Composite: board = green, copper under mask = lighter green, mask openings = gold (copper) or tan (bare), silkscreen = white, drills = black.
The back view is mirrored (as seen from the back). Fails on any aperture or command it does not understand.
"""
import math
import os
import re
import sys

from PIL import Image, ImageChops, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import verificacao as V  # noqa: E402


def arc_pts(cx, cy, r, a0, a1, n=24):
    return [(cx + r * math.cos(a0 + (a1 - a0) * i / n), cy + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


class Layer:
    def __init__(self, size, tr, s):
        self.img = Image.new("L", size, 0)
        self.d = ImageDraw.Draw(self.img)
        self.tr, self.s = tr, s

    def poly(self, pts, v):
        if len(pts) > 2:
            self.d.polygon([self.tr(p) for p in pts], fill=v)

    def disc(self, p, r, v):
        x, y = self.tr(p)
        r *= self.s
        self.d.ellipse([x - r, y - r, x + r, y + r], fill=v)

    def line(self, a, b, w, v):
        self.disc(a, w / 2, v)
        self.disc(b, w / 2, v)
        L = math.dist(a, b)
        if L > 0:
            nx, ny = -(b[1] - a[1]) / L * w / 2, (b[0] - a[0]) / L * w / 2
            self.poly([(a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny), (b[0] - nx, b[1] - ny), (a[0] - nx, a[1] - ny)], v)


def flash(layer, ap, macros, p, v):
    kind, args = ap
    x, y = p
    if kind == "C":
        layer.disc(p, args[0] / 2, v)
    elif kind == "R":
        w, h = args[0] / 2, args[1] / 2
        layer.poly([(x - w, y - h), (x + w, y - h), (x + w, y + h), (x - w, y + h)], v)
    elif kind == "O":
        w, h = args[0], args[1]
        d = abs(w - h) / 2
        a, b = ((x - d, y), (x + d, y)) if w > h else ((x, y - d), (x, y + d))
        layer.line(a, b, min(w, h), v)
    else:
        body = macros[kind]
        env = {i + 1: a for i, a in enumerate(args)}

        def val(t):
            t = re.sub(r"\$(\d+)", lambda m: "(%r)" % env.get(int(m.group(1)), 0.0), t.strip()).replace("x", "*").replace("X", "*")
            if not re.fullmatch(r"[-+*/().0-9e ]+", t):
                V.falha("expressao de macro: " + t)
            return float(eval(t, {"__builtins__": {}}))

        for blk in body:
            if blk.startswith("0 ") or blk == "0":
                continue
            m = re.match(r"^\$(\d+)=(.*)$", blk)
            if m:
                env[int(m.group(1))] = val(m.group(2))
                continue
            f = [val(t) for t in blk.split(",") if t.strip()]
            code = int(f[0])

            def rot(q, ang):
                c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
                return (x + q[0] * c - q[1] * s, y + q[0] * s + q[1] * c)

            pv = v if (code in (20, 21) or code in (1, 4, 5)) and f[1] else 255 - v
            if code == 1:
                layer.disc(rot((f[3], f[4]), f[5] if len(f) > 5 else 0), f[2] / 2, pv)
            elif code == 4:
                n = int(f[2])
                ang = f[3 + 2 * (n + 1)]
                layer.poly([rot((f[3 + 2 * i], f[4 + 2 * i]), ang) for i in range(n + 1)], pv)
            elif code == 20:
                a, b = (f[3], f[4]), (f[5], f[6])
                L = math.dist(a, b)
                if L:
                    nx, ny = -(b[1] - a[1]) / L * f[2] / 2, (b[0] - a[0]) / L * f[2] / 2
                    layer.poly([rot(q, f[7]) for q in ((a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny), (b[0] - nx, b[1] - ny), (a[0] - nx, a[1] - ny))], pv)
            elif code == 21:
                w, h, cx, cy = f[2] / 2, f[3] / 2, f[4], f[5]
                layer.poly([rot(q, f[6]) for q in ((cx - w, cy - h), (cx + w, cy - h), (cx + w, cy + h), (cx - w, cy + h))], pv)
            else:
                V.falha("primitiva de macro %d" % code)


def read(path, layer):
    text = open(path, encoding="utf-8").read()
    macros, aps = {}, {}
    for m in re.finditer(r"%AM([^*]+)\*(.*?)%", text, re.S):
        macros[m.group(1)] = [b.strip().replace("\n", "") for b in m.group(2).split("*") if b.strip()]
    text = re.sub(r"%AM.*?%", "", text, flags=re.S)
    cur, ap, mode, region, rpts, ink, n = (0.0, 0.0), None, 1, False, [], 255, 0
    for line in text.splitlines():
        line = line.strip()
        m = re.match(r"%ADD(\d+)([A-Za-z_0-9]+),?([^*]*)\*%", line)
        if m:
            aps[int(m.group(1))] = (m.group(2), [float(a) for a in m.group(3).split("X") if a])
            continue
        if line.startswith("%LP"):
            ink = 255 if line[3] == "D" else 0
            continue
        if not line or line.startswith("%") or line.startswith("G04") or line.startswith("M02"):
            continue
        if line in ("G01*", "G02*", "G03*", "G75*"):
            mode = {"G01*": 1, "G02*": 2, "G03*": 3}.get(line, mode)
            continue
        if line == "G36*":
            region, rpts = True, []
            continue
        if line == "G37*":
            layer.poly(rpts, ink)
            region, rpts = False, []
            continue
        m = re.match(r"^D(\d+)\*$", line)
        if m:
            ap = aps[int(m.group(1))]
            continue
        m = re.match(r"^(G0[123])?(?:X(-?\d+))?(?:Y(-?\d+))?(?:I(-?\d+))?(?:J(-?\d+))?D0([123])\*$", line)
        if not m:
            V.falha("%s: comando nao lido: %s" % (os.path.basename(path), line))
        if m.group(1):
            mode = int(m.group(1)[2])
        new = (int(m.group(2)) / 1e6 if m.group(2) else cur[0], int(m.group(3)) / 1e6 if m.group(3) else cur[1])
        op = int(m.group(6))
        n += 1
        if op == 1:
            pts = [cur, new]
            if mode != 1:
                cx, cy = cur[0] + int(m.group(4) or 0) / 1e6, cur[1] + int(m.group(5) or 0) / 1e6
                a0, a1 = math.atan2(cur[1] - cy, cur[0] - cx), math.atan2(new[1] - cy, new[0] - cx)
                if mode == 3 and a1 <= a0:
                    a1 += 2 * math.pi
                if mode == 2 and a1 >= a0:
                    a1 -= 2 * math.pi
                pts = arc_pts(cx, cy, math.dist(cur, (cx, cy)), a0, a1)
            if region:
                rpts.extend(pts)
            else:
                w = ap[1][0]
                for a, b in zip(pts, pts[1:]):
                    layer.line(a, b, w, ink)
        elif op == 2 and region:
            layer.poly(rpts, ink)
            rpts = [new]
        elif op == 3:
            flash(layer, ap, macros, new, ink)
        cur = new
    return n


def drills(path, layer):
    tools, t, n = {}, None, 0
    last = (0.0, 0.0)
    for line in open(path):
        line = line.strip()
        m = re.match(r"^T(\d+)C([\d.]+)", line)
        if m:
            tools[int(m.group(1))] = float(m.group(2))
            continue
        m = re.match(r"^T(\d+)$", line)
        if m:
            t = tools.get(int(m.group(1)))
            continue
        m = re.match(r"^(?:G0[01])?X(-?[\d.]+)Y(-?[\d.]+)(?:G85X(-?[\d.]+)Y(-?[\d.]+))?$", line)
        if m and t:
            a = (float(m.group(1)), float(m.group(2)))
            if m.group(3):
                layer.line(a, (float(m.group(3)), float(m.group(4))), t, 255)
            elif line.startswith("G01"):
                layer.line(last, a, t, 255)
            else:
                layer.disc(a, t / 2, 255)
            last = a
            n += 1
    return n


def main():
    T0 = V.inicio()
    os.makedirs(os.path.join(HERE, "img"), exist_ok=True)
    out = []
    for name in ("principal", "regua", "grade"):
        d = os.path.join(HERE, name, "gerbers")
        f = lambda s: os.path.join(d, [x for x in os.listdir(d) if x.endswith(s)][0])
        xy = [(int(a) / 1e6, int(b) / 1e6) for a, b in re.findall(r"X(-?\d+)Y(-?\d+)", open(f("Edge_Cuts.gm1")).read())]
        x0, x1 = min(p[0] for p in xy) - 1, max(p[0] for p in xy) + 1
        y0, y1 = min(p[1] for p in xy) - 1, max(p[1] for p in xy) + 1
        s = min(40.0, 3600 / (x1 - x0))
        size = (int((x1 - x0) * s), int((y1 - y0) * s))
        tr = lambda p: ((p[0] - x0) * s, (y1 - p[1]) * s)
        holes = Layer(size, tr, s)
        nh = drills(f("-PTH.drl"), holes) + drills(f("-NPTH.drl"), holes)
        edge = Layer(size, tr, s)
        read(f("Edge_Cuts.gm1"), edge)
        for side, face, ext in (("frente", "F", "t"), ("verso", "B", "b")):
            L = {}
            for key, suf in (("cu", "%s_Cu.g%sl" % (face, ext)), ("mask", "%s_Mask.g%ss" % (face, ext)), ("silk", "%s_Silkscreen.g%so" % (face, ext))):
                L[key] = Layer(size, tr, s)
                read(f(suf), L[key])
            im = Image.new("RGB", size, (20, 92, 52))
            im.paste((45, 130, 75), mask=L["cu"].img)
            im.paste((176, 150, 105), mask=L["mask"].img)
            im.paste((232, 190, 80), mask=ImageChops.multiply(L["mask"].img, L["cu"].img))
            im.paste((245, 245, 245), mask=L["silk"].img)
            im.paste((0, 0, 0), mask=holes.img)
            im.paste((255, 80, 80), mask=edge.img)
            if side == "verso":
                im = im.transpose(Image.FLIP_LEFT_RIGHT)
            p = os.path.join(HERE, "img", "gerber_%s_%s.png" % (name, side))
            im.save(p)
            out.append(p)
            print("%s: %d furos, %.0f px/mm -> %s" % (name, nh, s, os.path.basename(p)))
    out.append(zoom_teardrops())
    V.exige(out, T0, "ver_gerber")


def zoom_teardrops():
    """B.Cu of the main board, 24 x 16 mm round the rotary switch legs and their vias, at 90 px/mm: the teardrops"""
    d = os.path.join(HERE, "principal", "gerbers")
    x0, x1, y1, y0 = 148.0, 172.0, -52.0, -68.0
    s = 90.0
    L = Layer((int((x1 - x0) * s), int((y1 - y0) * s)), lambda p: ((p[0] - x0) * s, (y1 - p[1]) * s), s)
    read(os.path.join(d, "slim_principal-B_Cu.gbl"), L)
    H = Layer(L.img.size, L.tr, s)
    drills(os.path.join(d, "slim_principal-PTH.drl"), H)
    im = Image.new("RGB", L.img.size, (25, 25, 30))
    im.paste((225, 160, 70), mask=L.img)
    im.paste((255, 255, 255), mask=H.img)
    p = os.path.join(HERE, "img", "teardrops_principal_B.png")
    im.transpose(Image.FLIP_LEFT_RIGHT).save(p)
    return p


if __name__ == "__main__":
    main()
