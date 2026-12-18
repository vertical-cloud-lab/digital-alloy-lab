"""Stryker (Tornier) Perform Patient-Matched Primary Reversed Glenoid (Shoulder iD Primary Reversed Glenoid): a typical
case, the 25 mm baseplate with a centered 15 mm press-fit post and a 5 mm patient-matched Adaptis augment (3D printed
titanium alloy, FDA 510(k) K211359, K241491).
Reconstruction for issue 579 (grade B): the Shoulder iD brochure states the 25 and 29 mm diameters, the centered 15, 25
and 35 mm and offset 25 and 35 mm posts, and lateralization by an augment 5 or 10 mm thick (S3); the op tech says the
patient-matched augmentation is Adaptis porous metal (S2), and the baseplate comes with a press-fit post (S1). The
modeled case takes the smallest stated options. The augment's back is patient specific: here a convex spherical
surface, 5 mm deep at the posterior rim and 1 mm at the anterior rim, stands in for a posteriorly worn glenoid. The
post is drawn integral with the baseplate (est.), with four peripheral screw holes and a taper recess for the
glenosphere. No lattice is solved: no pore size or porosity is published for Adaptis.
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
    "S1": "a CT scan is used to create the implant; baseplate with a press-fit post, peripheral screws and a glenosphere; "
          "porous structure tests",
    "S2": "patient-matched augmentation uses Adaptis; centered (15, 25, 35 mm) and offset (25, 35 mm) press-fit posts; at "
          "least 10 mm of post engagement in the vault",
    "S3": "the 3D printed implant; 25 and 29 mm diameters; post options; lateralization by augment thickness 5 or 10 mm",
    "S4": "standard Perform baseplates are DMLS (the process family)",
    "S5": "later clearance under the Shoulder iD name; nothing taken",
    "S6": "first case; nothing taken",
})
d = {
    "plate_d": Dim(25.0, "S3 (stated: 25 and 29 mm diameters)", "exact"),
    "plate_t": Dim(4.0, "est.: baseplate thickness above the augment", "+-1.5"),
    "aug_max": Dim(5.0, "S3 (stated option: augment 5 or 10 mm thick); taken as its depth at the posterior rim", "exact"),
    "aug_min": Dim(1.0, "est.: augment depth at the anterior rim (patient specific)", "+-1"),
    "aug_R": Dim(32.0, "est.: radius of the convex back that stands in for the worn glenoid face (patient specific)", "+-15"),
    "post_len": Dim(15.0, "S2, S3 (stated: centered 15 mm post, the shortest option), measured from the plate's underside",
                    "exact"),
    "post_d": Dim(8.0, "est.: press-fit post diameter", "+-1.5"),
    "nose_len": Dim(3.0, "est.: blunt conical nose", "+-1"),
    "screw_n": Dim(4, "est.: four peripheral screw holes (S1 names peripheral screws, not their count)", "+-1", unit="count"),
    "hole_d": Dim(4.2, "est.: peripheral screw clearance hole", "+-0.5"),
    "hole_pcd": Dim(17.0, "est.: pitch circle (1.9 mm of metal to the rim)", "+-1.5"),
    "taper_d": Dim(9.6, "est.: taper recess for the glenosphere", "+-1"),
    "taper_depth": Dim(2.5, "est.", "+-1"),
}
D = {k: float(v.value) for k, v in d.items()}
R = D["plate_d"] / 2
# z = 0 is the plate's underside; the plate goes up to plate_t (lateral face), the augment and post go down; -y posterior
plate = cq.Workplane("XY").circle(R).extrude(D["plate_t"]).faces(">Z").edges().fillet(0.8)
# augment: the disc below z = 0 kept inside a sphere whose surface is aug_max deep at y = -R and aug_min deep at y = +R
Rs = D["aug_R"]


def depth_at(yc, zc, y):
    return zc - math.sqrt(Rs ** 2 - (y - yc) ** 2)  # z of the sphere's lower surface at (0, y)


# yc from the two rim conditions (difference of the squared distances), zc by bisection
def resid(zc):
    yc = -((D["aug_max"] + zc) ** 2 - (D["aug_min"] + zc) ** 2) / (4 * R)
    return depth_at(yc, zc, -R) + D["aug_max"], yc


lo, hi = 0.0, Rs
for _ in range(80):
    mid = (lo + hi) / 2
    if resid(mid)[0] > 0:
        hi = mid
    else:
        lo = mid
zc = (lo + hi) / 2
yc = resid(zc)[1]
assert abs(depth_at(yc, zc, R) + D["aug_min"]) < 0.05 and abs(depth_at(yc, zc, -R) + D["aug_max"]) < 0.05
aug = (cq.Workplane("XY").circle(R).extrude(-(D["aug_max"] + 1)).translate((0, 0, 0.01))
       .intersect(medlib.wp(cq.Solid.makeSphere(Rs, cq.Vector(0, yc, zc), angleDegrees1=-90, angleDegrees2=90))))
shaft = D["post_len"] - D["nose_len"]
post = (cq.Workplane("XY").workplane(offset=0.01).circle(D["post_d"] / 2).extrude(-shaft - 0.01)
        .faces("<Z").workplane().circle(D["post_d"] / 2).workplane(offset=D["nose_len"]).circle(1.2).loft(combine=True))
body = plate.union(aug).union(post)
body = body.cut(medlib.wp(cq.Solid.makeCone(D["taper_d"] / 2 - 0.5, D["taper_d"] / 2, D["taper_depth"] + 0.01,
                                            cq.Vector(0, 0, D["plate_t"] - D["taper_depth"]), cq.Vector(0, 0, 1))))
for k in range(int(D["screw_n"])):
    a = math.radians(45.0 + 90.0 * k)
    x, y = D["hole_pcd"] / 2 * math.cos(a), D["hole_pcd"] / 2 * math.sin(a)
    body = body.cut(cq.Workplane("XY").circle(D["hole_d"] / 2).extrude(D["plate_t"] + D["aug_max"] + 4)
                    .translate((x, y, -D["aug_max"] - 2)))
gaps = (R - D["hole_pcd"] / 2 - D["hole_d"] / 2, D["hole_pcd"] / 2 - D["hole_d"] / 2 - D["taper_d"] / 2,
        D["hole_pcd"] / 2 * math.sqrt(2) - D["hole_d"])
assert min(gaps) >= 1.5, gaps
part = Part(
    slug=SLUG,
    name="Stryker Tornier Perform Patient-Matched Primary Reversed Glenoid (Shoulder iD), typical case: 25 mm baseplate, "
         "centered 15 mm post, 5 mm Adaptis augment (3D printed titanium alloy, K211359)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="3D printed (S3); standard Perform baseplates are DMLS (S4)",
    grade="B",
    grade_reason="the diameter (25 mm), post length (15 mm) and augment thickness (5 mm) that set the envelope are "
                 "stated options (S2, S3); the augment's surface is patient specific and drawn as a typical case",
    sources=S, dims=d,
    plausible=["a convex spherical back, 5 mm deep posteriorly and 1 mm anteriorly, for a posteriorly worn glenoid",
               "4 mm plate thickness", "post integral with the baseplate, 8 mm across with a blunt conical nose",
               "four 4.2 mm peripheral holes", "a taper recess for the glenosphere", "the Adaptis porous back is drawn solid",
               "the alloy is taken as Ti-6Al-4V (the sources say titanium alloy)"],
    pins_down=["25 mm diameter (S3)", "centered 15 mm post option (S2, S3)", "5 mm augment option (S3)",
               "patient-matched Adaptis augmentation, made from the patient's CT (S1, S2)"],
    still_guessed=["the augment's surface (patient specific)", "whether the post is integral or a separate press-fit "
                   "part", "plate thickness, hole count, size and angles", "the glenosphere taper"],
    min_wall=1.5, min_hole=4.2, section_axis="x",
    method="A filleted disc with a taper recess on its lateral face; below it, the disc's outline cut by a sphere solved "
           "so its surface is 5 mm deep at the posterior rim and 1 mm at the anterior rim (the augment); a centered post "
           "lofted to a blunt nose; four axial screw holes through plate and augment (plain CadQuery). The build checks "
           "the rim depths and 1.5 mm of metal between holes, recess and rim.",
    print_note="{fit} The baseplate with its augment is the piece worth printing at full size: cut the post just below "
               "the augment and print the plate lateral face down, so the patient-matched back is the top surface.",
    section_suggestion="the plate and augment with the post cut off at the augment's deepest point (25 mm across, 9 mm "
                       "tall) fit D40 and D25 at full size",
    role="The scapular half of a reverse total shoulder planned from the patient's CT: its augmented back fills the worn "
         "glenoid without reaming, the post and peripheral screws fix it, and it carries the glenosphere.",
    view=(1, -1.2, -0.45),
)
medlib.finish_implant(part, body, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
