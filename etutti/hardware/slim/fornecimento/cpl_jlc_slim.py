"""CPL (bottom side only) of the Slim main board and R8 ruler by the Student V01 method: EasyEDA footprint of each LCSC code fitted on the board's pads.
KiCad python (the fit and the turn convention are imported from student_v01/fornecimento/cpl_jlc.py).

    cpl_jlc_slim.py busca                 # fetch the EasyEDA footprints still missing (plain curl, slow: the server refuses bursts)
    cpl_jlc_slim.py cpl                   # write fab/<board>/<board>_cpl.csv and fornecimento/cpl_jlc_slim.json

The pads are kept in fornecimento/easyeda_pads.json (tracked); raw answers in fornecimento/easyeda_cpl/ (not tracked).
The naive CPL it is compared with = KiCad's footprint origin and, on the bottom, rotation (180 - angle).
"""
import csv
import json
import math
import os
import subprocess
import sys
import time

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
SLIM = os.path.dirname(HERE)
V01 = os.path.join(os.path.dirname(SLIM), "student_v01", "fornecimento")
sys.path.insert(0, V01)
import cpl_jlc as C  # noqa: E402

C.CACHE = os.path.join(HERE, "easyeda_cpl")
C.PADS = os.path.join(HERE, "easyeda_pads.json")
BOARDS = {"principal": os.path.join(SLIM, "fab", "principal", "kicad", "slim_principal.kicad_pcb"),
          "regua": os.path.join(SLIM, "fab", "regua", "kicad", "slim_regua.kicad_pcb")}
SRC = {"principal": os.path.join(SLIM, "pcb", "principal", "rota", "kicad", "slim_principal_roteada.kicad_pcb"),
       "regua": os.path.join(SLIM, "pcb", "regua", "rota", "kicad", "slim_regua_rota.kicad_pcb")}
MM = pcbnew.ToMM
# EasyEDA has no component for these codes (404): the land of a part with the same package stands in (3225 4-pad crystal)
PROXY = {"C2901675": "C524739"}


def parts(board):
    for fp in sorted(board.GetFootprints(), key=lambda f: f.GetReference()):
        code = fp.GetFieldText("LCSC") if fp.HasField("LCSC") else ""
        yield fp, fp.GetReference(), code, fp.IsFlipped()


def busca():
    codes = []
    for p in SRC.values():
        for _, _, code, bottom in parts(pcbnew.LoadBoard(p)):
            if code and bottom and code not in codes:
                codes.append(code)
    known = json.load(open(C.PADS, encoding="utf-8")) if os.path.exists(C.PADS) else {}
    other = os.path.join(V01, "easyeda_pads.json")
    if os.path.exists(other):
        for k, v in json.load(open(other, encoding="utf-8")).items():
            if k in codes and k not in known:
                known[k] = v
        json.dump(known, open(C.PADS, "w", encoding="utf-8"), indent=0, sort_keys=True)
    for rounds in range(4):
        miss = [c for c in codes if c not in (json.load(open(C.PADS, encoding="utf-8")) if os.path.exists(C.PADS) else {})]
        print("rodada %d: %d de %d codigos faltam %s" % (rounds, len(miss), len(codes), miss), flush=True)
        if not miss:
            break
        for c in miss:
            print(c, "ok" if C.easyeda(c) else "RECUSADO", flush=True)
        if rounds < 3:
            time.sleep(240)
    miss = [c for c in codes if c not in json.load(open(C.PADS, encoding="utf-8"))]
    print("faltam no fim:", miss)
    return 1 if miss else 0


def cpl():
    report, failed_all = {}, []
    for name, path in BOARDS.items():
        board = pcbnew.LoadBoard(path)
        rows, ambiguous, failed, changed, naive_rows = [], [], [], [], []
        proxy_used = []
        for fp, ref, code, bottom in parts(board):
            if not bottom or fp.IsExcludedFromBOM() or fp.IsDNP() or not code:
                continue
            pads = [(p.GetNumber(), MM(p.GetPosition().x), -MM(p.GetPosition().y)) for p in fp.Pads() if p.GetNumber() != "" or p.IsOnCopperLayer()]
            ee = C.easyeda(code)
            if not ee and code in PROXY:
                ee = C.easyeda(PROXY[code])
                if ee:
                    proxy_used.append((ref, code, PROXY[code]))
            if not ee:
                failed.append((ref, code))
                continue
            fits = C.fit(pads, ee, bottom)
            cost, deg, tx, ty, how = fits[0]
            rot = (-deg) % 360
            ox, oy = MM(fp.GetPosition().x), -MM(fp.GetPosition().y)
            naive = (180 - fp.GetOrientationDegrees()) % 360
            drot = (rot - naive) % 360
            shift = math.hypot(tx - ox, ty - oy)
            if min(drot, 360 - drot) > 0.5 or shift > 0.1:
                changed.append({"ref": ref, "lcsc": code, "valor": fp.GetValue(), "rot_ingenua": naive, "rot": rot, "desloc_mm": round(shift, 3)})
            rows.append([ref, fp.GetValue(), str(fp.GetFPID().GetLibItemName()), "%.4fmm" % tx, "%.4fmm" % ty, "%d" % rot, "Bottom"])
            naive_rows.append([ref, "%.4f" % ox, "%.4f" % oy, "%d" % naive])
            twin = [f for f in fits[1:] if f[0] - cost < 0.05]
            if (twin and how == "posicoes") or cost > 0.35:
                ambiguous.append({"ref": ref, "lcsc": code, "erro_mm": round(cost, 3), "como": how, "outras_rot": [f[1] for f in twin]})
        out = os.path.join(SLIM, "fab", name, "slim_%s_cpl.csv" % name)
        with open(out, "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(["Designator", "Val", "Package", "Mid X", "Mid Y", "Rotation", "Layer"])
            w.writerows(rows)
        report[name] = {"pecas": len(rows), "mudaram": changed, "ambiguas": ambiguous, "sem_footprint": failed, "footprint_emprestado": proxy_used}
        if proxy_used:
            print("    EMPRESTADO (conferir na pre-visualizacao):", proxy_used)
        failed_all += failed
        print("%s: %d pecas, %d mudaram, ambiguas %d, sem footprint %s -> %s" % (name, len(rows), len(changed), len(ambiguous), failed, out))
        for c in changed:
            print("   ", c)
        for a in ambiguous:
            print("    OLHAR", a)
    json.dump(report, open(os.path.join(HERE, "cpl_jlc_slim.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    return 1 if failed_all else 0


if __name__ == "__main__":
    sys.exit(busca() if sys.argv[1] == "busca" else cpl())
