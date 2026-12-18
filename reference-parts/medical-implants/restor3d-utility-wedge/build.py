"""restor3d Utility Wedge (additively manufactured Ti-6Al-4V, FDA 510(k) K201314; follows the TiDAL design).
Reconstruction for issue 579 (grade B): S1 gives only varied footprints and heights. GUDID lists the K201314 implants as
"restor3d Utility Wedge": anatomic Evans wedges and left and right subtalar wedges (two footprints, 10-14 mm thick, 0, 5
or 10 degrees). This models the subtalar wedge 1105-2719120505R (S2), "Subtalar Wedge, Right foot, Small Footprint, 12mm
Thickness, 5 Degree": the 12 mm thickness and 5 degree angle are stated, and the 27 x 19 mm footprint is read from the
catalog number's size code (2719 small, 2723 large). The outline, window and which end is thick are est.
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
import refpart  # noqa: E402

SLUG = HERE.name
GUDID = refpart.Source(
    "S2", "GUDID record 1105-2719120505R: Titanium (Ti-6AI-4V) Subtalar Wedge, Right foot, Small Footprint, 12mm Thickness, 5 Degree (restor3d Utility Wedge, K201314)",
    "US FDA (GUDID, via openFDA)", "2026-12",
    "https://api.fda.gov/device/udi.json?search=version_or_model_number:%221105-2719120505R%22",
    "US-gov public record",
    "12 mm thickness and 5 degree angle (stated), and the 27 x 19 mm small footprint (the catalog number's size code)")
S = medlib.sources_from_catalog(SLUG, used_for={"S1": "510(k) summary: Ti-6Al-4V, varied footprints and heights"}, extra=(GUDID,))
d = {
    "L": Dim(27.0, "S2 GUDID 1105-2719120505R: small footprint, read from the size code 2719 in the catalog number (27 x 19 mm); taken along the taper", "+-1"),
    "W": Dim(19.0, "S2 GUDID 1105-2719120505R: small footprint, read from the size code 2719; the width across", "+-1"),
    "t_big": Dim(12.0, "S2 GUDID 1105-2719120505R (stated: 12mm Thickness), taken at the thick end", "exact"),
    "angle": Dim(5.0, "S2 GUDID 1105-2719120505R (stated: 5 Degree)", "exact", unit="deg"),
    "corner_r": Dim(4.0, "est.: rounded corners of the anatomic footprint", "+-2"),
    "win_l": Dim(10.0, "est.: graft window length", "+-3"),
    "win_w": Dim(7.0, "est.: graft window width", "+-2"),
}
D = {k: float(v.value) for k, v in d.items()}
t_small = D["t_big"] - D["L"] * math.tan(math.radians(D["angle"]))  # 5 degrees over the 27 mm length: 9.6 mm

shape = medlib.wedge(D["L"], D["W"], D["t_big"], t_small, corner_r=D["corner_r"], windows=[(0, 0, D["win_l"], D["win_w"], 2.5)])
part = Part(
    slug=SLUG, name="restor3d Utility Wedge, subtalar wedge 1105-2719120505R, 27 x 19 mm, 12 mm, 5 degrees (AM Ti-6Al-4V)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="additive manufacturing (process not named)", grade="B",
    grade_reason="the GUDID record 1105-2719120505R (S2) states the 12 mm thickness and the 5 degree angle, and its catalog "
                 "number codes the footprint as 27 x 19 mm; the outline and window are est.",
    sources=S, dims=d,
    plausible=["rounded-rectangle outline (the real footprint is anatomic, left or right)", "one graft window",
               "12 mm taken at the thick end, with the 5 degrees along the 27 mm length", "porous body drawn solid"],
    pins_down=["Ti-6Al-4V, varied footprints and heights (S1)",
               "subtalar wedges in two footprints, 10, 12 or 14 mm thick, 0, 5 or 10 degrees; this one small, 12 mm, 5 degrees (S2)"],
    still_guessed=["the anatomic outline", "the footprint decoding (from the catalog number, not stated in words)",
                   "whether the thickness is the thick end or the mean", "window"],
    min_wall=2.5, min_hole=7.0, section_axis="y",
    method="Trapezoidal wedge from medlib.wedge (12 mm at the thick end, 9.6 mm at the thin end for 5 degrees over 27 mm) with one rectangular through window.",
    print_note="{fit} Print it lying flat on one face.",
    section_suggestion="The whole wedge, lying flat.",
    role="A distraction block for subtalar fusion: placed in the opened posterior facet between the talus and the calcaneus, it restores hindfoot height and angle while graft packed around it fuses the joint.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
