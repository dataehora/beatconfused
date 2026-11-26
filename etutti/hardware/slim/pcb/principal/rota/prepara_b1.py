"""Session B, step B1 (SPEC R13SL 8.2): rules and layers for the main board's BGA escape. KiCad python, idempotent.

    python etutti/hardware/slim/rodar_verificado.py "C:/Program Files/KiCad/10.0/bin/python.exe" etutti/hardware/slim/pcb/principal/rota/prepara_b1.py

Reads the placed board pcb/kicad_principal/slim_principal.kicad_pcb (never writes there; no part moves) and writes rota/kicad/base/ with
  - the 4-layer stack-up JLC04121H-7628 (1.2 mm) in the board, layer roles in the layer names' comments (see ROTEAMENTO.md),
  - net classes (.kicad_pro) and the rules (.kicad_dru), rule area "Sombra BGA" over the RT1062 body,
  - the schematic files, so that kicad-cli's parity check really compares with the schematic (kicad_principal/ has none: see ROTEAMENTO.md),
and checks, with numbers, that the BGA geometry fits the rules (rota/build/regras_b1.json). Exit code != 0 when a check or the DRC fails or a file is not written now.
"""
import json
import math
import os
import shutil
import subprocess
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
SLIM = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, SLIM)
import verificacao as V  # noqa: E402

T0 = V.inicio()
V.forcar("prepara_b1")
SRC = os.path.join(SLIM, "pcb", "kicad_principal")
SCH = os.path.join(SLIM, "pcb", "kicad")
DST = os.path.join(HERE, "kicad", "base")
BUILD = os.path.join(HERE, "build")
CLI = "C:/Program Files/KiCad/10.0/bin/kicad-cli.exe"
M = pcbnew.FromMM
NAME = "slim_principal"

# ---------------------------------------------------------------- rules (mm)
PAD = 0.35            # BGA ball pad (footprint BGA-196_12x12mm_P0.8mm_RT1062)
PITCH = 0.8
TRACK_BGA = 0.127     # track inside the BGA shadow
CLR = 0.127           # clearance used for routing (DRC floor stays 0.1, the footprints' own gaps)
VIA = (0.45, 0.20)    # dog-bone via (diameter, drill); fallback VIA_ALT
VIA_ALT = (0.50, 0.30)
TRACK = 0.20          # default outside the BGA
TRACK_PWR = 0.30
USB_W, USB_GAP = 0.24, 0.15      # 91.2 ohm differential, viaggio/pcb/build/impedance.json (same symmetric stack-up, B.Cu over In2 GND)
MIN_ANNULAR = 0.10

os.makedirs(DST, exist_ok=True)
os.makedirs(BUILD, exist_ok=True)


def checks():
    gap = PITCH - PAD
    diag = PITCH / math.sqrt(2)
    out = {"folga_entre_pads": gap, "centro_do_quadrado_ao_pad": diag}
    for nome, (d, h) in (("via_0,45/0,20", VIA), ("via_0,50/0,30", VIA_ALT)):
        out[nome] = {"folga_via_pad": diag - PAD / 2 - d / 2, "anel": (d - h) / 2, "furo_a_furo_entre_vias_vizinhas": PITCH - h,
                     "folga_via_trilha_no_canal_vizinho": PITCH - d / 2 - TRACK_BGA / 2 - CLR}
    out["trilha_no_canal"] = {"largura_total_necessaria": TRACK_BGA + 2 * CLR, "folga_que_sobra": gap - (TRACK_BGA + 2 * CLR),
                              "duas_trilhas_cabem": (2 * TRACK_BGA + 3 * CLR) <= gap}
    bad = []
    for nome in ("via_0,45/0,20", "via_0,50/0,30"):
        c = out[nome]
        if c["folga_via_pad"] < CLR:
            bad.append("%s: folga via-pad %.3f < %.3f" % (nome, c["folga_via_pad"], CLR))
        if c["anel"] < MIN_ANNULAR:
            bad.append("%s: anel %.3f < %.3f" % (nome, c["anel"], MIN_ANNULAR))
    if out["trilha_no_canal"]["folga_que_sobra"] < 0:
        bad.append("a trilha de %.3f com folga %.3f nao cabe no canal de %.3f" % (TRACK_BGA, CLR, gap))
    return out, bad


chk, bad = checks()
print(json.dumps(chk, indent=1))
if bad:
    V.falha("geometria do BGA fora das regras: " + "; ".join(bad))

# ---------------------------------------------------------------- base board
for f in ("%s.kicad_pcb" % NAME, "%s.kicad_prl" % NAME, "fp-lib-table"):
    shutil.copy(os.path.join(SRC, f), os.path.join(DST, f))
shutil.copytree(os.path.join(SRC, "slim.pretty"), os.path.join(DST, "slim.pretty"), dirs_exist_ok=True)
# schematic: the root sheet keeps its name slim.kicad_sch; kicad-cli looks for <board name>.kicad_sch, so the root is copied under that name
for f in os.listdir(SCH):
    if f.endswith((".kicad_sch", ".kicad_sym")) or f == "sym-lib-table":
        shutil.copy(os.path.join(SCH, f), os.path.join(DST, f))
shutil.copy(os.path.join(SCH, "slim.kicad_sch"), os.path.join(DST, "%s.kicad_sch" % NAME))

DRU = """(version 1)
# eTutti Slim main board -- routing rules of session B (R13SL 8.2), step B1. Written by pcb/principal/rota/prepara_b1.py: do not edit by hand.
# 4 layers JLC04121H-7628 (1.2 mm): B.Cu parts + escape / In2 GND plane / In1 +3V3, VDD_SOC and inner escape / F.Cu free signal layer.

# Tracks: 0.2 preferred, 0.127 (JLCPCB 4-layer limit is 0.09) only where the BGA channel asks for it.
(rule "Trilhas: minimo 0,127; preferida 0,2"
    (condition "A.Type == 'track'")
    (constraint track_width (min 0.127mm) (opt 0.2mm)))
(rule "Potencia: trilha >= 0,3"
    (condition "A.Type == 'track' && A.NetClass == 'Potencia'")
    (constraint track_width (min 0.3mm) (opt 0.3mm)))
# USB pair: 0.24 / 0.15 on B.Cu over the In2 ground plane = 91.2 ohm (viaggio/pcb/impedance.py, same symmetric stack-up).
(rule "USB: trilha 0,24"
    (condition "A.Type == 'track' && A.NetClass == 'USB'")
    (constraint track_width (min 0.24mm) (max 0.24mm)))
(rule "USB: vao do par 0,15"
    (condition "A.NetClass == 'USB' && A.inDiffPair('USB_D')")
    (constraint diff_pair_gap (min 0.15mm) (max 0.15mm)))
(rule "USB: so na B.Cu"
    (condition "A.Type == 'track' && A.NetClass == 'USB' && A.Layer != 'B.Cu'")
    (constraint disallow track))
(rule "USB: desvio entre D+ e D- <= 0,15 mm"
    (condition "A.NetClass == 'USB'")
    (constraint skew (max 0.15mm)))

# Clearance: 0.127 for every net pair (the DRC floor of the board stays 0.1 because the footprints' own pad gaps are smaller).
(rule "Folga de roteamento 0,127"
    (condition "A.Type == 'track' || A.Type == 'via'")
    (constraint clearance (min 0.127mm)))

# Vias: 0.45 / 0.20 (inside JLCPCB's 0.25 / 0.15 minimum for 4 layers); power class 0.5 / 0.3. Through vias only.
(rule "Vias 0,45 / furo 0,20"
    (condition "A.Type == 'via' && A.NetClass != 'Potencia'")
    (constraint via_diameter (min 0.45mm))
    (constraint hole_size (min 0.2mm)))
(rule "Vias de potencia 0,5 / furo 0,3"
    (condition "A.Type == 'via' && A.NetClass == 'Potencia'")
    (constraint via_diameter (min 0.5mm))
    (constraint hole_size (min 0.3mm)))
(rule "Anel da via >= 0,1"
    (condition "A.Type == 'via'")
    (constraint annular_width (min 0.1mm)))

# Inside the BGA shadow: one track of 0.127 between two ball pads (gap 0.45 = 0.127 + 2 x 0.127 + 0.069), no wider.
(rule "Sombra do BGA: trilha <= 0,127"
    (condition "A.Type == 'track' && A.insideArea('Sombra BGA')")
    (constraint track_width (min 0.127mm) (max 0.127mm)))

# Holes and edges (as the placed board)
(rule "Furo a furo >= 0,25"
    (constraint hole_to_hole (min 0.25mm)))
"""
open(os.path.join(DST, "%s.kicad_dru" % NAME), "w", newline="\n").write(DRU)

pro_path = os.path.join(DST, "%s.kicad_pro" % NAME)
shutil.copy(os.path.join(SRC, "%s.kicad_pro" % NAME), pro_path)
d = json.load(open(pro_path, encoding="utf-8"))
ds = d["board"]["design_settings"]
ds["rules"].update({"min_clearance": 0.1, "min_track_width": 0.127, "min_via_diameter": 0.45, "min_through_hole_diameter": 0.2,
                    "min_via_annular_width": 0.1, "min_hole_to_hole": 0.25})
base = d["net_settings"]["classes"][0]
base.update({"clearance": CLR, "track_width": TRACK, "via_diameter": VIA[0], "via_drill": VIA[1], "diff_pair_width": USB_W, "diff_pair_gap": USB_GAP})
mk = lambda name, **kw: dict(dict(base), name=name, **kw)
d["net_settings"]["classes"] = [
    base,
    mk("USB", track_width=USB_W, diff_pair_width=USB_W, diff_pair_gap=USB_GAP, via_diameter=VIA[0], via_drill=VIA[1]),
    mk("Potencia", track_width=TRACK_PWR, via_diameter=VIA_ALT[0], via_drill=VIA_ALT[1]),
]
POT = ["+3V3", "VDD_SOC", "DCDC_IN", "DCDC_LP", "VBUS", "VDD_SNVS_IN", "PSWITCH"]
d["net_settings"]["netclass_patterns"] = [{"netclass": "USB", "pattern": "USB_D*"}] + [{"netclass": "Potencia", "pattern": n} for n in POT]
json.dump(d, open(pro_path, "w", encoding="utf-8"), indent=2)

# ---------------------------------------------------------------- board edits: stack-up and the rule area
pcb = os.path.join(DST, "%s.kicad_pcb" % NAME)
b = pcbnew.LoadBoard(pcb)
dsb = b.GetDesignSettings()
dsb.SetBoardThickness(M(1.2))
# (the pcbnew python stack-up API returns bare SwigPyObjects in KiCad 10: the stack-up block is written into the file text after SaveBoard)
STACKUP = '''		(stackup
			(layer "F.SilkS" (type "Top Silk Screen"))
			(layer "F.Paste" (type "Top Solder Paste"))
			(layer "F.Mask" (type "Top Solder Mask") (thickness 0.01))
			(layer "F.Cu" (type "copper") (thickness 0.035))
			(layer "dielectric 1" (type "prepreg") (thickness 0.2104) (material "7628") (epsilon_r 4.4) (loss_tangent 0.02))
			(layer "In1.Cu" (type "copper") (thickness 0.0152))
			(layer "dielectric 2" (type "core") (thickness 0.6) (material "FR4") (epsilon_r 4.36) (loss_tangent 0.02))
			(layer "In2.Cu" (type "copper") (thickness 0.0152))
			(layer "dielectric 3" (type "prepreg") (thickness 0.2104) (material "7628") (epsilon_r 4.4) (loss_tangent 0.02))
			(layer "B.Cu" (type "copper") (thickness 0.035))
			(layer "B.Mask" (type "Bottom Solder Mask") (thickness 0.01))
			(layer "B.Paste" (type "Bottom Solder Paste"))
			(layer "B.SilkS" (type "Bottom Silk Screen"))
			(copper_finish "ENIG")
			(dielectric_constraints no)
		)
'''

# rule area over the BGA body (12 x 12 mm round U101), all copper layers, no keep-out: it only scopes the rules
u = [f for f in b.GetFootprints() if f.GetReference() == "U101"][0]
p = u.GetPosition()
h = M(6.0)
z = pcbnew.ZONE(b)
ls = pcbnew.LSET()
for L in (pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu):
    ls.AddLayer(L)
z.SetLayerSet(ls)
z.SetZoneName("Sombra BGA")
z.SetIsRuleArea(True)
z.SetDoNotAllowTracks(False)
z.SetDoNotAllowVias(False)
z.SetDoNotAllowZoneFills(False)
z.SetDoNotAllowFootprints(False)
z.SetDoNotAllowPads(False)
o = z.Outline()
o.NewOutline()
for dx, dy in ((-h, -h), (h, -h), (h, h), (-h, h)):
    o.Append(p.x + dx, p.y + dy)
b.Add(z)
pcbnew.SaveBoard(pcb, b)
txt = open(pcb, encoding="utf-8").read()
if "(stackup" in txt:
    V.falha("a placa ja tem um bloco stackup: o texto esperado mudou")
MARK = "(setup" + chr(10)
i = txt.index(MARK) + len(MARK)
open(pcb, "w", encoding="utf-8", newline=chr(10)).write(txt[:i] + STACKUP + txt[i:])
V.exige([pcb, pro_path, os.path.join(DST, "%s.kicad_dru" % NAME)], T0, "prepara_b1")

# ---------------------------------------------------------------- DRC of the base (with the real schematic)
out = os.path.join(BUILD, "drc_base_b1_raw.json")
if os.path.exists(out):
    os.remove(out)
r = subprocess.run([CLI, "pcb", "drc", "--schematic-parity", "--severity-all", "--format", "json", "-o", out, pcb], capture_output=True, text=True)
print(r.stdout.strip(), r.stderr.strip())
V.exige([out], T0, "drc_base_b1")
rep = json.load(open(out, encoding="utf-8"))
import collections
c = collections.Counter(v["severity"] for v in rep["violations"])
res = {"placa": os.path.relpath(pcb, SLIM), "erros": c.get("error", 0), "avisos": c.get("warning", 0), "nao_ligados": len(rep.get("unconnected_items", [])),
       "paridade": len(rep.get("schematic_parity", [])), "tipos": dict(collections.Counter(v["type"] for v in rep["violations"])), "geometria": chk}
for v in rep["violations"][:15]:
    print(v["severity"], v["type"], v["description"][:100])
for v in rep.get("schematic_parity", [])[:10]:
    print("paridade:", v["type"], v["description"][:100])
json.dump(res, open(os.path.join(BUILD, "regras_b1.json"), "w"), indent=1)
print({k: res[k] for k in ("erros", "avisos", "nao_ligados", "paridade", "tipos")})
# Parity with the REAL schematic (kicad_principal/ has none, so drc_principal.py's "parity 0" compared nothing). Two items found in B1, both outside this
# session's scope (placement/footprints belong to `eletronica`); they are listed in ROTEAMENTO.md and must be gone before B4's acceptance (parity 0).
CONHECIDOS = {("footprint_symbol_mismatch", "R259"), ("net_conflict", "J301")}
achados = {(v["type"], v["items"][0]["description"].split()[-1]) for v in rep.get("schematic_parity", [])}
res["paridade_itens"] = sorted("%s:%s" % a for a in achados)
json.dump(res, open(os.path.join(BUILD, "regras_b1.json"), "w"), indent=1)
if res["erros"] + res["avisos"]:
    V.falha("DRC da base com erros ou avisos")
if achados - CONHECIDOS:
    V.falha("paridade com itens NOVOS: %s" % sorted(achados - CONHECIDOS))
print("PARIDADE: %d item(ns), todos conhecidos: %s (NAO e zero)" % (len(achados), sorted(achados)))
sys.exit(0)
