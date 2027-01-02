"""restor3d Pin Implants (additively manufactured implant-grade titanium alloy with a porous surface; FDA 510(k)
K211789).
Reconstruction for issue 579 (grade B): the 510(k) summary (S1) describes straight printed titanium pins with a porous
surface of unique topology, offered in a range of diameters, and gives no dimensions. GUDID files three restor3d
OsseoREBAR nails under the same 510(k), K211789 (2.0, 3.0 and 4.0 mm by 70 mm, trocar tip); the middle one, 1140-0370TR,
"Ti-6Al-4V Nail, 3.0 x 70mm, Trocar Tip", is drawn at its stated diameter and length (S2). The pin is press fit (no
thread is described), so it is a plain rod with a three-faceted trocar point and a chamfered trailing end; the porous
surface has no published pore size or porosity, so no lattice section is built and the surface layer is drawn solid in
the envelope.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import math
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part, Source  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "510(k) summary: printed titanium alloy pins with a porous surface, a range of diameters, no dimensions"},
    extra=(Source("S2", "GUDID record 1140-0370TR: restor3d OsseoREBAR Nail, Ti-6Al-4V Nail, 3.0 x 70mm, Trocar Tip "
                  "(sterile; filed under K211789)", "US FDA (GUDID, via openFDA)", "2026-12",
                  "https://api.fda.gov/device/udi.json?search=version_or_model_number:%221140-0370TR%22",
                  "US-gov public record", "diameter (3.0 mm), length (70 mm), trocar tip and Ti-6Al-4V of the modeled "
                  "pin; the record is filed under K211789, the restor3d Pin Implants 510(k) (S1)"),))
d = {
    "dia": Dim(3.0, "S2 GUDID 1140-0370TR (stated: 3.0 x 70mm)", "exact"),
    "L": Dim(70.0, "S2 GUDID 1140-0370TR (stated: 3.0 x 70mm)", "exact"),
    "tip_len": Dim(4.0, "est.: trocar tip length, where the three facets' centers meet the shaft (S2 states a trocar "
                        "tip, not its size)", "+-1.5"),
    "chamfer": Dim(0.4, "est.: trailing-end chamfer", "+-0.2"),
}
D = {k: float(v.value) for k, v in d.items()}
r = D["dia"] / 2
pts = [(0, 0), (r, 0), (r, D["L"] - D["chamfer"]), (r - D["chamfer"], D["L"]), (0, D["L"])]
shape = cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))
# trocar point: three flat facets through the apex on the axis at z = 0, each meeting the shaft at z = tip_len at its
# center (the facet edges reach the shaft at half that)
beta = math.degrees(math.atan2(r, D["tip_len"]))
for k in range(3):
    half = (cq.Workplane("XY").box(20, 20, 20, centered=(False, True, True))
            .rotate((0, 0, 0), (0, 1, 0), beta).rotate((0, 0, 0), (0, 0, 1), 120.0 * k))
    shape = shape.cut(half)
part = Part(
    slug=SLUG, name="restor3d pin implant, OsseoREBAR nail 1140-0370TR, 3.0 x 70 mm, trocar tip (AM Ti-6Al-4V, porous surface)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="additive manufacturing (process not named)", grade="B",
    grade_reason="the modeled pin's diameter and length are stated in its GUDID record (S2, 1140-0370TR: 3.0 x 70 mm, "
                 "trocar tip); the tip's size, the chamfer and the porous surface are estimates",
    sources=S, dims=d,
    plausible=["trocar tip length and chamfer",
               "the porous surface layer is drawn solid in the envelope"],
    pins_down=["straight printed titanium alloy pins with a porous surface in a range of diameters (S1)", "3.0 mm "
               "diameter, 70 mm length, trocar tip, Ti-6Al-4V (S2 GUDID 1140-0370TR)"],
    still_guessed=["the trocar tip's length and facet angle", "the trailing end's shape", "the porous surface's depth, "
                   "cell and pore size"],
    min_wall=1.5, min_hole=None, section_axis="y",
    method="Revolved profile: cylinder with a chamfered trailing end; three half-space cuts at 120 deg make the "
           "trocar point.",
    print_note="{fit} Print the whole pin lying flat, several at a time.",
    section_suggestion="The whole pin, lying flat.",
    role="Pressed across a small-bone fracture, osteotomy or fusion (for example in the toes or midfoot) to hold the "
         "alignment, with bone growing into its porous surface.",
    view=(1, -1.6, 0.6),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
