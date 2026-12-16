"""Tessellate the FT-1 STEP (fast-track/cad/out/ft-1.step) into one mesh per named part, for the video's CAD views.

    /tmp/venv312/bin/python cad_meshes.py            # $BRV_SCRATCH/cad/<index>_<name>.npz (default /tmp/brv)

Each npz holds the part's vertices (machine frame, mm: z up, the powder plane at z = 0, as ft_model.py and
sim/beamline.py use) and triangles. Only geometry from the repo's own STEP is used; nothing is drawn by hand.
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

import numpy as np
from OCP.BRep import BRep_Tool
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TCollection import TCollection_ExtendedString
from OCP.TDataStd import TDataStd_Name
from OCP.TDF import TDF_Label
from OCP.collections import Sequence_TDF_Label as TDF_LabelSequence
from OCP.TDocStd import TDocStd_Document
from OCP.TopAbs import TopAbs_FACE, TopAbs_REVERSED
from OCP.TopExp import TopExp_Explorer
from OCP.TopLoc import TopLoc_Location
from OCP.TopoDS import TopoDS
from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ShapeTool

HERE = Path(__file__).resolve().parent
STEP = HERE.parents[1] / "fast-track" / "cad" / "out" / "ft-1.step"
OUT = Path(os.environ.get("BRV_SCRATCH", "/tmp/brv")) / "cad"


def name_of(label) -> str:
    attr = TDataStd_Name()
    if label.FindAttribute(TDataStd_Name.GetID_s(), attr):
        return attr.Get().ToExtString()
    return ""


def mesh(shape, defl=0.25):
    BRepMesh_IncrementalMesh(shape, defl, False, 0.35, True)
    V, F, off = [], [], 0
    exp = TopExp_Explorer(shape, TopAbs_FACE)
    while exp.More():
        face = TopoDS.Face(exp.Current())
        loc = TopLoc_Location()
        tri = BRep_Tool.Triangulation_s(face, loc)
        if tri is not None:
            tr = loc.Transformation()
            n = tri.NbNodes()
            pts = np.empty((n, 3))
            for i in range(1, n + 1):
                p = tri.Node(i).Transformed(tr)
                pts[i - 1] = (p.X(), p.Y(), p.Z())
            m = tri.NbTriangles()
            tris = np.empty((m, 3), int)
            rev = face.Orientation() == TopAbs_REVERSED
            for i in range(1, m + 1):
                a, b, c = tri.Triangle(i).Get()
                tris[i - 1] = (a - 1, c - 1, b - 1) if rev else (a - 1, b - 1, c - 1)
            V.append(pts)
            F.append(tris + off)
            off += n
        exp.Next()
    if not V:
        return None, None
    return np.vstack(V), np.vstack(F)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    doc = TDocStd_Document(TCollection_ExtendedString("XmlOcaf"))
    rd = STEPCAFControl_Reader()
    rd.SetNameMode(True)
    assert rd.ReadFile(str(STEP)) == 1, STEP
    rd.Transfer(doc)
    st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    free = TDF_LabelSequence()
    st.GetFreeShapes(free)
    parts = []

    def walk(label, loc, nm):
        if XCAFDoc_ShapeTool.IsAssembly_s(label):
            comps = TDF_LabelSequence()
            XCAFDoc_ShapeTool.GetComponents_s(label, comps)
            for i in range(1, comps.Length() + 1):
                c = comps.Value(i)
                cl = loc.Multiplied(XCAFDoc_ShapeTool.GetLocation_s(c))
                ref = TDF_Label()
                if XCAFDoc_ShapeTool.GetReferredShape_s(c, ref):
                    walk(ref, cl, name_of(ref) or name_of(c))
                else:
                    walk(c, cl, name_of(c))
        else:
            shape = XCAFDoc_ShapeTool.GetShape_s(label).Moved(loc)
            parts.append((nm or name_of(label), shape))

    for i in range(1, free.Length() + 1):
        walk(free.Value(i), TopLoc_Location(), name_of(free.Value(i)))
    index = []
    for j, (nm, shape) in enumerate(parts):
        V, F = mesh(shape)
        if V is None:
            continue
        slug = re.sub(r"[^A-Za-z0-9]+", "_", nm).strip("_")[:70]
        np.savez_compressed(OUT / f"{j:03d}_{slug}.npz", V=V.astype(np.float32), F=F.astype(np.int32))
        index.append(dict(i=j, name=nm, file=f"{j:03d}_{slug}.npz", lo=V.min(0).round(1).tolist(),
                          hi=V.max(0).round(1).tolist(), tris=int(len(F))))
        print(f"{j:3d} {nm[:60]:60s} {V.min(0).round(0)} {V.max(0).round(0)}", flush=True)
    (OUT / "index.json").write_text(json.dumps(index, indent=1))


if __name__ == "__main__":
    sys.exit(main())
