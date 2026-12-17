"""Anatomics / CSIRO titanium calcaneus (2014, EBM Ti-6Al-4V on an Arcam A1, custom-made device in Australia).
Reconstruction for issue 579 (grade D): a one-off patient-specific heel bone with no published dimensions; a generic adult calcaneus
envelope (est. about 80 x 40 x 50 mm) is drawn, with the posterior tuberosity, a raised sustentaculum on the medial side and an
anterior face for the cuboid.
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
S = medlib.sources_from_catalog(SLUG, used_for={"S1": "case report: Ti-6Al-4V powder, EBM on an Arcam A1, custom calcaneus", "S2": "supporting"})
d = {
    "L": Dim(80.0, "est.: adult calcaneus length 70-85 mm (anatomy; not in the sources)", "+-8"),
    "W": Dim(40.0, "est.: width at the tuberosity about 40 mm", "+-6"),
    "H": Dim(50.0, "est.: height at the posterior facet 45-55 mm", "+-6"),
}
D = {k: float(v.value) for k, v in d.items()}


def sec(x, ry, rz, zc, yc, w=None):
    return (x, ry, rz, zc, yc)

secs = [(0, 15, 14, 4, 0), (10, 19, 19, 6, 0), (28, 15, 21, 8, 0), (50, 11, 20, 12, -1), (68, 9, 16, 12, -1), (80, 10, 14, 9, -1)]
w = None
for i, (x, ry, rz, zc, yc) in enumerate(secs):
    if w is None:
        w = cq.Workplane("YZ").workplane(offset=x).center(yc, zc).ellipse(ry, rz)
    else:
        px, pyc, pzc = secs[i - 1][0], secs[i - 1][4], secs[i - 1][3]
        w = w.workplane(offset=x - px).center(yc - pyc, zc - pzc).ellipse(ry, rz)
body = w.loft(combine=True)
# sustentaculum tali: a shelf on the medial side
shelf = cq.Workplane("XY").box(24, 12, 7).edges().fillet(2.5).translate((46, 14, 10))
body = body.union(shelf)
# flatten the sole
body = body.cut(cq.Workplane("XY").box(200, 100, 30, centered=(True, True, False)).translate((0, 0, -39)))
bb = body.val().BoundingBox()
s = body.val().transformGeometry(cq.Matrix([[D["L"] / bb.xlen, 0, 0, 0], [0, D["W"] / bb.ylen, 0, 0], [0, 0, D["H"] / bb.zlen, 0]]))
shape = cq.Workplane("XY").add(s)
part = Part(
    slug=SLUG, name="Anatomics / CSIRO titanium calcaneus, 2014 (generic adult heel-bone envelope, EBM Ti-6Al-4V)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="EBM (Arcam A1)", grade="D",
    grade_reason="the sources give no dimensions; the envelope is a typical size for this kind of implant and the shape a plausible one",
    sources=S, dims=d,
    plausible=["entire shape", "sustentaculum shelf", "flat sole"],
    pins_down=["Ti-6Al-4V powder, electron beam melting on an Arcam A1 (S1)"],
    still_guessed=["all dimensions and the shape; the porous regions and suture holes are not modeled"],
    min_wall=3.0, min_hole=3.0, section_axis="y",
    method="Six elliptical sections lofted along the heel-bone axis, a sustentaculum shelf added on the medial side, the sole flattened, then scaled to 80 x 40 x 50 mm.",
    print_note="About 80 x 40 x 50 mm: too tall for FT-1 at full size; print at 0.2 scale, or the lower 10 mm slab lying flat.",
    section_suggestion="A 10 mm thick horizontal slab of the lower body, printed flat.",
    role="Replaces the heel bone of a patient after a tumor or severe destruction: the Achilles tendon attaches at the back, the talus sits on its upper facets, and the cuboid meets its front face.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
