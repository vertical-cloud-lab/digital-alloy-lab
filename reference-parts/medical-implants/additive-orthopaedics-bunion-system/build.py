"""Additive Orthopaedics Bunion System plate (additively manufactured Ti-6Al-4V ELI; screws conventionally made;
FDA 510(k) K163593).
Reconstruction for issue 579 (grade D): the 510(k) summary (S1) says there is one plate size, used with locking and
non-locking screws in four lengths, and gives no drawing or dimensions. The plate is drawn as a typical low-profile
first-metatarsal osteotomy plate (est.): four screw holes, two on each side of the osteotomy, in lobes joined by a
narrower waist, curved across its width to sit on the metatarsal's medial surface. Solid plate: no lattice described.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "510(k) summary: AM Ti-6Al-4V ELI plate in one size; locking and non-locking screws in four lengths"})
d = {
    "L": Dim(35.0, "est.: typical first-metatarsal osteotomy plate length (research hints)", "+-8"),
    "W": Dim(10.0, "est.: lobe width (research hints)", "+-3"),
    "t": Dim(1.6, "est.: low-profile foot plate thickness (research hints)", "+-0.5"),
    "waist": Dim(6.0, "est.: width between the lobes", "+-2"),
    "n_holes": Dim(4, "est.: two screws each side of the osteotomy (research hints)", "+-1", unit="count"),
    "hole_d": Dim(2.8, "est.: hole for a 2.5-2.7 mm screw", "+-0.3"),
    "csk_d": Dim(4.6, "est.: countersink for the screw head", "+-0.5"),
    "gap": Dim(10.0, "est.: spacing of the two middle holes, which straddle the osteotomy", "+-3"),
    "R": Dim(12.0, "est.: radius the plate is curved to across its width (medial first-metatarsal surface)", "+-4"),
}
D = {k: float(v.value) for k, v in d.items()}
L, W, t, R = D["L"], D["W"], D["t"], D["R"]
# outline: a lobe round each hole joined by a waist; the end holes sit one lobe radius from the ends
lobe_r = W / 2
xs_end = L / 2 - lobe_r
xs = [-xs_end, -D["gap"] / 2, D["gap"] / 2, xs_end]
prism = cq.Workplane("XY").box(2 * xs_end, D["waist"], 4 * R)
for x in xs:
    prism = prism.union(cq.Workplane("XY").circle(lobe_r).extrude(2 * R, both=True).translate((x, 0, 0)))
# curved across the width: a cylindrical shell about an axis along x, top surface through z = 0 at y = 0
shell = (cq.Workplane("YZ").circle(R).circle(R - t).extrude(L, both=True).translate((0, 0, -R)))
plate = shell.intersect(prism).intersect(cq.Workplane("XY").box(L + 4, W + 4, R).translate((0, 0, -R / 2 + 0.01)))
for x in xs:
    plate = plate.cut(cq.Workplane("XY").circle(D["hole_d"] / 2).extrude(R, both=True).translate((x, 0, 0)))
    csk = cq.Solid.makeCone(D["hole_d"] / 2, D["csk_d"] / 2, 0.8, cq.Vector(x, 0, -0.8 + 0.01), cq.Vector(0, 0, 1))
    plate = plate.cut(medlib.wp(csk))
part = Part(
    slug=SLUG, name="Additive Orthopaedics Bunion System plate (the one size, typical shape; AM Ti-6Al-4V ELI)",
    catalog_id=SLUG, material="Ti-6Al-4V ELI", process="additive manufacturing (process not named)", grade="D",
    grade_reason="S1 gives no dimensions or drawing; the envelope is a typical first-metatarsal osteotomy plate and "
                 "the shape a plausible one",
    sources=S, dims=d,
    plausible=["four-hole lobed outline", "curvature across the width", "hole and countersink sizes",
               "all dimensions"],
    pins_down=["one plate size, locking and non-locking screws in four lengths, AM Ti-6Al-4V ELI plate (S1)"],
    still_guessed=["the plate's outline, length, thickness, hole count and layout"],
    min_wall=1.6, min_hole=2.8, section_axis="x", section_at=xs[1],
    method="Lobed outline (circles at the holes, joined by a waist) intersected with a cylindrical shell so the plate "
           "curves across its width; through holes with countersinks.",
    print_note="{fit} Print the whole plate on its convex outer face with light supports under the curved underside, "
               "or bow-up on the build plate.",
    section_suggestion="The whole plate.",
    role="Fixes the first-metatarsal osteotomy of a bunion (hallux valgus) correction: two screws on each side of the "
         "cut hold the corrected fragment to the shaft while it heals.",
    view=(1, -1.3, 1.1),
)
medlib.finish_implant(part, plate, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
