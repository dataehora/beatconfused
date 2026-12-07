"""eTutti Slim (B4, step 1): downloads the datasheet of every LCSC part of the main board and the ruler from JLCPCB's parts library, and keeps the permanent part-page link.

    python etutti/hardware/slim/fornecimento/specs_b4.py

The PDFs are the makers' documents: they stay local (fornecimento/datasheets/baixados/, not in Git); the permanent links go to specs_b4.json (in Git).
Plain curl, 2 s apart. Nothing is bought or ordered.
"""
import csv
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SL = os.path.dirname(HERE)
OUT = os.path.join(HERE, "datasheets", "baixados")
JLC = "https://jlcpcb.com/api/overseas-pcb-order/v1/shoppingCart/smtGood/selectSmtComponentList"
EXTRA = ["C470375", "C2884926", "C7496631", "C48985906", "C165948"]


def curl(args):
    return subprocess.run(["curl", "-s", "-f", "-L", "--max-time", "90"] + args, capture_output=True).stdout


def codes():
    s = set(EXTRA)
    for f in ("bom_esquema.csv", "bom_regua.csv"):
        for r in csv.DictReader(open(os.path.join(SL, "pcb", f), encoding="utf-8")):
            if r["lcsc"].startswith("C"):
                s.add(r["lcsc"])
    return sorted(s)


def main():
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(HERE, "specs_b4.json")
    log = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}
    for c in codes():
        pdf = os.path.join(OUT, c + ".pdf")
        if c in log and os.path.exists(pdf):
            continue
        body = json.dumps({"keyword": c, "currentPage": 1, "pageSize": 5})
        try:
            lst = json.loads(curl(["-H", "Content-Type: application/json", "-d", body, JLC]))["data"]["componentPageInfo"]["list"]
            it = next(x for x in lst if x.get("componentCode") == c)
        except Exception as e:  # noqa: BLE001
            print("FALHOU %s: %r" % (c, e))
            continue
        rec = {"fabricante": it.get("componentBrandEn"), "pn": it.get("componentModelEn"), "pagina": "https://jlcpcb.com/partdetail/" + (it.get("urlSuffix") or c), "pdf": None}
        url = it.get("dataManualFileAccessIdUrl") or it.get("dataManualUrl")
        if url:
            data = curl([url])
            if data[:5] == b"%PDF-":
                open(pdf, "wb").write(data)
                rec["pdf"] = "fornecimento/datasheets/baixados/%s.pdf" % c
                rec["bytes"] = len(data)
                rec["data"] = time.strftime("%Y-%m-%d")
        log[c] = rec
        print("%-10s %-24s %-30s %s" % (c, rec["fabricante"], rec["pn"], rec["pdf"] or "SEM PDF"), flush=True)
        json.dump(log, open(path, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        time.sleep(2)
    print("%d codigos, %d com PDF" % (len(codes()), sum(1 for c in codes() if log.get(c, {}).get("pdf"))))


if __name__ == "__main__":
    sys.exit(main())
