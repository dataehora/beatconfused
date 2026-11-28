"""Liebling (E4): PROVISIONAL CPL and BOM for JLCPCB, from the placed board and the EasyEDA pads of each LCSC code.

    "C:/Program Files/KiCad/10.0/bin/python.exe" minimic/pcb/cpl_jlc.py v1|v2|v2_tssop

Method of etutti/hardware/student_v01/fornecimento/cpl_jlc.py: JLCPCB places a part by the EasyEDA footprint of its LCSC code,
so, for each part with EasyEDA pads (easyeda_pads.json, read by baixa_easyeda.py), the turn (0/90/180/270) and the shift that lay
the EasyEDA pads on the board's pads are found (by pad number, else by place); X/Y = where the EasyEDA origin lands, Rotation =
that turn (a bottom part: the EasyEDA footprint is mirrored left-right first, the turn counted the other way). Resistors and
capacitors (no EasyEDA pads fetched: symmetric 0402/0603) keep KiCad's origin and orientation. Test points are not assembled.

Writes build/liebling_cpl_provisorio.csv, build/liebling_bom_provisoria.csv and build/cpl_jlc.json (the fit report).
Provisional: the routing (E5) and the plug/mic orientation can still change the placement.
"""
import csv
import json
import math
import os
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
TAG = sys.argv[1] if len(sys.argv) > 1 else "v1"          # v1, v2 or v2_tssop
BOARD = os.path.join(HERE, "kicad", "liebling_%s.kicad_pcb" % TAG)
PADS = json.load(open(os.path.join(HERE, "easyeda_pads.json"), encoding="utf-8"))
MM = pcbnew.ToMM


def turn(p, deg):
    c, s = round(math.cos(math.radians(deg))), round(math.sin(math.radians(deg)))
    return (p[0] * c - p[1] * s, p[0] * s + p[1] * c)


def fit(board_pads, ee_pads, bottom):
    ee = [(n, -x, y) if bottom else (n, x, y) for n, x, y in ee_pads]
    bn, en = [n for n, _, _ in board_pads], [n for n, _, _ in ee]
    common = {n for n in bn if n and bn.count(n) == 1 and en.count(n) == 1}
    by_number = len(common) >= max(2, 0.6 * min(len(bn), len(en)))
    out = []
    for deg in (0, 90, 180, 270):
        e = [(n,) + turn((x, y), deg) for n, x, y in ee]
        if by_number:
            eb = {n: (x, y) for n, x, y in e}
            pairs = [((x, y), eb[n]) for n, x, y in board_pads if n in common]
        else:
            cb = [sum(v) / len(board_pads) for v in zip(*[(x, y) for _, x, y in board_pads])]
            ce = [sum(v) / len(e) for v in zip(*[(x, y) for _, x, y in e])]
            pairs = []
            for _, x, y in board_pads:
                q = min(e, key=lambda t: (t[1] - ce[0] - x + cb[0]) ** 2 + (t[2] - ce[1] - y + cb[1]) ** 2)
                pairs.append(((x, y), (q[1], q[2])))
        tx = sum(b[0] - q[0] for b, q in pairs) / len(pairs)
        ty = sum(b[1] - q[1] for b, q in pairs) / len(pairs)
        cost = max(math.hypot(b[0] - q[0] - tx, b[1] - q[1] - ty) for b, q in pairs)
        out.append((cost, deg, tx, ty, "numeros" if by_number else "posicoes"))
    return sorted(out)


def main():
    board = pcbnew.LoadBoard(BOARD)
    rows, report, assembled = [], {}, {}
    for fp in sorted(board.GetFootprints(), key=lambda f: f.GetReference()):
        ref = fp.GetReference()
        name = str(fp.GetFPID().GetLibItemName())
        mont = fp.GetFieldText("Montagem") if fp.HasField("Montagem") else ""
        if mont.startswith("sem peca"):
            continue
        code = fp.GetFieldText("LCSC")
        bottom = fp.IsFlipped()
        pos = fp.GetPosition()
        if code in PADS:
            pads = [(p.GetNumber(), MM(p.GetPosition().x), -MM(p.GetPosition().y)) for p in fp.Pads()]
            cost, deg, tx, ty, how = fit(pads, PADS[code], bottom)[0]
            rot = (-deg) % 360 if bottom else deg
            rows.append([ref, fp.GetValue(), name, "%.4fmm" % tx, "%.4fmm" % ty, "%d" % rot, "Bottom" if bottom else "Top"])
            report[ref] = {"lcsc": code, "como": how, "erro_max_mm": round(cost, 3), "giro_easyeda": deg,
                           "kicad_orientacao": round(fp.GetOrientationDegrees(), 1), "lado": "baixo" if bottom else "cima"}
        else:
            rot = int(round(fp.GetOrientationDegrees())) % 360
            rot = (-rot) % 360 if bottom else rot
            rows.append([ref, fp.GetValue(), name, "%.4fmm" % MM(pos.x), "%.4fmm" % -MM(pos.y), "%d" % rot,
                         "Bottom" if bottom else "Top"])
            report[ref] = {"lcsc": code, "como": "origem e orientacao do KiCad (passivo simetrico, sem pads da EasyEDA)",
                           "lado": "baixo" if bottom else "cima"}
        assembled[ref] = (fp.GetValue(), name, code)
    with open(os.path.join(HERE, "build", "liebling_%s_cpl_provisorio.csv" % TAG), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Designator", "Val", "Package", "Mid X", "Mid Y", "Rotation", "Layer"])
        w.writerows(rows)
    groups = {}
    for ref, (val, pkg, code) in assembled.items():
        groups.setdefault((code, val, pkg), []).append(ref)
    with open(os.path.join(HERE, "build", "liebling_%s_bom_provisoria.csv" % TAG), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #", "Qtd"])
        for (code, val, pkg), refs in sorted(groups.items(), key=lambda kv: kv[0][0]):
            w.writerow([val, ",".join(sorted(refs, key=lambda r: (r.rstrip("0123456789"), int(r.lstrip("ABCDEFGHIJKLMNOPQRSTUVWXYZ"))))),
                        pkg, code, len(refs)])
    json.dump(report, open(os.path.join(HERE, "build", "cpl_jlc_%s.json" % TAG), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    for ref in ("MK1", "MK2", "J1", "U1", "U4", "SW1", "L1", "D1", "D13"):
        print(ref, report.get(ref))
    print("pecas no CPL:", len(rows), "| tipos na BOM:", len(groups))
    bad = {r: v for r, v in report.items() if v.get("erro_max_mm", 0) > 0.6}
    print("ajuste ruim (> 0,6 mm):", bad)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
