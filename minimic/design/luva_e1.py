"""Liebling (R4MIC, D7): a luva de espuma E1 (reta) modelada em 3D, com fenda da placa, canal e bolsos da capsula e do MEMS.

    C:/Users/julia/.venvs/cadquery/Scripts/python.exe minimic/design/luva_e1.py

Quadro: o da placa (x para a direita, y para BAIXO, z para cima; a placa vai de z 0 a 1,0). Ponta esquerda: o bloco cobre x -1,3 a 13,0,
y -1,3 a 23,3, z -2,6 a 8,1 (a capsula Primo vai ate z 5,5: 2,6 de espuma por cima; o MEMS ate z 2,3). A fenda da placa (0,8 de vao,
z 0,1 a 0,9) vai da abertura (x = 13) ate x = -0,1, deixando 1,2 de parede de ponta; a capsula entra por um canal de Ø10,5 aberto
para o lado do plugue (a luva e empurrada de x = 13 para a ponta e a capsula de 4,5 mm passa por ele) e o MEMS por um canal de 3,6.
Escreve minimic/design/img/luva_e1.stl (ponta esquerda), luva_e1.json (volumes, numeros). A ponta direita e o espelho em x -> 72 - x.
O STL e para os renders; a espuma real e um corte de espuma de PU de celula aberta (peça solta, nao montada pela JLCPCB).
"""
import json
import os

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
X0, X1, Y0, Y1, Z0, Z1 = -1.3, 13.0, -1.3, 23.3, -2.6, 8.1
CX, CY = 6.5, 11.5          # eixo da capsula
MX, MY = 6.5 + 0.68, 3.6    # centro do corpo do MEMS (porta em (6,5; 3,6), corpo 0,68 alem da porta)


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def luva():
    s = box(X0, X1, Y0, Y1, Z0, Z1)
    s = s.edges("|Z and <X").fillet(3.0)                   # cantos da ponta
    s = s.faces("<X or >Z or <Z").edges().fillet(1.2)      # arestas externas (tira o vivo da espuma)
    s = s.cut(box(-0.1, X1 + 0.01, Y0 - 0.1, Y1 + 0.1, 0.1, 0.9))                         # fenda da placa (0,8)
    cap = cq.Workplane("XY").circle(5.25).extrude(4.8).translate((CX, CY, 0.9))
    s = s.cut(cap).cut(box(CX, X1 + 0.01, CY - 5.25, CY + 5.25, 0.9, 5.7))               # bolsao e canal da capsula
    s = s.cut(box(MX - 2.5, X1 + 0.01, MY - 1.8, MY + 1.8, 0.9, 2.6))                    # canal do MEMS
    return s


def main():
    s = luva()
    v = s.val()
    out = os.path.join(HERE, "img")
    os.makedirs(out, exist_ok=True)
    cq.exporters.export(s, os.path.join(out, "luva_e1.stl"), tolerance=0.02, angularTolerance=0.1)
    bb = v.BoundingBox()
    info = {"volume_mm3": round(v.Volume(), 1), "bbox": [round(bb.xmin, 2), round(bb.ymin, 2), round(bb.zmin, 2),
                                                        round(bb.xmax, 2), round(bb.ymax, 2), round(bb.zmax, 2)],
            "solidos": len(s.solids().vals()),
            "parede_acima_da_capsula_mm": round(Z1 - 5.5, 2), "parede_abaixo_mm": round(0 - Z0, 2), "parede_da_ponta_mm": 1.2,
            "folga_capsula_no_canal_mm": 0.25, "peso_espuma_g_a_30kg_m3": round(v.Volume() * 30e-6, 2),
            "nota": "peso estimado com 30 kg/m3 (espuma de PU de celula aberta tipica; sem medida)"}
    json.dump(info, open(os.path.join(HERE, "img", "luva_e1.json"), "w"), indent=1)
    print(info)


if __name__ == "__main__":
    main()
