"""LimaCorporate SMR TT metal back glenoid (Trabecular Titanium, EBM Ti-6Al-4V est., FDA 510(k) K161120, K191746).
Reconstruction for issue 579 (grade D): the public summaries give no dimensions. GUDID lists the TT Metal Back as a
baseplate (Small-R, Small, Standard) plus a separate Trabecular Titanium peg (S4); the Small-R baseplate is modeled. Its
27 mm diameter is transferred from GUDID's stated "Dia. 27 mm" for the S-R baseplate of the sibling SMR TT Augmented 360
(S5, same 1375.15 catalog family), so it is still an estimate for this baseplate. A round baseplate with a central
cylindrical peg ending in a bullet nose and two screw holes (superior and inferior) is modeled. The lattice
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
import refpart  # noqa: E402
import cadquery as cq  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "TT augmented glenoid: Trabecular Titanium metal back",
    "S2": "metal back glenoid with central peg and screws",
    "S3": "Trabecular Titanium is EBM; Delta TT cup micro-CT values (porosity 72.3 %, pore 841 um, strut 472 um)",
}, extra=(
    refpart.Source("S4", "GUDID record 1375.15.605: SMR TT Metal Back Baseplate (Ti6Al4V) - Small R; and 1375.14.652: SMR TT "
                   "Metal Back Peg (Ti6Al4V) - S-R Medium", "US FDA (GUDID, via openFDA)", "2026-12",
                   "https://api.fda.gov/device/udi.json?search=device_description:%22TT+METAL+BACK%22&limit=20",
                   "US-gov public record", "the modular baseplate-plus-peg build and the sizes (Small-R, Small, Standard; pegs "
                   "Short to X-Long); the Small-R baseplate with a medium peg is modeled; no dimensions are listed"),
    refpart.Source("S5", "GUDID record 1375.15.524: SMR TT Augmented 360 Baseplate S-R +4mm, Dia. 27 mm",
                   "US FDA (GUDID, via openFDA)", "2026-12",
                   "https://api.fda.gov/device/udi.json?search=identifiers.id:%2208033390162104%22",
                   "US-gov public record", "27 mm diameter stated for the S-R baseplate of the sibling Augmented 360, "
                   "transferred to the TT Metal Back Small-R as an estimate"),
))
d = {
    "plate_d": Dim(27.0, "est.: S5 GUDID 1375.15.524 states Dia. 27 mm for the S-R baseplate of the sibling SMR TT "
                         "Augmented 360; the TT Metal Back Small-R (S4) is taken to share it. It fits inside the glenoid face "
                         "(about 25-30 mm front to back)", "+-2"),
    "plate_t": Dim(4.0, "est.: baseplate thickness", "+-1.5"),
    "peg_d": Dim(10.0, "est.: central Trabecular Titanium peg diameter (S4 peg for the S-R plate)", "+-2"),
    "peg_len": Dim(15.0, "est.: medium peg length below the plate (S4 lists Short to X-Long)", "+-5"),
    "screw_n": Dim(2, "est.: two screws, superior and inferior; the count is not published for this baseplate", "+-2", unit="count"),
    "screw_hole_d": Dim(4.8, "est.: clearance for 4.5 mm screws", "+-0.5"),
    "screw_pcd": Dim(18.0, "est.: screw hole pitch circle; keeps about 2 mm of metal to the rim and 1.6 mm to the peg", "+-3"),
    "taper_d": Dim(10.0, "est.: central socket for the insert or glenosphere connector (superior face)", "+-3"),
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
    a = 2 * math.pi * k / D["screw_n"] + math.pi / 2  # superior (+y) and inferior (-y)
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
    slug=SLUG, name="LimaCorporate SMR TT metal back glenoid, Small-R baseplate, 27 mm (est.) with a medium peg (Trabecular Titanium, K161120)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="EBM (Trabecular Titanium; S3)", grade="D",
    grade_reason="no dimensions are published for this baseplate; the 27 mm diameter is transferred from the sibling "
                 "Augmented 360 S-R baseplate's GUDID record (S5), so the envelope is still an estimate",
    sources=S, dims=d,
    plausible=["27 mm plate, 4 mm thick, inside a glenoid face about 25-30 mm front to back", "10 mm x 15 mm peg with bullet nose",
               "two 4.8 mm screw holes, superior and inferior", "taper socket"],
    pins_down=["metal-back glenoid with a Trabecular Titanium central peg and screws (S1, S2)",
               "modular baseplate plus peg, sizes Small-R, Small, Standard (S4)", "27 mm S-R diameter on the sibling baseplate (S5)"],
    still_guessed=["the diameter (transferred from S5)", "plate thickness, peg and screw sizes", "porous layer thickness"],
    min_wall=0.47, min_hole=0.84, section_axis="y",
    method="Disc baseplate with a cylindrical peg tapering to a bullet nose and two screw holes (superior and inferior); the "
           "27 mm diameter comes from the sibling Augmented 360 S-R record (S5), the rest are estimates.",
    print_note="{fit} Lay it plate down with the peg up, or print the plate-and-peg-root-11mm piece (the whole plate with the root of the peg) and the lattice coupon at full size.",
    section_suggestion="the whole plate with the root of the peg, 11 mm tall, fits T3 and D40 at full size",
    role="The metal back of an anatomic or reverse shoulder glenoid: seated on the scapula's glenoid face, held by the bone-ingrowth peg and screws, it takes the polyethylene insert or glenosphere.",
    view=(1, -1, 0.9),
)
medlib.finish_implant(part, shape, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
