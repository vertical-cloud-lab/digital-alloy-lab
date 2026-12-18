"""Army Medical University (Southwest Hospital, Chongqing) personalized 3D-printed porous tantalum acetabular buttress
(electron beam powder bed fusion of pure tantalum on a Sailong Y150; custom device under hospital ethics approval).
Reconstruction for issue 579 (grade D). The paper (S1) gives the cups the buttresses supported (48, 56 and 60 mm),
four or five screws into the ilium, cement between buttress and cup, and the lattice design ranges, but no buttress
dimensions; each buttress is patient-matched. The buttress for the 56 mm cup is drawn as a curved block that wraps the
superior rim of the cup: its inner face is a sphere 1 mm (cement) larger than the cup, its outer face follows a
larger sphere, and five radial holes take the screws into the ilium. The porous tantalum is represented by an octet strut
unit cell solved to S1's mid-range pore and strut sizes. The knee cones of S2 are not modeled.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py <slug>)
"""
import math
import sys
from pathlib import Path

import cadquery as cq
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "EBM of Ta1 powder on a Sailong Y150; buttresses paired with 48, 56 and 60 mm cups; four or five screws into the ilium; cement between buttress and cup; pores 250-550 um and struts 250-450 um",
    "S2": "the same center's printed tantalum knee cones (75-80 % design porosity); not modeled",
})
d = {
    "cup_od": Dim(56.0, "S1 (stated: one of the three cases used a 56 mm cup)", "exact"),
    "cement_gap": Dim(1.0, "est.: cement mantle between the buttress and the cup (S1 states cement, not its thickness)", "+-0.5"),
    "thickness": Dim(15.0, "est.: radial thickness of the buttress (patient-matched)", "+-8"),
    "span": Dim(70.0, "est.: span along the cup rim", "+-20"),
    "depth_below_rim": Dim(26.0, "est.: how far the buttress reaches from the rim plane toward the dome", "+-8"),
    "above_rim": Dim(4.0, "est.: how far it stands above the rim plane", "+-4"),
    "y_cut": Dim(8.0, "est.: the buttress keeps the part of the shell more than 8 mm above the cup center (the superior side)", "+-5"),
    "n_screws": Dim(5, "S1 (stated: four or five screws)", "+-1", unit="count"),
    "hole_d": Dim(6.5, "est.: clearance for 6.5 mm cancellous screws", "+-1"),
}
D = {k: float(v.value) for k, v in d.items()}
Ri = D["cup_od"] / 2 + D["cement_gap"]
Ro = Ri + D["thickness"]
# cup center at the origin, cup opening facing +z, superior (toward the ilium) is +y
shell = cq.Workplane("XY").sphere(Ro).cut(cq.Workplane("XY").sphere(Ri))
keep = (cq.Workplane("XY").box(D["span"], 2 * Ro, D["depth_below_rim"] + D["above_rim"], centered=(True, False, False))
        .translate((0, D["y_cut"], -D["depth_below_rim"])))
butt = shell.intersect(keep)
# five radial screw holes: three in a row near the rim, two further toward the dome (azimuth from +y, elevation below the rim plane)
HOLES = [(-30.0, 10.0), (0.0, 10.0), (30.0, 10.0), (-15.0, 30.0), (15.0, 30.0)]
assert len(HOLES) == int(D["n_screws"])
us = []
for az, el in HOLES:
    a, e = math.radians(az), math.radians(el)
    us.append(np.array([math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), -math.sin(e)]))
alpha = math.asin(D["hole_d"] / 2 / Ri)
gap = min(Ri * (math.acos(float(np.clip(us[i] @ us[j], -1, 1))) - 2 * alpha) for i in range(len(us)) for j in range(i + 1, len(us)))
assert gap >= 1.5, gap
for u in us:
    butt = butt.cut(medlib.wp(medlib.cyl_between(u * (Ri - 3), u * (Ro + 3), D["hole_d"] / 2)))

lat = medlib.Lattice(
    "octet",
    {"pore_um": (400, "S1, middle of the 250-550 um design pore range"),
     "strut_um": (350, "S1, middle of the 250-450 um design strut range")},
    "est.: S1 gives pore and strut ranges but no cell type; an octet truss (a strut lattice) stands in. At S1's mid-range "
    "pore and strut sizes it is about 50 % porous, below the 75-80 % design porosity S2 gives for the same center's cones",
)
part = Part(
    slug=SLUG,
    name="Army Medical University patient-matched porous tantalum acetabular buttress for a 56 mm cup (EBM Ta; estimated envelope)",
    catalog_id=SLUG, material="Ta", process="EBM (electron beam powder bed fusion, Sailong Y150)", grade="D",
    grade_reason="the buttress is patient-matched and S1 gives no dimensions; only the paired cup size, the screw count and the lattice ranges are stated, so the envelope is a plausible one",
    sources=S, dims=d,
    plausible=["a curved block 15 mm thick spanning 70 mm of the superior rim", "inner face a sphere 1 mm larger than the 56 mm cup",
               "five radial screw holes, at least 1.5 mm of metal between them (checked)", "fully porous body drawn as a solid envelope"],
    pins_down=["56 mm cup (S1)", "four or five screws into the ilium (S1)", "EBM tantalum on a Sailong Y150 (S1)",
               "pores 250-550 um and struts 250-450 um (S1)"],
    still_guessed=["the whole shape (patient-matched to each defect)", "screw positions and size", "the lattice cell type", "the knee cones (S2, not modeled)"],
    min_wall=0.35, min_hole=0.4, section_axis="x",
    method="The part of a thick spherical shell (inner radius the cup radius plus a cement gap) on the superior side of the cup, inside a box that limits its span and height; five radial screw holes, spaced so neighbors keep at least 1.5 mm of metal at the inner surface (the build checks it).",
    print_note="{fit} Worth printing at full size: the 11 mm slice next to the cup rim, laid on its flat rim-side face, with three screw holes, plus the lattice coupon.",
    section_suggestion="the 11 mm slice of the buttress next to the rim plane (about 70 x 36 x 11 mm, three screw holes) fits T3 at full size",
    role="Rebuilds a massive superior acetabular defect in complex hip arthroplasty: screwed to the ilium, it supports the acetabular cup (cemented to its concave face) at the hip center, and bone grows into its porous tantalum.",
    view=(1, 1.3, -0.6),
)
medlib.finish_implant(part, butt, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
