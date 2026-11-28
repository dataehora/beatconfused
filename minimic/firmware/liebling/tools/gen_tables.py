"""Liebling (R3MIC) F2: gera src/dsp_tables.c e src/dsp_tables.h a partir do modelo do F1.

    python tools/gen_tables.py          (de minimic/firmware/liebling/)

Usa minimic/firmware/sim/chain.py (a mesma cadeia que o F1 mediu).  Os arquivos gerados vao
para o git porque o CMake nao roda Python.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "sim"))
import chain as C  # noqa: E402

c = C.Chain()


def pairs(q, name):
    n = len(q)
    ctr = (n - 1) // 2
    assert n % 4 == 3
    for k in range(0, ctr + 1):
        assert q[ctr - k] == q[ctr + k], name + ": nao simetrica"
        if k % 2 == 0 and k != 0:
            assert q[ctr + k] == 0, name + ": nao e meia-banda"
    ks = [int(q[ctr + k]) for k in range(1, ctr + 1, 2)]
    return int(q[ctr]), ks


hb2_c, hb2_k = pairs(c.hb2[1], "hb2")
hb3_c, hb3_k = pairs(c.hb3[1], "hb3")
assert c.QB == 17 and c.T.shape == (10, 256)


def arr(vals, per=8):
    out = []
    for i in range(0, len(vals), per):
        out.append("    " + ", ".join(str(int(v)) for v in vals[i:i + per]) + ",")
    return "\n".join(out)


h = """/* GERADO por tools/gen_tables.py a partir de minimic/firmware/sim/chain.py (F1). NAO EDITAR. */
#ifndef DSP_TABLES_H
#define DSP_TABLES_H
#include <stdint.h>

#define DSP_SINC_LOOKUPS   10
#define DSP_HB2_PAIRS      %d
#define DSP_HB2_HIST       %d      /* 2 * centro */
#define DSP_HB3_PAIRS      %d
#define DSP_HB3_HIST       %d
#define DSP_HB_QBITS       17
#define DSP_COMP_QBITS     15
#define DSP_GAIN_N         %d
#define DSP_GAIN_Q         %d
#define DSP_METER_N        %d

extern const int32_t dsp_sinc_T[DSP_SINC_LOOKUPS][256];
extern const int32_t dsp_hb2_center;
extern const int32_t dsp_hb2_k[DSP_HB2_PAIRS];   /* q[c+1], q[c+3], ... */
extern const int32_t dsp_hb3_center;
extern const int32_t dsp_hb3_k[DSP_HB3_PAIRS];
extern const int32_t dsp_comp_q[3];
extern const int32_t dsp_gain_tab[DSP_GAIN_N];
extern const int32_t dsp_meter_thr[DSP_METER_N];
#define DSP_CLIP_THR    %d
#define DSP_SENSOR_THR  %d
#define DSP_MAXOUT      %d

#endif
""" % (len(hb2_k), len(c.hb2[1]) - 1, len(hb3_k), len(c.hb3[1]) - 1, C.GAIN_N, C.GAIN_Q, len(C.METER_DB),
       C.CLIP_THR, C.SENSOR_THR, C.MAXOUT)

s = ["/* GERADO por tools/gen_tables.py a partir de minimic/firmware/sim/chain.py (F1). NAO EDITAR. */",
     '#include "dsp_tables.h"', "",
     "const int32_t dsp_sinc_T[DSP_SINC_LOOKUPS][256] = {"]
for m in range(10):
    s.append("  {")
    s.append(arr(c.T[m], 8))
    s.append("  },")
s.append("};")
s.append("const int32_t dsp_hb2_center = %d;" % hb2_c)
s.append("const int32_t dsp_hb2_k[DSP_HB2_PAIRS] = {%s};" % ", ".join(map(str, hb2_k)))
s.append("const int32_t dsp_hb3_center = %d;" % hb3_c)
s.append("const int32_t dsp_hb3_k[DSP_HB3_PAIRS] = {%s};" % ", ".join(map(str, hb3_k)))
s.append("const int32_t dsp_comp_q[3] = {%s};" % ", ".join(str(int(v)) for v in c.comp))
s.append("const int32_t dsp_gain_tab[DSP_GAIN_N] = {%s};" % ", ".join(str(int(v)) for v in C.GAIN_TAB))
s.append("const int32_t dsp_meter_thr[DSP_METER_N] = {%s};" % ", ".join(str(int(v)) for v in C.METER_THR))
s.append("")
open(os.path.join(HERE, "..", "src", "dsp_tables.h"), "w", newline="\n").write(h)
open(os.path.join(HERE, "..", "src", "dsp_tables.c"), "w", newline="\n").write("\n".join(s))
print("ok: hb2 pares", len(hb2_k), "hb3 pares", len(hb3_k), "comp", list(map(int, c.comp)))
