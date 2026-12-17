"""LimaCorporate SMR TT metal back glenoid (Trabecular Titanium, EBM Ti-6Al-4V est., FDA 510(k) K161120, K191746).
Reconstruction for issue 579 (grade D): the public summaries give no dimensions. A round baseplate with a central
cylindrical peg ending in a bullet nose and four peripheral screw holes is modeled at a typical size. The lattice
numbers are transferred from the Delta TT cup micro-CT (same Trabecular Titanium), flagged as an estimate.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402
import cadquery as cq  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "TT augmented glenoid: Trabecular Titanium metal back",
    "S2": "metal back glenoid with central peg and screws",
    "S3": "Trabecular Titanium is EBM; Delta TT cup micro-CT values (porosity 72.3 %, pore 841 um, strut 472 um)",
})
d = {
    "plate_d": Dim(40.0, "est.: typical metal-back glenoid baseplate diameter; no value in S1-S3", "+-6"),
    "plate_t": Dim(4.0, "est.: baseplate thickness", "+-1.5"),
    "peg_d": Dim(12.0, "est.: central peg diameter", "+-3"),
    "peg_len": Dim(18.0, "est.: central peg length below the plate", "+-5"),
    "screw_n": Dim(4, "est.: four peripheral screws", "+-1", unit="count"),
    "screw_hole_d": Dim(4.8, "est.: clearance for 4.5 mm screws", "+-0.5"),
    "screw_pcd": Dim(28.0, "est.: screw hole pitch circle diameter", "+-4"),
    "taper_d": Dim(12.0, "est.: central socket for the polyethylene insert taper (superior face)", "+-3"),
}
D = {k: float(v.value) for k, v in d.items()}
plate = cq.Workplane("XY").circle(D["plate_d"] / 2).extrude(D["plate_t"]).edges(">Z").fillet(1.0)
peg = (cq.Workplane("XY").circle(D["peg_d"] / 2).extrude(-(D["peg_len"] - 5))
       .faces("<Z").workplane().circle(D["peg_d"] / 2).workplane(offset=5).circle(D["peg_d"] / 2 - 3.5).loft(combine=True))
peg = cq.Workplane("XY").circle(D["peg_d"] / 2).extrude(-(D["peg_len"] - 5))
nose = (cq.Workplane("XY").workplane(offset=-(D["peg_len"] - 5)).circle(D["peg_d"] / 2).workplane(offset=-5)
        .circle(D["peg_d"] / 2 - 3.5).loft(combine=True))
shape = plate.union(peg).union(nose)
for k in range(int(D["screw_n"])):
    a = 2 * math.pi * k / D["screw_n"] + math.pi / 4
    x, y = D["screw_pcd"] / 2 * math.cos(a), D["screw_pcd"] / 2 * math.sin(a)
    shape = shape.cut(cq.Workplane("XY").circle(D["screw_hole_d"] / 2).extrude(D["plate_t"] + 2).translate((x, y, -1)))
shape = shape.cut(cq.Workplane("XY").circle(D["taper_d"] / 2).extrude(1.5).translate((0, 0, D["plate_t"] - 1.5)))
lat = medlib.Lattice(
    "hexagonal",
    {"pore_um": (841, "S3 via Delta TT cup micro-CT (est. transfer)"), "strut_um": (472, "same"),
     "porosity_pct": (72.3, "same"), "porous_layer_mm": (1.35, "est.: Delta TT lattice layer")},
    "est.: Trabecular Titanium is hexagon-like in the Delta TT micro-CT; assumed the same here",
    coupon={"shape": "cylinder", "dia": 10.0, "height": 4.0, "base": 2.6},
)
part = Part(
    slug=SLUG, name="LimaCorporate SMR TT metal back glenoid, generic 40 mm (Trabecular Titanium, K161120)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="EBM (Trabecular Titanium; S3)", grade="D",
    grade_reason="no dimensions are published; a typical baseplate with a central peg and four screws is modeled",
    sources=S, dims=d,
    plausible=["40 mm plate, 4 mm thick", "12 mm x 18 mm peg with bullet nose", "four 4.8 mm screw holes", "taper socket"],
    pins_down=["metal-back glenoid with a Trabecular Titanium central peg and screws (S1, S2)"],
    still_guessed=["all dimensions", "porous layer thickness"],
    min_wall=0.47, min_hole=0.84, section_axis="y",
    method="Disc baseplate with a cylindrical peg tapering to a bullet nose and four peripheral screw holes; all sizes are estimates.",
    print_note="Does not fit FT-1 at full size (40 mm wide, 22 mm tall); print at 0.68x on D40 and the full-size lattice coupon.",
    section_suggestion="none needed; print the whole part at 0.68x on D40",
    role="The metal back of an anatomic or reverse shoulder glenoid: seated on the scapula's glenoid face, held by the bone-ingrowth peg and screws, it takes the polyethylene insert or glenosphere.",
    view=(1, -1, 0.9),
)
medlib.finish_implant(part, shape, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
