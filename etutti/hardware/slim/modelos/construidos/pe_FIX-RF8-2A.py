"""R46SL (exception approved): the FIX&FASTEN FIX-RF8-2A foot BUILT from the maker's drawing (A 8, B 2.0, C 1.0; https://www.tme.eu/Document/c82f03d93c39db302c09f5b6ee31e717/FIX-RF-002.pdf).
CadQuery venv. The geometry lives in case/case.py foot_solid() (one source). -> modelos/construidos/pe_FIX-RF8-2A.step"""
import os
import sys

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
SLIM = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path[:0] = [os.path.join(SLIM, "case"), SLIM]
import case as C  # noqa: E402
import verificacao as V  # noqa: E402

T0 = V.inicio()
f = C.foot_solid()
bb = f.val().BoundingBox()
print("pe: D %.2f, altura %.2f, solidos %d, valido %s" % (bb.xlen, bb.zlen, len(f.val().Solids()), f.val().isValid()))
out = os.path.join(HERE, "pe_FIX-RF8-2A.step")
V.forcar("pe_rf8")
cq.exporters.export(f, out)
V.exige([out], T0, "pe_rf8")
