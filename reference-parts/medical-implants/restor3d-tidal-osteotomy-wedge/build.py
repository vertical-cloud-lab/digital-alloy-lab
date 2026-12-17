"""restor3d TiDAL osteotomy wedge (additively manufactured Ti-6Al-4V, single continuous piece, FDA 510(k) K191047).
Reconstruction for issue 579 (grade D): S1 gives a round graft window, a porous body and a strike plate, but no millimeter values; a
mid-size wedge is drawn at est. dimensions. The porous body is drawn solid (type and sizes unpublished).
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

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={"S1": "510(k) summary: Ti-6Al-4V additive, circular graft window, varied footprints and heights"})
d = {
    "L": Dim(22.0, "est.: length along the taper", "+-4"),
    "W": Dim(20.0, "est.: width", "+-4"),
    "t_small": Dim(3.0, "est.: thin edge", "+-1"),
    "t_big": Dim(10.0, "est.: thick edge", "+-3"),
    "win_d": Dim(8.0, "est.: round graft window diameter (S1: circular window)", "+-2"),
    "plate_t": Dim(1.5, "est.: strike plate thickness on the thick end", "+-0.5"),
}
D = {k: float(v.value) for k, v in d.items()}

body = medlib.wedge(D["L"], D["W"], D["t_big"], D["t_small"], corner_r=2.0)
body = body.cut(cq.Workplane("XY").circle(D["win_d"] / 2).extrude(D["t_big"] + 4).translate((-D["L"] * 0.05, 0, -(D["t_big"] + 4) / 2)))
plate = cq.Workplane("XY").box(D["plate_t"], D["W"] * 0.6, D["t_big"] * 0.6).translate((D["L"] / 2 + D["plate_t"] / 2 - 0.2, 0, 0))
shape = body.union(plate)
part = Part(
    slug=SLUG, name="restor3d TiDAL osteotomy wedge (mid-size, round window, strike plate, AM Ti-6Al-4V)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="additive manufacturing (process not named)", grade="D",
    grade_reason="the sources give no dimensions; the envelope is a typical size for this kind of implant and the shape a plausible one",
    sources=S, dims=d,
    plausible=["strike plate size", "window position", "all dimensions", "porous body drawn solid"],
    pins_down=["single continuous additively manufactured Ti-6Al-4V piece with a circular graft window (S1)"],
    still_guessed=["all dimensions"],
    min_wall=2.5, min_hole=8.0, section_axis="y",
    method="Trapezoidal wedge from medlib.wedge, a round vertical bore for graft, and a small strike plate added on the thick end.",
    print_note="Fits FT-1 at full size lying on its side (about 23 x 20 x 10 mm).",
    section_suggestion="The whole wedge, on its side.",
    role="Opened into a cut in the foot (calcaneal or cuneiform osteotomy) and struck home by the plate on its thick end, it holds the correction while graft in the window and the porous body integrate.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
