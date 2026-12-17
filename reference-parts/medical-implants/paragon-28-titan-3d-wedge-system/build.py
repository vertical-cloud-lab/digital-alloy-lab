"""Paragon 28 TITAN 3-D Wedge System, Cotton 6 mm wedge (Ti-6Al-4V per ASTM F2924, powder bed fusion; FDA 510(k)
K162241, K231496).
Reconstruction for issue 579 (grade D): GUDID (S4) states only the correction height of each wedge (Cotton 5, 6, 7 and
8 mm; Evans Small and Large 6-12 mm), so the 6 mm thick end is stated and the footprint is a typical medial-cuneiform
size (est.). The brochure (S2 p. 2) shows the features drawn here: a taper from the thick dorsal end to the thin plantar
end, spikes on both bone faces, a smooth dorsal back face and a central opening, open at the plantar end between two
legs, that passes a 3.5 or 4.0 mm Mini-Monster screw. The open three-dimensional scaffold has no published pore size or
porosity, so no lattice section is built; the body is drawn solid in its envelope.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "510(k) summary: Ti-6Al-4V per ASTM F2924 (powder bed fusion), predicates, tests",
    "S2": "brochure p. 2: dorsal-to-plantar taper of the Cotton wedge, spikes on both faces, central screw opening, "
          "smooth back face; screws 3.5 and 4.0 mm",
    "S3": "technique guide: Cotton 5-8 mm and Evans 6-12 mm corrections, screw passed through the opening",
    "S4": "GUDID P03-COT-1006-S 'TITAN 3-D Wedge, Cotton, 6mm': the modeled size (thick-end height)",
})
d = {
    "t_big": Dim(6.0, "S4 GUDID P03-COT-1006-S (stated 6 mm; the correction height at the dorsal end)", "+-0.2"),
    "t_small": Dim(1.5, "est.: thin plantar edge of an opening wedge, about a quarter of the dorsal height", "+-1"),
    "L": Dim(18.0, "est.: dorsal-to-plantar depth, a typical medial-cuneiform osteotomy (research hints)", "+-3"),
    "W": Dim(14.0, "est.: width across the cuneiform (research hints)", "+-3"),
    "screw_d": Dim(4.0, "S2/S3 (stated): the opening passes a 3.5 or 4.0 mm Mini-Monster screw", "exact"),
    "slot_w": Dim(5.0, "est.: opening width, the 4.0 mm screw plus clearance", "+-1"),
    "slot_l": Dim(9.0, "est.: opening length from the plantar end, about half the depth (S2 photo shows two legs)", "+-3"),
    "corner_r": Dim(2.0, "est.: rounded corners in plan", "+-1"),
    "spike_pitch": Dim(2.0, "est.: spike spacing on the bone faces (S2 shows spikes; size not stated)", "+-0.5"),
    "spike_h": Dim(0.6, "est.: spike height", "+-0.3"),
}
D = {k: float(v.value) for k, v in d.items()}
L, W = D["L"], D["W"]
# taper along x: thin plantar end at -x, thick dorsal end at +x; the opening is open at the plantar end
slot = (-L / 2 + D["slot_l"] / 2 - 1.0, 0.0, D["slot_l"] + 2.0, D["slot_w"], D["slot_w"] / 2 - 0.05)
body = medlib.wedge(L, W, D["t_big"], D["t_small"], corner_r=D["corner_r"], windows=[slot])
# pyramidal spikes: V grooves across both bone faces in two directions
for ax in ("x", "y"):
    body = medlib.add_teeth(body, L, W, D["t_small"], D["t_big"], D["spike_pitch"], D["spike_h"], axis="x",
                            teeth_axis=ax, x_range=(-L / 2, L / 2 - 1.0) if ax == "x" else None)
part = Part(
    slug=SLUG, name="Paragon 28 TITAN 3-D Wedge, Cotton 6 mm (P03-COT-1006-S; AM Ti-6Al-4V)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="powder bed fusion (inferred from ASTM F2924; process not named)",
    grade="D",
    grade_reason="only the 6 mm correction height is stated (S4); the footprint is a typical medial-cuneiform size "
                 "and the shape follows the brochure's description (S2)",
    sources=S, dims=d,
    plausible=["18 x 14 mm footprint", "thin-end height", "opening size", "spike size and pitch",
               "the open scaffold is drawn solid in the envelope"],
    pins_down=["Cotton wedge, 6 mm correction (S4)", "taper, spikes on both faces, smooth back face, central screw "
               "opening for a 3.5 or 4.0 mm screw (S2, S3)", "Ti-6Al-4V per ASTM F2924 (S1)"],
    still_guessed=["footprint and thin-end height", "the scaffold's cell, strut and pore sizes (not published)"],
    min_wall=1.5, min_hole=5.0, section_axis="y",
    method="medlib.wedge (thin plantar end at -x, thick dorsal end at +x) with a U-shaped opening cut from the "
           "plantar end; V grooves cut across both bone faces in two directions leave pyramidal spikes.",
    print_note="{fit} Print the whole wedge lying on a trapezoidal side face, so both spiked faces build as walls "
               "without support.",
    section_suggestion="The whole wedge, on its side.",
    role="Holds a Cotton (medial cuneiform, dorsal opening) osteotomy open for flatfoot correction in place of an "
         "allograft wedge, with bone growing into it; a screw can pass through its opening across the osteotomy.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, body, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
