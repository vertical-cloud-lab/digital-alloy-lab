"""Load an assembly STEP with names (XDE) and write a table of leaf parts with world bounding boxes."""
import sys, json
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.XCAFDoc import XCAFDoc_DocumentTool
from OCP.TDF import TDF_LabelSequence, TDF_Label
from OCP.TDataStd import TDataStd_Name
from OCP.IFSelect import IFSelect_RetDone
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.TopLoc import TopLoc_Location
from OCP.BRepTools import BRepTools
from OCP.BRep import BRep_Builder
from OCP.TopoDS import TopoDS_Compound

def load(path):
    doc = TDocStd_Document(TCollection_ExtendedString("doc"))
    rd = STEPCAFControl_Reader(); rd.SetNameMode(True)
    assert rd.ReadFile(path) == IFSelect_RetDone
    rd.Transfer(doc)
    st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    roots = TDF_LabelSequence(); st.GetFreeShapes(roots)
    parts = []
    def name(lab):
        n = TDataStd_Name()
        if lab.FindAttribute(TDataStd_Name.GetID_s(), n):
            return n.Get().ToExtString()
        return ""
    def walk(lab, loc, path_):
        ref = TDF_Label()
        nm = name(lab)
        if st.IsReference_s(lab):
            st.GetReferredShape_s(lab, ref)
            l2 = loc.Multiplied(st.GetLocation_s(lab))
            nm2 = name(ref) or nm
            walk_def(ref, l2, path_ + [nm or nm2])
        else:
            walk_def(lab, loc, path_ + [nm])
    def walk_def(lab, loc, path_):
        if st.IsAssembly_s(lab):
            comps = TDF_LabelSequence(); st.GetComponents_s(lab, comps)
            for i in range(1, comps.Length() + 1):
                walk(comps.Value(i), loc, path_)
        else:
            shp = st.GetShape_s(lab).Moved(loc)
            parts.append((" / ".join(p for p in path_ if p), shp))
    for i in range(1, roots.Length() + 1):
        walk(roots.Value(i), TopLoc_Location(), [])
    return parts

if __name__ == "__main__":
    parts = load(sys.argv[1])
    rows = []
    for nm, shp in parts:
        b = Bnd_Box(); BRepBndLib.AddOptimal_s(shp, b, False, False)
        if b.IsVoid(): continue
        x0, y0, z0, x1, y1, z1 = b.Get()
        g = GProp_GProps(); BRepGProp.VolumeProperties_s(shp, g)
        rows.append(dict(name=nm, bb=[round(v, 2) for v in (x0, y0, z0, x1, y1, z1)], vol=round(g.Mass(), 1)))
    json.dump(rows, open(sys.argv[2], "w"), indent=0)
    print(len(rows), "leaf parts")
    for r_ in rows[:400]:
        print("%-110s %s" % (r_["name"][:110], r_["bb"]))
