"""B4 fixes after the independent review: extra GND vias at the converter / charger capacitors and the battery pad, doubled VBAT vias, HP_L widened where it fits.
kicad/73 -> kicad/74.  KiCad python."""
import json
import math
import os

import pcbnew

from comum import BUILD, Pen, V, board_path, drc, save, show
from critico import own_via
from grade import Grid
from planos import encher

mm = pcbnew.ToMM
EXTRA = [("C207.2", 2), ("C208.2", 2), ("C209.2", 1), ("C201.2", 1), ("C203.2", 1), ("J202.2", 2)]
DOBRAR = [(138.7, 46.8), (145.9, 46.8)]


def clear_line(g, free, p, q):
    n = int(math.dist(p, q) / 0.05) + 1
    return all(free[int(round((p[1] + (q[1] - p[1]) * k / n - g.y0) / g.step)), int(round((p[0] + (q[0] - p[0]) * k / n - g.x0) / g.step))] for k in range(n + 1))


def main():
    T0 = V.inicio()
    b = pcbnew.LoadBoard(board_path("73"))
    pen = Pen(b)
    g = Grid(b, 0.05)
    rep = {"vias_extra": {}, "vbat": [], "hp_l": {}}
    for name, n in EXTRA:
        p = g.pad(name)[0]
        got = []
        for _ in range(n):
            d, w = own_via(g, name, p)
            if d is not None:
                got.append(round(d, 2))
        rep["vias_extra"]["%s %s" % (name, p["net"])] = got
    for at in DOBRAR:
        v = [t for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T and t.GetNetname() == "VBAT" and math.dist((mm(t.GetPosition().x), mm(t.GetPosition().y)), at) < 0.2]
        if not v:
            rep["vbat"].append({"em": at, "erro": "via nao encontrada"})
            continue
        o = (mm(v[0].GetPosition().x), mm(v[0].GetPosition().y))
        done = None
        src = [(li, int(round((o[1] - g.y0) / g.step)), int(round((o[0] - g.x0) / g.step))) for li in (0, 1)]
        for w in (0.3, 0.25, 0.2, 0.15):
            free = g.free("VBAT", w / 2)
            vf = g.vfree("VBAT")
            # candidates: nearest spots where a second via fits and BOTH layers can reach it from the first
            cand = []
            for dj in range(-50, 51, 2):
                for di in range(-50, 51, 2):
                    j, i = src[0][1] + dj, src[0][2] + di
                    if 0 <= j < g.ny and 0 <= i < g.nx and vf[j, i]:
                        cand.append((math.hypot(dj, di), j, i))
            for _, j, i in sorted(cand)[:25]:
                p0 = g.search([free[0], free[1] & False], [src[0]], [(0, j, i)], limit=8000)
                p1 = g.search([free[0] & False, free[1]], [src[1]], [(1, j, i)], limit=8000) if p0 else None
                if p0 and p1:
                    g.draw("VBAT", p0, w)
                    g.draw("VBAT", p1, w)
                    done = (g.xy((0, j, i)), w, round(len(p0) * g.step, 2))
                    g.add_item(pen.via("VBAT", done[0]))
                    break
            if done:
                break
        rep["vbat"].append({"em": o, "segunda_via": done})
    out = board_path("74")
    save(b, out)
    # HP_L to the width of HP_R, segment by segment, taking back what the DRC refuses
    b = pcbnew.LoadBoard(out)
    segs = [t for t in b.GetTracks() if t.Type() != pcbnew.PCB_VIA_T and t.GetNetname() == "HP_L"]
    g = Grid(b, 0.05)
    free = g.free("HP_L", 0.125)
    wide = narrow = 0.0
    for t in segs:
        li = 0 if t.GetLayer() == pcbnew.B_Cu else 1
        p, q = (mm(t.GetStart().x), mm(t.GetStart().y)), (mm(t.GetEnd().x), mm(t.GetEnd().y))
        if clear_line(g, free[li], p, q):
            t.SetWidth(pcbnew.FromMM(0.25))
            wide += math.dist(p, q)
        else:
            narrow += math.dist(p, q)
    rep["hp_l"] = {"mm_a_0.25": round(wide, 1), "mm_mais_estreito": round(narrow, 1)}
    save(b, out)
    b = pcbnew.LoadBoard(out)
    encher(b)
    save(b, out)
    res, d = drc(out, "74")
    print(rep)
    print("DRC:", res)
    show(d)
    json.dump(rep, open(os.path.join(BUILD, "revisao.json"), "w"), indent=1)
    V.exige([out], T0, "revisao")
    if any(res.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
