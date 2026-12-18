"""KLS Martin Individual Patient Solutions (IPS) Forearm System, patient-specific distal radius plate (additively
manufactured Ti-6Al-4V per ASTM F136; FDA 510(k) K250865).
Reconstruction for issue 579 (grade D): the 510(k) summary (S1) says the radius and ulna plates are made additively from
Ti-6Al-4V and are patient specific, with width, length and thickness inside the ranges of the predicate systems, and
gives no numbers. One representative plate for a distal radius corrective osteotomy is drawn at typical sizes (est.):
a narrow shaft with two screws on each side of the osteotomy, a wider distal head with a row of three locking holes
and two small pin holes that register the matching cutting guide, curved across its width to sit on the volar radius.
Solid plate: no lattice.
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
    "S1": "510(k) summary: patient-specific AM Ti-6Al-4V (ASTM F136) radius and ulna plates, guides and models; sizes "
          "inside the predicates' ranges; used with KLS Martin screws"})
d = {
    "L": Dim(60.0, "est.: typical distal radius corrective osteotomy plate (research hints)", "+-15"),
    "w_shaft": Dim(11.0, "est.: shaft width (research hints)", "+-3"),
    "w_head": Dim(24.0, "est.: distal head width, about the volar distal radius", "+-5"),
    "head_len": Dim(15.0, "est.: distal head length", "+-4"),
    "t": Dim(2.2, "est.: plate thickness (research hints)", "+-0.6"),
    "hole_d": Dim(2.8, "est.: hole for a 2.5-2.7 mm locking screw", "+-0.4"),
    "csk_d": Dim(4.8, "est.: countersink, 90 deg, 1 mm deep", "+-0.5"),
    "pin_d": Dim(1.3, "est.: pin hole for a 1.2 mm wire that registers the cutting guide", "+-0.3"),
    "R": Dim(20.0, "est.: radius the plate is curved to across its width (volar radius)", "+-6"),
    "n_holes": Dim(7, "est.: four shaft and three head holes (research hints: 8 +-3)", "+-3", unit="count"),
}
D = {k: float(v.value) for k, v in d.items()}
L, t, R, ws, wh, hl = D["L"], D["t"], D["R"], D["w_shaft"], D["w_head"], D["head_len"]
x_head0 = L / 2 - hl  # where the head reaches full width
# outline in plan: shaft from -L/2, a taper, the head to +L/2 (x along the plate, proximal to distal)
outline = [(-L / 2, -ws / 2), (x_head0 - 7.0, -ws / 2), (x_head0, -wh / 2), (L / 2, -wh / 2), (L / 2, wh / 2),
           (x_head0, wh / 2), (x_head0 - 7.0, ws / 2), (-L / 2, ws / 2)]
prism = cq.Workplane("XY").polyline(outline).close().extrude(2 * R, both=True).edges("|Z").fillet(3.0)
shell = cq.Workplane("YZ").circle(R).circle(R - t).extrude(L, both=True).translate((0, 0, -R))
plate = shell.intersect(prism).intersect(cq.Workplane("XY").box(L + 4, wh + 4, R).translate((0, 0, -R / 2 + 0.01)))
screws = [(-L / 2 + 5.0, 0.0), (-L / 2 + 13.5, 0.0), (-L / 2 + 30.0, 0.0), (-L / 2 + 38.5, 0.0),
          (L / 2 - 5.5, -7.5), (L / 2 - 5.5, 0.0), (L / 2 - 5.5, 7.5)]
for (x, y) in screws:
    # holes and countersinks run normal to the curved plate, radially from the shell's axis (x, 0, -R)
    zt = -R + (R * R - y * y) ** 0.5
    n = (0.0, y / R, (zt + R) / R)
    c = (x, 0.0, -R)
    at = lambda rr: tuple(c[i] + rr * n[i] for i in range(3))  # noqa: E731
    plate = plate.cut(medlib.wp(medlib.cyl_between(at(R - t - 2.0), at(R + 2.0), D["hole_d"] / 2)))
    csk = cq.Solid.makeCone(D["hole_d"] / 2, D["hole_d"] / 2 + 3.0, 3.0, cq.Vector(*at(R - 1.0)), cq.Vector(*n))
    plate = plate.cut(medlib.wp(csk))
for y in (-9.5, 9.5):
    plate = plate.cut(cq.Workplane("XY").circle(D["pin_d"] / 2).extrude(R, both=True).translate((x_head0 + 2.0, y, 0)))
part = Part(
    slug=SLUG, name="KLS Martin IPS Forearm patient-specific distal radius plate (typical shape; AM Ti-6Al-4V)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="additive manufacturing (process not named)", grade="D",
    grade_reason="the plates are patient specific and S1 gives no dimensions; the envelope is a typical distal radius "
                 "corrective osteotomy plate and the shape a plausible one",
    sources=S, dims=d,
    plausible=["shaft-and-head outline", "hole count and layout", "guide pin holes", "curvature across the width",
               "all dimensions"],
    pins_down=["patient-specific AM Ti-6Al-4V (ASTM F136) radius and ulna plates used with KLS Martin screws, with "
               "matching guides and models (S1)"],
    still_guessed=["every dimension and the outline (each plate follows one patient's bone and plan)"],
    min_wall=1.5, min_hole=1.3, section_axis="x", section_at=L / 2 - 5.5,
    method="Shaft-and-head outline extruded through a cylindrical shell so the plate curves across its width; screw "
           "holes with countersinks and two pin holes.",
    print_note="{fit} Print the whole plate on its convex outer face, with light supports under the curved underside.",
    section_suggestion="The whole plate.",
    role="Holds a distal radius corrective osteotomy (or fracture) in the planned position: the screws go into the "
         "radius on both sides of the cut through holes placed from the patient's CT plan.",
    view=(1, -1.3, 1.1),
)
medlib.finish_implant(part, plate, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
