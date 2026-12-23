"""Stryker (Tornier) Perform Reversed Glenoid with Adaptis integrated porous metal: the standard 25 mm baseplate with the
15 mm press-fit post (DMLS titanium alloy, FDA 510(k) K161742, K183696, K260102).
Reconstruction for issue 579 (grade B): the brochure's sizing table states the 25 and 29 mm baseplates, the 7 and 15 mm
press-fit posts and the 6.5 and 9.5 mm central screws (S2), and S1 and S3 say the baseplates and press-fit posts are
both additively manufactured, the post being used in place of the central screw. The 25 mm baseplate and the 15 mm post
are modeled as two separate printed parts, assembled: a disc with a porous (Adaptis, drawn solid) bone face, a central
bore with a taper recess for the glenosphere, and four peripheral screw holes; and a post whose spigot sits in the
baseplate's bore from below ("bottom loading", S2). Thickness, hole pattern and post diameter are estimates. No lattice
is solved: no pore size or porosity is published for Adaptis.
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
    "S1": "the baseplates and the press-fit posts are both additively manufactured (DMLS validations); the post replaces "
          "the central screw on the standard baseplate; peripheral screws",
    "S2": "sizing table: 25 and 29 mm baseplates, 7 and 15 mm press-fit posts, 6.5 and 9.5 mm central screws; bottom "
          "loading baseplate; Adaptis 3D-printed titanium alloy porous face",
    "S3": "the 15 mm (long) press-fit post with the augmented baseplates",
    "S4": "later clearance; nothing taken",
})
d = {
    "plate_d": Dim(25.0, "S2 sizing table (stated: 25 mm baseplate; 29 mm is the other size)", "exact"),
    "plate_t": Dim(5.0, "est.: baseplate thickness including the porous face", "+-1.5"),
    "post_len": Dim(15.0, "S2 sizing table and S3 (stated: 15 mm press-fit post, the long one; 7 mm is the short one)",
                    "exact"),
    "post_d": Dim(8.0, "est.: press-fit post diameter", "+-1.5"),
    "nose_len": Dim(3.5, "est.: blunt conical nose of the post", "+-1"),
    "bore_d": Dim(7.0, "est.: central bore, big enough for S2's 6.5 mm central screw", "+-0.5"),
    "spigot_len": Dim(3.0, "est.: length of the post's spigot inside the baseplate's bore", "+-1"),
    "fit_gap": Dim(0.1, "est.: radial clearance drawn between spigot and bore so the two parts stay separate", "+-0.05"),
    "taper_d": Dim(9.6, "est.: mouth of the taper recess that takes the glenosphere", "+-1"),
    "taper_depth": Dim(2.5, "est.", "+-1"),
    "screw_n": Dim(4, "est.: four peripheral screw holes (S1, S2 name peripheral screws but not their count)", "+-1",
                   unit="count"),
    "hole_d": Dim(4.2, "est.: peripheral screw clearance hole", "+-0.5"),
    "hole_pcd": Dim(17.0, "est.: pitch circle (1.9 mm of metal to the rim, 1.6 mm to the taper recess)", "+-1.5"),
}
D = {k: float(v.value) for k, v in d.items()}
R = D["plate_d"] / 2
# z = 0 is the porous bone face, the plate's lateral face is at z = plate_t; the post goes down (-z)
plate = cq.Workplane("XY").circle(R).extrude(D["plate_t"]).faces(">Z").edges().fillet(0.8)
plate = plate.cut(cq.Workplane("XY").circle(D["bore_d"] / 2).extrude(D["plate_t"] + 2).translate((0, 0, -1)))
plate = plate.cut(medlib.wp(cq.Solid.makeCone(D["taper_d"] / 2 - 0.5, D["taper_d"] / 2, D["taper_depth"] + 0.01,
                                              cq.Vector(0, 0, D["plate_t"] - D["taper_depth"]), cq.Vector(0, 0, 1))))
for k in range(int(D["screw_n"])):
    a = math.radians(90.0 * k)
    x, y = D["hole_pcd"] / 2 * math.cos(a), D["hole_pcd"] / 2 * math.sin(a)
    plate = plate.cut(cq.Workplane("XY").circle(D["hole_d"] / 2).extrude(D["plate_t"] + 2).translate((x, y, -1)))
gaps = (R - D["hole_pcd"] / 2 - D["hole_d"] / 2, D["hole_pcd"] / 2 - D["hole_d"] / 2 - D["taper_d"] / 2,
        D["hole_pcd"] / 2 * math.sqrt(2) - D["hole_d"])
assert min(gaps) >= 1.5, gaps
shaft = D["post_len"] - D["nose_len"]
post = (cq.Workplane("XY").circle(D["post_d"] / 2).extrude(-shaft)
        .faces("<Z").workplane().circle(D["post_d"] / 2).workplane(offset=D["nose_len"]).circle(1.2).loft(combine=True))
post = post.union(cq.Workplane("XY").circle(D["bore_d"] / 2 - D["fit_gap"]).extrude(D["spigot_len"]))
# two printed parts, kept as separate solids in one compound (not fused)
shape = cq.Workplane("XY").add(cq.Compound.makeCompound([plate.val(), post.val()]))
part = Part(
    slug=SLUG,
    name="Stryker Tornier Perform Reversed Glenoid, 25 mm standard baseplate with the 15 mm press-fit post (DMLS "
         "titanium alloy with Adaptis porous metal, K161742)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="DMLS (laser powder bed fusion; S1)", grade="B",
    grade_reason="the baseplate diameter (25 mm) and post length (15 mm), which set the envelope, are stated in the "
                 "maker's sizing table (S2); thickness, hole pattern, taper and post diameter are estimates",
    sources=S, dims=d,
    plausible=["5 mm plate thickness", "four 4.2 mm peripheral holes on a 17 mm circle", "a 7 mm central bore with a "
               "taper recess for the glenosphere", "an 8 mm post with a blunt conical nose and a spigot into the bore",
               "the Adaptis porous face is drawn solid", "the alloy is taken as Ti-6Al-4V (S2 says titanium alloy)"],
    pins_down=["25 mm baseplate and 15 mm press-fit post (S2, S3)", "both are printed, as separate parts (S1)",
               "a central screw (6.5 or 9.5 mm) can replace the post (S2)"],
    still_guessed=["plate thickness and hole count, size and angles", "the glenosphere taper", "how the post locks into "
                   "the baseplate", "the Adaptis porous structure (not published)"],
    min_wall=1.5, min_hole=4.2, section_axis="x",
    method="The baseplate is a filleted disc with a central bore, a conical recess for the glenosphere and four axial "
           "screw holes; the post is a cylinder lofted to a blunt conical nose with a spigot that sits in the bore with "
           "0.1 mm clearance. The two are separate solids in one compound (plain CadQuery); the build checks 1.5 mm of "
           "metal between holes, recess and rim.",
    print_note="{fit} Print the two parts apart: the baseplate bone face down, and the post lying on its side.",
    section_suggestion="the baseplate alone (25 mm across, 5 mm thick) and the post alone (8 mm across, 18 mm long) each "
                       "fit FT-1 at full size",
    role="The scapular half of a reverse total shoulder: the post (or a central screw) and peripheral screws fix it in "
         "the glenoid, bone grows into its Adaptis porous back, and it carries the glenosphere.",
    view=(1, -1, 0.55),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
