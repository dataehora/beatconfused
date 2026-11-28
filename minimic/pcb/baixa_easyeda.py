"""Liebling (E4): fetch the EasyEDA footprints (pads) of the BOM's LCSC codes, slowly, with plain curl (precedent:
etutti/hardware/student_v01/fornecimento/cpl_jlc.py; the server refuses after about a dozen requests in a few minutes).

    python minimic/pcb/baixa_easyeda.py [codes...]

Writes minimic/pcb/easyeda/<code>.json (raw answers, only read) and minimic/pcb/easyeda_pads.json
({code: [[pad number, x, y]]} in mm, y up, relative to the EasyEDA footprint origin). Nothing is bought; read-only requests.
"""
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "easyeda")
PADS = os.path.join(HERE, "easyeda_pads.json")
API = "https://easyeda.com/api/products/%s/components?version=6.4.19.5"
UNIT = 0.254
DEFAULT = ["C36405960", "C5183853", "C318884", "C42411118", "C2456211", "C20625731", "C42411119", "C5446", "C7512",
           "C2687116", "C2297", "C2296", "C84256", "C2293", "C2290"]


def read_pads(path):
    d = json.load(open(path, encoding="utf-8"))["result"]["packageDetail"]["dataStr"]
    ox, oy = float(d["head"]["x"]), float(d["head"]["y"])
    out = []
    for s in d["shape"]:
        f = s.split("~")
        if f[0] == "PAD":
            out.append([f[8], round((float(f[2]) - ox) * UNIT, 4), round(-(float(f[3]) - oy) * UNIT, 4)])
    return out


def main():
    os.makedirs(CACHE, exist_ok=True)
    known = json.load(open(PADS, encoding="utf-8")) if os.path.exists(PADS) else {}
    for code in sys.argv[1:] or DEFAULT:
        path = os.path.join(CACHE, code + ".json")
        if not os.path.exists(path):
            raw = subprocess.run(["curl", "-s", "-f", "--max-time", "90", API % code], capture_output=True).stdout
            try:
                json.loads(raw)["result"]["packageDetail"]["dataStr"]["shape"]
            except Exception:
                print(code, "recusado ou vazio; tente depois")
                time.sleep(25)
                continue
            open(path, "wb").write(raw)
            time.sleep(25)
        known[code] = read_pads(path)
        json.dump(known, open(PADS, "w", encoding="utf-8"), indent=0, sort_keys=True)
        print(code, len(known[code]), "pads")


if __name__ == "__main__":
    main()
