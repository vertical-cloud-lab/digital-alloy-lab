"""ORNL-CFS CRADA: wire-arc AM (316LMn) 180-degree toroidal shield / vacuum-vessel demonstrator, the scaled and defeatured
part delivered to CFS (S1 sec. 4.3). Inner radius 8.6 in, outer radius 15.6 in, section bounding box 19 x 7 in, about
150 lb. The section outline is traced from S1 fig. 25 (bead model) and scaled to the stated box; the wall thickness is
set so the hollow section matches the stated weight. Grade C. Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [Source("S1", "Advanced manufacturing workflows for tokamak internal components (ORNL/TM-2023/3200, CRADA final report)",
            "Oak Ridge National Laboratory with Commonwealth Fusion Systems", "2023",
            "https://info.ornl.gov/sites/publications/Files/Pub205707.pdf", "US government report, cited only",
            "sec. 4.3: inner radius 8.6 in, outer radius 15.6 in, cross-section bounding box 19 x 7 in, about 150 lb, 0.85 mm "
            "average scan deviation; fig. 24 (shield, defeatured part), fig. 25 (section bead model), fig. 26-27 (part)")]
IN = 25.4
d = {
    "r_in": Dim(8.6 * IN, "S1 sec. 4.3: inner radius 8.6 in", "+-0"),
    "r_out": Dim(15.6 * IN, "S1 sec. 4.3: outer radius 15.6 in", "+-0"),
    "height": Dim(19.0 * IN, "S1 sec. 4.3: cross-section bounding box 19 x 7 in (19 in along the axis)", "+-0"),
    "sweep": Dim(180.0, "S1 fig. 24 right, fig. 27: a half ring (the simplified toroid of sec. 4.2 was also 180 deg)", "+-0", unit="deg"),
    "wall": Dim(7.5, "derived: wall that gives the stated ~150 lb for this hollow section in 316LMn (single WAAM bead width)", "+-2"),
    "mass_lb": Dim(150.0, "S1 sec. 4.3: approximately 150 lb", "+-10 %", unit="lb"),
}
# S1 fig. 25 outline, pixel coordinates read from the figure (x along the axis, y radial, y down = toward the axis)
UP = [(12, 222), (45, 222), (153, 308), (205, 257), (255, 195), (347, 133), (453, 133), (545, 195), (590, 245), (647, 308),
      (755, 222), (787, 222)]
LO = [(787, 255), (660, 362), (660, 397), (630, 377), (570, 392), (497, 414), (300, 414), (240, 392), (170, 376), (138, 397),
      (138, 362), (12, 255)]
px = UP + LO
x0, x1 = min(p[0] for p in px), max(p[0] for p in px)
y0, y1 = min(p[1] for p in px), max(p[1] for p in px)
sz = d["height"].value / (x1 - x0)
sr = (d["r_out"].value - d["r_in"].value) / (y1 - y0)
pts = [(d["r_in"].value + (y1 - y) * sr, (x - (x0 + x1) / 2) * sz) for x, y in px]  # (radius, z)
outer_w = cq.Wire.makePolygon([cq.Vector(r, 0, z) for r, z in pts], close=True)
outer_f = cq.Face.makeFromWires(outer_w)
inner_ws = outer_w.offset2D(-d["wall"].value, "intersection")
ang = d["sweep"].value
solid = cq.Solid.revolve(outer_f, ang, cq.Vector(0, 0, 0), cq.Vector(0, 0, 1))
for w in inner_ws:
    if abs(cq.Face.makeFromWires(w).Area()) < 50:
        continue
    solid = solid.cut(cq.Solid.revolve(cq.Face.makeFromWires(w), ang, cq.Vector(0, 0, 0), cq.Vector(0, 0, 1)))
body = cq.Workplane("XY").add(solid)
vol = body.val().Volume()
print(f"section area {outer_f.Area():.0f} mm2, wall-section volume {vol:.0f} mm3, mass {vol * 7.95e-6 / 0.4536:.0f} lb (316LMn)")

part = Part(
    slug="ornl-cfs-waam-vacuum-vessel-toroidal-segment",
    name="ORNL-CFS wire-arc AM 316LMn toroidal shield demonstrator (180-degree half ring, delivered to CFS)",
    catalog_id="ornl-cfs-waam-vacuum-vessel-toroidal-segment", material="316LMn", process="WAAM", grade="C",
    grade_reason="the inner and outer radii, the 19 x 7 in section box and the weight are stated (S1 sec. 4.3); the section "
                 "outline is traced from the bead-model figure and the wall thickness is derived from the weight.",
    sources=S, dims=d,
    plausible=["one uniform 7.5 mm wall around the closed section (the arms come out solid)"],
    pins_down=["180-degree toroidal segment, inner radius 218 mm, outer radius 396 mm, section 483 x 178 mm (S1)",
               "about 150 lb of 316LMn deposited by WAAM on a two-axis positioner with wedge-shaped layers (S1)",
               "average deviation from CAD 0.85 mm by 3D scan (S1)"],
    still_guessed=["the exact wall thicknesses (beads vary in width with radius)", "the ends of the half ring"],
    min_wall=d["wall"].value, min_hole=None, section_axis="x", section_at=0.0,
    method="The closed outline in S1 fig. 25 (the part cross-section bead model) was read as pixel points, scaled so it "
           "spans the stated 19 in along the axis and runs from the 8.6 in inner radius to the 15.6 in outer radius, and "
           "revolved 180 degrees. The section is hollow: the outline is offset inward by the wall that makes the solid "
           f"weigh the stated 150 lb ({vol * 7.95e-6 / 0.4536:.0f} lb as modeled).",
    print_note="About 0.8 m across, so far too big for FT-1; a scaled model needs about 0.09x. In steel, a full-size "
               "section of the arm and lip (about 50 x 30 x 11 mm) tests the 7.5 mm wall and its overhang angle.",
    section_suggestion="a 50 x 30 x 11 mm full-size slice of the arm and lip",
    role="Demonstrator for printing ARC-class toroidal vacuum vessel and shield sections near net shape.",
    view=(1, -1.6, 0.7),
)
finish(part, body, HERE)
