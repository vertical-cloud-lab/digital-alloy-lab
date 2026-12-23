"""Additive Orthopaedics Locking Lattice plate (additively manufactured Ti-6Al-4V ELI, FDA 510(k) K170214, K183011).
Reconstruction for issue 579 (grade D): S2 gives patient-specific plate lengths of 30-80 mm; the 55 mm midpoint (est.) is drawn as a
narrow plate with locking holes and lattice web windows. Width and thickness are est.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import math
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={"S1": "510(k) summary: Ti-6Al-4V ELI plates and screws, additive", "S2": "patient-specific plates 30-80 mm"})
d = {
    "L": Dim(55.0, "S2 midpoint of the stated 30-80 mm range (est.)", "+-25"),
    "W": Dim(12.0, "est.: plate width", "+-2"),
    "t": Dim(2.5, "est.: plate thickness", "+-0.5"),
    "n_holes": Dim(6, "est.: locking holes", "+-2", unit="count"),
    "hole_d": Dim(3.4, "est.: locking hole for about 3.5 mm screws", "+-0.5"),
    "web_w": Dim(3.0, "est.: lattice web window width", "+-1"),
}
D = {k: float(v.value) for k, v in d.items()}

plate = cq.Workplane("XY").box(D["L"], D["W"], D["t"]).edges("|Z").fillet(D["W"] * 0.4)
n = int(D["n_holes"])
pitch = (D["L"] - 12) / (n - 1)
xs = [-D["L"] / 2 + 6 + i * pitch for i in range(n)]
for x in xs:
    plate = plate.cut(cq.Workplane("XY").circle(D["hole_d"] / 2).extrude(D["t"] + 2).translate((x, 0, -D["t"] / 2 - 1)))
for a, b in zip(xs[:-1], xs[1:]):
    wl = pitch - D["hole_d"] - 3.0
    plate = plate.cut(cq.Workplane("XY").box(wl, D["web_w"], D["t"] + 2).edges("|Z").fillet(1.0).translate(((a + b) / 2, 0, 0)))
shape = plate
part = Part(
    slug=SLUG, name="Additive Orthopaedics Locking Lattice plate (55 mm, six locking holes, AM Ti-6Al-4V ELI)",
    catalog_id=SLUG, material="Ti-6Al-4V ELI", process="additive manufacturing (process not named)", grade="D",
    grade_reason="the sources give no dimensions; the envelope is a typical size for this kind of implant and the shape a plausible one",
    sources=S, dims=d,
    plausible=["width and thickness", "six holes", "web windows as the lattice", "flat plate (no contour)"],
    pins_down=["Ti-6Al-4V ELI, additively manufactured, patient-specific plates 30-80 mm (S1, S2)"],
    still_guessed=["width, thickness, hole count and diameter, the lattice pattern"],
    min_wall=1.5, min_hole=1.0, section_axis="y",
    method="Rounded bar with six through holes and open windows between them for the lattice web.",
    print_note="Fits FT-1 at full size flat (55 x 12 x 2.5 mm).",
    section_suggestion="The whole plate, flat.",
    role="A bone plate screwed across a foot or ankle fusion or fracture with locking screws; the open web lowers stiffness and lets tissue grow through.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
