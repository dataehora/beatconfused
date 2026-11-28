"""Liebling (E4b): the STEP models of EasyEDA, put in each KiCad footprint's own frame (top side, KiCad's model frame).

    "C:/Users/julia/.venvs/cadquery/Scripts/python.exe" minimic/pcb/modelos_kicad.py

Method of etutti/hardware/student_v04/pcb/modelos_kicad.py: the EasyEDA model is turned by its c_rotation, put at its place relative
to the EasyEDA footprint origin (bounding-box-centre rule, lowest point at the model's z), and then the EasyEDA footprint is laid on
the KiCad footprint's pads (the same turn/shift fit as cpl_jlc.py, without the bottom mirror: KiCad mirrors a bottom part and its model
itself). The result goes to modelos/kicad/<footprint>.step with offset/rotation 0, plus modelos/kicad/mapa.json
({footprint name: file}). A part whose model failed would be a box of the pad box and the datasheet height (BOX_H): none failed.
The folder minimic/pcb/modelos/ is gitignored.
"""
import json
import math
import os
import re

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.join(HERE, "modelos")
OUT = os.path.join(MOD, "kicad")
KICAD_FP = "C:/Program Files/KiCad/10.0/share/kicad/footprints"
UNIT = 0.254
# model name (baixa_modelos.py) -> (lcsc, footprint file)
MODELS = {
    "botao_TS-1187A": ("C318884", os.path.join(HERE, "kicad", "liebling.pretty", "SW_TS-1187A_5.1x5.1_XKB.kicad_mod")),
    "plugue_USB4155-03-C": ("C5183853", os.path.join(HERE, "kicad", "liebling.pretty", "USB4155-03-C_Plug_GCT.kicad_mod")),
    "microfone_IM72D128VV01": ("C36405960", os.path.join(HERE, "kicad", "liebling.pretty", "IM72D128_LLGA-5_4x3_Infineon.kicad_mod")),
    "rp2350a_QFN60": ("C42411118", KICAD_FP + "/Package_DFN_QFN.pretty/QFN-60-1EP_7x7mm_P0.4mm_EP3.4x3.4mm.kicad_mod"),
    "indutor_AOTA-B201610S3R3": ("C42411119", os.path.join(HERE, "kicad", "liebling.pretty", "L_AOTA-B201610S3R3_Abracon.kicad_mod")),
}


def local_pads(path):
    txt = open(path, encoding="utf-8").read()
    out = []
    for m in re.finditer(r'\(pad "([^"]*)" \w+ \w+\s+\(at ([-\d.]+) ([-\d.]+)', txt):
        out.append((m.group(1), float(m.group(2)), -float(m.group(3))))      # y up
    return [p for p in out if p[0] != ""]


def fit_local(local, ee):
    ln = [n for n, _, _ in local]
    en = [n for n, _, _ in ee]
    common = {n for n in ln if ln.count(n) == 1 and en.count(n) == 1}
    best = None
    for deg in (0, 90, 180, 270):
        c, s = round(math.cos(math.radians(deg))), round(math.sin(math.radians(deg)))
        e = [(n, x * c - y * s, x * s + y * c) for n, x, y in ee]
        eb = {n: (x, y) for n, x, y in e}
        pairs = [((x, y), eb[n]) for n, x, y in local if n in common]
        tx = sum(b[0] - q[0] for b, q in pairs) / len(pairs)
        ty = sum(b[1] - q[1] for b, q in pairs) / len(pairs)
        cost = max(math.hypot(b[0] - q[0] - tx, b[1] - q[1] - ty) for b, q in pairs)
        if best is None or cost < best[0]:
            best = (cost, deg, tx, ty)
    return best


def main():
    os.makedirs(OUT, exist_ok=True)
    idx = json.load(open(os.path.join(MOD, "index.json"), encoding="utf-8"))
    pads = json.load(open(os.path.join(HERE, "easyeda_pads.json"), encoding="utf-8"))
    mapa = {}
    for name, (code, fpfile) in MODELS.items():
        rec = idx.get(name, {})
        if "file" not in rec:
            print("sem modelo", name, rec)
            continue
        ox, oy = rec["footprint_origin"]
        cx, cy = (float(v) for v in rec["c_origin"].split(","))
        if abs(cx - ox) > 200 or abs(cy - oy) > 200:
            cx, cy = ox, oy
        rx, ry, rz = (float(v) for v in rec["c_rotation"].split(","))
        sh = cq.importers.importStep(os.path.join(MOD, rec["file"]))
        for ax, a in (((1, 0, 0), rx), ((0, 1, 0), ry), ((0, 0, 1), rz)):
            if a:
                sh = sh.rotate((0, 0, 0), ax, a)
        bb = sh.val().BoundingBox()
        cxy = ((bb.xmin + bb.xmax) / 2, (bb.ymin + bb.ymax) / 2)
        dz = float(rec["z"]) * UNIT - bb.zmin
        sh = sh.translate((-cxy[0] + (cx - float(ox)) * UNIT, -cxy[1] - (cy - float(oy)) * UNIT, dz))
        cost, deg, tx, ty = fit_local(local_pads(fpfile), pads[code])
        sh = sh.rotate((0, 0, 0), (0, 0, 1), deg).translate((tx, ty, 0))
        key = os.path.basename(fpfile)[:-len(".kicad_mod")]
        path = os.path.join(OUT, key + ".step")
        cq.exporters.export(sh, path)
        b2 = sh.val().BoundingBox()
        mapa[key] = path.replace("\\", "/")
        print("%-46s ajuste dos pads %.3f mm, giro %d, caixa x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f" % (
            key, cost, deg, b2.xmin, b2.xmax, b2.ymin, b2.ymax, b2.zmin, b2.zmax), flush=True)
    json.dump(mapa, open(os.path.join(OUT, "mapa.json"), "w", encoding="utf-8"), indent=1)


if __name__ == "__main__":
    main()
