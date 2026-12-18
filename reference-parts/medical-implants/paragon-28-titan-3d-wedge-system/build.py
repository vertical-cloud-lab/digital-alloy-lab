"""Paragon 28 TITAN 3-D Wedge System, Cotton 6 mm wedge (Ti-6Al-4V per ASTM F2924, powder bed fusion; FDA 510(k)
K162241, K231496).
Reconstruction for issue 579 (grade C: the modeled size's thickness is stated in its GUDID record, S7, but not its
footprint): GUDID (S4, S7) states only the correction height of each wedge (Cotton 5, 6, 7 and
8 mm; Evans Small and Large 6-12 mm), so the 6 mm thick end is stated and the footprint is a typical medial-cuneiform
size (est.). The brochure (S2 p. 2) shows the features drawn here: a taper from the thick dorsal end to the thin plantar
end, spikes on both bone faces, a smooth back face and a central opening that passes a 3.5 or 4.0 mm Mini-Monster
screw. The technique guide (S3) describes the Evans wedge's opening as lying between two legs, so the Cotton's is drawn
open at the plantar nose the same way (est.), and labels an alignment hole on the Cotton wedge; the inserter threads
onto the back of the implant and locates on an alignment pin (S2 p. 3), so the back face has a threaded hole and an
alignment hole (sizes est.). The open three-dimensional scaffold has no published pore size or porosity, so no lattice
section is built; the body is drawn solid in its envelope.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part, Source  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "510(k) summary: Ti-6Al-4V per ASTM F2924 (powder bed fusion), predicates, tests",
    "S2": "brochure p. 2: dorsal-to-plantar taper of the Cotton wedge, spikes on both faces, central screw opening, "
          "smooth back face; screws 3.5 and 4.0 mm",
    "S3": "technique guide: Cotton 5-8 mm and Evans 6-12 mm corrections; smooth back, spikes, tapered nose and an "
          "alignment hole on the Cotton wedge; the Evans opening lies between two legs and passes the screw",
    "S4": "GUDID P03-COT-1006-S 'TITAN 3-D Wedge, Cotton, 6mm': the modeled size (thick-end height)",
}, extra=(
    Source("S7", "GUDID record P03-COT-1006-S: TITAN 3-D Wedge, Cotton, 6mm, Sterile", "US FDA (GUDID, via openFDA)",
           "2026-12", "https://api.fda.gov/device/udi.json?search=version_or_model_number:%22P03-COT-1006-S%22",
           "US-gov public record", "thickness (6 mm correction height) of the modeled Cotton wedge; no footprint stated"),
))
d = {
    "t_big": Dim(6.0, "S7 GUDID P03-COT-1006-S (stated: Cotton, 6mm; the correction height at the dorsal end)", "exact"),
    "t_small": Dim(1.5, "est.: thin plantar edge of an opening wedge, about a quarter of the dorsal height", "+-1"),
    "L": Dim(18.0, "est.: dorsal-to-plantar depth, a typical medial-cuneiform osteotomy (research hints)", "+-3"),
    "W": Dim(14.0, "est.: width across the cuneiform (research hints)", "+-3"),
    "screw_d": Dim(4.0, "S2/S3 (stated): the opening passes a 3.5 or 4.0 mm Mini-Monster screw", "exact"),
    "slot_w": Dim(5.0, "est.: opening width, the 4.0 mm screw plus clearance", "+-1"),
    "slot_l": Dim(9.0, "est.: opening length from the plantar end, about half the depth (S3 p. 15 places the Evans "
                       "wedge's opening between two legs; the Cotton's is drawn the same way)", "+-3"),
    "thread_d": Dim(2.5, "est.: threaded hole in the back face for the inserter's threaded post (S2 p. 3; size not "
                         "stated)", "+-0.5"),
    "thread_depth": Dim(4.0, "est.", "+-1.5"),
    "align_d": Dim(1.5, "est.: alignment hole for the inserter's alignment pin (S3 labels it; size not stated)", "+-0.5"),
    "align_y": Dim(4.0, "est.: alignment hole offset from the threaded hole", "+-1.5"),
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
# inserter interface in the smooth back (dorsal, +x) face: a threaded hole on the center line and an alignment hole
body = body.cut(cq.Workplane("YZ").circle(D["thread_d"] / 2).extrude(-D["thread_depth"]).translate((L / 2 + 0.01, 0, 0)))
body = body.cut(cq.Workplane("YZ").circle(D["align_d"] / 2).extrude(-2.5).translate((L / 2 + 0.01, D["align_y"], 0)))
part = Part(
    slug=SLUG, name="Paragon 28 TITAN 3-D Wedge, Cotton 6 mm (P03-COT-1006-S; AM Ti-6Al-4V)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="powder bed fusion (inferred from ASTM F2924; process not named)",
    grade="C",
    grade_reason="the thickness (6 mm correction height) is stated in the modeled size's GUDID record (S7, "
                 "P03-COT-1006-S), but not the footprint, which is a typical medial-cuneiform size; the shape follows "
                 "the brochure's description (S2)",
    sources=S, dims=d,
    plausible=["18 x 14 mm footprint", "thin-end height", "opening size and its open plantar end",
               "spike size and pitch", "inserter thread and alignment hole sizes",
               "the open scaffold is drawn solid in the envelope"],
    pins_down=["Cotton wedge, 6 mm correction (S7 GUDID P03-COT-1006-S; S4)", "taper, spikes on both faces, smooth back face, tapered nose, "
               "central screw opening for a 3.5 or 4.0 mm screw, alignment hole, inserter threaded onto the back "
               "(S2, S3)", "Ti-6Al-4V per ASTM F2924 (S1)"],
    still_guessed=["footprint and thin-end height", "whether the Cotton's opening is open at the nose like the "
                   "Evans's or a closed window", "the scaffold's cell, strut and pore sizes (not published)"],
    min_wall=1.5, min_hole=5.0, section_axis="y",
    method="medlib.wedge (thin plantar end at -x, thick dorsal end at +x) with a U-shaped opening cut from the "
           "plantar end; V grooves cut across both bone faces in two directions leave pyramidal spikes; a threaded "
           "hole and an alignment hole in the back face take the inserter.",
    print_note="{fit} Print the whole wedge lying on a trapezoidal side face, so both spiked faces build as walls "
               "without support.",
    section_suggestion="The whole wedge, on its side.",
    role="Holds a Cotton (medial cuneiform, dorsal opening) osteotomy open for flatfoot correction in place of an "
         "allograft wedge, with bone growing into it; a screw can pass through its opening across the osteotomy.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, body, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
