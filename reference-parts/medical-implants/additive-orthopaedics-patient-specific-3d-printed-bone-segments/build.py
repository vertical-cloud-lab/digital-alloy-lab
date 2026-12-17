"""Additive Orthopaedics patient-specific 3D-printed bone segments (FDA 510(k) K180239).
Reconstruction for issue 579 (grade D): the summary text could not be read and no dimensions or shape are given; a generic
hollow bone-segment replica (a short shaft piece with fenestrations) at est. foot-bone size stands in. Material is est. titanium
(the company's plates are Ti-6Al-4V ELI).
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
S = medlib.sources_from_catalog(SLUG, used_for={"S1": "510(k) title: patient-specific 3D-printed bone segments", "S2": "supporting record"})
d = {
    "L": Dim(35.0, "est.: segment length (a metatarsal-size piece)", "+-15"),
    "OD": Dim(16.0, "est.: outer diameter", "+-5"),
    "ID": Dim(8.0, "est.: medullary bore", "+-3"),
    "flare": Dim(1.3, "est.: end flare factor of a long-bone segment", "+-0.2"),
    "win": Dim(5.0, "est.: lattice fenestration size", "+-2"),
}
D = {k: float(v.value) for k, v in d.items()}

outer = (cq.Workplane("XY").circle(D["OD"] / 2 * D["flare"]).workplane(offset=D["L"] * 0.25).circle(D["OD"] / 2)
         .workplane(offset=D["L"] * 0.5).circle(D["OD"] / 2).workplane(offset=D["L"] * 0.25).circle(D["OD"] / 2 * D["flare"]).loft(ruled=True))
shape = outer.cut(cq.Workplane("XY").circle(D["ID"] / 2).extrude(D["L"] + 2).translate((0, 0, -1)))
for k in range(4):
    for z in (D["L"] * 0.35, D["L"] * 0.65):
        win = cq.Workplane("XY").box(D["OD"] * 2, D["win"], D["win"]).translate((0, 0, z)).rotate((0, 0, 0), (0, 0, 1), 45 * k)
        shape = shape.cut(win.intersect(cq.Workplane("XY").circle(D["OD"] / 2 + 3).circle(D["ID"] / 2 - 0.0).extrude(D["L"])) if False else win.cut(cq.Workplane("XY").circle(D["ID"] / 2 - 0.5).extrude(D["L"] + 2)))
part = Part(
    slug=SLUG, name="Additive Orthopaedics patient-specific bone segment (generic hollow shaft piece, est. titanium)",
    catalog_id=SLUG, material="Ti-6Al-4V ELI", process="3D printing (powder bed fusion assumed; not named)", grade="D",
    grade_reason="the sources give no dimensions; the envelope is a typical size for this kind of implant and the shape a plausible one",
    sources=S, dims=d,
    plausible=["the whole shape (the source gives none)", "material (est.)", "fenestrations"],
    pins_down=["a patient-specific 3D-printed bone segment, cleared as K180239 (S1 title)"],
    still_guessed=["everything: shape, size, material, structure"],
    min_wall=2.0, min_hole=5.0, section_axis="y",
    method="Lofted tube with flared ends, a medullary bore and fenestrations cut through the shaft in four directions.",
    print_note="35 mm tall and 21 mm across: too tall for FT-1 standing and too thick lying down; print at 0.5 scale, or a 10 mm slice of the shaft.",
    section_suggestion="A 10 mm long ring slice of the shaft, flat.",
    role="Replaces a missing segment of bone, matched to the patient's CT, so the limb keeps its length; ends are fixed with screws or plates and bone grows through the fenestrations.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
