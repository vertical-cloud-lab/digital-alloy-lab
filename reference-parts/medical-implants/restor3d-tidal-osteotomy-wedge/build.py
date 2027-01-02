"""restor3d TiDAL osteotomy wedge (additively manufactured Ti-6Al-4V, single continuous piece, FDA 510(k) K191047).
Reconstruction for issue 579 (grade B): S1 gives a round graft window, a porous body and a strike plate, but no millimeter
values. GUDID lists the K191047 wedges as "restor3d Osteotomy Wedge" (Evans and Cotton, by footprint and thickness). This
models 1101-20181018 (S2), "Wedge, Evans, Medium Footprint, 10mm Thickness". restor3d's TIDAL osteotomy wedge brochure
(S3) tabulates the Evans footprints (width x depth 16 x 18, 18 x 20 and 20 x 22 mm, 8-12 mm thick), which matches the
catalog numbers' size codes (1816, 2018, 2220, depth first): the medium wedge is 18 mm wide, 20 mm deep and 10 mm thick.
S3 also states laser powder bed fusion. The thin end, window and strike plate are est. The porous body is drawn solid.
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
    "S2", "GUDID record 1101-20181018: Titanium (Ti-6AI-4V) Wedge, Evans, Medium Footprint, 10mm Thickness (restor3d Osteotomy Wedge, K191047)",
    "US FDA (GUDID, via openFDA)", "2026-12",
    "https://api.fda.gov/device/udi.json?search=version_or_model_number:%221101-20181018%22",
    "US-gov public record",
    "10 mm thickness (stated) and the 20 x 18 mm medium footprint (the catalog number's size code) of the modeled Evans wedge")
BROCHURE = refpart.Source(
    "S3", "TIDAL Osteotomy Wedge System, Evans and Cotton Wedges brochure (MKG-10019 Rev 00, sizing options); public copy hosted by The Spine Market Group",
    "restor3d", "2021", "https://thespinemarketgroup.com/wp-content/uploads/2023/01/restor3d-osteotomy_wedges-brochure.restor3d.pdf",
    "copyrighted, cited only",
    "Evans wedge footprints (width x depth 16 x 18, 18 x 20, 20 x 22 mm; 8-12 mm thick in 2 mm steps); laser powder bed fusion of titanium alloy; central graft aperture")
S = medlib.sources_from_catalog(SLUG, used_for={"S1": "510(k) summary: Ti-6Al-4V additive, circular graft window, varied footprints and heights"},
                                extra=(GUDID, BROCHURE))
d = {
    "L": Dim(20.0, "S3 sizing table (stated: medium Evans depth 20 mm), the length along the taper; agrees with the size code 2018 of S2", "exact"),
    "W": Dim(18.0, "S3 sizing table (stated: medium Evans width 18 mm), across the wedge", "exact"),
    "t_big": Dim(10.0, "S2 GUDID 1101-20181018 (stated: 10mm Thickness), taken at the thick end", "exact"),
    "t_small": Dim(3.0, "est.: thin edge (not in S1 or S2)", "+-1"),
    "win_d": Dim(8.0, "est.: round graft window diameter (S1: circular window)", "+-2"),
    "plate_t": Dim(1.5, "est.: strike plate thickness on the thick end", "+-0.5"),
}
D = {k: float(v.value) for k, v in d.items()}

body = medlib.wedge(D["L"], D["W"], D["t_big"], D["t_small"], corner_r=2.0)
body = body.cut(cq.Workplane("XY").circle(D["win_d"] / 2).extrude(D["t_big"] + 4).translate((-D["L"] * 0.05, 0, -(D["t_big"] + 4) / 2)))
plate = cq.Workplane("XY").box(D["plate_t"], D["W"] * 0.6, D["t_big"] * 0.6).translate((D["L"] / 2 + D["plate_t"] / 2 - 0.2, 0, 0))
shape = body.union(plate)
part = Part(
    slug=SLUG, name="restor3d TiDAL osteotomy wedge, Evans medium 1101-20181018, 20 x 18 x 10 mm (round window, strike plate, AM Ti-6Al-4V)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="LPBF (S3: laser powder bed fusion of titanium alloy)", grade="B",
    grade_reason="the GUDID record 1101-20181018 (S2) states the 10 mm thickness of the medium Evans wedge and restor3d's "
                 "sizing table (S3) states its 18 mm width and 20 mm depth; the thin end, window and strike plate are est.",
    sources=S, dims=d,
    plausible=["thin-end height (wedge angle)", "strike plate size", "window position and size", "porous body drawn solid"],
    pins_down=["single continuous additively manufactured Ti-6Al-4V piece with a circular graft window (S1)",
               "Evans wedges in small, medium and large footprints, 8-12 mm thick; this one medium, 10 mm (S2)",
               "medium Evans footprint 18 mm wide by 20 mm deep; made by laser powder bed fusion (S3)"],
    still_guessed=["the thin-end height", "window and strike plate"],
    min_wall=2.5, min_hole=8.0, section_axis="y",
    method="Trapezoidal wedge from medlib.wedge, a round vertical bore for graft, and a small strike plate added on the thick end.",
    print_note="{fit} Lay it flat on its long face.",
    section_suggestion="The whole wedge, lying flat.",
    role="Opened into a cut in the foot (an Evans calcaneal lengthening) and struck home by the plate on its thick end, it holds the correction while graft in the window and the porous body integrate.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
