"""Porte linha a linha de liebling/src/dsp.c para Python (inteiros exatos, com verificacao de
estouro de int32/int64 onde o C usa esses tipos).  Serve para provar que o ALGORITMO do C
(historicos, indices, blocos de 1 ms, estado entre blocos) e bit a bit igual ao modelo do F1.
O C em si so pode ser rodado no PC quando houver um compilador de host (test/host_test.c)."""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "liebling", "src")


def _read_tables():
    h = open(os.path.join(SRC, "dsp_tables.h")).read()
    c = open(os.path.join(SRC, "dsp_tables.c")).read()
    d = {}
    for name in ("DSP_HB2_HIST", "DSP_HB3_HIST", "DSP_HB2_PAIRS", "DSP_HB3_PAIRS", "DSP_CLIP_THR",
                 "DSP_SENSOR_THR", "DSP_MAXOUT", "DSP_GAIN_N", "DSP_GAIN_Q", "DSP_METER_N"):
        d[name] = int(re.search(r"#define %s\s+(\d+)" % name, h).group(1))

    def arr(name):
        m = re.search(name + r"[^=]*=\s*\{(.*?)\};", c, re.S)
        return [int(v) for v in re.findall(r"-?\d+", m.group(1))]

    d["sinc"] = arr("dsp_sinc_T")
    assert len(d["sinc"]) == 10 * 256
    d["sinc"] = [d["sinc"][i * 256:(i + 1) * 256] for i in range(10)]
    for k in ("hb2_k", "hb3_k", "comp_q", "gain_tab", "meter_thr"):
        d[k] = arr("dsp_" + k)
    d["hb2_c"] = int(re.search(r"dsp_hb2_center = (-?\d+)", c).group(1))
    d["hb3_c"] = int(re.search(r"dsp_hb3_center = (-?\d+)", c).group(1))
    return d


T = _read_tables()
I32 = (-(1 << 31), (1 << 31) - 1)
I64 = (-(1 << 63), (1 << 63) - 1)


def c32(v):
    assert I32[0] <= v <= I32[1], "estouro int32: %d" % v
    return v


def c64(v):
    assert I64[0] <= v <= I64[1], "estouro int64"
    return v


def unshuffle(w):
    x = w
    M = 0xFFFFFFFF
    t = (x ^ (x >> 1)) & 0x22222222; x ^= t ^ ((t << 1) & M)
    t = (x ^ (x >> 2)) & 0x0C0C0C0C; x ^= t ^ ((t << 2) & M)
    t = (x ^ (x >> 4)) & 0x00F000F0; x ^= t ^ ((t << 4) & M)
    t = (x ^ (x >> 8)) & 0x0000FF00; x ^= t ^ ((t << 8) & M)
    x &= M
    return x >> 16, x & 0xFFFF


class Front:
    def __init__(self):
        self.hist = [[0] * 8, [0] * 8]
        self.hb2 = [[0] * T["DSP_HB2_HIST"], [0] * T["DSP_HB2_HIST"]]

    def block(self, words):
        assert len(words) == 192
        byt = [list(self.hist[0]), list(self.hist[1])]
        for w in words:
            a, b = unshuffle(w)
            byt[0] += [a >> 8, a & 255]
            byt[1] += [b >> 8, b & 255]
        out = []
        H = T["DSP_HB2_HIST"]
        C = H // 2
        for ch in range(2):
            x = []
            for n in range(192):
                p = 8 + 2 * n + 1
                y = 0
                for m in range(10):
                    y += T["sinc"][m][byt[ch][p - m]]
                x.append(c32(y))
            self.hist[ch] = byt[ch][2 * 192:2 * 192 + 8]
            buf = self.hb2[ch] + x
            o = []
            for m in range(96):
                base = H + 2 * m - C
                acc = T["hb2_c"] * buf[base]
                for j in range(T["DSP_HB2_PAIRS"]):
                    k = 2 * j + 1
                    acc += T["hb2_k"][j] * c32(buf[base - k] + buf[base + k])
                c64(acc)
                o.append(c32((acc + (1 << 16)) >> 17))
            self.hb2[ch] = buf[192:192 + H]
            out.append(o)
        return out


class Chan:
    def __init__(self):
        self.hb3 = [0] * T["DSP_HB3_HIST"]
        self.x1 = self.x2 = 0
        self.dc = 0
        self.dc_n = 0

    def hb3_block(self, inp):
        H = T["DSP_HB3_HIST"]
        C = H // 2
        buf = self.hb3 + list(inp)
        out = []
        for m in range(48):
            base = H + 2 * m - C
            acc = T["hb3_c"] * buf[base]
            for j in range(T["DSP_HB3_PAIRS"]):
                k = 2 * j + 1
                acc += T["hb3_k"][j] * c32(buf[base - k] + buf[base + k])
            c64(acc)
            out.append(c32((acc + (1 << 16)) >> 17))
        self.hb3 = buf[96:96 + H]
        return out

    def comp_block(self, x):
        q = T["comp_q"]
        out = []
        for xn in x:
            acc = q[0] * xn + q[1] * self.x1 + q[2] * self.x2
            out.append(c32((acc + (1 << 14)) >> 15))
            self.x2, self.x1 = self.x1, xn
        return out

    def dc_block(self, x):
        out = []
        for xi in x:
            diff = c64((xi << 8) - self.dc)
            if self.dc_n < 8192:
                k = (self.dc_n + 2).bit_length()          # = 32 - clz(n + 2)
                k = min(k, 12)
                self.dc += diff >> k
                self.dc_n += 1
            else:
                self.dc += (diff >> 12) + (diff >> 13)
            out.append(c32(xi - (self.dc >> 8)))
        return out


class Meter:
    def __init__(self):
        self.level = 0
        self.sat_ms = 0
        self.t_ms = 0

    def step(self, pk_out, pk_pre, clipped):
        lvl = self.level
        lvl = lvl - (lvl >> 9) - (lvl >> 11) + (lvl >> 13)
        if pk_out > lvl:
            lvl = pk_out
        self.level = lvl
        ev = clipped or pk_out >= T["DSP_CLIP_THR"] or pk_pre >= T["DSP_SENSOR_THR"]
        if ev:
            self.sat_ms = 2000
        elif self.sat_ms > 0:
            self.sat_ms -= 1
        mask = 0
        for k in range(T["DSP_METER_N"]):
            if lvl >= T["meter_thr"][k]:
                mask |= 1 << k
        if self.sat_ms > 0:
            on = (self.t_ms % 125) < 63
            mask &= ~((1 << 9) | (1 << 10))
            if on:
                mask |= (1 << 9) | (1 << 10) | (1 << 11)
        self.t_ms += 1
        return mask


class Back:
    def __init__(self, gain_idx, mute_ms=50):
        self.ch = [Chan(), Chan()]
        self.gain_idx = gain_idx
        self.g = T["gain_tab"][gain_idx]
        self.mute = mute_ms
        self.meter = Meter()
        self.leds = 0
        self.dbg = None

    def block(self, in_a, in_b):
        x = []
        for ch, inp in enumerate((in_a, in_b)):
            y = self.ch[ch].hb3_block(inp)
            y = self.ch[ch].comp_block(y)
            y = self.ch[ch].dc_block(y)
            x.append(y)
        tgt = T["gain_tab"][min(self.gain_idx, T["DSP_GAIN_N"] - 1)]
        out = [[0] * 48, [0] * 48]
        pk_out = pk_pre = 0
        clipped = 0
        g = self.g
        mx = T["DSP_MAXOUT"]
        for i in range(48):
            d = tgt - g
            if -(1 << 9) < d < (1 << 9):
                g = tgt
            else:
                g += d >> 9
            for ch in range(2):
                assert g < 2 ** 31
                v = (x[ch][i] * g + (1 << 23)) >> 24
                if v > mx:
                    v = mx
                    clipped = 1
                elif v < -mx:
                    v = -mx
                    clipped = 1
                out[ch][i] = c32(v)
                pk_out = max(pk_out, abs(v))
                pk_pre = max(pk_pre, abs(x[ch][i]))
        self.g = g
        self.dbg = (x, out, pk_out, pk_pre, clipped)
        if self.mute > 0:
            self.mute -= 1
            self.leds = 0
            return [[0] * 48, [0] * 48]
        self.leds = self.meter.step(pk_out, pk_pre, clipped)
        return out
