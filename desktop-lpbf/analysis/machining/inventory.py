"""Inventory of every machined part of the low-profile desktop LPBF (issue #260, PR #266), for the machining review.

Builds the model (lpbf_low.build, M50 module, fasteners on so joints.py cuts every hole), classifies the parts the way
cad/render_build.py does (machined from stock / sheet-and-weld / bought), and writes, for each machined part:
  <out>/<slug>.brep and <slug>.stl     the solid and a tessellation (0.05 mm chordal) for the CAM and DFM scripts
  <out>/parts.json                     name, material, bbox, volume, the joint keys and hole tools joints.py cut into it

Run:  /tmp/capmem 3 /tmp/venv/bin/python desktop-lpbf/analysis/machining/inventory.py [--cad DIR] [--out DIR]
      --cad defaults to desktop-lpbf/cad (use a frozen copy while someone else edits the model); --out to
      /tmp/mach-work/parts. Takes ~1-2 min.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys
import time

REPO = pathlib.Path(__file__).resolve().parents[3]


def kind(p):
    """Copy of render_build.kind(): 'stock' (machined), 'sheet' (cut, bent, welded), 'bought', 'context', 'fastener'."""
    n = p.name
    if "context" in p.tags:
        return "context"
    if "fastener" in p.tags:
        return "fastener"
    # 2026-12-06: "Overflow bin (" (the 316L bin: 1.5 mm sheet folded and welded to a 5 mm flange, its face groove cut after
    # welding) replaces the funnel block. A weldment like the plenums, bought finished with its groove cut (the BOM's M4 line),
    # so it is not costed in hours.py
    sheet_keys = ("inlet plenum +", "outlet plenum under", "liners", "Dose chute", "Gas knife", "Reservoir M (", "Reservoir M shutter",
                  "Radiation shields", "Laser guard panels", "Sliding guard door", "Rack side panels", "Umbilical duct",
                  "Operator panel box", "Overflow bin (", "Upper-slot plenum (")
    # 2026-12-09: "Upper-slot plenum (" (decisions.md item 8), a 316L weldment with a bolted flange and its face groove, like the
    # inlet plenum; without this key its material made it "bought", and cad/drawings.py would have drawn no sheet for it
    if any(k in n for k in sheet_keys):
        return "sheet"
    # 2026-12-06: the bin's cam shafts, cranks and lobes are turned from 17-4 PH bar (the shafts: cut to length, an E-clip groove
    # and two set-screw flats; the cranks: an arm and a pin cut from Ø5 bar and welded to the shaft; the lobes: Ø10 discs bored
    # 1.5 mm off center with a radial M3 hole). The model draws them as mat "ss304" / "steel", which would make them "bought"
    if any(k in n for k in ("Overflow bin cam shafts", "Overflow bin cam crank", "Overflow bin cam lobes")):
        return "stock"
    # 2026-12-06, second pass: two more turned parts the model's mat would make "bought", as cad/render_build.py and cad/drawings.py
    # (its EXTRA list) already count them: each crank's grip (acetal, Ø8 x 14 with a Ø5.2 bore; mat "misc") and the door
    # balance shaft (303 stainless, Ø23 arbor and Ø12 shaft with an M12 x 1 end, plus its 6061 left arbor; mat "ss304")
    if any(k in n for k in ("Overflow bin crank grip", "Door balance shaft")):
        return "stock"
    # 2026-12-09, as render_build.kind(): bought optomechanics, even where drawn as 6061 (the default model now draws the layer
    # light, whose Thorlabs SM1L05 lens tube this rule keeps out of the machined parts)
    if any(k in n for k in ("Thorlabs", "SM1-class")):
        return "bought"
    if p.mat in ("al6061", "mic6", "macor") and not p.mcm.startswith(("KF", "9572", "TSLOT", "SHEET")):
        return "stock"
    if p.mat == "ss316l" and p.mcm.startswith("FA"):  # Solid Sealing's weld-in feedthroughs (FA11631 ...): bought (2026-11-25)
        return "bought"
    if p.mat == "ss316l" and any(k in n for k in ("Build module", "bottom flange", "Rod end", "Hollow piston rod")):
        return "stock"
    if "Striker" in n:
        return "stock"
    return "bought"


# 2026-12-09: parts the model draws tilted (the layer light looks in through the BW window at an angle). Exported square to their own
# principal axes of inertia, the odd one out (a turned part's spindle axis) along z, about the center of mass, so that dfm.py's bar and
# plate sizes and cam_sim.py's six reach directions are the part's own and not those of its tilted bounding box
TILTED = ("Layer light heat sink", "Layer light clamp")


def square_up(shape):
    """gp_Trsf taking shape's principal axes of inertia onto x, y, z (the most distinct moment's axis onto z)"""
    from OCP.BRepGProp import BRepGProp
    from OCP.GProp import GProp_GProps
    from OCP.gp import gp_Ax3, gp_Dir, gp_Trsf
    props = GProp_GProps()
    BRepGProp.VolumeProperties_s(shape.wrapped, props)
    pp = props.PrincipalProperties()
    m = pp.Moments()
    axes = [pp.FirstAxisOfInertia(), pp.SecondAxisOfInertia(), pp.ThirdAxisOfInertia()]
    k = max(range(3), key=lambda i: min(abs(m[i] - m[j]) for j in range(3) if j != i))
    zx = [axes[k], axes[(k + 1) % 3]]
    tr = gp_Trsf()
    tr.SetTransformation(gp_Ax3(props.CentreOfMass(), gp_Dir(zx[0].XYZ()), gp_Dir(zx[1].XYZ())))
    return tr


def slug(name):
    s = re.sub(r"[^A-Za-z0-9]+", "_", name).strip("_").lower()
    return s[:60]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cad", default=str(REPO / "desktop-lpbf" / "cad"))
    ap.add_argument("--out", default="/tmp/mach-work/parts")
    ap.add_argument("--module", default="M50")
    a = ap.parse_args()
    sys.path.insert(0, a.cad)
    import cadquery as cq  # noqa
    import joints as J
    import lpbf_low as M
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    parts = M.build(include_tray=False, module=a.module, fasteners=True)
    print(f"built {len(parts)} parts in {time.time() - t0:.0f} s", flush=True)
    rows, counts = [], {}
    # joint key -> fastener part numbers (main + extra), to tell inserts / tapped / dowel holes apart
    key_pns = {k: [r["pn"]] + [pn for pn, _ in r["extra"]] for k, r in J.REGISTRY.items()}
    for i, p in enumerate(parts):
        k = kind(p)
        counts[k] = counts.get(k, 0) + 1
        if k not in ("stock", "sheet"):
            continue
        s = slug(p.name)
        if any(r["slug"] == s for r in rows):
            s = f"{s}_{i}"
        shape, tr = p.shape, None
        if p.name.startswith(TILTED):
            tr = square_up(p.shape)
            shape = p.shape.moved(cq.Location(tr))
        bb = shape.BoundingBox()
        cuts = []
        for prefix, lst in J.CUTS.items():
            if p.name.startswith(prefix):
                for key, tool in lst:
                    tb = (tool.moved(cq.Location(tr)) if tr is not None else tool).BoundingBox()
                    cuts.append(dict(key=key, pns=key_pns.get(key, []), bbox=[tb.xmin, tb.xmax, tb.ymin, tb.ymax, tb.zmin, tb.zmax]))
        row = dict(i=i, slug=s, name=p.name, kind=k, mat=p.mat, bom=p.bom, mcm=p.mcm, module=p.module, step=p.step,
                   n_solids=len(shape.Solids()), volume_mm3=shape.Volume(), area_mm2=shape.Area(),
                   bbox=[bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax], cuts=cuts, squared_up=tr is not None)
        if k == "stock":
            shape.exportBrep(str(out / f"{s}.brep"))
            cq.exporters.export(cq.Workplane().add(shape), str(out / f"{s}.stl"), tolerance=0.05, angularTolerance=0.15)
        rows.append(row)
        print(f"{k:6s} {s:60s} {p.mat:7s} {bb.xlen:7.1f} x {bb.ylen:7.1f} x {bb.zlen:7.1f}", flush=True)
    meta = dict(module=a.module, counts=counts, built_utc=time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()),
                cad=str(a.cad), parts=rows)
    (out / "parts.json").write_text(json.dumps(meta, indent=1))
    print(counts, f"{time.time() - t0:.0f} s total")


if __name__ == "__main__":
    main()
