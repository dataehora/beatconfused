"""Converte o STEP do IM72D128 (PG-LLGA-5-3, Infineon) em STLs por camada (mm), para os renders.
As camadas vêm do próprio STEP (PRESENTATION_LAYER_ASSIGNMENT): Soldermask, Pins, Logo, Lid, Pin1.
uso: python3 step_im72.py <arquivo.stp> <pasta_saida>"""
import os, re, sys
from OCP.STEPControl import STEPControl_Reader
from OCP.IFSelect import IFSelect_RetDone
from OCP.BRep import BRep_Builder
from OCP.TopoDS import TopoDS_Compound
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRepBndLib import BRepBndLib
from OCP.Bnd import Bnd_Box
from OCP.StlAPI import StlAPI_Writer

src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
txt = open(src, encoding="latin-1").read()
layers = {}
for m in re.finditer(r"PRESENTATION_LAYER_ASSIGNMENT\('\d+','3D_(\w+)',\(([^)]*)\)\)", txt.replace("\n", "")):
    for ref in m.group(2).split(","):
        layers[ref.strip()] = m.group(1).lower()
ids = re.findall(r"^#(\d+)\s*=", txt, re.M)
r = STEPControl_Reader()
assert r.ReadFile(src) == IFSelect_RetDone
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SOLID
r.TransferRoots()
shape = r.OneShape()
# os sólidos saem na ordem das MANIFOLD_SOLID_BREP do arquivo (#198..#218)
breps = [m.group(1) for m in re.finditer(r"^#(\d+)\s*=\s*MANIFOLD_SOLID_BREP", txt, re.M)]
sols = []
ex = TopExp_Explorer(shape, TopAbs_SOLID)
while ex.More():
    sols.append(ex.Current()); ex.Next()
assert len(sols) == len(breps), (len(sols), len(breps))
groups = {}
for ref, sol in zip(breps, sols):
    groups.setdefault(layers.get("#" + ref, "outros"), []).append(sol)
b = BRep_Builder()
for name, shs in groups.items():
    comp = TopoDS_Compound(); b.MakeCompound(comp)
    for s in shs: b.Add(comp, s)
    BRepMesh_IncrementalMesh(comp, 0.004, False, 0.15, True)
    bb = Bnd_Box(); BRepBndLib.Add_s(comp, bb)
    x0, y0, z0 = bb.CornerMin().X(), bb.CornerMin().Y(), bb.CornerMin().Z(); x1, y1, z1 = bb.CornerMax().X(), bb.CornerMax().Y(), bb.CornerMax().Z()
    fn = os.path.join(out, name + ".stl")
    StlAPI_Writer().Write(comp, fn)
    print(f"{name:11s} {len(shs):3d}  x {x0:6.3f}..{x1:6.3f}  y {y0:6.3f}..{y1:6.3f}  z {z0:6.3f}..{z1:6.3f}")
