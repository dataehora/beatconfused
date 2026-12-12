"""C4: the printed ruler spacer D3.8 / D2.2 x 1.3 as a file to upload (MJF) -> case/out/espacador_regua.{step,stl}."""
import os
import sys

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import verificacao as V  # noqa: E402
sys.path.insert(0, HERE)
import solido  # noqa: E402

T0 = V.inicio()
s = cq.Workplane("XY").circle(1.9).circle(1.1).extrude(1.3)
out = [os.path.join(HERE, "out", "espacador_regua." + e) for e in ("step", "stl")]
solido.exporta(s, os.path.join(HERE, "out", "espacador_regua"), "espacador_regua")        # R54SL: closed solid or stop
V.exige(out, T0, "espacador")
