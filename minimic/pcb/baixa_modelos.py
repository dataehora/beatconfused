"""Liebling (E4b): fetch the 3D models (STEP) that KiCad's library lacks, from EasyEDA's public model server, by LCSC code
(precedent: etutti/hardware/student_v01/model3d/fetch_models.py). A few requests, 20 s apart (the API refuses after about a
dozen in a few minutes). Read-only; nothing is bought.

    python minimic/pcb/baixa_modelos.py

Writes minimic/pcb/modelos/<name>_<lcsc>.step and modelos/index.json (the model's placement data as EasyEDA gives it).
The folder is gitignored (minimic/pcb/modelos/).
"""
import json
import os
import subprocess
import time

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "modelos")
PARTS = {"botao_TS-1187A": "C318884", "plugue_USB4155-03-C": "C5183853", "microfone_IM72D128VV01": "C36405960",
         "rp2350a_QFN60": "C42411118", "indutor_AOTA-B201610S3R3": "C42411119"}
API = "https://easyeda.com/api/products/%s/components?version=6.4.19.5"
STEP = "https://modules.easyeda.com/qAxj6KHrDKw4blvCG8QJPs7Y/%s"


def get(url):
    return subprocess.run(["curl", "-s", "-f", "--max-time", "90", url], check=True, capture_output=True).stdout


def main():
    os.makedirs(OUT, exist_ok=True)
    idx_path = os.path.join(OUT, "index.json")
    index = json.load(open(idx_path, encoding="utf-8")) if os.path.exists(idx_path) else {}
    for name, lcsc in PARTS.items():
        if name in index and "file" in index[name]:
            continue
        try:
            doc = json.loads(get(API % lcsc))
            time.sleep(20)
            shapes = doc["result"]["packageDetail"]["dataStr"]["shape"]
            node = next(json.loads(s.split("~", 1)[1]) for s in shapes if s.startswith("SVGNODE~"))
            a = node["attrs"]
            data = get(STEP % a["uuid"])
            time.sleep(20)
            if not data.lstrip().startswith(b"ISO-10303"):
                raise ValueError("not a STEP file (%d bytes)" % len(data))
            path = os.path.join(OUT, "%s_%s.step" % (name, lcsc))
            open(path, "wb").write(data)
            head = doc["result"]["packageDetail"]["dataStr"]["head"]
            index[name] = {"lcsc": lcsc, "file": os.path.basename(path), "bytes": len(data), "title": a.get("title"),
                           "c_origin": a.get("c_origin"), "c_rotation": a.get("c_rotation"), "z": a.get("z"),
                           "footprint_origin": [head.get("x"), head.get("y")]}
            print("ok   %-26s %s  %7d bytes  %s" % (name, lcsc, len(data), a.get("title")), flush=True)
        except Exception as e:                          # a part without a model stays a box
            index[name] = {"lcsc": lcsc, "error": str(e)}
            print("FAIL %-26s %s  %s" % (name, lcsc, e), flush=True)
        json.dump(index, open(idx_path, "w", encoding="utf-8"), indent=1)


if __name__ == "__main__":
    main()
