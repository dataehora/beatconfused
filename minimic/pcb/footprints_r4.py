"""Liebling (R4MIC, E6): footprints do caso R4MIC (os da R3MIC, mais o conversor e a capsula Primo).

    python minimic/pcb/footprints_r4.py

Plain CPython (stdlib only). Reaproveita footprints.py (GCT, IM72D128, TS-1187A, indutor) e escreve em
minimic/pcb/kicad_r4/liebling.pretty/. Quadro de cada footprint: x para a direita, y para BAIXO (KiCad), mm.

  ADC_WQFN-20_RTE0020A_TI   U7, TI TLV320ADC5120IRTER (C5183767) ou TLV320ADC3120IRTER (C2875075): mesmo encapsulamento
      WQFN-20 3 x 3 mm. Lido do desenho "RTE0020A EXAMPLE BOARD LAYOUT" (SBASA91A, pagina 116 do PDF; escala 134,6 px/mm
      na figura): pinos de lado 1-4 / 6-9 / 11-14 / 16-19 a 0,5 mm de passo (centros em +-0,25 e +-0,75), pads 0,60 x 0,25
      a 1,40 mm do centro; pinos de canto 5, 10, 15, 20 em L (duas barras 0,60 x 0,17 e 0,17 x 0,56); pad termico 21 de
      1,4 x 1,4. O passo NAO e o de 0,4 mm da biblioteca do KiCad: leitura com precisao de ~0,03 mm, CONFERIR antes de rotear.
      Numeracao anti-horaria: 1-5 esquerda (de cima para baixo), 6-10 embaixo, 11-15 direita (de baixo para cima),
      16-20 em cima (da direita para a esquerda). Pino 1 = superior esquerdo do lado esquerdo.
  EM297M1Z1_Primo           MC1, MC2, Primo EM297M1Z1 (eletreto cardioide Ø10 x 4,5), desenho da ficha (dez 2024, sem cotas
      alem de Ø10, 4,5 e P.C.D. 4,86): a capsula fica com as costas na placa e a frente (roseta de furos) para cima. Origem =
      eixo da capsula. Vista de TRAS da ficha: HOT a esquerda e GND a direita da parte de cima, cada um uma cunha de
      ~1,3 x 1,6 mm a ~2,1 mm do eixo, ate 1,75 mm "acima" do eixo (lido da imagem a 20 px/mm). Vista de CIMA da placa
      (capsula virada de cabeca para baixo): trocam de lado, entao HOT em x +1,2 e GND em x -1,1, y -1,75. O anel de
      aberturas traseiras (P.C.D. 4,86) fica abaixo dos pads. A placa tem um RECORTE (Edge.Cuts) de Ø6 atras da capsula,
      menos uma lingueta (|x| < 2,2, y < -0,6) que carrega os dois pads. Posicao dos pads: LEITURA da imagem, conferir na
      ficha em tamanho real ou com a capsula na mao antes da fabricacao.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import footprints as F  # noqa: E402

F.PRETTY = os.path.join(HERE, "kicad_r4", F.LIB + ".pretty")
f, head, line, rect, dot, smd, write = F.f, F.head, F.line, F.rect, F.dot, F.smd, F.write

ADC = "ADC_WQFN-20_RTE0020A_TI"
PRIMO = "EM297M1Z1_Primo"
GCT, MIC, SW, IND = F.GCT, F.MIC, F.SW, F.IND
PRIMO_HOT = (1.2, -1.75)
PRIMO_GND = (-1.1, -1.75)
PRIMO_CUT_R = 3.0
PRIMO_TAB_X, PRIMO_TAB_Y = 2.2, -0.6


def adc_pads():
    """[(num, x, y, w, h)] (corner pins in two pieces)."""
    out = []
    for i in range(4):
        out.append((str(1 + i), -1.40, -0.75 + 0.5 * i, 0.60, 0.25))
        out.append((str(6 + i), -0.75 + 0.5 * i, 1.40, 0.25, 0.60))
        out.append((str(11 + i), 1.40, 0.75 - 0.5 * i, 0.60, 0.25))
        out.append((str(16 + i), 0.75 - 0.5 * i, -1.40, 0.25, 0.60))
    for num, sx, sy in (("20", -1, -1), ("5", -1, 1), ("10", 1, 1), ("15", 1, -1)):
        out.append((num, sx * 1.41, sy * 1.20, 0.60, 0.17))
        out.append((num, sx * 1.22, sy * 1.42, 0.17, 0.56))
    return out


def adc():
    L = head(ADC, "TI WQFN-20 3 x 3 mm RTE0020A (TLV320ADC5120/ADC3120), land pattern read from the TI drawing (passo 0,5 com cantos em L)",
             "ADC TLV320ADC5120 WQFN20 RTE0020A", ref_y=-2.6, val_y=2.6)
    L += [rect(-1.5, -1.5, 1.5, 1.5, "F.Fab", 0.1), rect(-1.9, -1.9, 1.9, 1.9, "F.CrtYd", 0.05),
          dot(-1.15, -1.0, 0.12, "F.SilkS")]
    for num, x, y, w, h in adc_pads():
        L.append(smd(num, x, y, w, h))
    L.append('\t(pad "21" smd rect (at 0 0) (size 1.4 1.4) (layers "F.Cu" "F.Paste" "F.Mask"))')
    write(ADC, L)
    return ADC


def primo_cut():
    """Closed outline of the hole: circle R3 minus the tab, as a list of points (x, y), y down."""
    r = PRIMO_CUT_R
    yt = -math.sqrt(r * r - PRIMO_TAB_X ** 2)
    a0 = math.atan2(yt, PRIMO_TAB_X)            # angle of the right end of the tab (negative, y up in the formula)
    a1 = math.atan2(yt, -PRIMO_TAB_X)
    pts = []
    n = 72
    # from the right end of the tab, clockwise on screen (towards +y), to the left end
    start = a0                                  # about -0.75 rad; increasing angle goes through +x, +y (bottom), -x
    end = a1 + 2 * math.pi                      # about 3.89 rad
    for k in range(n + 1):
        a = start + (end - start) * k / n
        pts.append((r * math.cos(a), r * math.sin(a)))
    pts.append((-PRIMO_TAB_X, PRIMO_TAB_Y))
    pts.append((PRIMO_TAB_X, PRIMO_TAB_Y))
    return pts


def primo():
    L = head(PRIMO, "Primo EM297M1Z1 electret condenser microphone, cardioid, 10 x 4.5 mm, rear solder pads HOT/GND, rear ports on P.C.D. 4.86; "
                    "board cut-out D6 behind the capsule with a tab carrying the pads (Edge.Cuts)",
             "microphone electret Primo EM297M1Z1 cardioid", ref_y=-6.3, val_y=6.3)
    L += ['\t(fp_circle (center 0 0) (end 5 0) (stroke (width 0.1) (type solid)) (fill no) (layer "F.Fab"))',
          '\t(fp_circle (center 0 0) (end 5.3 0) (stroke (width 0.05) (type solid)) (fill no) (layer "F.CrtYd"))',
          '\t(fp_circle (center 0 0) (end 2.43 0) (stroke (width 0.1) (type dash)) (fill no) (layer "Dwgs.User"))',
          line(-5.5, 0, 5.5, 0, "Dwgs.User", 0.05), line(0, -5.5, 0, 5.5, "Dwgs.User", 0.05)]
    pts = primo_cut()
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        L.append(line(x0, y0, x1, y1, "Edge.Cuts", 0.1))
    L.append(smd("1", PRIMO_HOT[0], PRIMO_HOT[1], 1.3, 1.4))
    L.append(smd("2", PRIMO_GND[0], PRIMO_GND[1], 1.3, 1.4))
    L.append(dot(PRIMO_HOT[0], -3.6, 0.2, "F.SilkS"))
    write(PRIMO, L)
    return PRIMO


def write_all():
    names = [F.gct(), F.mic(), F.sw(), F.ind(), adc(), primo()]
    for fn in os.listdir(F.PRETTY):
        if fn.endswith(".kicad_mod") and fn[:-len(".kicad_mod")] not in names:
            os.remove(os.path.join(F.PRETTY, fn))
    return names, len(F.gct_pads())


if __name__ == "__main__":
    n, k = write_all()
    print("kicad_r4/liebling.pretty:", ", ".join(n))
