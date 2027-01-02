"""Medyssey NeckTune SA Cervical Cage, printed titanium anterior plate only (Ti-6Al-4V ELI to ASTM F3001, FDA 510(k)
K262726); the PEEK spacer, the separate locking plate and the two screws are left out.
Reconstruction for issue 579, grade D: the summary (S1) says the cage's plate and locking plate are F3001 titanium on a
PEEK spacer with two screws, but gives no dimensions and GUDID has no records; the plate is sized from typical
cervical stand-alone cages: a rounded plate with two screw holes angled one up and one down, and a central lock seat.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py <slug>)
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402

cq = medlib.cq
SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={"S1": "printed Ti-6Al-4V ELI plate (ASTM F3001) on a PEEK spacer; two screws"})
d = {
    "W": Dim(15.0, "est.: typical cervical stand-alone cage width (14 to 18 mm)", "+-2"),
    "H": Dim(8.0, "est.: plate height for a mid-size cage (cages 5 to 12 mm tall)", "+-2"),
    "T": Dim(3.5, "est.: anterior plate thickness", "+-1"),
    "corner_r": Dim(2.5, "est.", "+-1"),
    "screws": Dim(2, "S1 (stated: two fixation screws)", "exact", unit="count"),
    "screw_hole_d": Dim(4.3, "est.: hole for a 4.0 mm cervical screw", "+-0.5"),
    "screw_x": Dim(3.8, "est.: hole offset from the midline", "+-1"),
    "screw_angle": Dim(35.0, "est.: one screw up and one down, from the plate normal", "+-10", unit="deg"),
    "lock_seat_d": Dim(5.5, "est.: seat for the locking plate", "+-1"),
    "lock_seat_depth": Dim(1.0, "est.", "+-0.5"),
    "lock_hole_d": Dim(2.2, "est.: hole for the locking plate's post", "+-0.5"),
}
D = {k: float(v.value) for k, v in d.items()}
# lying flat as printed: x = medial-lateral width, y = cranial-caudal height, z = thickness (anterior face up)
plate = cq.Workplane("XY").rect(D["W"], D["H"]).extrude(D["T"]).edges("|Z").fillet(D["corner_r"])
a = math.radians(D["screw_angle"])
for x, s in ((-D["screw_x"], 1), (D["screw_x"], -1)):
    c = (x, 0.0, D["T"] / 2)
    v = (0.0, s * math.sin(a), math.cos(a))
    p0 = tuple(ci + 8 * vi for ci, vi in zip(c, v))
    p1 = tuple(ci - 8 * vi for ci, vi in zip(c, v))
    plate = plate.cut(medlib.wp(medlib.cyl_between(p0, p1, D["screw_hole_d"] / 2)))
seat = cq.Workplane("XY").circle(D["lock_seat_d"] / 2).extrude(D["lock_seat_depth"]).translate((0, 0, D["T"] - D["lock_seat_depth"]))
plate = plate.cut(seat).cut(cq.Workplane("XY").circle(D["lock_hole_d"] / 2).extrude(D["T"] * 3).translate((0, 0, -D["T"])))
part = Part(
    slug=SLUG, name="Medyssey NeckTune SA cervical cage plate, about 15 x 8 mm (Ti-6Al-4V ELI, ASTM F3001; PEEK spacer not modeled)",
    catalog_id=SLUG, material="Ti-6Al-4V ELI (ASTM F3001)", process="powder bed fusion (ASTM F3001; method not stated)",
    grade="D", grade_reason="the printed plate is stated (S1) but no dimension is public; sized from typical cervical stand-alone cages",
    sources=S, dims=d,
    plausible=["rounded rectangular anterior plate", "two screw holes, one angled up and one down", "central seat for the locking plate"],
    pins_down=["plate and locking plate are Ti-6Al-4V ELI to ASTM F3001 on a PEEK spacer (S1)", "two fixation screws (S1)"],
    still_guessed=["every dimension", "plate outline and how it attaches to the spacer", "screw hole angles", "locking plate form",
                   "the PEEK spacer, the locking plate and the screws are not modeled"],
    min_wall=0.6, min_hole=2.0, section_axis="x",
    method="CadQuery: a filleted rectangular plate with two angled screw holes (`medlib.cyl_between`) and a counterbored central seat for the locking plate.",
    print_note="{fit} Lay it on its back face; the two angled screw holes and the lock seat are the features to check.",
    role="The titanium front plate of a stand-alone anterior cervical cage: it sits on the PEEK spacer in the disc space and takes the two screws and the locking plate that hold the cage to the vertebrae.",
    view=(1, -1.2, 1.4),
)
medlib.finish_implant(part, plate, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
