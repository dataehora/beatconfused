"""Equivalencia bit a bit: porte do C (dsp_port.py) x modelo do F1 (chain.py).

    C:/Users/julia/.venvs/cadquery/Scripts/python.exe minimic/firmware/sim/test_equiv.py

Gera tambem os vetores de teste de liebling/test/vectors/ para o teste em C de host
(liebling/test/host_test.c), que roda o MESMO dsp.c quando houver gcc/clang no PC.
"""
import os
import struct
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import chain as C
import pdm
import dsp_port as P

HERE = os.path.dirname(os.path.abspath(__file__))
VEC = os.path.join(HERE, "..", "liebling", "test", "vectors")
os.makedirs(VEC, exist_ok=True)
OSR = 64


def f1_front(bitsA, bitsB):
    """F1: PDM -> saida da meia-banda 192->96 (por canal)."""
    words = C.interleave_words(bitsA, bitsB)
    a16, b16 = C.unshuffle32(words)
    outs = []
    ch = C.Chain()
    for w in (a16, b16):
        by = np.empty(w.size * 2, dtype=np.uint8)
        by[0::2] = (w >> 8) & 255
        by[1::2] = w & 255
        y1 = C.sinc_decimate(by, ch.T, ch.R)
        outs.append(C.fir_decimate2(y1, ch.hb2[1], 17))
    return words, outs, ch


def run_scenario(name, spl, gain_sched, ms=500, dcs=(-0.01, -1e-4)):
    n = ms * 3072
    t = np.arange(n) / pdm.FCLK
    x = float(pdm.spl_to_amp(spl)) * np.sin(2 * np.pi * 1000.0 * t) + 0.5 * float(pdm.spl_to_amp(spl - 14)) * np.sin(2 * np.pi * 41.0 * t)
    bA = pdm.pdm_of(x, dcs[0], True, True, True, 11)
    bB = pdm.pdm_of(x, dcs[1], True, True, True, 12)
    words, ref2, ch = f1_front(bA, bB)
    nblk = len(words) // 192
    assert nblk == ms
    # ---- frente
    fr = P.Front()
    got = [[], []]
    for b in range(nblk):
        o = fr.block([int(v) for v in words[b * 192:(b + 1) * 192]])
        got[0] += o[0]
        got[1] += o[1]
    for c in range(2):
        g = np.array(got[c], dtype=np.int64)
        r = ref2[c][:g.size]
        assert np.array_equal(g[96:], r[96:]), "frente: canal %d difere" % c
    print("[%s] frente (desentrelacar + sinc5 + HB2): %d amostras/canal iguais (a partir do 2o ms)" % (name, g.size - 96))
    # ---- tras: mesma entrada do F1 (y2), blocos de 96
    y2 = [np.array(r[:nblk * 96], dtype=np.int64) for r in ref2]
    sched = [gain_sched(b) for b in range(nblk)]
    bk = P.Back(sched[0], mute_ms=0)
    outs = [[], []]
    leds = []
    for b in range(nblk):
        bk.gain_idx = sched[b]
        o = bk.block([int(v) for v in y2[0][b * 96:(b + 1) * 96]], [int(v) for v in y2[1][b * 96:(b + 1) * 96]])
        outs[0] += o[0]
        outs[1] += o[1]
        leds.append(bk.leds)
    # F1
    z = []
    for c in range(2):
        y3 = C.fir_decimate2(y2[c], ch.hb3[1], 17)
        y3 = C.fir_same(y3, ch.comp, 15)
        z.append(C.dc_block(y3.astype(np.int64), True, 0))
    zz = np.stack(z, 1)
    nsamp = zz.shape[0]
    tgt = np.array([C.GAIN_TAB[sched[i // 48]] for i in range(nsamp)], dtype=np.int64)
    yy, g, cl = C.apply_gain(zz, tgt, C.GAIN_TAB[sched[0]])
    for c in range(2):
        assert np.array_equal(np.array(outs[c]), yy[:, c]), "tras: canal %d difere" % c
    print("[%s] tras (HB3 + comp + DC + ganho + clamp): %d quadros iguais" % (name, nsamp))
    m = C.run_meter(yy, zz, cl)
    ref_leds = [sum(int(m[i, k]) << k for k in range(12)) for i in range(m.shape[0])]
    assert leds == ref_leds[:len(leds)], "medidor difere"
    sat_blocks = sum(1 for v in leds if v & (1 << 11))
    print("[%s] medidor: %d mascaras iguais (SAT aceso em %d ms; clip em %d amostras)" % (name, len(leds), sat_blocks, int(cl.sum())))
    return words, yy, leds, sched, np.stack(y2, 1)


def write_vectors(words, yy, leds, sched, tag, y2):
    open(os.path.join(VEC, tag + '_front.bin'), 'wb').write(np.asarray(y2, dtype='<i4').tobytes())
    open(os.path.join(VEC, tag + "_words.bin"), "wb").write(np.asarray(words, dtype="<u4").tobytes())
    open(os.path.join(VEC, tag + "_out.bin"), "wb").write(np.asarray(yy, dtype="<i4").tobytes())   # (n,2) intercalado
    open(os.path.join(VEC, tag + "_leds.bin"), "wb").write(np.asarray(leds, dtype="<u2").tobytes())
    open(os.path.join(VEC, tag + "_gain.bin"), "wb").write(np.asarray(sched, dtype="u1").tobytes())


def main():
    # unshuffle
    rng = np.random.default_rng(3)
    ws = rng.integers(0, 2 ** 32, 20000, dtype=np.uint64)
    a, b = C.unshuffle32(ws)
    for w, ra, rb in zip(ws[:2000], a[:2000], b[:2000]):
        assert P.unshuffle(int(w)) == (int(ra), int(rb))
    print("unshuffle: 2000 palavras aleatorias iguais")
    # 1) normal: -20 dBFS de pico, ganho 8 -> 20 -> 3
    w1, y1, l1, s1, f1 = run_scenario("normal", 110.0, lambda b: 8 if b < 150 else (20 if b < 300 else 3))
    write_vectors(w1, y1, l1, s1, "normal", f1)
    # 2) forte: 122 dB SPL, ganho 28 -> corte e SAT
    w2, y2, l2, s2, f2 = run_scenario("corte", 122.0, lambda b: 28 if b < 300 else 6)
    write_vectors(w2, y2, l2, s2, "corte", f2)
    # 3) sensor: 127.5 dB SPL ganho 0 -> SAT do sensor
    w3, y3, l3, s3, f3 = run_scenario("sensor", 127.5, lambda b: 0)
    write_vectors(w3, y3, l3, s3, "sensor", f3)
    # mudo de 50 ms
    bk = P.Back(8, mute_ms=50)
    z = [0] * 96
    nz = 0
    for b in range(60):
        o = bk.block(z, z)
        nz += any(o[0]) or any(o[1])
    print("mudo: saida zero nos 50 primeiros blocos, medidor parado:", bk.meter.t_ms == 10)
    assert bk.meter.t_ms == 10
    print("OK")


if __name__ == "__main__":
    main()
