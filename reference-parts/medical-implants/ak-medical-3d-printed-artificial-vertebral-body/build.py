"""AK Medical 3D-printed artificial vertebral body (cervical, EBM) (EBM porous Ti-6Al-4V; NMPA Class III; number not verified).
Reconstruction for issue 579 (grade D): no dimension is published in the abstract (S1), so a typical cervical vertebral-body replacement size stands in.
No pore size or porosity is published in the sources read, so no lattice section is built; the porous body is drawn
solid in the envelope.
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
S = medlib.sources_from_catalog(SLUG)
d = {
    "ML": Dim(18.0, "est.: typical cervical body width; none stated (S1)", "+-3"),
    "AP": Dim(14.0, "est.: typical cervical body depth", "+-3"),
    "height": Dim(28.0, "est.: typical one-level corpectomy height", "+-6"),
    "channel_d": Dim(8.0, "est.: central graft channel", "+-2"),
    "tooth_pitch": Dim(1.5, "est.: endplate teeth", "+-0.4"),
}
D = {k: float(v.value) for k, v in d.items()}
pts, _ = medlib.outline_points("kidney", D["ML"], D["AP"], notch_w=D["ML"] * 0.2, notch_d=D["AP"] * 0.12)
body = cq.Workplane("XY").polyline(pts).close().extrude(D["height"])
body = body.faces(">Z or <Z").edges().chamfer(0.8)
body = body.cut(cq.Workplane("XY").circle(D["channel_d"] / 2).extrude(D["height"] + 2).translate((0, D["AP"] * 0.04, -1)))
# transverse side windows through the walls
win = cq.Workplane("XZ").rect(D["channel_d"], D["height"] * 0.4).extrude(D["AP"] * 2, both=True).translate((0, 0, D["height"] / 2))
body = body.cut(win)
part = Part(
    slug=SLUG, name="AK Medical cervical artificial vertebral body, typical size (EBM porous Ti-6Al-4V)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="EBM (S1)", grade="D",
    grade_reason="no dimension is published",
    sources=S, dims=d,
    plausible=["kidney-shaped prism", "central graft channel", "side windows", "chamfered endplates"],
    pins_down=["porous Ti-6Al-4V made by EBM (S1)"],
    still_guessed=["every dimension", "the true shape follows the patient's anatomy and the adjacent endplates"],
    min_wall=1.0, min_hole=3.0, section_axis="y",
    method="A kidney outline extruded to the vertebral-body height, with a central channel and a side window cut through it.",
    print_note="Fits FT-1 at full size (about 18.0 x 14.0 x 28.0 mm); the dimensions are guesses.",
    role="Replaces a cervical vertebral body removed in a corpectomy, held between the vertebrae above and below with an anterior plate, and filled with bone graft.",
    view=(1, -1.3, 0.8),
)
medlib.finish_implant(part, body, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
