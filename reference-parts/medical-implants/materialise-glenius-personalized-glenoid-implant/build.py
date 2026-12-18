"""Materialise Glenius personalized glenoid implant: a typical case for a large central glenoid defect (SLM titanium alloy;
custom-made device under EU MDR and in Australia).
Reconstruction for issue 579 (grade D): Glenius is designed per patient and the maker publishes no dimensions. S2 says
the metal implant is made by selective laser melting with porous structures, and its case was fixed with five screws.
This models a typical case: a 29 mm plate that carries the glenosphere on a taper boss, merged into a porous augment that
fills a 15 mm deep defect, tapering and shifted posteriorly as it goes into the vault, with a convex back; five screw
holes, a central one and four angled outward (superior pair toward the coracoid base, inferior pair toward the scapular
pillar). Every size is an estimate. No lattice is solved: no pore size or porosity is published.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402
import cadquery as cq  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "Materialise 3D prints the implant (with bone models and guides); patient specific; markets and route",
    "S2": "metal implant made by selective laser melting with porous structures; the case's implant was fixed with five "
          "screws",
    "S3": "distribution with Exactech; nothing geometric",
})
d = {
    "plate_d": Dim(29.0, "est.: glenosphere-carrying plate diameter, typical of reverse baseplates (patient specific)", "+-4"),
    "plate_t": Dim(4.0, "est.", "+-1.5"),
    "boss_d": Dim(10.0, "est.: taper boss for the CoCr glenosphere", "+-2"),
    "boss_h": Dim(3.5, "est.", "+-1"),
    "aug_depth": Dim(15.0, "est.: depth of the augment that fills a large central defect (patient specific)", "+-8"),
    "aug_end_a": Dim(10.0, "est.: semi-axis (superior-inferior) of the augment where it reaches the remaining vault", "+-3"),
    "aug_end_b": Dim(7.0, "est.: semi-axis (anterior-posterior) there", "+-2"),
    "aug_shift": Dim(2.0, "est.: posterior shift of the augment's deep end (the vault's axis)", "+-2"),
    "back_R": Dim(30.0, "est.: radius of the convex back of the augment", "+-10"),
    "screw_n": Dim(5, "S2 (stated: five screws in the published case)", "exact", unit="count"),
    "hole_d": Dim(4.8, "est.: clearance for 4.5 mm class screws", "+-0.6"),
    "hole_r": Dim(9.5, "est.: radius of the four peripheral holes' circle on the plate's lateral face", "+-1.5"),
    "screw_tilt": Dim(12.0, "est.: outward tilt of the peripheral screws from the implant's axis", "+-8", unit="deg"),
}
D = {k: float(v.value) for k, v in d.items()}
R = D["plate_d"] / 2
# z = 0 is the plate's underside (the glenoid's rim level), +z lateral; the augment goes into the vault (-z); +y superior,
# +x anterior
plate = cq.Workplane("XY").circle(R).extrude(D["plate_t"]).faces(">Z").edges().fillet(1.0)
boss = medlib.wp(cq.Solid.makeCone(D["boss_d"] / 2, D["boss_d"] / 2 - 0.25, D["boss_h"], cq.Vector(0, 0, D["plate_t"] - 0.01),
                                   cq.Vector(0, 0, 1)))
aug = (cq.Workplane("XY").workplane(offset=0.01).ellipse(R - 1.5, R - 1.5)  # a 1.5 mm ledge shows the plate's rim
       .workplane(offset=-(D["aug_depth"] + 0.01)).center(-D["aug_shift"], 0).ellipse(D["aug_end_b"], D["aug_end_a"])
       .loft(combine=True))
zc = -D["aug_depth"] + D["back_R"]
aug = aug.intersect(medlib.wp(cq.Solid.makeSphere(D["back_R"], cq.Vector(-D["aug_shift"], 0, zc), angleDegrees1=-90,
                                                  angleDegrees2=90)))
body = plate.union(boss).union(aug)
holes = [((0.0, 0.0), (0.0, 0.0, -1.0))]
for az in (60.0, 120.0, 240.0, 300.0):  # superior pair (60, 120 deg) and inferior pair (240, 300 deg)
    a, t = math.radians(az), math.radians(D["screw_tilt"])
    holes.append(((D["hole_r"] * math.cos(a), D["hole_r"] * math.sin(a)),
                  (math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), -math.cos(t))))
assert len(holes) == int(D["screw_n"])
for (x, y), u in holes:  # each hole passes through (x, y) on the plate's lateral face
    u = np.array(u)
    p0 = np.array([x, y, D["plate_t"]])
    p_top = p0 - u * (D["boss_h"] + 1.0) / abs(u[2])
    p_bot = p0 + u * (D["plate_t"] + D["aug_depth"] + 8) / abs(u[2])
    body = body.cut(medlib.wp(medlib.cyl_between(p_top, p_bot, D["hole_d"] / 2)))
# metal between neighboring holes on the lateral face, to the boss there, and to the rim at the underside (z = 0), where
# the outward tilt brings the holes closest to the edge
t = math.radians(D["screw_tilt"])
r_half = D["hole_d"] / 2 / math.cos(t)  # the tilted hole's half-width in the plane
pts = [np.array(h[0]) for h in holes[1:]]
gaps = [float(np.linalg.norm(pts[i] - pts[j])) - 2 * r_half for i in range(4) for j in range(i + 1, 4)]
gaps += [D["hole_r"] - r_half - D["boss_d"] / 2, R - (D["hole_r"] + D["plate_t"] * math.tan(t)) - r_half]
assert min(gaps) >= 1.5, gaps
part = Part(
    slug=SLUG,
    name="Materialise Glenius personalized glenoid implant, typical case: 29 mm plate with a 15 mm deep augment and five "
         "screws (SLM titanium alloy)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="SLM (selective laser melting; S2)", grade="D",
    grade_reason="the implant is patient specific and no dimensions are published (S1, S2); this is a typical case of "
                 "its class, with the screw count from the published case",
    sources=S, dims=d,
    plausible=["a 29 mm plate with a taper boss for the glenosphere", "a 15 mm deep augment tapering into the vault, "
               "shifted posteriorly, with a convex back", "a central screw and four peripheral screws tilted 12 deg "
               "outward", "the porous structure is drawn solid", "the alloy is taken as Ti-6Al-4V (not named)"],
    pins_down=["patient-specific SLM titanium implant with porous structures (S1, S2)", "five screws in the published "
               "case (S2)"],
    still_guessed=["every dimension and the augment's shape (patient specific)", "screw positions and trajectories",
                   "the glenosphere interface", "the porous structure (not published)"],
    min_wall=1.5, min_hole=4.8, section_axis="x",
    method="A filleted disc with a taper boss; below it, a loft from the disc's outline to a smaller ellipse 15 mm deeper "
           "and 2 mm posterior, trimmed by a sphere to a convex back (the augment); five screw holes cut as cylinders "
           "along their trajectories (plain CadQuery). The build checks 1.5 mm of metal between the holes at the plate "
           "and to the boss and rim.",
    print_note="{fit} The plate with the top of the augment is the piece worth printing at full size, lateral face down; "
               "the angled screw holes then print as overhanging tunnels, so check them for sag.",
    section_suggestion="the plate and boss with the top 7 mm of the augment (29 mm across, about 14.5 mm tall) fit D40 at "
                       "full size",
    role="The scapular half of a reverse shoulder for a patient with severe glenoid bone loss: its augment fills the "
         "defect, screws into the coracoid base and scapular pillar fix it, and it carries the CoCr glenosphere.",
    view=(1, -1.1, -0.5),
)
medlib.finish_implant(part, body, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
