"""C4 step 3 (R46SL): the SparkFun MicroMod Teensy STEP split by its NAMED components, one mesh per colour, in the STEP's own frame (cached in case/out/tmp)."""
import glob
import os

import cadquery as cq
import pyvista as pv
from OCP.BRep import BRep_Builder
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TCollection import TCollection_ExtendedString
from OCP.TDataStd import TDataStd_Name
from OCP.TDF import TDF_Label, TDF_LabelSequence
from OCP.TDocStd import TDocStd_Document
from OCP.TopLoc import TopLoc_Location
from OCP.TopoDS import TopoDS_Compound
from OCP.XCAFDoc import XCAFDoc_DocumentTool

TMP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "tmp")
COLOURS = {"pcb": "#1d6b36", "mascara": "#17582d", "cobre": "#d4a437", "ci": "#161616", "metal": "#c4c7cc", "ceramico": "#a8855a", "resistor": "#26262b", "ferrite": "#4a4a4f", "led": "#8fe08f"}


def category(path):
    p, leaf = "/".join(path).lower(), path[-1].lower()
    if leaf == "board":
        return "pcb"
    if "soldermask" in leaf:
        return "mascara"
    if "copper" in leaf:
        return "cobre"
    if any(k in leaf for k in ("contact", "pins", "cover", "lötende")) or ("chipled" in p and "pad" in leaf):
        return "metal"
    if "chipled" in p:
        return "led"
    if "wcap" in p:
        return "ceramico"
    if "r0402" in leaf:
        return "resistor"
    if "tmsb" in p or "indc" in leaf:
        return "ferrite"
    return "ci"


def leaves(step):
    doc = TDocStd_Document(TCollection_ExtendedString("d"))
    r = STEPCAFControl_Reader()
    r.SetNameMode(True)
    r.ReadFile(step)
    r.Transfer(doc)
    st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    free = TDF_LabelSequence()
    st.GetFreeShapes(free)

    def name(lab):
        n = TDataStd_Name()
        return n.Get().ToExtString() if lab.FindAttribute(TDataStd_Name.GetID_s(), n) else "?"

    out = []

    def walk(lab, path, loc):
        ref = TDF_Label()
        if st.IsReference_s(lab):
            st.GetReferredShape_s(lab, ref)
            loc = loc.Multiplied(st.GetLocation_s(lab))
        else:
            ref = lab
        if st.IsAssembly_s(ref):
            seq = TDF_LabelSequence()
            st.GetComponents_s(ref, seq)
            for i in range(1, seq.Length() + 1):
                walk(seq.Value(i), path + [name(ref)], loc)
        else:
            out.append((path + [name(ref)], st.GetShape_s(ref).Moved(loc)))

    for i in range(1, free.Length() + 1):
        walk(free.Value(i), [], TopLoc_Location())
    return out


def meshes(step):
    """[(category, colour, mesh)]"""
    files = {k: os.path.join(TMP, "mm_%s.stl" % k) for k in COLOURS}
    if not glob.glob(os.path.join(TMP, "mm_*.stl")):
        os.makedirs(TMP, exist_ok=True)
        groups = {}
        for path, shape in leaves(step):
            groups.setdefault(category(path), []).append(shape)
        for k, shapes in groups.items():
            b, comp = BRep_Builder(), TopoDS_Compound()
            b.MakeCompound(comp)
            for s in shapes:
                b.Add(comp, s)
            cq.exporters.export(cq.Shape.cast(comp), files[k], tolerance=0.03, angularTolerance=0.2)
    return [(k, COLOURS[k], pv.read(f)) for k, f in files.items() if os.path.exists(f)]
