"""C3 step 1: every pad of J101 (M.2) against SparkFun's MicroMod-Teensy.sch (J1 MICROMOD-2222), then against the board's nets.
Usage: m2_sparkfun.py <MicroMod-Teensy.sch (downloaded from github.com/sparkfun/MicroMod_Teensy_Processor, kept out of the repo)>  -> m2_sparkfun.json"""
import ast, json, os, re, sys, xml.etree.ElementTree as ET
HERE = os.path.dirname(os.path.abspath(__file__))
SLIM = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, SLIM)
import verificacao as V
T0 = V.inicio()
sch = ET.parse(sys.argv[1]).getroot().find("drawing/schematic")
part = [p for p in sch.find("parts") if p.get("deviceset") == "MICROMOD"][0]
lib = [l for l in sch.find("libraries") if l.get("name") == part.get("library")][0]
ds = [d for d in lib.find("devicesets") if d.get("name") == "MICROMOD"][0]
dev = [d for d in ds.find("devices") if (d.get("name") or "") == part.get("device")][0]
nets = {}
for sheet in sch.find("sheets"):
    for n in sheet.find("nets"):
        for pr in n.iter("pinref"):
            if pr.get("part") == part.get("name"):
                nets[(pr.get("gate"), pr.get("pin"))] = n.get("name")
sf = {int(x): (c.get("pin"), nets.get((c.get("gate"), c.get("pin")), "-")) for c in dev.find("connects") for x in c.get("pad").split() if x.isdigit()}
src = ast.parse(open(os.path.join(SLIM, "pcb", "schematic.py"), encoding="utf-8").read())
const = {t.targets[0].id: ast.literal_eval(t.value) for t in src.body if isinstance(t, ast.Assign) and getattr(t.targets[0], "id", "") in ("MM_PADS", "TEENSY_NETS")}
board = json.load(open(os.path.join(HERE, "pads.json")))["principal:J101"]["pads"]
bn = {p["n"]: p["net"] for p in board}
SPECIAL = {"GND": "GND", "3.3V": "+3V3", "V_USB": "VBUS", "USB_D+": "USB_DP", "USB_D-": "USB_DN", "PROGRAM": "PROG"}
rows, bad = [], []
for pad in sorted(sf):
    pin, net = sf[pad]
    m = re.search(r"(?:^|/)(\d+)(?=/|$)", net)
    teensy = m.group(1) if m else None
    mine = const["MM_PADS"].get(pad, ("?", "?"))
    mm = re.match(r"(\d+)(?=/|$)", mine[1])
    mine_t = mm.group(1) if mm else None
    role_ok = mine_t == teensy
    if net in SPECIAL:
        expect = SPECIAL[net]
    else:
        expect = next((v for k, v in const["TEENSY_NETS"].items() if teensy and k.split("/")[0] == teensy), None)
    got = bn.get(str(pad), "?")
    ok = (got == expect) if expect else (got.startswith("unconnected") or got == "")
    rows.append([pad, pin, net, mine[0], mine[1], got, bool(role_ok), bool(ok)])
    if not (role_ok and ok):
        bad.append(rows[-1])
V.forcar("m2_sparkfun")
J = os.path.join(HERE, "m2_sparkfun.json")
json.dump({"pads_conferidos": len(rows), "diferencas": bad, "linhas": rows}, open(J, "w"), indent=1)
print("pads:", len(rows), "differences:", len(bad), "| pads with a net:", sum(1 for r in rows if not r[5].startswith("unconnected") and r[5]))
for r in bad:
    print("  ", r)
V.exige([J], T0, "m2_sparkfun")
