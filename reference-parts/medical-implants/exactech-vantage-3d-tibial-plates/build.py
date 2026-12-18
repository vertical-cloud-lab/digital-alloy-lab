"""Exactech Vantage Total Ankle 3D+ fixed-bearing tibial plate, size 1 left, 10 mm cage (additively manufactured
Ti-6Al-4V ELI; FDA 510(k) K230717).
Reconstruction for issue 579 (grade B): GUDID record 03-PML-10-0001 (S2: FIXED BEARING TIBIAL PLATE, 3D+ Tibia; Left,
Size 1, width 25 mm, length 33 mm, 10MM Cage Height) gives the envelope. The 510(k) summary (S1) describes printed
tibial plates with a porous bone interface and a central cage that sits in the distal tibia, holding the polyethylene
bearing with a locking clip. The trapezoidal outline (narrower at the back), the plate thickness, the hollow windowed
cage and the bearing rails underneath are estimates. No pore size or porosity is published, so no lattice section is
built; the porous bone face is drawn solid in the envelope.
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
    "S1": "510(k) summary: AM tibial plates (Ti-6Al-4V ELI per ASTM F3001 or F136) with a porous bone interface and a "
          "central cage; locking clip for the bearing",
    "S2": "GUDID 03-PML-10-0001 (3D+ Tibia, Left, Size 1): width 25 mm, length 33 mm, 10 mm cage height; the brand's "
          "other records list sizes 1-6 and cage heights 10-30 mm"})
d = {
    "W": Dim(25.0, "S2 GUDID 03-PML-10-0001 (stated width 25 mm, medial-lateral at the front)", "exact"),
    "L": Dim(33.0, "S2 GUDID 03-PML-10-0001 (stated length 33 mm, anterior-posterior)", "exact"),
    "cage_h": Dim(10.0, "S2 GUDID 03-PML-10-0001 (stated 10 mm cage height), above the bone face", "exact"),
    "W_post": Dim(21.0, "est.: the plate narrows toward the back, like the talar dome it covers", "+-2"),
    "t": Dim(4.0, "est.: plate thickness (research hints)", "+-1"),
    "corner_r": Dim(3.0, "est.", "+-1.5"),
    "cage_od": Dim(12.0, "est.: cage diameter (research hints 10 +-3; GUDID lists 12-13 mm reamers, read as est.)",
                   "+-3"),
    "cage_wall": Dim(2.0, "est.: cage wall", "+-0.5"),
    "win_w": Dim(4.0, "est.: four windows through the cage wall", "+-1.5"),
    "rail_h": Dim(1.5, "est.: rails under the plate that hold the bearing", "+-0.5"),
    "rail_w": Dim(2.0, "est.", "+-0.5"),
}
D = {k: float(v.value) for k, v in d.items()}
W, L, t, Wp = D["W"], D["L"], D["t"], D["W_post"]
# x medial-lateral, y anterior (+y) to posterior (-y), z proximal (up, into the tibia); the bone face is z = 0
# the outline is a trapezoid inset by the corner radius and offset back out, so the rounded plate is exactly W x L
rc = D["corner_r"]
inner = [(-Wp / 2 + rc, -L / 2 + rc), (Wp / 2 - rc, -L / 2 + rc), (W / 2 - rc, L / 2 - rc), (-W / 2 + rc, L / 2 - rc)]
plate = cq.Workplane("XY").polyline(inner).close().offset2D(rc).extrude(-t)
# hollow cage with four windows and an open top
ro, ri = D["cage_od"] / 2, D["cage_od"] / 2 - D["cage_wall"]
cage = cq.Workplane("XY").circle(ro).circle(ri).extrude(D["cage_h"])
for ang in (45, 135):
    win = (cq.Workplane("XY").box(D["win_w"], D["cage_od"] + 4, D["cage_h"] * 0.55).edges("|Y").fillet(D["win_w"] / 2 - 0.05)
           .translate((0, 0, D["cage_h"] * 0.5)).rotate((0, 0, 0), (0, 0, 1), ang))
    cage = cage.cut(win)
plate = plate.union(cage)
# bearing rails along the medial and lateral edges underneath, joined by a posterior stop; open at the front
y0, y1 = -L / 2 + 1.0, L / 2 - 2.0
for sgn in (-1, 1):
    xa = sgn * (Wp / 2 - D["rail_w"] / 2 - 0.6)
    xb = sgn * (W / 2 - D["rail_w"] / 2 - 0.6)
    rail = (cq.Workplane("XY").polyline([(xa - D["rail_w"] / 2, y0), (xa + D["rail_w"] / 2, y0),
                                         (xb + D["rail_w"] / 2, y1), (xb - D["rail_w"] / 2, y1)]).close()
            .extrude(-D["rail_h"]).translate((0, 0, -t + 0.01)))
    plate = plate.union(rail)
stop = cq.Workplane("XY").box(Wp - 3.0, D["rail_w"], D["rail_h"]).translate((0, y0 + D["rail_w"] / 2, -t - D["rail_h"] / 2 + 0.01))
plate = plate.union(stop)
part = Part(
    slug=SLUG, name="Exactech Vantage 3D+ tibial plate 03-PML-10-0001, size 1 left, 25 x 33 mm, 10 mm cage (AM Ti-6Al-4V ELI)",
    catalog_id=SLUG, material="Ti-6Al-4V ELI", process="additive manufacturing (process not named)", grade="B",
    grade_reason="width, length and cage height are one GUDID record's stated size (S2); the outline's taper, the "
                 "plate thickness, the cage's diameter and windows and the bearing rails are estimates",
    sources=S, dims=d,
    plausible=["trapezoidal outline", "4 mm plate", "12 mm hollow cage with four windows", "bearing rails and stop",
               "the porous bone face is drawn solid in the envelope"],
    pins_down=["25 x 33 mm, 10 mm cage height, size 1 left (S2)", "printed plate with a porous bone interface and a "
               "central cage, bearing held by a locking clip (S1)"],
    still_guessed=["outline taper", "plate thickness", "cage diameter and windows", "the bearing lock", "GUDID also "
                   "lists a peripheral peg punch, so the plate may carry small pegs that are not modeled"],
    min_wall=1.5, min_hole=4.0, section_axis="x",
    method="Trapezoidal plate extruded down from the bone face with rounded corners; a hollow cylindrical cage with "
           "four windows rises from the bone face; two rails and a posterior stop underneath hold the bearing.",
    print_note="{fit} Worth printing at full size: the plate with the cage cut 5 mm above the bone face, on T3 with "
               "its bearing rails down on the build plate.",
    section_suggestion="The plate with the cage cut 5 mm above the bone face, rails down.",
    role="The tibial half of a total ankle replacement: it sits on the cut end of the tibia with its cage in the bone "
         "and holds the polyethylene bearing that slides on the talar component.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, plate, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
