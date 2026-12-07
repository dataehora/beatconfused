"""C3: raw EasyEDA component (symbol + footprint) of every non-passive LCSC code of both boards, plain curl, slow, retrying (the server refuses bursts).
Raw answers in fornecimento/easyeda_c3/ (not tracked)."""
import json, os, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "easyeda_c3")
CODES = "C318884 C165948 C167747 C20917 C347373 C7519 C3250113 C2884926 C965845 C48985906 C2651833 C470375 C7496631 C28060 C15464 C730243 C22401868".split()
os.makedirs(D, exist_ok=True)
for rnd in range(6):
    miss = [c for c in CODES if not os.path.exists(os.path.join(D, c + ".json"))]
    print("round", rnd, "missing", miss, flush=True)
    if not miss:
        break
    for c in miss:
        raw = subprocess.run(["curl", "-s", "-f", "--max-time", "90", "https://easyeda.com/api/products/%s/components?version=6.4.19.5" % c], capture_output=True).stdout
        try:
            json.loads(raw)["result"]["packageDetail"]["dataStr"]["shape"]
            open(os.path.join(D, c + ".json"), "wb").write(raw)
            print(c, "ok", flush=True)
            time.sleep(25)
        except Exception:
            print(c, "refused", flush=True)
            break
    time.sleep(200)
sys.exit(0 if all(os.path.exists(os.path.join(D, c + ".json")) for c in CODES) else 1)
