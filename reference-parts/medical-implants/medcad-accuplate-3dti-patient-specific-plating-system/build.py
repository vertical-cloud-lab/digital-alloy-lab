"""MedCAD AccuPlate 3DTi Patient-Specific Plating System: a representative mandibular plate (3D printed Ti-6Al-4V ELI,
FDA 510(k) K230398).
Reconstruction for issue 579 (grade B): the plates are patient specific, but the 510(k) summary's comparison table states
the cleared design envelope (S1): for mandibular (non-continuity defect) plates, thickness 0.8-2.0 mm, width at least
4.5 mm around screw holes and 2.5 mm elsewhere, hole spacing at least 4.5 mm, at least two holes on each side of the
defect, length 18-350 mm, and out-of-plane curvature 15-180 deg; screws are non-locking, 1.5-2.7 mm. The modeled plate
takes those stated limits for its cross-section and spacing and chooses the rest inside the stated ranges: a 2.0 mm strip
64 mm long that follows the lateral surface of the mandibular body (bent through about 92 deg on a 40 mm radius), with
four 2.2 mm holes on each side of an osteotomy or fracture line, 6 mm lobes around the holes joined by 3.5 mm bridges,
and a solid 6 mm bar across the line. Solid plate; no lattice.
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
    "S1": "3D printed Ti-6Al-4V ELI; design envelope table for mandibular (non-continuity) plates: thickness 0.8-2.0 mm, "
          "width >= 4.5 mm around holes and >= 2.5 mm elsewhere, hole spacing >= 4.5 mm, >= 2 holes per side, length "
          "18-350 mm, curvature; non-locking screws 1.5-2.7 mm",
    "S2": "launch press; nothing geometric",
    "S3": "the earlier CP titanium, subtractively made AccuPlate; nothing taken",
})
d = {
    "plate_t": Dim(2.0, "S1 table (stated: mandibular non-continuity plates 0.8-2.0 mm); the upper limit, usual for the "
                        "mandible", "chosen in 0.8-2.0"),
    "lobe_d": Dim(6.0, "est.: lobe width around each hole, above S1's stated minimum of 4.5 mm", "+-1"),
    "bridge_w": Dim(3.5, "est.: bridge width between lobes, above S1's stated minimum of 2.5 mm", "+-0.8"),
    "bar_w": Dim(6.0, "est.: solid bar across the osteotomy or fracture line", "+-1.5"),
    "screw_d": Dim(2.0, "S1 (stated range 1.5-2.7 mm non-locking screws); 2.0 mm chosen", "chosen in 1.5-2.7"),
    "hole_d": Dim(2.2, "est.: clearance for the 2.0 mm screws", "+-0.2"),
    "hole_pitch": Dim(8.0, "est.: hole spacing, above S1's stated minimum of 4.5 mm", "+-2"),
    "holes_per_side": Dim(4, "est.: four holes each side (S1: at least two per side)", "+-2", unit="count"),
    "gap_half": Dim(5.0, "est.: half the hole-free span across the line", "+-2"),
    "arc_R": Dim(40.0, "est.: radius of the mandibular body's lateral surface that the plate follows", "+-10"),
    "csk_d": Dim(3.4, "est.: countersink for the non-locking screw heads", "+-0.4"),
    "csk_depth": Dim(0.6, "est.", "+-0.2"),
}
D = {k: float(v.value) for k, v in d.items()}
T, Rm = D["plate_t"], D["arc_R"]
n = int(D["holes_per_side"])
S_HOLES = [sgn * (D["gap_half"] + k * D["hole_pitch"]) for sgn in (-1, 1) for k in range(n)]
s_end = max(abs(s) for s in S_HOLES)
length = 2 * s_end + D["lobe_d"]
bend_deg = math.degrees(length / Rm)
assert 15.0 <= bend_deg <= 180.0 and 18.0 <= length <= 350.0  # inside S1's stated curvature and length ranges


def unit(s):
    """Outward normal of the arc at arc length s (the plate wraps round the z axis; s = 0 on +y)."""
    p = s / Rm
    return np.array([math.sin(p), math.cos(p), 0.0])


def band(s0, s1, h):
    """Curved strip of height h (along z) between arc lengths s0 and s1, from radius Rm - T (bone face) to Rm."""
    span = math.degrees((s1 - s0) / Rm)
    outer = cq.Solid.makeCylinder(Rm, h, cq.Vector(0, 0, -h / 2), cq.Vector(0, 0, 1), span)
    inner = cq.Solid.makeCylinder(Rm - T, h + 2, cq.Vector(0, 0, -h / 2 - 1), cq.Vector(0, 0, 1), span + 2)
    w = medlib.wp(outer).cut(medlib.wp(inner).rotate((0, 0, 0), (0, 0, 1), -1))
    # the sector starts on +x and runs counterclockwise; s runs clockwise from +y, so start at polar angle 90 - s1/Rm
    return w.rotate((0, 0, 0), (0, 0, 1), 90.0 - math.degrees(s1 / Rm))


plate = band(-s_end, s_end, D["bridge_w"]).union(band(-D["gap_half"] - 1.0, D["gap_half"] + 1.0, D["bar_w"]))
for s in S_HOLES:
    u = unit(s)
    plate = plate.union(medlib.wp(medlib.cyl_between(u * (Rm - T), u * Rm, D["lobe_d"] / 2)))
for s in S_HOLES:
    u = unit(s)
    plate = plate.cut(medlib.wp(medlib.cyl_between(u * (Rm - T - 1), u * (Rm + 1), D["hole_d"] / 2)))
    csk = cq.Solid.makeCone(D["hole_d"] / 2, D["csk_d"] / 2 + 0.2, D["csk_depth"] + 0.2,
                            cq.Vector(*(u * (Rm - D["csk_depth"]))), cq.Vector(*u))
    plate = plate.cut(medlib.wp(csk))
# stated limits: metal around each hole and between holes
around = (D["lobe_d"] - D["hole_d"]) / 2
between = D["hole_pitch"] - D["csk_d"]
assert D["lobe_d"] >= 4.5 and D["bridge_w"] >= 2.5 and D["hole_pitch"] >= 4.5 and around >= 1.5 and between >= 1.5
part = Part(
    slug=SLUG,
    name="MedCAD AccuPlate 3DTi patient-specific plate, representative mandibular plate: 2.0 mm, 64 mm, eight holes "
         "(3D printed Ti-6Al-4V ELI, K230398)",
    catalog_id=SLUG, material="Ti-6Al-4V ELI", process="3D printed (additive manufacturing; S1; process not named)",
    grade="B",
    grade_reason="the plate's thickness, widths, hole spacing and hole count follow limits stated in S1's design-envelope "
                 "table; its length and bend are chosen inside S1's stated ranges because each plate is patient specific",
    sources=S, dims=d,
    plausible=["a 64 mm strip bent on a 40 mm radius to follow the mandibular body", "four holes each side of a "
               "hole-free 10 mm span across the line", "6 mm lobes, 3.5 mm bridges and a 6 mm bar", "shallow countersinks"],
    pins_down=["2.0 mm thickness at the stated upper limit (S1)", "at least 4.5 mm around holes and 2.5 mm elsewhere (S1)",
               "hole spacing at least 4.5 mm and at least two holes per side (S1)", "non-locking 1.5-2.7 mm screws (S1)",
               "3D printed Ti-6Al-4V ELI (S1)"],
    still_guessed=["the plate's outline, length and bend (patient specific)", "the defect's position", "countersink size"],
    min_wall=1.9, min_hole=2.2, section_axis="x",
    method="Two curved strips (3.5 mm bridges along the plate and a 6 mm bar across the line), each an annular sector "
           "2.0 mm thick on a 40 mm radius, with 6 mm round lobes at the eight holes; holes and countersinks are cut "
           "radially (plain CadQuery). The build checks the S1 limits (width, spacing, length and bend ranges).",
    print_note="{fit} Print it standing on one long edge, so the curve lies in the bed's plane and the holes print as "
               "horizontal tunnels; or lay it on its convex face with support under the ends.",
    section_suggestion="the whole plate fits FT-1 at full size",
    role="Fixes the mandible across an osteotomy or a non-continuity defect: designed from the patient's CT and bent to "
         "the bone surface, it is screwed to the bone on both sides with non-locking screws.",
    view=(0.2, 1.0, 0.45),
)
medlib.finish_implant(part, plate, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
