"""LINK Embrace Shoulder System reverse glenoid baseplate, 25 mm standard (3D-printed Ti6Al4V per GUDID, FDA 510(k)
K231445, 2023-11-16).
Reconstruction for issue 579 (grade C): the 25 mm diameter is stated (S1), and GUDID record 645-081/25 says the baseplate
is Ti6Al4V, 3D-printed (S2). The thickness, central post, taper recess and peripheral screw holes are estimates; the
wedged (10, 15, 20 deg) and lateralized (+3, +6 mm) variants are not modeled.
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
    "S1": "25 mm diameter; neutral, wedged and lateralized variants; 4.5 mm peripheral screws",
    "S2": "Ti6Al4V, 3D-printed, uncemented, standard reverse baseplate",
})
d = {
    "plate_d": Dim(25.0, "S1 (stated: 25 mm reverse glenoid baseplates)", "exact"),
    "plate_t": Dim(5.0, "est.: baseplate thickness", "+-1.5"),
    "post_len": Dim(12.0, "est.: central press-fit post", "+-4"),
    "post_d": Dim(8.0, "est.", "+-1.5"),
    "nose_len": Dim(3.0, "est.: blunt nose of the post", "+-1"),
    "bore_d": Dim(4.0, "est.: central bore", "+-1"),
    "taper_d": Dim(9.6, "est.: mouth of the taper recess that takes the glenosphere", "+-1"),
    "taper_depth": Dim(2.5, "est.", "+-1"),
    "screw_n": Dim(4, "est.: four peripheral holes for the 4.5 mm screws (S1 names the screws, not their count)", "+-1",
                   unit="count"),
    "hole_d": Dim(4.8, "est.: clearance for S1's 4.5 mm screws", "+-0.3"),
    "hole_pcd": Dim(17.0, "est.: pitch circle", "+-1.5"),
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
gaps = (R - D["hole_pcd"] / 2 - D["hole_d"] / 2, D["hole_pcd"] / 2 - D["hole_d"] / 2 - D["taper_d"] / 2)
assert min(gaps) >= 1.2, gaps
shaft = D["post_len"] - D["nose_len"]
post = (cq.Workplane("XY").circle(D["post_d"] / 2).extrude(-shaft)
        .faces("<Z").workplane().circle(D["post_d"] / 2).workplane(offset=D["nose_len"]).circle(1.5).loft(combine=True))
body = plate.union(post)
body = body.cut(cq.Workplane("XY").circle(D["bore_d"] / 2).extrude(D["plate_t"] + D["post_len"] + 2)
                .translate((0, 0, -D["post_len"] - 1)))
part = Part(
    slug=SLUG,
    name="LINK Embrace reverse glenoid baseplate, 25 mm standard (3D-printed Ti6Al4V, K231445)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="3D printing (method not stated)", grade="C",
    grade_reason="the 25 mm diameter is stated (S1); thickness, post, taper and screw holes are estimates",
    sources=S, dims=d,
    plausible=["5 mm plate", "a 12 mm central post with a blunt nose", "four 4.8 mm peripheral holes on a 17 mm circle",
               "a taper recess for the glenosphere", "the bone face is drawn solid"],
    pins_down=["25 mm diameter (S1)", "Ti6Al4V, 3D-printed (S2)"],
    still_guessed=["thickness", "post size and length", "screw hole pattern", "taper", "porous face"],
    min_wall=1.0, min_hole=4.0, section_axis="y",
    method="A 25 mm disc with a taper recess and four peripheral screw holes, fused to a central post with a blunt nose "
           "and a small through bore.",
    print_note="{fit} Print the full-size piece in `print/` on D40, plate down: the whole plate and the first 9.7 mm "
               "of the post.",
    section_suggestion="the plate and the first 9.7 mm of the post, 14.8 mm tall, fit D40 at full size",
    role="Fixed to the prepared glenoid with a central post and peripheral screws, it carries the glenosphere of a reverse "
         "shoulder replacement; bone grows onto its back face.",
    view=(1, -1.2, -0.8),
)
medlib.finish_implant(part, body, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
