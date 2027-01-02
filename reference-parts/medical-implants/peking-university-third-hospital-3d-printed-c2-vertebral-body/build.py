"""Customized 3D-printed C2 vertebral body (Peking University Third Hospital) (EBM Ti-6Al-4V; custom device in a study; NMPA status not found).
Reconstruction for issue 579 (grade D): S1 says the shape matches the patient's contact surfaces and gives no dimensions, so a typical C2-sized kidney prism stands in.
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
    "ML": Dim(22.0, "est.: typical axis-vertebra body width; none stated (S1)", "+-3"),
    "AP": Dim(17.0, "est.: typical C2 body depth", "+-3"),
    "height": Dim(24.0, "est.: typical C2 body-to-odontoid-base height after tumor resection", "+-6"),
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
    slug=SLUG, name="Customized C2 vertebral body, typical size (EBM Ti-6Al-4V)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="EBM (S1)", grade="D",
    grade_reason="no dimension is published; patient specific",
    sources=S, dims=d,
    plausible=["kidney-shaped prism", "central graft channel", "side windows", "chamfered endplates"],
    pins_down=["EBM Ti-6Al-4V (S1, S2)", "shape matches the contact surfaces (S1)"],
    still_guessed=["every dimension", "the true shape follows the patient's anatomy and the adjacent endplates"],
    min_wall=1.0, min_hole=3.0, section_axis="y",
    method="A kidney outline extruded to the vertebral-body height, with a central channel and a side window cut through it.",
    print_note="Too tall for FT-1 whole (0.896x on D40); print a 11 mm tall section. Dimensions are guesses.",
    role="Replaces the C2 vertebral body removed for a tumor, sitting between C1 and C3 and restoring the load path of the upper cervical spine; posterior fixation is added.",
    view=(1, -1.3, 0.8),
)
medlib.finish_implant(part, body, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
