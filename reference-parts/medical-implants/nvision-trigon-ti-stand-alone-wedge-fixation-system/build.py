"""Nvision Trigon Ti Stand-Alone Wedge Fixation System, Cotton wedge 16 x 16 mm, 8 mm (additively manufactured
titanium with an organized lattice; FDA 510(k) K192645).
Reconstruction for issue 579 (grade D): the 510(k) summary (S1) states only ranges, rectangular and kidney-shaped
footprints from 16 x 16 mm to 20 x 22 mm and thicknesses of 5-12 mm, and two 2.5 mm screws 10-20 mm long. The modeled
wedge is the smallest stated footprint at a thickness inside the stated range (est.); the two screw holes enter the
thick end face and leave through the two bone faces (one up, one down), the usual stand-alone layout (est.), with a
graft window between them. S1 names an organized lattice but gives no cell, pore or porosity, so no lattice section is
built; the body is drawn solid in its envelope.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402
import refpart  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(
    SLUG,
    used_for={"S1": "510(k) summary: AM titanium with an organized lattice; footprints 16 x 16 to 20 x 22 mm, thickness "
                    "5-12 mm; two 2.5 mm screws 10-20 mm long; rectangular and kidney-shaped footprints"},
    extra=(refpart.Source(
        "S2", "GUDID record COP-16-16-08: Implant: 16mm x 16mm x 8mm Cotton PEEK HA Wedge (Trigon HA, the PEEK sibling)",
        "US FDA (GUDID, via openFDA)", "2026-12",
        "https://api.fda.gov/device/udi.json?search=version_or_model_number:%22COP-16-16-08%22", "US-gov public record",
        "supporting only: the Trigon family lists a 16 x 16 x 8 mm Cotton size (length 16, width 16, depth 8 mm) for "
        "its PEEK HA wedge; GUDID has no Trigon Ti wedge records, so the Ti size is not confirmed"),),
)
d = {
    "L": Dim(16.0, "S1 (stated smallest footprint, 16 x 16 mm); depth along the taper", "exact"),
    "W": Dim(16.0, "S1 (stated smallest footprint, 16 x 16 mm)", "exact"),
    "t_big": Dim(8.0, "est.: a thickness inside S1's stated 5-12 mm range; the PEEK HA sibling has a 16 x 16 x 8 mm "
                       "Cotton size (S2)", "+-3"),
    "t_small": Dim(2.0, "est.: thin end of the taper", "+-1"),
    "screw_d": Dim(2.5, "S1 (stated): 2.5 mm screws", "exact"),
    "hole_d": Dim(2.7, "est.: screw clearance hole", "+-0.2"),
    "cbore_d": Dim(4.0, "est.: counterbore for the screw head", "+-0.5"),
    "screw_y": Dim(4.0, "est.: screw holes 4 mm either side of the center line", "+-1.5"),
    "screw_angle": Dim(35.0, "est.: screw angle from the wedge mid-plane, up and down", "+-10", unit="deg"),
    "win_l": Dim(5.0, "est.: graft window, along the taper", "+-2"),
    "win_w": Dim(6.0, "est.: graft window, across", "+-2"),
    "corner_r": Dim(2.0, "est.", "+-1"),
}
D = {k: float(v.value) for k, v in d.items()}
L, W = D["L"], D["W"]
# taper along x: thin plantar end at -x, thick dorsal end at +x (where the screws go in)
body = medlib.wedge(L, W, D["t_big"], D["t_small"], corner_r=D["corner_r"],
                    windows=[(-2.0, 0.0, D["win_l"], D["win_w"], 1.5)])
a = math.radians(D["screw_angle"])
for k, y in enumerate((-D["screw_y"], D["screw_y"])):
    sgn = 1 if k == 0 else -1  # one screw exits the top face, the other the bottom face
    u = (-math.cos(a), 0.0, sgn * math.sin(a))  # direction into the wedge
    p_in = (L / 2, y, -sgn * 0.3)
    p0 = tuple(p_in[i] - 6 * u[i] for i in range(3))
    p1 = tuple(p_in[i] + 20 * u[i] for i in range(3))
    body = body.cut(medlib.wp(medlib.cyl_between(p0, p1, D["hole_d"] / 2)))
    p2 = tuple(p_in[i] + 1.2 * u[i] for i in range(3))
    body = body.cut(medlib.wp(medlib.cyl_between(p0, p2, D["cbore_d"] / 2)))
part = Part(
    slug=SLUG, name="Nvision Trigon Ti stand-alone Cotton wedge, 16 x 16 mm, 8 mm (AM titanium)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="additive manufacturing (process not named)", grade="D",
    grade_reason="S1 states only footprint and thickness ranges and the screw size; the modeled size is the smallest "
                 "stated footprint at a thickness inside the range, and the screw layout and window are plausible",
    sources=S, dims=d,
    plausible=["8 mm thick end (inside the stated 5-12 mm) and 2 mm thin end", "screw-hole positions and angles",
               "graft window", "the organized lattice is drawn solid in the envelope"],
    pins_down=["16 x 16 mm smallest footprint, 5-12 mm thickness range (S1)", "two 2.5 mm screws (S1)",
               "additively manufactured titanium with an organized lattice (S1)"],
    still_guessed=["thickness of this size", "screw trajectory", "window", "lattice cell and pore size",
                   "titanium alloy grade (S1 says titanium; Ti-6Al-4V assumed)"],
    min_wall=1.5, min_hole=2.7, section_axis="y", section_at=D["screw_y"],
    method="medlib.wedge with a central graft window; two inclined 2.7 mm holes with counterbores enter the thick end "
           "face and leave through the top and bottom faces.",
    print_note="{fit} Print the whole wedge lying on one bone face; the window builds straight up and the small "
               "inclined screw holes are usually self-supporting.",
    section_suggestion="The whole wedge, lying on one bone face.",
    role="Holds a Cotton (medial cuneiform) or Evans opening-wedge osteotomy open while it fuses, fixed by its own two "
         "screws into the bone on either side (stand-alone) or with a plate.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, body, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
