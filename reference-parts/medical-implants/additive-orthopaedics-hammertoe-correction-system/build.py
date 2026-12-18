"""Additive Orthopaedics Hammertoe Correction System, 3.0 x 3.2 x 18 mm straight non-cannulated implant (additively
manufactured Ti-6Al-4V; FDA 510(k) K160264).
Reconstruction for issue 579 (grade B): GUDID record AOHT303318i (S2) states the implant as 3.0 x 3.2 x 18 mm,
non-cannulated, read here as a 3.0 x 3.2 mm non-circular section 18 mm long. The 510(k) summary (S1) describes a
one-piece implant with a non-circular barbed shaft, in 0 and 10 deg configurations, cannulated or not. The barbs
(sharp faces toward the middle on both halves, so each half resists pulling out of its phalanx), the rounded-square
section and the tapered tips are plausible. Solid metal: no lattice is described.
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
    "S1": "510(k) summary: AM Ti-6Al-4V, one-piece implant with a non-circular barbed shaft, 0 and 10 deg, cannulated "
          "and non-cannulated",
    "S2": "GUDID AOHT303318i 'Hammertoe Implant - 3.0x3.2x18mm, Non-Cannulated': the modeled size"})
d = {
    "L": Dim(18.0, "S2 GUDID AOHT303318i (stated 18 mm)", "exact"),
    "Wy": Dim(3.0, "S2 GUDID AOHT303318i (stated 3.0 mm), read as the section width", "exact"),
    "Wz": Dim(3.2, "S2 GUDID AOHT303318i (stated 3.2 mm), read as the section depth", "exact"),
    "barb_h": Dim(0.4, "est.: barb height (research hints)", "+-0.2"),
    "barb_pitch": Dim(1.5, "est.: barb spacing", "+-0.5"),
    "tip_len": Dim(2.0, "est.: tapered tip at each end", "+-1"),
    "tip_r": Dim(0.6, "est.: half-width of the blunt tip", "+-0.3"),
    "corner_r": Dim(1.95, "est.: the section's corners are rounded by a 3.9 mm circle (non-circular section)", "+-0.2"),
}
D = {k: float(v.value) for k, v in d.items()}
Lh, p, bh, tl = D["L"] / 2, D["barb_pitch"], D["barb_h"], D["tip_len"]


def barbed_outline(R):
    """Closed outline (x, half-width) of the barbed bar: barbs on both halves with their sharp faces toward x = 0,
    tapered tips at both ends; R is the half-width at the barb tips."""
    r = R - bh
    top = [(0.0, r)]
    x = 0.6
    while x + p <= Lh - tl + 1e-6:
        top += [(x, r), (x, R), (x + p, r)]
        x += p
    top += [(Lh - tl, r), (Lh, D["tip_r"])]
    right = top + [(xx, -yy) for (xx, yy) in reversed(top)]
    left = [(-xx, yy) for (xx, yy) in reversed(right)]
    pts = right + left
    out = []
    for q in pts:  # drop consecutive duplicates
        if not out or (abs(q[0] - out[-1][0]) > 1e-9 or abs(q[1] - out[-1][1]) > 1e-9):
            out.append(q)
    if abs(out[0][0] - out[-1][0]) < 1e-9 and abs(out[0][1] - out[-1][1]) < 1e-9:
        out.pop()
    return out


side = cq.Workplane("XZ").polyline(barbed_outline(D["Wz"] / 2)).close().extrude(D["Wy"], both=True)
plan = cq.Workplane("XY").polyline(barbed_outline(D["Wy"] / 2)).close().extrude(D["Wz"], both=True)
rnd = cq.Workplane("YZ").circle(D["corner_r"]).extrude(D["L"], both=True)
shape = side.intersect(plan).intersect(rnd)
part = Part(
    slug=SLUG, name="Additive Orthopaedics hammertoe implant AOHT303318i, 3.0 x 3.2 x 18 mm (AM Ti-6Al-4V)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="additive manufacturing (process not named)", grade="B",
    grade_reason="length and section are one GUDID record's stated size (S2); the barbs, tips and section shape "
                 "follow S1's description at estimated sizes",
    sources=S, dims=d,
    plausible=["barb height, spacing and direction", "rounded-square section", "tapered tips"],
    pins_down=["3.0 x 3.2 x 18 mm, non-cannulated (S2)", "one piece, non-circular barbed shaft, AM Ti-6Al-4V (S1)"],
    still_guessed=["barb geometry", "whether 3.0 and 3.2 mm are the section's two sides or the two ends' sizes "
                   "(the system's other implants are listed as 3.0/3.9)"],
    min_wall=0.4, min_hole=None, section_axis="y",
    method="Two barbed outlines (side and plan) extruded and intersected, then rounded by a 3.9 mm cylinder along the "
           "axis, so the barbs run round all four sides of a non-circular section.",
    print_note="{fit} Print the whole implant lying flat on its side, or several at once; the barbs are near the "
               "smallest feature FT-1 can resolve, so check them under a loupe.",
    section_suggestion="The whole implant, lying flat.",
    role="Fuses the proximal interphalangeal joint of a lesser toe: one half is pushed into the proximal phalanx and "
         "the other into the middle phalanx, and the barbs hold the two bones together while they fuse.",
    view=(1, -1.6, 0.9),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
