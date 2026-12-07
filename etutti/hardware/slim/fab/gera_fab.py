"""Session C1: JLCPCB files from the fab boards. KiCad python.

    "C:/Program Files/KiCad/10.0/bin/python.exe" etutti/hardware/slim/fab/gera_fab.py

For principal, regua (fab/<name>/kicad/) and grade (pcb/regua/rota/kicad/grade/): Gerbers + Excellon (PTH and NPTH separate) -> fab/<name>/slim_<name>_gerbers.zip.
For principal and regua: BOM of the BOTTOM side only (JLCPCB assembles one side) -> fab/<name>/slim_<name>_bom.csv; top-side parts and parts without a JLCPCB code
go to fab/em_casa.csv. The CPL is written by fornecimento/cpl_jlc_slim.py cpl. Then checks: no mask opening on F over a via (tented), U301 thermal vias included.
Nothing is bought, quoted or ordered.
"""
import csv
import json
import math
import os
import re
import shutil
import subprocess
import sys
import zipfile

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
SLIM = os.path.dirname(HERE)
sys.path.insert(0, SLIM)
import verificacao as V  # noqa: E402

CLI = "C:/Program Files/KiCad/10.0/bin/kicad-cli.exe"
mm = pcbnew.ToMM
BOARDS = {"principal": os.path.join(HERE, "principal", "kicad", "slim_principal.kicad_pcb"),
          "regua": os.path.join(HERE, "regua", "kicad", "slim_regua.kicad_pcb"),
          "grade": os.path.join(SLIM, "pcb", "regua", "rota", "kicad", "grade", "slim_grade.kicad_pcb")}


def run(*a):
    r = subprocess.run([CLI] + list(a), capture_output=True, text=True)
    if r.returncode:
        V.falha("kicad-cli %s: %s" % (a[:3], r.stderr[-500:]))


def gerbers(name, pcb):
    d = os.path.join(HERE, name, "gerbers")
    os.makedirs(d, exist_ok=True)
    for f in os.listdir(d):
        os.remove(os.path.join(d, f))
    b = pcbnew.LoadBoard(pcb)
    n = b.GetCopperLayerCount()
    layers = ["F.Cu"] + ["In%d.Cu" % i for i in range(1, n - 1)] + ["B.Cu", "F.Mask", "B.Mask", "F.Silkscreen", "B.Silkscreen", "Edge.Cuts"]
    if name != "grade":
        layers.append("B.Paste")
    run("pcb", "export", "gerbers", "--layers", ",".join(layers), "--subtract-soldermask", "-o", d + os.sep, pcb)
    run("pcb", "export", "drill", "--format", "excellon", "--excellon-units", "mm", "--excellon-separate-th", "--generate-map", "--map-format", "gerberx2", "-o", d + os.sep, pcb)
    z = os.path.join(HERE, name, "slim_%s_gerbers.zip" % name)
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as f:
        for x in sorted(os.listdir(d)):
            f.write(os.path.join(d, x), x)
    return z, len(os.listdir(d))


def flashes(path):
    """centres (mm) of every flash and the bounding boxes of every region of a Gerber"""
    pts, regions, cur, inreg = [], [], [], False
    x = y = 0.0
    for line in open(path, encoding="utf-8", errors="replace"):
        line = line.strip()
        if line.startswith("G36"):
            inreg, cur = True, []
        elif line.startswith("G37"):
            inreg = False
            if cur:
                xs, ys = zip(*cur)
                regions.append((min(xs), min(ys), max(xs), max(ys)))
        m = re.match(r"^(?:X(-?\d+))?(?:Y(-?\d+))?(?:I-?\d+)?(?:J-?\d+)?D0([123])\*$", line)
        if m:
            x = int(m.group(1)) / 1e6 if m.group(1) else x
            y = int(m.group(2)) / 1e6 if m.group(2) else y
            if inreg:
                cur.append((x, y))
            elif m.group(3) == "3":
                pts.append((x, y))
    return pts, regions


def tenting(pcb):
    b = pcbnew.LoadBoard(pcb)
    d = os.path.join(HERE, "principal", "gerbers")
    mask = [f for f in os.listdir(d) if "F_Mask" in f]
    pts, regions = flashes(os.path.join(d, mask[0]))
    vias = [(mm(t.GetPosition().x), -mm(t.GetPosition().y)) for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T]
    open_vias = [v for v in vias if any(math.dist(v, p) < 0.2 for p in pts) or any(r[0] <= v[0] <= r[2] and r[1] <= v[1] <= r[3] for r in regions)]
    u = b.FindFootprintByReference("U301").GetPosition()
    u301 = [v for v in vias if math.hypot(v[0] - mm(u.x), v[1] + mm(u.y)) < 1.0]
    return {"vias": len(vias), "aberturas_F_Mask": len(pts) + len(regions), "vias_com_abertura_F_Mask": len(open_vias), "vias_sob_U301": len(u301),
            "vias_U301_abertas_F": len([v for v in u301 if v in open_vias])}


HOME = {r for row in csv.DictReader(open(os.path.join(SLIM, "pcb", "bom_esquema.csv"), encoding="utf-8")) if row["montagem"].startswith("casa") for r in row["referencias"].split()}


def bom():
    casa = []
    for name in ("principal", "regua"):
        b = pcbnew.LoadBoard(BOARDS[name])
        lines = {}
        for f in sorted(b.GetFootprints(), key=lambda f: (re.sub(r"\d", "", f.GetReference()), int(re.sub(r"\D", "", f.GetReference()) or 0))):
            code = f.GetFieldText("LCSC") if f.HasField("LCSC") else ""
            r = f.GetReference()
            if f.IsExcludedFromBOM() or f.IsDNP():
                continue
            home = name == "principal" and r in HOME            # R41SL: parts the BOM marks "casa" (H101) stay out of the JLCPCB files even on the bottom face
            if not f.IsFlipped() or not code or home:
                casa.append([name, r, f.GetValue(), code, "cima" if not f.IsFlipped() else ("baixo (soldado em casa)" if home else "baixo (sem codigo JLCPCB)")])
                continue
            lines.setdefault((f.GetValue(), str(f.GetFPID().GetLibItemName()), code), []).append(r)
        with open(os.path.join(HERE, name, "slim_%s_bom.csv" % name), "w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"])
            for (val, fp, code), refs in lines.items():
                w.writerow([val, ",".join(refs), fp, code])
        print("%s BOM: %d linhas, %d pecas" % (name, len(lines), sum(map(len, lines.values()))))
    with open(os.path.join(HERE, "em_casa.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["placa", "ref", "valor", "LCSC", "face"])
        w.writerows(casa)
    for c in casa:
        print("  em casa:", c)


def main():
    T0 = V.inicio()
    out = []
    for name, pcb in BOARDS.items():
        z, n = gerbers(name, pcb)
        print("%s: %d arquivos -> %s" % (name, n, os.path.basename(z)))
        out.append(z)
    bom()
    t = tenting(BOARDS["principal"])
    print("tampamento:", t)
    json.dump(t, open(os.path.join(HERE, "principal", "tampamento.json"), "w"), indent=1)
    if t["vias_com_abertura_F_Mask"]:
        V.falha("vias com abertura de mascara na frente")
    V.exige(out + [os.path.join(HERE, "principal", "slim_principal_bom.csv"), os.path.join(HERE, "regua", "slim_regua_bom.csv")], T0, "gera_fab")


if __name__ == "__main__":
    main()
