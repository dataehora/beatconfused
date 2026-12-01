"""Runs a SPICE deck through the ngspice.dll that ships with KiCad (no separate install) and returns the vectors written by `wrdata`.   Plain CPython.

    from roda_ngspice import run
    cols = run(deck_text, ["v(arm)", "v(sysoff)"])      # -> {"time": [...], "v(arm)": [...], ...}
"""
import ctypes
import os
import tempfile

DLL = "C:/Program Files/KiCad/10.0/bin/ngspice.dll"


def run(deck, vectors, tstep_unused=None):
    os.add_dll_directory(os.path.dirname(DLL))
    ng = ctypes.CDLL(DLL)
    SendChar = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_void_p)
    SendStat = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_void_p)
    Exit = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_int, ctypes.c_bool, ctypes.c_bool, ctypes.c_int, ctypes.c_void_p)
    SendData = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_void_p, ctypes.c_int, ctypes.c_int, ctypes.c_void_p)
    SendInit = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p)
    BG = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_bool, ctypes.c_int, ctypes.c_void_p)
    log = []

    def on_char(s, i, u):
        log.append(s.decode(errors="replace"))
        return 0
    cbs = (SendChar(on_char), SendStat(lambda s, i, u: 0), Exit(lambda a, b, c, d, e: 0), SendData(lambda a, b, c, d: 0), SendInit(lambda a, b, c: 0), BG(lambda a, b, c: 0))
    ng.ngSpice_Init(*cbs, None)
    tmp = tempfile.mkdtemp()
    cir = os.path.join(tmp, "deck.cir").replace("\\", "/")
    out = os.path.join(tmp, "out.txt").replace("\\", "/")
    open(cir, "w").write(deck)
    ng.ngSpice_Command(b"remcirc")
    ng.ngSpice_Command(b"destroy all")
    for cmd in ("source " + cir, "run", "set wr_vecnames", "wrdata " + out + " " + " ".join(vectors)):
        ng.ngSpice_Command(cmd.encode())
    bad = [l for l in log if "not parsed" in l or "syntax error" in l or "cannot recover" in l or "Error:" in l and "initialization file" not in l]
    if bad:
        raise RuntimeError("ngspice reported errors (the results would be stale):" + chr(10) + chr(10).join(bad[:8]))
    if not os.path.exists(out):
        raise RuntimeError("ngspice wrote nothing:\n" + "\n".join(log[-30:]))
    rows = [l.split() for l in open(out).read().splitlines() if l.strip()]
    # wrdata writes a (time, value) pair of columns per vector
    res = {"time": []}
    names = vectors
    data = [[float(x) for x in r] for r in rows[1:]]
    for i, n in enumerate(names):
        res[n] = [r[2 * i + 1] for r in data]
    res["time"] = [r[0] for r in data]
    return res
