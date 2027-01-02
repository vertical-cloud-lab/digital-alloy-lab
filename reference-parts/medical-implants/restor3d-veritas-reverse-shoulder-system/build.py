"""restor3d Veritas Reverse Total Shoulder System: the standard monoblock central-post glenoid baseplate (additively
manufactured Ti-6Al-4V with an integrally printed porous bone face, FDA 510(k) K243643; patient-specific version K253992).
Reconstruction for issue 579 (grade C: the modeled size's post length is stated in its GUDID record, S7, but not the
baseplate's diameter): GUDID lists "Monoblock Central Post Baseplate" in 15, 30 and 45 mm (S4), read
here as the length of the central post, and 4.75 mm peripheral screws (S4); the baseplate's diameter, thickness and
screw pattern are not published, so the 30 mm version is modeled on a typical 28 mm reverse baseplate: a disc with a
porous bone face (drawn solid), a printed central post with a bullet nose, four peripheral screw holes with spherical
seats, and a lateral taper boss with a hole for the glenosphere's security screw. No lattice is solved: no pore size
or porosity is published.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part, Source  # noqa: E402
import medlib  # noqa: E402
import cadquery as cq  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "the glenoid baseplate and humeral stems are additively manufactured with a porous surface; test list",
    "S2": "the patient-specific baseplate is made the same way, with an integrally built 3D-printed porous surface",
    "S3": "baseplate printed from Ti-6Al-4V (ASTM F2924); central post or central screw; glenosphere taper and security screw",
    "S4": "GUDID 1500-1130 'Monoblock Central Post Baseplate, 30 mm' (post length); 4.75 mm locking and compression "
          "screws; glenospheres 32-42 mm",
    "S5": "peripheral screw holes of the standard baseplates are machined after printing (recall notice)",
    "S6": "later line extension; nothing taken",
}, extra=(
    Source("S7", "GUDID record 1500-1130: Veritas rTSA, Monoblock Central Post Baseplate, 30 mm", "US FDA (GUDID, via openFDA)",
           "2026-12", "https://api.fda.gov/device/udi.json?search=version_or_model_number:%221500-1130%22",
           "US-gov public record", "the modeled baseplate's stated 30 mm, read as its central post length; no diameter stated"),
))
d = {
    "plate_d": Dim(28.0, "est.: typical reverse-shoulder baseplate diameter; not published (S3, S4)", "+-3"),
    "plate_t": Dim(5.0, "est.: baseplate thickness", "+-1.5"),
    "post_len": Dim(30.0, "S7 GUDID 1500-1130 (stated: Monoblock Central Post Baseplate, 30 mm; read as the post "
                          "length below the bone face)", "exact"),
    "post_d": Dim(8.0, "est.: central post diameter at the plate", "+-1.5"),
    "post_tip_d": Dim(6.5, "est.: post diameter at the start of the bullet nose (slight taper)", "+-1"),
    "nose_len": Dim(4.0, "est.: bullet nose length", "+-1.5"),
    "screw_n": Dim(4, "est.: four peripheral screw holes (typical); S4 lists the 4.75 mm screws but not the count", "+-1",
                   unit="count"),
    "screw_d": Dim(4.75, "S4 (stated: 4.75 mm locking and compression screws)", "exact"),
    "hole_d": Dim(5.2, "est.: clearance for the 4.75 mm screws", "+-0.3"),
    "seat_d": Dim(6.8, "est.: spherical seat for the screw heads in the plate's lateral face", "+-1"),
    "seat_depth": Dim(1.5, "est.: depth of the spherical seat", "+-0.5"),
    "hole_pcd": Dim(19.0, "est.: pitch circle of the screw holes (at least 1.5 mm of metal to the rim and the boss)", "+-2"),
    "boss_d": Dim(10.0, "est.: lateral taper boss for the glenosphere's taper lock (S3)", "+-2"),
    "boss_h": Dim(4.0, "est.", "+-1.5"),
    "boss_taper": Dim(3.0, "est.: boss taper half-angle (Morse-type)", "+-1", unit="deg"),
    "security_hole_d": Dim(4.0, "est.: threaded hole for the glenosphere's Ti security screw (S3)", "+-1"),
}
D = {k: float(v.value) for k, v in d.items()}
R = D["plate_d"] / 2
# z = 0 is the porous bone face; the plate goes up to z = plate_t, the boss above it; the post goes down (-z)
plate = cq.Workplane("XY").circle(R).extrude(D["plate_t"]).faces(">Z").edges().fillet(1.0)
r_top = D["boss_d"] / 2 - D["boss_h"] * math.tan(math.radians(D["boss_taper"]))
boss = medlib.wp(cq.Solid.makeCone(D["boss_d"] / 2, r_top, D["boss_h"], cq.Vector(0, 0, D["plate_t"] - 0.01),
                                   cq.Vector(0, 0, 1)))
shaft_len = D["post_len"] - D["nose_len"]
shaft = medlib.wp(cq.Solid.makeCone(D["post_d"] / 2, D["post_tip_d"] / 2, shaft_len, cq.Vector(0, 0, 0.01),
                                    cq.Vector(0, 0, -1)))
nose = medlib.wp(cq.Solid.makeSphere(D["post_tip_d"] / 2, cq.Vector(0, 0, 0), angleDegrees1=-90, angleDegrees2=0)) \
    .translate((0, 0, -shaft_len + 0.01))
# scale the hemisphere's height to the nose length (a bullet), by lofting instead if it differs
if abs(D["nose_len"] - D["post_tip_d"] / 2) > 1e-6:
    nose = (cq.Workplane("XY").workplane(offset=-shaft_len + 0.01).circle(D["post_tip_d"] / 2)
            .workplane(offset=-D["nose_len"] * 0.6).circle(D["post_tip_d"] / 2 * 0.8)
            .workplane(offset=-D["nose_len"] * 0.4).circle(0.8).loft(combine=True))
body = plate.union(boss).union(shaft).union(nose)
body = body.cut(cq.Workplane("XY").circle(D["security_hole_d"] / 2).extrude(D["plate_t"] + D["boss_h"] + 2)
                .translate((0, 0, D["plate_t"] - 6.0)))
for k in range(int(D["screw_n"])):
    a = math.radians(90.0 * k)  # superior, anterior, inferior, posterior
    x, y = D["hole_pcd"] / 2 * math.cos(a), D["hole_pcd"] / 2 * math.sin(a)
    body = body.cut(cq.Workplane("XY").circle(D["hole_d"] / 2).extrude(D["plate_t"] + 2).translate((x, y, -1)))
    body = body.cut(medlib.wp(cq.Solid.makeSphere(D["seat_d"] / 2, cq.Vector(x, y, D["plate_t"] + D["seat_d"] / 2 - D["seat_depth"]),
                                                angleDegrees1=-90, angleDegrees2=90)))
# keep at least 1.5 mm of metal between the holes, and between each hole and the boss and rim
sr = D["seat_d"] / 2
seat_top_r = math.sqrt(sr ** 2 - (sr - D["seat_depth"]) ** 2)  # the seat's radius where it meets the lateral face
gap_rim = R - D["hole_pcd"] / 2 - seat_top_r
gap_boss = D["hole_pcd"] / 2 - seat_top_r - D["boss_d"] / 2
gap_holes = D["hole_pcd"] / 2 * math.sqrt(2) - 2 * seat_top_r
assert min(gap_rim, gap_boss, gap_holes) >= 1.5, (gap_rim, gap_boss, gap_holes)
part = Part(
    slug=SLUG,
    name="restor3d Veritas reverse shoulder, standard monoblock central-post glenoid baseplate with a 30 mm post, "
         "typical 28 mm diameter (AM Ti-6Al-4V, K243643)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="additive manufacturing with an integrally printed porous surface "
    "(S1, S2; process not named)", grade="C",
    grade_reason="the modeled baseplate's post length is stated in its GUDID record (S7, 1500-1130: 30 mm) and the screw "
                 "size in S4, but not the diameter; the baseplate's diameter, thickness and screw pattern are typical "
                 "values for the class",
    sources=S, dims=d,
    plausible=["a 28 mm, 5 mm thick disc", "an 8 mm central post with a bullet nose", "four peripheral screw holes with "
               "spherical seats", "a lateral taper boss with a security-screw hole", "the porous bone face is drawn solid"],
    pins_down=["printed Ti-6Al-4V baseplate with an integrally built porous surface (S1, S2, S3)", "monoblock central "
               "post in 15, 30 and 45 mm (S4); the modeled 1500-1130 is the 30 mm one (S7)", "4.75 mm peripheral screws (S4)"],
    still_guessed=["the diameter and thickness", "that the stated 30 mm is the post's length", "post diameter and nose", "screw count, positions and angles",
                   "the glenosphere taper's size", "the porous layer (not published)"],
    min_wall=1.5, min_hole=4.0, section_axis="x",
    method="Disc with a filleted lateral edge, a Morse-type taper boss on top with a central security-screw hole, a "
           "slightly tapered central post lofted to a bullet nose, and four axial screw holes with spherical head seats "
           "(plain CadQuery). The build checks that holes keep at least 1.5 mm of metal to each other, the boss and the rim.",
    print_note="{fit} The plate with the root of the post is the piece worth printing at full size: cut the post about "
               "5 mm below the bone face and print it bone face down, the post stub up.",
    section_suggestion="the plate and boss with the post cut 5 mm below the bone face (28 mm across, 14 mm tall) fit D40 "
                       "at full size",
    role="The scapular half of a reverse total shoulder: the post and peripheral screws fix it in the glenoid, bone "
         "grows into its porous back, and it carries the CoCr glenosphere that the humeral insert articulates on.",
    view=(1, -1, 0.55),
)
medlib.finish_implant(part, body, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
