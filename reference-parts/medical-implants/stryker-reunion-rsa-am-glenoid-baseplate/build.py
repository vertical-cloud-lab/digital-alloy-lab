"""Stryker ReUnion RSA Baseplate, additively manufactured glenoid baseplate (Tritanium, Laser Rapid Manufacturing,
FDA 510(k) K210861, 2021-09-03).
Reconstruction for issue 579, grade C: no dimension of the AM baseplate (GUDID 5572-2802) is published. The 28 mm
diameter is the one stated for the earlier ReUnion baseplate (GUDID 5572-2800, S3), which the AM version replaced with
"minor design and dimensional modifications" (S1). The plate thickness, the hollow central post for the locking center
screw, the four peripheral locking screw holes and the glenosphere taper are estimates; the porous Tritanium back face
is drawn solid.
Run with the CadQuery env: python ../_lib/runbuild.py <slug>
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
    "S1": "additively manufactured (LRM, Tritanium) solid and porous baseplate; locking center and peripheral screws",
    "S2": "the AM-era baseplate record 5572-2802 (no size)",
    "S3": "28.0 mm diameter of the earlier baseplate 5572-2800",
})
d = {
    "plate_d": Dim(28.0, "S3 GUDID 5572-2800 (stated for the earlier baseplate: Diameter 28.0 Millimeter); assumed kept by the AM version", "+-2"),
    "plate_t": Dim(4.5, "est.: baseplate thickness including the porous back face", "+-1.5"),
    "post_len": Dim(11.0, "est.: hollow central post that guides the locking center screw", "+-4"),
    "post_d": Dim(10.0, "est.", "+-2"),
    "center_bore_d": Dim(6.8, "est.: clearance for the locking center screw (S1 names it, not its size)", "+-1"),
    "taper_d": Dim(11.0, "est.: mouth of the taper recess that takes the glenosphere", "+-1.5"),
    "taper_depth": Dim(2.5, "est.", "+-1"),
    "screw_n": Dim(4, "est.: four peripheral locking screw holes (S1 names the screws, not their count)", "+-1", unit="count"),
    "hole_d": Dim(5.0, "est.: clearance for the peripheral locking screws", "+-0.5"),
    "hole_pcd": Dim(19.5, "est.: pitch circle of the peripheral holes", "+-2"),
}
D = {k: float(v.value) for k, v in d.items()}
R = D["plate_d"] / 2
plate = cq.Workplane("XY").circle(R).extrude(D["plate_t"]).faces(">Z").edges().fillet(0.8)
plate = plate.cut(medlib.wp(cq.Solid.makeCone(D["taper_d"] / 2 - 0.5, D["taper_d"] / 2, D["taper_depth"] + 0.01,
                                              cq.Vector(0, 0, D["plate_t"] - D["taper_depth"]), cq.Vector(0, 0, 1))))
for k in range(int(D["screw_n"])):
    a = math.radians(90.0 * k)
    x, y = D["hole_pcd"] / 2 * math.cos(a), D["hole_pcd"] / 2 * math.sin(a)
    plate = plate.cut(cq.Workplane("XY").circle(D["hole_d"] / 2).extrude(D["plate_t"] + 2).translate((x, y, -1)))
gaps = (R - D["hole_pcd"] / 2 - D["hole_d"] / 2, D["hole_pcd"] / 2 - D["hole_d"] / 2 - D["taper_d"] / 2,
        (D["post_d"] - D["center_bore_d"]) / 2)
assert min(gaps) >= 1.2, gaps
post = cq.Workplane("XY").circle(D["post_d"] / 2).extrude(-D["post_len"]).faces("<Z").edges().chamfer(1.0)
body = plate.union(post)
body = body.cut(cq.Workplane("XY").circle(D["center_bore_d"] / 2).extrude(D["plate_t"] + D["post_len"] + 2)
                .translate((0, 0, -D["post_len"] - 1)))
part = Part(
    slug=SLUG,
    name="Stryker ReUnion RSA additively manufactured glenoid baseplate, 28 mm (Tritanium, K210861)",
    catalog_id=SLUG, material="titanium alloy (Tritanium; Ti-6Al-4V assumed)", process="Laser Rapid Manufacturing (laser powder bed fusion, Tritanium)", grade="C",
    grade_reason="no dimension of the AM baseplate is published; its 28 mm diameter is taken from the earlier ReUnion baseplate's GUDID record (S3), and thickness, post, screw holes and taper are estimates",
    sources=S, dims=d,
    plausible=["4.5 mm plate", "a hollow 10 mm central post, 11 mm long, for the locking center screw",
               "four 5.0 mm peripheral locking screw holes on a 19.5 mm circle", "a taper recess for the glenosphere",
               "the porous Tritanium back face is drawn solid"],
    pins_down=["additively manufactured, solid and porous Tritanium built together (S1)", "locking center and peripheral screws (S1)",
               "28 mm diameter of the earlier ReUnion baseplate (S3)"],
    still_guessed=["whether the AM baseplate kept the 28 mm diameter", "thickness", "post size and length", "screw hole count and pattern", "taper", "porous layer"],
    min_wall=1.0, min_hole=4.0, section_axis="y",
    method="A 28 mm disc (the earlier baseplate's stated diameter) with a glenosphere taper recess and four peripheral screw holes, fused to a hollow central post whose bore takes the locking center screw.",
    print_note="{fit} Print the full-size piece in `print/` on D40, plate down: the whole 28 mm plate and the first 10.2 mm of the hollow post.",
    section_suggestion="the plate and the first 10.2 mm of the post, 14.8 mm tall, fit D40 at full size",
    role="Fixed to the prepared glenoid with a locking center screw and peripheral locking screws, it carries the glenosphere of a reverse shoulder replacement; bone grows into its porous Tritanium back face.",
    view=(1, -1.2, -0.8),
)
medlib.finish_implant(part, body, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
