"""Session B3b: DRC (with schematic parity) of any board of the B3b chain, plus dangling ends. Plain python (calls kicad-cli).

    python etutti/hardware/slim/rodar_verificado.py --arquivos <out json> -- python etutti/hardware/slim/pcb/principal/rota/drc_b3b.py <board.kicad_pcb> [out.json]

The board is copied (with the project, the rules and the schematic of kicad/b3) into kicad/b3b/drc/<name>/slim_principal.kicad_pcb so that kicad-cli's
parity check reads the real schematic. Prints errors / warnings by type, unconnected items, parity items; exit 0 always (the caller reads the numbers),
exit 2 only if kicad-cli wrote nothing.
"""
import collections
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CLI = "C:/Program Files/KiCad/10.0/bin/kicad-cli.exe"
SUP = os.path.join(HERE, "kicad", "b3")


def drc(board, out=None, quiet=False):
    name = os.path.splitext(os.path.basename(board))[0]
    d = os.path.join(HERE, "kicad", "b3b", "drc", name)
    os.makedirs(d, exist_ok=True)
    for f in os.listdir(SUP):
        s = os.path.join(SUP, f)
        if f.endswith((".kicad_pcb", ".kicad_prl")) or f.startswith("t0.") or f.startswith(("escape_b3", "rotas_b3", "usb_b3")):
            continue
        if os.path.isdir(s):
            shutil.copytree(s, os.path.join(d, f), dirs_exist_ok=True)
        else:
            shutil.copy2(s, os.path.join(d, f))
    # the rules/project that belong to the board win when they sit next to it
    bdir = os.path.dirname(board)
    for ext in (".kicad_dru", ".kicad_pro"):
        for cand in (os.path.join(bdir, os.path.splitext(os.path.basename(board))[0] + ext), os.path.join(bdir, "slim_principal" + ext)):
            if os.path.exists(cand) and os.path.abspath(cand) != os.path.abspath(os.path.join(d, "slim_principal" + ext)):
                shutil.copy2(cand, os.path.join(d, "slim_principal" + ext))
                break
    if os.environ.get("DRU_C"):
        shutil.copy2(os.path.join(HERE, "kicad", "b3b", "slim_principal_c.kicad_dru"), os.path.join(d, "slim_principal.kicad_dru"))
    pcb = os.path.join(d, "slim_principal.kicad_pcb")
    shutil.copy2(board, pcb)
    out = out or os.path.join(HERE, "build", "drc_%s.json" % name)
    if os.path.exists(out):
        os.remove(out)
    subprocess.run([CLI, "pcb", "drc", "--schematic-parity", "--severity-all", "--format", "json", "-o", out, pcb], capture_output=True)
    if not os.path.exists(out):
        return None
    j = json.load(open(out))
    viol = j.get("violations", [])
    err = collections.Counter(v["type"] for v in viol if v["severity"] == "error")
    war = collections.Counter(v["type"] for v in viol if v["severity"] == "warning")
    unc = j.get("unconnected_items", [])
    par = j.get("schematic_parity", [])
    res = {"erros": sum(err.values()), "avisos": sum(war.values()), "erros_tipos": dict(err), "avisos_tipos": dict(war),
           "nao_ligados": len(unc), "paridade": len(par)}
    if not quiet:
        print(json.dumps(res, ensure_ascii=False))
    return res, j


def main():
    board = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else None
    r = drc(board, out)
    if r is None:
        print("kicad-cli nao gravou nada")
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
